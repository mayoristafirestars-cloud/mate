"""Pruebas de la 0.9: socios CIFRADOS, y el trato entre dos negocios (los pasos de la
conversación y su huella). Las que cifran de verdad piden el paquete 'cryptography' (si no
está, se saltean); el camino "falta la biblioteca" se prueba simulando que no está.
Correr con: python3 -m pytest mate/pruebas -q"""

import base64
import hashlib
import hmac
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

import pytest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

import mate  # noqa: E402


@pytest.fixture(autouse=True)
def sin_red_ni_registro(monkeypatch):
    """Ninguna prueba sale a la red, ni anota en el registro de errores de uso de verdad."""
    import urllib.request

    def nadie_sale(*_a, **_k):
        raise AssertionError("una prueba quiso salir a la red")

    monkeypatch.setattr(urllib.request, "urlopen", nadie_sale)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("MATE_SIN_REGISTRO", "1")
    monkeypatch.setattr(mate, "_QUIEN_ME_LANZO", "")
    monkeypatch.setenv("MATE_ORDEN", "python")
    monkeypatch.delenv("OneDrive", raising=False)
    monkeypatch.delenv("OneDriveConsumer", raising=False)


@pytest.fixture
def biblioteca():
    """Las pruebas que cifran de verdad: con el paquete instalado tienen que CORRER."""
    pytest.importorskip("cryptography")
    clase = mate.biblioteca_de_cifrado()
    assert clase is not None
    return clase


@pytest.fixture
def sin_biblioteca(monkeypatch):
    """Como en una PC sin el paquete: la única puerta a la biblioteca dice que no está.
    (Tapar sys.modules["cryptography"] no alcanza: si otra prueba ya la importó, el
    submódulo sigue cargado y el import anda igual.)"""
    monkeypatch.setattr(mate, "biblioteca_de_cifrado", lambda: None)


# ── ayudas ──
CIFRAS = "0123456789" * 4
CLAVE = CIFRAS + "0183"  # una clave CIFRADA fija, con su control: solo para estas pruebas
FIRMADA = CIFRAS + "0469"  # la misma, con el control de las sin cifrar (la de la 0.8)
OTRA = "9876543210" * 4 + mate.control_de_clave("9876543210" * 4, True)

TRATO = """\
# El trato de las pruebas (el mismo del ejemplo 14).
mensaje Pedido { pedido: texto, producto: texto, cantidad: numero desde 1 hasta 1000 }
mensaje Cotizacion {
    pedido: texto, producto: texto, cantidad: numero desde 1 hasta 1000,
    precio_unitario: numero desde 0, total: numero desde 0,
    hay: logico, vale_hasta: texto
}
mensaje Confirmacion { pedido: texto, total: numero desde 0 }
mensaje Confirmado { pedido: texto }
contrato conversacion {
    id: "pedido",
    entre: ["comprador", "proveedor"],
    inicio: "nuevo",
    final: ["confirmado", "sin_stock"],
    pasos: [
        { estado: "nuevo",       origen: "comprador", mensaje: "Pedido",       sigue: "pedido" },
        { estado: "pedido",      origen: "proveedor", mensaje: "Cotizacion",   sigue: "cotizado",  campos: { hay: verdadero } },
        { estado: "pedido",      origen: "proveedor", mensaje: "Cotizacion",   sigue: "sin_stock", campos: { hay: falso } },
        { estado: "cotizado",    origen: "comprador", mensaje: "Confirmacion", sigue: "confirmando" },
        { estado: "confirmando", origen: "proveedor", mensaje: "Confirmado",   sigue: "confirmado" }
    ]
}
"""

COMPRADOR = """\
usar "trato.mate"
usar socio Proveedor como proveedor
mensaje Pedir { pedido: texto, cantidad: numero }
mensaje Confirmar { pedido: texto }
mensaje Romper { pedido: texto }
agente Compras {
    estado recordado vistos = []
    al recibir Pedir como p {
        vistos = agregar(vistos, "pido " + p.pedido)
        enviar Pedido { pedido: p.pedido, producto: "yerba", cantidad: p.cantidad } a Proveedor
    }
    al recibir Confirmar como k {
        vistos = agregar(vistos, "confirmo " + k.pedido)
        enviar Confirmacion { pedido: k.pedido, total: 500 } a Proveedor
    }
    al recibir Romper como r {
        enviar Pedido { pedido: r.pedido, producto: "yerba", cantidad: 5 } a Proveedor
        fallar "me arrepentí"
    }
    al recibir Cotizacion como c { vistos = agregar(vistos, "cotizado " + c.pedido) }
    al recibir Confirmado como c { vistos = agregar(vistos, "listo " + c.pedido) }
    al fallar como f { vistos = agregar(vistos, "rechazado " + f.mensaje.pedido) }
}
"""

PROVEEDOR = """\
usar "trato.mate"
usar socio Cliente como comprador
agente Ventas {
    estado recordado anotados = []
    al recibir Pedido como p {
        si p.producto == "bomba" { fallar "eso no" }
        anotados = agregar(anotados, p.pedido)
        responder Cotizacion {
            pedido: p.pedido, producto: p.producto, cantidad: p.cantidad,
            precio_unitario: 100, total: 100 * p.cantidad, hay: p.cantidad < 500,
            vale_hasta: "hoy"
        }
    }
    al recibir Confirmacion como c {
        anotados = agregar(anotados, "confirma " + c.pedido)
        responder Confirmado { pedido: c.pedido }
    }
}
"""


def orden(capsys, monkeypatch, donde, *argumentos, respuestas=()):
    """Corre una orden de Mate parada en esa carpeta. Lo que se "teclea" sale de respuestas
    (cuando se acaban, es como si no hubiera teclado)."""
    cola = list(respuestas)

    def entrada(pregunta=""):
        print(pregunta)
        if not cola:
            raise EOFError
        return cola.pop(0)

    monkeypatch.setattr("builtins.input", entrada)
    monkeypatch.chdir(donde)
    capsys.readouterr()
    codigo = mate.main([str(a) for a in argumentos])
    capturado = capsys.readouterr()
    return codigo, capturado.out, capturado.err


def negocio(base, nombre, fuente, socio, lado, clave=CLAVE, renglones="", trato=TRATO,
            **ficha):
    """Arma la carpeta de un negocio: su programa, su copia del trato y su clave."""
    carpeta = base / nombre
    carpeta.mkdir(exist_ok=True)
    (carpeta / f"{nombre}.mate").write_text(fuente + renglones, encoding="utf-8")
    if trato is not None:
        (carpeta / "trato.mate").write_text(trato, encoding="utf-8")
    compartida = base / "compartida"
    compartida.mkdir(exist_ok=True)
    for sub in ("de-a", "de-b"):
        (compartida / sub).mkdir(exist_ok=True)
    if clave:
        mate.guardar_socios(str(carpeta / f"{nombre}.mate"), {socio: dict(
            {"clave": clave, "lado": lado, "carpeta": str(compartida), "estrenado": False},
            **ficha)})
    return carpeta


def par(base, clave=CLAVE, trato_del_proveedor=TRATO):
    """Un comprador (lado A) y un proveedor (lado B) con la misma clave y la compartida."""
    comprador = negocio(base, "comprador", COMPRADOR, "Proveedor", "A", clave)
    proveedor = negocio(base, "proveedor", PROVEEDOR, "Cliente", "B", clave,
                        trato=trato_del_proveedor)
    return comprador, proveedor, base / "compartida"


def con_renglones(carpeta, renglones, fuente=None):
    """Cambia los renglones sueltos del programa (lo que hace en la próxima corrida)."""
    if fuente is None:
        fuente = COMPRADOR if carpeta.name == "comprador" else PROVEEDOR
    (carpeta / f"{carpeta.name}.mate").write_text(fuente + renglones, encoding="utf-8")


def correr(capsys, monkeypatch, carpeta, *respuestas, renglones=None, opciones=()):
    if renglones is not None:
        con_renglones(carpeta, renglones)
    return orden(capsys, monkeypatch, carpeta, "correr", f"{carpeta.name}.mate", *opciones,
                 respuestas=list(respuestas))


def pedir(pedido, cantidad=5):
    return f'enviar Pedir {{ pedido: "{pedido}", cantidad: {cantidad} }} a Compras\n'


def memoria(carpeta):
    archivo = carpeta / f"{carpeta.name}.memoria.json"
    if not archivo.exists():
        return {}
    return json.loads(archivo.read_text(encoding="utf-8-sig"))


def de_socio(carpeta, socio=None):
    socios = memoria(carpeta).get("correo", {}).get("socios", {})
    return socios.get(socio or ("Proveedor" if carpeta.name == "comprador" else "Cliente"), {})


def charla(carpeta, pedido):
    return de_socio(carpeta).get("charlas", {}).get(pedido, {})


def en_que_anda(carpeta, pedido):
    """"abierta: estado", o el cierre, de esa conversación en la memoria de ese negocio."""
    ficha = charla(carpeta, pedido)
    return ficha.get("cierre") or (f"abierta: {ficha['estado']}" if ficha else "no existe")


def estado_de(carpeta, agente, nombre):
    return memoria(carpeta).get("agentes", {}).get(agente, {}).get("estado", {}).get(nombre)


def sobres(carpeta):
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(carpeta.iterdir())
            if p.name.endswith(".json")]


def rechazados(carpeta):
    """{archivo: motivo} de lo que hay en 'rechazados' de ese negocio."""
    lugar = carpeta / f"{carpeta.name}.buzon" / "rechazados"
    if not lugar.is_dir():
        return {}
    return {p.name: p.read_text(encoding="utf-8-sig") for p in sorted(lugar.iterdir())
            if p.name.endswith(".motivo.txt")}


def todo_lo_escrito(carpeta):
    """Los bytes de todos los archivos de esa carpeta (y de las de adentro), juntos."""
    return b"\n".join(p.read_bytes() for p in sorted(carpeta.rglob("*")) if p.is_file())


def huella_del_trato(texto=TRATO):
    return mate.Trato.del_programa(mate.analizar(texto)).huella


def interior(numero, mensaje, clase="mensaje", **cambios):
    identidad = f"20260101T000000-{'ab' * 10}-{numero:04d}"
    adentro = {"id": identidad, "clase": clase,
               "de": {"programa": "otro", "agente": "Alguien"},
               "para": {"programa": "(socio)", "agente": "(socio)"},
               "conversacion": identidad, "en_respuesta_a": None,
               "cuando": "2026-01-01T00:00:00", "mensaje": mensaje}
    adentro.update(cambios)
    return adentro


def del_otro(numero, mensaje, lado, papel, clave=CLAVE, trato=TRATO, **cambios):
    """Un sobre como el que escribiría el otro negocio con esa clave (cifrado si la clave
    es cifrada; firmado si no), con la huella de su trato y su papel."""
    adentro = interior(numero, mensaje, **cambios)
    if trato is not None:
        adentro.setdefault("trato", trato if len(trato) == 32 else huella_del_trato(trato))
        adentro.setdefault("papel", papel)
    quien = {"huella": mate.huella_de_clave(clave), "lado": lado, "numero": numero}
    if mate.es_clave_cifrada(clave):
        return mate.cifrar_sobre(adentro, clave, quien)
    sobre = dict(adentro, mate_buzon=2, socio=quien)
    sobre["firma"] = mate.firma_de_sobre(sobre, clave, lado)
    return sobre


def dejar(compartida, sobre, nombre=None):
    lado = sobre["socio"]["lado"] if isinstance(sobre.get("socio"), dict) else "B"
    carpeta = compartida / f"de-{str(lado).lower()}"
    archivo = carpeta / (nombre or f"{int(sobre['socio']['numero']):08d}-{'0' * 8}.json")
    archivo.write_text(json.dumps(sobre), encoding="utf-8")
    return archivo


PEDIDO = {"tipo": "Pedido", "campos": {"pedido": "P-1", "producto": "yerba", "cantidad": 5}}
CONFIRMACION = {"tipo": "Confirmacion", "campos": {"pedido": "P-1", "total": 500}}


def cotizacion(pedido="P-1", hay=True, **campos):
    return {"tipo": "Cotizacion", "campos": dict({
        "pedido": pedido, "producto": "yerba", "cantidad": 5, "precio_unitario": 100,
        "total": 500, "hay": hay, "vale_hasta": "hoy"}, **campos)}


def ficha_de(lado="A", clave=CLAVE):
    return {"clave": clave, "lado": lado, "carpeta": "x", "estrenado": True,
            **({"cifrado": True} if mate.es_clave_cifrada(clave) else {})}


# ── 1. la clave dice el modo ──
def test_la_clave_cifrada_tiene_otro_control_y_la_08_no_la_carga():
    """El modo va en las 4 cifras de control. Una clave cifrada no cierra con el control de
    la 0.8 (recalculado acá como lo hacía): una 0.8.1 no la carga, y falla del lado seguro."""
    def control_de_la_08(cifras):
        resumen = hashlib.sha256(("mate-socio-1 clave " + cifras).encode("ascii")).hexdigest()
        return f"{int(resumen, 16) % 10000:04d}"

    assert mate.clave_y_modo(CLAVE) == (CLAVE, True)
    assert mate.clave_y_modo(FIRMADA) == (FIRMADA, False)
    assert mate.clave_de_socio_valida(CLAVE) == CLAVE and mate.es_clave_cifrada(CLAVE)
    assert not mate.es_clave_cifrada(FIRMADA) and not mate.es_clave_cifrada("cualquiera")
    assert control_de_la_08(CIFRAS) == "0469" != CLAVE[-4:]
    assert mate.control_de_clave(CIFRAS) == control_de_la_08(CIFRAS)  # (la 0.8 no cambió)
    for _ in range(300):
        nueva = mate.nueva_clave_de_socio(True)
        assert mate.clave_y_modo(nueva) == (nueva, True)
        # ninguna generada coincide en los dos controles: la 0.8 nunca la toma por buena
        assert control_de_la_08(nueva[:-4]) != nueva[-4:]
        comun = mate.nueva_clave_de_socio()
        assert mate.clave_y_modo(comun) == (comun, False)
    # Las huellas y los controles de 6 cifras de las dos son distintos: son otra clave.
    assert mate.huella_de_clave(CLAVE) == "b65cb3c4" != mate.huella_de_clave(FIRMADA)
    assert mate.control_de_socio(CLAVE) == "735 884"
    assert mate.modo_a_la_vista(CLAVE) == "CIFRADA" and mate.modo_a_la_vista(FIRMADA) == "SIN CIFRAR"


def test_si_los_dos_controles_coinciden_la_clave_es_sin_cifrar(monkeypatch):
    """El orden es fijo: primero el control de las sin cifrar. Una clave de la 0.8 sigue
    siendo sin cifrar aunque (1 en 10.000) su control cifrado dé lo mismo, y una clave
    cifrada nunca se genera así."""
    de_verdad = mate.control_de_clave
    monkeypatch.setattr(mate, "control_de_clave", lambda cifras, cifrada=False: "1234")
    assert mate.clave_y_modo(CIFRAS + "1234") == (CIFRAS + "1234", False)
    veces = []

    def control(cifras, cifrada=False):
        veces.append(cifras)
        if len({v for v in veces}) == 1:  # la primera candidata: los dos controles iguales
            return "1234"
        return de_verdad(cifras, cifrada)

    monkeypatch.setattr(mate, "control_de_clave", control)
    nueva = mate.nueva_clave_de_socio(True)
    assert nueva[:-4] != veces[0] and nueva[-4:] == de_verdad(nueva[:-4], True)


def test_una_ficha_con_el_cifrado_editado_a_mano_no_vale(tmp_path):
    """El modo lo dice la clave; "cifrado" en la ficha es solo informativo. Si alguien lo
    cambia a mano en el archivo (para "bajar" a sin cifrar), la ficha es mala."""
    programa = str(tmp_path / "p.mate")
    archivo = tmp_path / "p.socios.json"
    mate.guardar_socios(programa, {"Socio": {"clave": CLAVE, "lado": "A",
                                             "carpeta": "c", "estrenado": False}})
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    assert datos["socios"]["Socio"]["cifrado"] is True  # (lo anota Mate, según la clave)
    assert mate.leer_socios(programa)[0]["Socio"]["cifrado"] is True
    for cambio in (False, None, "no", 0):
        datos["socios"]["Socio"]["cifrado"] = cambio
        archivo.write_text(json.dumps(datos), encoding="utf-8")
        fichas, problema = mate.leer_socios(programa)
        assert fichas == {} and "no entiendo" in problema
    del datos["socios"]["Socio"]["cifrado"]
    archivo.write_text(json.dumps(datos), encoding="utf-8")
    assert mate.leer_socios(programa)[0] == {}
    # ...y al revés: una clave sin cifrar marcada como cifrada tampoco vale.
    mate.guardar_socios(programa, {"Socio": {"clave": FIRMADA, "lado": "A", "carpeta": "c",
                                             "estrenado": False, "cifrado": True}})
    datos = json.loads(archivo.read_text(encoding="utf-8"))
    assert "cifrado" not in datos["socios"]["Socio"]  # (guardar lo corrige según la clave)
    datos["socios"]["Socio"]["cifrado"] = True
    archivo.write_text(json.dumps(datos), encoding="utf-8")
    assert mate.leer_socios(programa)[0] == {}


SOCIOS_DE_LA_081 = """{
  "que_es": "Las claves de los socios de local.mate. NO lo copies, no lo mandes y no lo subas a ningún lado: quien lo tenga puede firmar mensajes como vos o como tu socio. No se edita a mano: lo lleva la orden 'socio' de Mate.",
  "socios": {
    "Socio": {
      "clave": "01234567890123456789012345678901234567890469",
      "lado": "A",
      "carpeta": "CARPETA",
      "estrenado": true,
      "antes": [{"huella": "0a1b2c3d", "lado": "B"}]
    }
  }
}
"""

RECIBE = """\
mensaje Dato { n: numero desde 1 hasta 100, nota: texto }
usar socio Socio acepta Dato
agente Caja {
    estado recordado suma = 0
    al recibir Dato como d { suma = suma + d.n }
}
"""


def test_los_archivos_de_la_081_se_siguen_leyendo_y_su_sobre_firmado_se_entrega(
        tmp_path, capsys, monkeypatch):
    """Compatibilidad: el archivo de claves y la memoria que dejó la 0.8.1 (acá, escritos a
    mano tal como los escribía) se leen, la cuenta sigue, y un sobre firmado de la 0.8 de
    un socio sin cifrar se entrega igual que antes."""
    local = tmp_path / "local"
    compartida = tmp_path / "compartida"
    for carpeta in (local, compartida, compartida / "de-a", compartida / "de-b"):
        carpeta.mkdir()
    (local / "local.mate").write_text(RECIBE, encoding="utf-8")
    (local / "local.socios.json").write_text(
        SOCIOS_DE_LA_081.replace("CARPETA", str(compartida).replace("\\", "\\\\")),
        encoding="utf-8")
    huella = mate.huella_de_clave(FIRMADA)
    assert huella == "e07089c2"  # (la de la 0.8: el vector fijo de test_socios)
    (local / "local.memoria.json").write_text(json.dumps({
        "mate_memoria": 1, "programa": "local.mate", "agentes": {
            "Caja": {"estado": {"suma": 7}}},
        "correo": {"enviados": [], "socios": {"Socio": {
            "huella": huella, "enviado": 3, "piso": 0, "vistos": {"1": "ab" * 8},
            "traidos": [], "ids": {}, "por_salir": [], "en_espera": [], "rotos": {}}}}}),
        encoding="utf-8")
    fichas, problema = mate.leer_socios(str(local / "local.mate"))
    assert problema is None and fichas["Socio"] == {
        "clave": FIRMADA, "lado": "A", "carpeta": str(compartida), "estrenado": True,
        "antes": [{"huella": "0a1b2c3d", "lado": "B"}]}
    leida = mate.leer_correo_de_memoria(str(local / "local.memoria.json"))["socios"]["Socio"]
    assert leida["enviado"] == 3 and leida["vistos"] == {"1": "ab" * 8}
    assert "charlas" not in leida and "fue_cifrado" not in leida
    # Un sobre firmado como los de la 0.8 (sin "trato" ni nada nuevo):
    sobre = interior(2, {"tipo": "Dato", "campos": {"n": 5, "nota": "hola"}})
    sobre.update(mate_buzon=2, socio={"huella": huella, "lado": "B", "numero": 2})
    sobre["firma"] = mate.firma_de_sobre(sobre, FIRMADA, "B")
    dejar(compartida, sobre)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert codigo == 0 and "(control 663 460, SIN cifrar) te manda Dato" in salida
    assert estado_de(local, "Caja", "suma") == 12
    assert "SIN cifrar" in err and "socio cifrar local.mate Socio" in err  # (un renglón)
    assert err.count("SIN cifrar") == 1
    assert de_socio(local, "Socio")["enviado"] == 3  # (la cuenta de la 0.8.1 sigue)


def test_con_socio_sin_cifrar_y_sin_pasos_el_sobre_sale_como_en_la_08(
        tmp_path, capsys, monkeypatch):
    """Sin clave cifrada y sin 'como', el sobre firmado trae exactamente las claves de la
    0.8 (ni "trato" ni "papel"), y su firma verifica como entonces."""
    fuente = RECIBE + 'enviar Dato { n: 1, nota: "va" } a Socio\n'
    local = negocio(tmp_path, "local", fuente, "Socio", "A", FIRMADA, trato=None)
    assert orden(capsys, monkeypatch, local, "correr", "local.mate")[0] == 0
    (sobre,) = sobres(tmp_path / "compartida" / "de-a")
    assert set(sobre) == {"mate_buzon", "id", "clase", "de", "para", "conversacion",
                          "en_respuesta_a", "cuando", "mensaje", "socio", "firma"}
    assert sobre["mate_buzon"] == 2
    assert sobre["firma"] == mate.firma_de_sobre(sobre, FIRMADA, "A")
    assert "charlas" not in de_socio(local, "Socio")


# ── 2. el sobre cifrado ──
INTERIOR_FIJO = {
    "id": "20260101T000000-abababababababababab-0001", "clase": "mensaje",
    "de": {"programa": "proveedor", "agente": "Ventas"},
    "para": {"programa": "(socio)", "agente": "(socio)"},
    "conversacion": "20260101T000000-abababababababababab-0001",
    "en_respuesta_a": None, "cuando": "2026-01-01T00:00:00",
    "mensaje": {"tipo": "Cotizacion", "campos": {
        "pedido": "A-17 ñandú", "precio": 3500.5, "hay": True}}}
QUIEN_FIJO = {"huella": "b65cb3c4", "lado": "B", "numero": 17}


def test_vector_fijo_del_cifrado(biblioteca):
    """Clave, sal y número fijos dan EXACTAMENTE ese sobre: si cambia, dos negocios dejan
    de entenderse. Y la biblioteca pasa el caso conocido de la RFC 8439."""
    assert mate._vector_de_cifrado(biblioteca) is True
    sal = bytes(range(16))
    assert mate._clave_de_mensaje(CLAVE, "B", sal, 17).hex() == (
        "26b164d88528bc6e5ae00d52219fc8b9490d57fa1f023fe9d21f6eeb63d8132b")
    assert mate._datos_asociados(QUIEN_FIJO, sal.hex()) == (
        b'mate-sobre-3\n{"mate_buzon":3,"sal":"000102030405060708090a0b0c0d0e0f",'
        b'"socio":{"huella":"b65cb3c4","lado":"B","numero":17}}')
    sobre = mate.cifrar_sobre(INTERIOR_FIJO, CLAVE, QUIEN_FIJO, sal=sal)
    assert set(sobre) == {"mate_buzon", "socio", "sal", "cifrado"}
    assert sobre["mate_buzon"] == 3 and sobre["socio"] == QUIEN_FIJO
    assert sobre["sal"] == "000102030405060708090a0b0c0d0e0f"
    assert sobre["cifrado"].startswith(
        "fVrpKkpnfwLS+I8XaDpz/V4ZoUu/RfUdQIu8xPosnv7Ochy0LngF2YJSAY/q5kGW")
    crudo = base64.b64decode(sobre["cifrado"])
    assert len(crudo) == 4096 + 16
    assert hashlib.sha256(crudo).hexdigest() == (
        "99b5e666467c7c751cb2839c374d2dde6939cec8a86ee452a14e079c87755668")
    assert mate.nombre_de_sobre(sobre) == "00000017-99b5e666.json"
    motivo, abierto = mate.abrir_sobre_cifrado(sobre, CLAVE)
    assert motivo is None and abierto["marca"] == "99b5e666467c7c75"
    assert abierto["mate_buzon"] == 3 and abierto["socio"] == QUIEN_FIJO
    assert {k: v for k, v in abierto.items()
            if k not in ("mate_buzon", "socio", "marca")} == INTERIOR_FIJO
    # Las claves se derivan por sentido, y aparte de las de firma y de la huella:
    assert mate._clave_de_mensaje(CLAVE, "A", sal, 17) != mate._clave_de_mensaje(
        CLAVE, "B", sal, 17)
    derivadas = {mate._derivada(CLAVE, que) for que in ("firma A", "firma B", "huella",
                                                       "control")}
    assert mate._clave_de_mensaje(CLAVE, "B", sal, 17) not in derivadas
    # La sal es nueva en cada sellado: el mismo interior con el mismo número no se repite.
    uno, otro = (mate.cifrar_sobre(INTERIOR_FIJO, CLAVE, QUIEN_FIJO) for _ in range(2))
    assert uno["sal"] != otro["sal"] and uno["cifrado"] != otro["cifrado"]


def test_con_una_clave_cifrada_no_se_firma_y_con_una_sin_cifrar_no_se_cifra(biblioteca):
    """Un solo lugar sella, y elige por la clave: firmar con una clave cifrada es un error
    (nunca "sale firmado" lo que tenía que salir cifrado), y al revés."""
    sobre = dict(INTERIOR_FIJO, mate_buzon=2, socio=QUIEN_FIJO)
    with pytest.raises(ValueError):
        mate.firma_de_sobre(sobre, CLAVE, "B")
    with pytest.raises(ValueError):
        mate.cifrar_sobre(INTERIOR_FIJO, FIRMADA, QUIEN_FIJO)
    for de_mas in ("mate_buzon", "socio", "firma", "sal", "cifrado", "otra"):
        with pytest.raises(ValueError):  # (el interior es una lista cerrada)
            mate.cifrar_sobre(dict(INTERIOR_FIJO, **{de_mas: 1}), CLAVE, QUIEN_FIJO)


def _cambiado(sobre, que):
    """Ese sobre cifrado con UNA cosa cambiada."""
    nuevo = json.loads(json.dumps(sobre))
    crudo = bytearray(base64.b64decode(sobre["cifrado"]))
    if que.startswith("cifrado"):
        donde = {"cifrado al principio": 0, "cifrado al medio": len(crudo) // 2,
                 "cifrado en la etiqueta": len(crudo) - 1}[que]
        crudo[donde] ^= 1
        nuevo["cifrado"] = base64.b64encode(bytes(crudo)).decode("ascii")
    elif que == "cifrado más corto":
        nuevo["cifrado"] = base64.b64encode(bytes(crudo[:-1])).decode("ascii")
    elif que == "sal":
        nuevo["sal"] = ("1" if sobre["sal"][0] != "1" else "2") + sobre["sal"][1:]
    elif que == "numero":
        nuevo["socio"]["numero"] += 1
    elif que == "lado":
        nuevo["socio"]["lado"] = "A" if sobre["socio"]["lado"] == "B" else "B"
    elif que == "huella":
        nuevo["socio"]["huella"] = "0" * 8
    elif que == "una clave de más":
        nuevo["de_mas"] = 1
    elif que == "una clave de más en socio":
        nuevo["socio"]["de_mas"] = 1
    elif que == "version":
        nuevo["mate_buzon"] = 4
    return nuevo


CAMBIOS = ["cifrado al principio", "cifrado al medio", "cifrado en la etiqueta", "sal",
           "numero", "lado", "huella", "una clave de más", "una clave de más en socio",
           "version"]


@pytest.mark.parametrize("que", CAMBIOS)
def test_cualquier_cambio_en_el_sobre_cifrado_lo_invalida(biblioteca, que):
    """Todo el sobre está autenticado: lo cifrado, la sal, el número, el lado, la huella y
    el juego exacto de claves."""
    sobre = mate.cifrar_sobre(INTERIOR_FIJO, CLAVE, QUIEN_FIJO)
    assert mate.sobre_de_socio(ficha_de("A"), sobre)[0] is None
    motivo, abierto = mate.sobre_de_socio(ficha_de("A"), _cambiado(sobre, que))
    assert motivo is not None and abierto is None
    assert CLAVE not in motivo and "A-17" not in motivo


def test_un_sobre_cifrado_cambiado_se_rechaza_sin_contestar(biblioteca, tmp_path, capsys,
                                                             monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    bueno = del_otro(1, PEDIDO, "A", "comprador")
    dejar(compartida, _cambiado(bueno, "cifrado al medio"))
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "¿Lo entrego?" not in salida and estado_de(proveedor, "Ventas", "anotados") in (None, [])
    (motivo,) = rechazados(proveedor).values()
    assert "no lo cifró tu socio con esta clave, o alguien lo cambió" in motivo
    assert sobres(compartida / "de-b") == []  # a quien no se autenticó no se le contesta
    assert sobres(compartida / "de-a") == []  # y lo rechazado sale de la compartida
    # El de verdad, con su número, después se entrega: el falso no contó como visto.
    dejar(compartida, bueno)
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "¿Lo entrego?" in salida and estado_de(proveedor, "Ventas", "anotados") == ["P-1"]


def test_un_sobre_mio_devuelto_a_mi_carpeta_no_abre(biblioteca):
    """Las claves de cifrado son una por sentido: lo que cifré yo (lado A) no abre como si
    viniera del otro, ni diciendo la verdad sobre el lado ni mintiendo."""
    quien = dict(QUIEN_FIJO, lado="A")
    mio = mate.cifrar_sobre(INTERIOR_FIJO, CLAVE, quien)
    motivo, _ = mate.sobre_de_socio(ficha_de("A"), mio)
    assert "mi propio lado" in motivo
    motivo, _ = mate.sobre_de_socio(ficha_de("A"), _cambiado(mio, "lado"))
    assert "no lo cifró tu socio con esta clave" in motivo
    assert mate.sobre_de_socio(ficha_de("B"), mio)[0] is None  # (el otro sí lo abre)


def _firmado_a_mano(sobre, clave, lado):
    """La firma de la 0.8 hecha a mano con cualquier clave (Mate se niega con una cifrada)."""
    return hmac.new(mate._derivada(clave, "firma " + lado), mate.bytes_canonicos(sobre),
                    hashlib.sha256).hexdigest()


def test_un_sobre_sin_cifrar_de_un_socio_cifrado_se_rechaza_aunque_su_firma_cierre(
        biblioteca, tmp_path, capsys, monkeypatch):
    """Sin vuelta atrás silenciosa: con un socio de clave cifrada, un sobre firmado (el
    formato de la 0.8) se RECHAZA aunque traiga una firma hecha con esa misma clave, y no
    se contesta."""
    comprador, proveedor, compartida = par(tmp_path)
    sobre = interior(1, PEDIDO, trato=huella_del_trato(), papel="comprador")
    sobre.update(mate_buzon=2, socio={"huella": mate.huella_de_clave(CLAVE), "lado": "A",
                                      "numero": 1})
    sobre["firma"] = _firmado_a_mano(sobre, CLAVE, "A")
    dejar(compartida, sobre)
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "¿Lo entrego?" not in salida and estado_de(proveedor, "Ventas", "anotados") in (None, [])
    (motivo,) = rechazados(proveedor).values()
    assert "llegó sin cifrar y con este socio todo va cifrado" in motivo
    assert sobres(compartida / "de-b") == [] and "vistos" in de_socio(proveedor)
    assert de_socio(proveedor)["vistos"] == {}  # (no cuenta como visto)


def test_un_sobre_cifrado_para_un_socio_sin_cifrar_se_rechaza_nombrando_la_version(
        biblioteca, tmp_path, capsys, monkeypatch):
    """Lo que hace la 0.8.1 (y la 0.9 con una clave sin cifrar) ante un sobre cifrado: lo
    rechaza con un motivo que nombra la versión del formato. El texto es el de la 0.8.1."""
    local = negocio(tmp_path, "local", RECIBE, "Socio", "A", FIRMADA, trato=None)
    cifrado = mate.cifrar_sobre(
        interior(1, {"tipo": "Dato", "campos": {"n": 5, "nota": "hola"}}), CLAVE,
        {"huella": mate.huella_de_clave(FIRMADA), "lado": "B", "numero": 1})
    assert mate.sobre_de_socio(ficha_de("A", FIRMADA), cifrado)[0] == (
        "no es un sobre entre negocios (dice mate_buzon: 3 y acá solo valen los firmados, "
        "que dicen 2)")
    dejar(tmp_path / "compartida", cifrado)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert "¿Lo entrego?" not in salida and estado_de(local, "Caja", "suma") in (None, 0)
    (motivo,) = rechazados(local).values()
    assert "dice mate_buzon: 3" in motivo and "que dicen 2" in motivo
    assert sobres(tmp_path / "compartida" / "de-a") == []


def _armado_a_mano(clase, adentro, numero=1, lado="A", sal=None, clave=CLAVE):
    """Un sobre cifrado con lo que sea adentro (bytes), para probar lo que Mate no escribe."""
    sal = sal or bytes(range(16))
    quien = {"huella": mate.huella_de_clave(clave), "lado": lado, "numero": numero}
    cifrado = clase(mate._clave_de_mensaje(clave, lado, sal, numero)).encrypt(
        b"\0" * 4 + numero.to_bytes(8, "big"), adentro,
        mate._datos_asociados(quien, sal.hex()))
    return {"mate_buzon": 3, "socio": quien, "sal": sal.hex(),
            "cifrado": base64.b64encode(cifrado).decode("ascii")}


def test_la_forma_del_sobre_cifrado_es_estricta_por_fuera_y_por_dentro(biblioteca):
    """Antes de abrir: la sal en minúsculas, el número entero de verdad, el base64 escrito
    de la única manera. Después de abrir: sin claves repetidas, sin claves de más, el
    relleno solo de equis, la clase conocida, la huella del trato con su forma."""
    ficha = ficha_de("B")
    bueno = mate.cifrar_sobre(INTERIOR_FIJO, CLAVE, dict(QUIEN_FIJO, lado="A"))
    assert mate.sobre_de_socio(ficha, bueno)[0] is None

    def con(**cambios):
        nuevo = json.loads(json.dumps(bueno))
        for clave, valor in cambios.items():
            if clave in ("numero", "huella", "lado"):
                nuevo["socio"][clave] = valor
            else:
                nuevo[clave] = valor
        return nuevo

    crudo = base64.b64decode(bueno["cifrado"])
    de_otra_manera = [
        con(sal=bueno["sal"].upper() if bueno["sal"].upper() != bueno["sal"] else "A" * 32),
        con(sal=bueno["sal"][:-2]), con(sal=17), con(numero=True), con(numero=17.0),
        con(numero="17"), con(numero=0), con(numero=2 ** 53 + 1),
        con(cifrado=bueno["cifrado"] + "\n"), con(cifrado=" " + bueno["cifrado"]),
        con(cifrado=bueno["cifrado"].rstrip("=") + "=" * 4),
        con(cifrado=base64.urlsafe_b64encode(crudo).decode("ascii").replace("=", "")),
        con(cifrado=base64.b64encode(b"corto").decode("ascii")), con(cifrado=""),
        con(cifrado=[bueno["cifrado"]]), con(mate_buzon=3.0), con(mate_buzon=True)]
    # (un base64 que decodifica a lo mismo pero con otros bits sueltos en el final)
    if len(crudo) % 3:
        letras = bueno["cifrado"].rstrip("=")
        alfabeto = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
        otra = alfabeto[alfabeto.index(letras[-1]) | 1]
        if otra != letras[-1]:
            de_otra_manera.append(con(cifrado=letras[:-1] + otra
                                      + "=" * (len(bueno["cifrado"]) - len(letras))))
    for malo in de_otra_manera:
        assert mate.partes_de_sobre_cifrado(malo) is None, malo
        assert mate.sobre_de_socio(ficha, malo)[0] is not None

    def adentro(texto):
        return mate.sobre_de_socio(ficha, _armado_a_mano(biblioteca, texto.encode("utf-8")))

    escrito = json.dumps(INTERIOR_FIJO)
    assert adentro(escrito)[0] is None  # (sin relleno también se entiende)
    assert adentro(json.dumps(dict(INTERIOR_FIJO, relleno="xxx")))[0] is None
    for malo in (
            escrito[:-1] + ', "id": "otro"}',  # una clave repetida
            json.dumps(dict(INTERIOR_FIJO, de_mas=1)),
            json.dumps(dict(INTERIOR_FIJO, firma="a" * 64)),
            json.dumps(dict(INTERIOR_FIJO, socio={"huella": "x"})),
            json.dumps(dict(INTERIOR_FIJO, mate_buzon=2)),
            json.dumps(dict(INTERIOR_FIJO, relleno="xxy")),
            json.dumps(dict(INTERIOR_FIJO, relleno=["x"])),
            json.dumps(dict(INTERIOR_FIJO, relleno="x" * 5000)),
            json.dumps(dict(INTERIOR_FIJO, clase="otra")),
            json.dumps(dict(INTERIOR_FIJO, trato="ZZZZ")),
            json.dumps(dict(INTERIOR_FIJO, trato="A" * 32)),
            json.dumps(dict(INTERIOR_FIJO, papel="dos palabras")),
            json.dumps([INTERIOR_FIJO]), "no es json", "[" * 5000,
            '{"id": ' + "[" * 60 + "1" + "]" * 60 + "}"):
        motivo, abierto = adentro(malo)
        assert motivo is not None and abierto is None, malo
        assert "ñandú" not in motivo and "A-17" not in motivo


def test_el_mismo_sobre_escrito_de_otra_manera_es_un_repetido_y_no_una_alarma(
        biblioteca, tmp_path, capsys, monkeypatch):
    """La marca de un sobre cifrado sale de los bytes de lo cifrado, no de cómo está escrito
    el archivo: quien ve la carpeta puede reescribir el mismo sobre con otros espacios, y
    eso es "el mismo, otra vez" (se borra sin ruido), no "tu socio repitió un número"."""
    comprador, proveedor, compartida = par(tmp_path)
    sobre = del_otro(1, PEDIDO, "A", "comprador")
    dejar(compartida, sobre)
    correr(capsys, monkeypatch, proveedor, "si")
    assert estado_de(proveedor, "Ventas", "anotados") == ["P-1"]
    reescrito = compartida / "de-a" / "00000001-ffffffff.json"
    reescrito.write_text(json.dumps(sobre, indent=4, sort_keys=True) + "\n\n",
                         encoding="utf-8")
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert not reescrito.exists() and rechazados(proveedor) == {}
    assert "repitió un número" not in err and "¿Lo entrego?" not in salida
    # El mismo número con OTRO contenido sí es para avisar (y no se entrega).
    otro = del_otro(1, dict(PEDIDO, campos=dict(PEDIDO["campos"], pedido="P-9")), "A",
                    "comprador")
    dejar(compartida, otro)
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "¿Lo entrego?" not in salida
    assert any("por segunda vez y con OTRO contenido" in m for m in rechazados(proveedor).values())
    assert estado_de(proveedor, "Ventas", "anotados") == ["P-1"]


# ── 3. la ida y vuelta, cifrada ──
def _ensayo(tmp_path, capsys, monkeypatch):
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")
    assert codigo == 0, err
    base = tmp_path / "ensayo_de_socios"
    return salida, tuple(base / n for n in ("comprador", "proveedor", "compartida"))


def test_ida_y_vuelta_cifrada_del_ejemplo_14(biblioteca, tmp_path, capsys, monkeypatch):
    """El ensayo de 'nuevo socio' de punta a punta, con la biblioteca: los seis pasos, cada
    uno con el si. En la carpeta compartida no hay NUNCA nada que se pueda leer: ni el tipo
    del mensaje, ni el producto, ni el número de pedido, ni la huella del trato."""
    impreso, (comprador, proveedor, compartida) = _ensayo(tmp_path, capsys, monkeypatch)
    assert "La clave es CIFRADA" in impreso and "viajan CIFRADOS" in impreso
    assert "NO cifrados" not in impreso
    fichas = mate.leer_socios(str(comprador / "comprador.mate"))[0]
    clave = fichas["Proveedor"]["clave"]
    assert fichas["Proveedor"]["cifrado"] is True and clave not in impreso
    trato = huella_del_trato((comprador / "trato.mate").read_text(encoding="utf-8-sig"))
    prohibido = [b"Pedido", b"Cotizacion", b"Confirmacion", b"Confirmado", b"yerba", b"A-17",
                 b"pedido", b"35000", trato.encode(), clave.encode(), b"comprador",
                 b"proveedor", b"Ventas", b"Compras", b"firma"]

    def nada_legible():
        junto = todo_lo_escrito(compartida / "de-a") + todo_lo_escrito(compartida / "de-b")
        assert junto, "tendría que haber algo viajando"
        for palabra in prohibido:
            assert palabra not in junto, palabra
        for carpeta in (compartida / "de-a", compartida / "de-b"):
            for sobre in sobres(carpeta):
                assert set(sobre) == {"mate_buzon", "socio", "sal", "cifrado"}
                assert sobre["mate_buzon"] == 3

    codigo, salida, err = orden(capsys, monkeypatch, comprador, "correr", "comprador.mate")
    assert codigo == 0 and "dejé 1 mensaje para Proveedor" in salida
    assert "SIN cifrar" not in err  # (ese aviso es solo de los socios sin cifrar)
    nada_legible()
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "correr", "proveedor.mate",
                                respuestas=["si"])
    assert codigo == 0, err
    control = mate.control_de_socio(clave)
    assert (f'Cliente (control {control}, cifrado) te manda Pedido {{ pedido: "A-17", '
            'producto: "yerba", cantidad: 10 }') in salida  # el dueño lo ve DESCIFRADO
    assert "Trato: pedido A-17: Pedido; después te toca Cotizacion." in salida
    nada_legible()
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "correr", "comprador.mate",
                                respuestas=["si"])
    assert codigo == 0 and f"Proveedor (control {control}, cifrado) te manda Cotizacion" in salida
    assert "después te toca Confirmacion." in salida
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "correr", "comprador.mate",
                                respuestas=["si"])
    assert codigo == 0 and "¿Confirmás el pedido A-17" in salida
    nada_legible()
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "correr", "proveedor.mate",
                                respuestas=["si"])
    assert codigo == 0 and "Quedan 30." in salida
    nada_legible()
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "correr", "comprador.mate",
                                respuestas=["si"])
    assert codigo == 0 and "con esto termina ('confirmado')." in salida
    assert "Pedido A-17: confirmado por el proveedor." in salida
    assert sobres(compartida / "de-a") == [] and sobres(compartida / "de-b") == []
    assert en_que_anda(comprador, "A-17") == "terminó" == en_que_anda(proveedor, "A-17")
    assert estado_de(proveedor, "Ventas", "stock")["yerba"] == 30
    # Nada de lo de los dos negocios quedó escrito con la clave adentro, salvo su archivo.
    for carpeta in (comprador, proveedor):
        for archivo in carpeta.rglob("*"):
            if archivo.is_file() and not archivo.name.endswith(".socios.json"):
                assert clave.encode() not in archivo.read_bytes(), archivo


def test_un_pedido_y_una_cotizacion_cifrados_pesan_lo_mismo(biblioteca, tmp_path, capsys,
                                                             monkeypatch):
    """El relleno: lo cifrado de un Pedido (3 campos) y el de una Cotizacion (7 campos)
    caen en el mismo escalón de 4096 bytes, y el de un aviso de falla también: por el
    tamaño no se sabe qué mensaje es."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    (pedido,) = sobres(compartida / "de-a")
    correr(capsys, monkeypatch, proveedor, "si")
    (cotizado,) = sobres(compartida / "de-b")
    correr(capsys, monkeypatch, comprador, "no", renglones="")
    (falla,) = sobres(compartida / "de-a")
    largos = {len(base64.b64decode(s["cifrado"])) for s in (pedido, cotizado, falla)}
    assert largos == {mate.ESCALON_DE_RELLENO + 16}
    # Un mensaje bien largo pasa al escalón siguiente, no a un tamaño a medida.
    largo = mate.cifrar_sobre(interior(1, {"tipo": "T", "campos": {"a": "y" * 5000}}), CLAVE,
                              QUIEN_FIJO)
    assert len(base64.b64decode(largo["cifrado"])) == 2 * mate.ESCALON_DE_RELLENO + 16


def test_con_la_memoria_restaurada_el_numero_se_repite_pero_no_la_sal_ni_lo_cifrado(
        biblioteca, tmp_path, capsys, monkeypatch):
    """El nonce es el número, y el número se repite si se restaura una memoria vieja. Por
    eso cada sobre lleva una sal al azar adentro de su clave: dos sobres con el mismo
    número no repiten ni la clave del mensaje ni el texto cifrado."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador)  # (la primera corrida estrena la clave)
    copia = (comprador / "comprador.memoria.json").read_bytes()
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    (uno,) = sobres(compartida / "de-a")
    (comprador / "comprador.memoria.json").write_bytes(copia)
    for viejo in (compartida / "de-a").iterdir():
        viejo.unlink()
    correr(capsys, monkeypatch, comprador)
    (otro,) = sobres(compartida / "de-a")
    assert uno["socio"] == otro["socio"] and uno["socio"]["numero"] == 1
    assert uno["sal"] != otro["sal"] and uno["cifrado"] != otro["cifrado"]
    assert base64.b64decode(uno["cifrado"])[:32] != base64.b64decode(otro["cifrado"])[:32]


def test_pendientes_y_rechazados_guardan_lo_cifrado_y_un_pendiente_cambiado_se_descarta(
        biblioteca, tmp_path, capsys, monkeypatch):
    """En el disco de esta PC lo que espera el si y lo rechazado quedan CIFRADOS (el
    archivo tal como llegó). Y si alguien cambia el pendiente antes del si, no se entrega:
    su conversación queda rechazada, y se avisa."""
    comprador, proveedor, compartida = par(tmp_path)
    dejar(compartida, del_otro(1, PEDIDO, "A", "comprador"))
    correr(capsys, monkeypatch, proveedor)  # (sin teclado: queda esperando el si)
    (pendiente,) = (proveedor / "proveedor.buzon" / "pendientes").iterdir()
    guardado = json.loads(pendiente.read_text(encoding="utf-8"))
    assert set(guardado) == {"mate_buzon", "socio", "sal", "cifrado"}
    assert b"yerba" not in pendiente.read_bytes() and b"Pedido" not in pendiente.read_bytes()
    assert en_que_anda(proveedor, "P-1") == "abierta: pedido"
    assert charla(proveedor, "P-1")["espera"] == 1
    # Lo cambian por otro sobre BIEN cifrado por el socio, pero que no es el que llegó.
    pendiente.write_text(json.dumps(del_otro(
        1, dict(PEDIDO, campos=dict(PEDIDO["campos"], cantidad=900)), "A", "comprador")),
        encoding="utf-8")
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "¿Lo entrego?" not in salida and estado_de(proveedor, "Ventas", "anotados") in (None, [])
    (motivo,) = rechazados(proveedor).values()
    assert "no es el mismo sobre que llegó con ese número" in motivo
    assert en_que_anda(proveedor, "P-1") == "rechazado" and "quedó RECHAZADA" in err
    for archivo in (proveedor / "proveedor.buzon" / "rechazados").iterdir():
        assert b"yerba" not in archivo.read_bytes() and b"900" not in archivo.read_bytes()


def test_buzon_muestra_el_tipo_del_pendiente_descifrando_y_sin_biblioteca_no_adivina(
        biblioteca, tmp_path, capsys, monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    dejar(compartida, del_otro(1, PEDIDO, "A", "comprador"))
    correr(capsys, monkeypatch, proveedor)
    antes = todo_lo_escrito(proveedor)
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "buzon", "proveedor.mate")
    assert codigo == 0 and "Socio Cliente (control 735 884, CIFRADO):" in salida
    assert "Esperan tu si: 1 mensaje" in salida and "- el número 1: Pedido" in salida
    assert "- P-1: espera tu si: Pedido de Cliente" in salida
    assert todo_lo_escrito(proveedor) == antes  # 'buzon' solo mira
    # Si el pendiente ya no es lo que llegó, no muestra un tipo: dice que se descarta.
    (pendiente,) = (proveedor / "proveedor.buzon" / "pendientes").iterdir()
    original = pendiente.read_bytes()
    pendiente.write_text(json.dumps(del_otro(1, CONFIRMACION, "A", "comprador")),
                         encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "buzon", "proveedor.mate")
    assert "Confirmacion" not in salida.split("Esperan tu si")[1].split("Trato:")[0]
    assert "ya no es lo que mandó tu socio" in salida
    pendiente.write_bytes(original)
    # Sin la biblioteca no adivina nada: dice que está cifrado y cómo instalarla.
    monkeypatch.setattr(mate, "biblioteca_de_cifrado", lambda: None)
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "buzon", "proveedor.mate")
    assert "cifrado: no lo puedo mostrar hasta instalar la biblioteca" in salida
    assert "py -m pip install cryptography" in salida and "- el número 1: Pedido" not in salida


CENTINELA = "CENTINELA-7731"


def test_ni_la_clave_ni_lo_descifrado_aparecen_donde_no_iban(biblioteca, tmp_path, capsys,
                                                             monkeypatch):
    """La clave y las claves que salen de ella no aparecen en la salida, la traza, la
    bitácora, la memoria, los rechazados ni la carpeta compartida. Lo descifrado solo
    aparece donde ya aparecía (lo que se le muestra al dueño y lo que guarda su agente):
    nunca en la compartida ni en los rechazados, y el motivo de un rechazo por el orden o
    por el trato nombra el tipo y el pedido, no los campos."""
    comprador, proveedor, compartida = par(tmp_path)
    secretos = [CLAVE, mate.clave_en_grupos(CLAVE)]
    for lado in "AB":
        de_lado = hmac.new(CLAVE.encode(), f"mate-socio-2 cifrado {lado}".encode(),
                           hashlib.sha256).digest()
        secretos += [de_lado.hex(), base64.b64encode(de_lado).decode()]
        secretos += [mate._derivada(CLAVE, f"firma {lado}").hex()]
    juntado = []

    def corrida(carpeta, *respuestas, **mas):
        codigo, salida, err = correr(capsys, monkeypatch, carpeta, *respuestas,
                                     opciones=("--traza",), **mas)
        juntado.append(salida + err)
        return salida, err

    # Un pedido con el centinela en un campo, entregado; uno fuera de orden; uno de otro trato.
    dejar(compartida, del_otro(1, dict(PEDIDO, campos=dict(
        PEDIDO["campos"], producto=CENTINELA)), "A", "comprador"))
    dejar(compartida, del_otro(2, {"tipo": "Confirmacion", "campos": {
        "pedido": "P-2", "total": 7731}}, "A", "comprador"))
    dejar(compartida, del_otro(3, dict(PEDIDO, campos=dict(
        PEDIDO["campos"], pedido="P-3", producto=CENTINELA)), "A", "comprador",
        trato="1" * 32))
    salida, err = corrida(proveedor, "si")
    assert CENTINELA in salida  # (lo que se le muestra al dueño antes del si: como siempre)
    motivos = rechazados(proveedor)
    assert len(motivos) == 2
    for motivo in motivos.values():
        assert CENTINELA not in motivo and "7731" not in motivo and "yerba" not in motivo
    assert any("no era el paso que tocaba (el pedido P-2 está en 'nuevo'" in m
               for m in motivos.values())
    assert any("tu socio tiene el trato distinto" in m for m in motivos.values())
    en_rechazados = todo_lo_escrito(proveedor / "proveedor.buzon" / "rechazados")
    assert CENTINELA.encode() not in en_rechazados and b"7731" not in en_rechazados
    assert CENTINELA.encode() not in todo_lo_escrito(compartida)
    orden(capsys, monkeypatch, proveedor, "buzon", "proveedor.mate")
    juntado.append("".join(capsys.readouterr()))
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "buzon", "proveedor.mate")
    juntado.append(salida + err)
    for texto in juntado:
        for secreto in secretos:
            assert secreto not in texto
    for carpeta in (proveedor, compartida):
        for archivo in carpeta.rglob("*"):
            if archivo.is_file() and not archivo.name.endswith(".socios.json"):
                crudo = archivo.read_bytes()
                for secreto in secretos:
                    assert secreto.encode() not in crudo, archivo
    # Ni la sal ni lo cifrado de un sobre se muestran en pantalla.
    for sobre in sobres(compartida / "de-b"):
        for texto in juntado:
            assert sobre["sal"] not in texto and sobre["cifrado"][:40] not in texto
    # El LEEME de la compartida no dice nada del par: ni control, ni huella, ni modo.
    mate.preparar_compartida(str(compartida))
    leeme = (compartida / mate.LEEME_DE_COMPARTIDA).read_text(encoding="utf-8-sig")
    for dato in (mate.control_de_socio(CLAVE), mate.huella_de_clave(CLAVE),
                 huella_del_trato(), mate.huella_corta_de_trato(huella_del_trato())):
        assert dato not in leeme
    assert "cifrados SOLO si" in leeme


def test_renovar_a_cifrada_con_sobres_firmados_viejos_en_viaje(biblioteca, tmp_path, capsys,
                                                               monkeypatch):
    """'socio cifrar' cambia una clave sin cifrar por una cifrada. Lo firmado que quedó
    viajando con la clave vieja no se entrega: se avisa de los dos lados y se limpia, como
    ya pasaba al renovar. Desde ahí, todo lo que sale va cifrado."""
    comprador, proveedor, compartida = par(tmp_path, FIRMADA)
    pen = tmp_path / "pen"
    pen.mkdir()
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    (viejo,) = sobres(compartida / "de-a")
    assert viejo["mate_buzon"] == 2 and viejo["trato"] == huella_del_trato()
    assert viejo["papel"] == "comprador"  # (firmado: la huella del trato viaja a la vista)
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "socio", "cifrar",
                                "comprador.mate", "Proveedor", f"--invitacion={pen}",
                                respuestas=["si"])
    assert codigo == 0, err
    assert "La clave nueva va a ser CIFRADA" in salida and "necesita Mate 0.9" in salida
    assert "borra de la carpeta lo cifrado sin avisarte" in salida
    assert "Vas a cambiar la clave con Proveedor por una nueva CIFRADA" in salida
    assert "1 mensaje tuyo que tu socio todavía no trajo" in salida
    nueva = mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]
    assert nueva["cifrado"] is True and nueva["clave"] not in salida + err
    control = mate.control_de_socio(nueva["clave"])
    assert f"Número de control: {control} (clave CIFRADA)" in salida
    # El proveedor todavía tiene la clave vieja: lo viejo SÍ se lo entregan (es de su clave).
    # Lo saca de en medio el comprador... que ya no lo puede firmar. Acá: el proveedor
    # acepta primero, y ahí lo viejo deja de valer.
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "socio", "aceptar",
                                "proveedor.mate", "Cliente", f"--invitacion={pen}",
                                respuestas=["si"])
    assert codigo == 0, err
    assert f"Número de control: {control} (clave CIFRADA)" in salida  # los dos ven lo mismo
    assert mate.leer_socios(str(proveedor / "proveedor.mate"))[0]["Cliente"]["cifrado"] is True
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "¿Lo entrego?" not in salida and "1 mensaje firmado con otra clave" in err
    assert rechazados(proveedor) == {} and len(sobres(compartida / "de-a")) == 1
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones="")
    assert "seguía en la carpeta compartida firmado con la clave anterior" in err
    assert sobres(compartida / "de-a") == []
    # Lo nuevo sale cifrado (otro pedido: el P-1 quedó "enviado" y no llegó nunca).
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-2"))
    (nuevo,) = sobres(compartida / "de-a")
    assert set(nuevo) == {"mate_buzon", "socio", "sal", "cifrado"} and nuevo["mate_buzon"] == 3
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "cifrado) te manda Pedido" in salida
    assert estado_de(proveedor, "Ventas", "anotados") == ["P-2"]


# ── 4. falta la biblioteca ──
def test_socio_cifrado_sin_biblioteca_no_manda_no_mira_no_entrega_y_no_baja_a_firmado(
        sin_biblioteca, tmp_path, capsys, monkeypatch):
    """Sin la biblioteca, con un socio de clave cifrada Mate no manda (queda anotado), no
    mira ni entrega, y dice cómo instalarla. NUNCA sale nada sin cifrar: en toda la
    carpeta compartida (provisorios incluidos) no aparece ningún archivo nuevo."""
    comprador, proveedor, compartida = par(tmp_path)
    ajeno = compartida / "de-b" / "00000001-00000000.json"
    ajeno.write_text('{"mate_buzon": 3, "socio": {"huella": "b65cb3c4", "lado": "B", '
                     '"numero": 1}, "sal": "' + "0" * 32 + '", "cifrado": "'
                     + base64.b64encode(b"x" * 64).decode() + '"}', encoding="utf-8")
    antes = sorted(str(p.relative_to(compartida)) for p in compartida.rglob("*"))
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si",
                                 renglones=pedir("P-1"))
    assert codigo == 0
    assert "la clave con Proveedor es CIFRADA y en esta PC falta la biblioteca" in err
    assert "py -m pip install cryptography" in err and sys.executable in err
    assert "no mando ni entrego nada con Proveedor" in err
    assert "1 mensaje para Proveedor queda anotado y NO salió" in err
    assert "¿Lo entrego?" not in salida and "dejé" not in salida
    assert sorted(str(p.relative_to(compartida)) for p in compartida.rglob("*")) == antes
    assert ajeno.exists() and rechazados(comprador) == {}
    estado = de_socio(comprador)
    assert len(estado["en_espera"]) == 1 and "por_salir" not in estado
    assert "firma" not in json.dumps(estado)
    # 'buzon' también lo dice.
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "buzon", "comprador.mate")
    assert "la clave es CIFRADA y en esta PC falta la biblioteca" in salida
    assert "Anotados" in salida or "Por salir: 1 mensaje" in salida


def test_cuando_la_biblioteca_aparece_lo_anotado_sale_cifrado(biblioteca, tmp_path, capsys,
                                                              monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    with monkeypatch.context() as sin:
        sin.setattr(mate, "biblioteca_de_cifrado", lambda: None)
        correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    assert sobres(compartida / "de-a") == []
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones="")
    (sobre,) = sobres(compartida / "de-a")
    assert set(sobre) == {"mate_buzon", "socio", "sal", "cifrado"}
    assert en_que_anda(comprador, "P-1") == "abierta: pedido"
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert estado_de(proveedor, "Ventas", "anotados") == ["P-1"]


def test_si_la_biblioteca_desaparece_a_mitad_de_la_corrida_nada_sale_sin_cifrar(
        biblioteca, tmp_path, capsys, monkeypatch):
    """El único lugar que sella no tiene plan B: si al momento de cifrar no hay biblioteca,
    el mensaje queda anotado y no sale (ni firmado, ni en claro)."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador)
    de_verdad = mate.Socios.sellar

    def sin_nada(self, socio, est, borrador, numero):
        monkeypatch.setattr(mate, "biblioteca_de_cifrado", lambda: None)
        return de_verdad(self, socio, est, borrador, numero)

    monkeypatch.setattr(mate.Socios, "sellar", sin_nada)
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    assert "NO salió: la clave es CIFRADA y falta la biblioteca" in err
    assert list((compartida / "de-a").iterdir()) == []
    estado = de_socio(comprador)
    assert len(estado["en_espera"]) == 1 and estado["por_salir"] == [] and estado["enviado"] == 0
    assert "charlas" not in estado  # (el paso no quedó dado)


def test_dejar_no_escribe_nada_sin_cifrar_para_un_socio_cifrado(biblioteca, tmp_path):
    carpeta = negocio(tmp_path, "comprador", COMPRADOR, "Proveedor", "A")
    socios = mate.Socios(str(carpeta / "comprador.mate"), {"Proveedor": []},
                         mate.Buzon(str(carpeta / "comprador.mate")))
    socios.cargar_claves()
    destino = tmp_path / "compartida" / "de-a"
    firmado = dict(interior(1, PEDIDO), mate_buzon=2,
                   socio={"huella": mate.huella_de_clave(CLAVE), "lado": "A", "numero": 1},
                   firma="a" * 64)
    assert socios.dejar(str(destino), firmado, "Proveedor") is False
    assert socios.dejar(str(destino), interior(1, PEDIDO), "Proveedor") is False
    assert list(destino.iterdir()) == []
    cifrado = mate.cifrar_sobre(interior(1, PEDIDO), CLAVE, firmado["socio"])
    assert socios.dejar(str(destino), cifrado, "Proveedor") is True
    (archivo,) = destino.iterdir()
    assert archivo.name == mate.nombre_de_sobre(cifrado)  # el nombre sale de lo cifrado
    assert hashlib.sha256(interior(1, PEDIDO)["id"].encode()).hexdigest()[:8] not in archivo.name


def test_socio_invitar_sin_biblioteca_genera_sin_cifrar_y_lo_dice(sin_biblioteca, tmp_path,
                                                                  capsys, monkeypatch):
    comprador = negocio(tmp_path, "comprador", COMPRADOR, "Proveedor", "A", clave=None)
    pen = tmp_path / "pen"
    pen.mkdir()
    base = ("comprador.mate", "Proveedor", f"--carpeta={tmp_path / 'compartida'}",
            f"--invitacion={pen}")
    # Pedida cifrada y sin biblioteca: error, y no hace nada.
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "socio", "invitar", *base,
                                "--cifrado")
    assert codigo == 1 and "hace falta la biblioteca de cifrado" in err
    assert "py -m pip install cryptography" in err and "No hice nada" in err
    assert not (comprador / "comprador.socios.json").exists() and list(pen.iterdir()) == []
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "socio", "invitar", *base,
                                "--cifrado", "--sin-cifrar")
    assert codigo == 2 and "no van juntas" in err
    # Sin opción: sale sin cifrar, diciéndolo y diciendo cómo instalar.
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "socio", "invitar", *base)
    assert codigo == 0, err
    ficha = mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]
    assert "cifrado" not in ficha and not mate.es_clave_cifrada(ficha["clave"])
    control = mate.control_de_socio(ficha["clave"])
    assert f"Número de control: {control} (clave SIN CIFRAR)" in salida
    assert "OJO: la clave salió SIN CIFRAR porque en esta PC falta la biblioteca" in salida
    assert "py -m pip install cryptography" in salida
    assert "socio cifrar comprador.mate Proveedor" in salida


def test_socio_invitar_con_biblioteca_genera_cifrada_y_aceptar_detecta_el_modo(
        biblioteca, tmp_path, capsys, monkeypatch):
    """Con la biblioteca, la clave nueva sale CIFRADA sin pedirlo. El que acepta no elige:
    el modo lo trae la clave, también dictada. Y si a él le falta la biblioteca, la carga
    igual y queda avisado de que está frenado."""
    comprador = negocio(tmp_path, "comprador", COMPRADOR, "Proveedor", "A", clave=None)
    proveedor = negocio(tmp_path, "proveedor", PROVEEDOR, "Cliente", "B", clave=None)
    pen = tmp_path / "pen"
    pen.mkdir()
    carpeta = f"--carpeta={tmp_path / 'compartida'}"
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "socio", "invitar",
                                "comprador.mate", "Proveedor", carpeta, f"--invitacion={pen}")
    assert codigo == 0, err
    ficha = mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]
    clave = ficha["clave"]
    assert ficha["cifrado"] is True and clave not in salida + err
    control = mate.control_de_socio(clave)
    assert f"Número de control: {control} (clave CIFRADA). Tu socio necesita Mate 0.9" in salida
    assert f"Él tiene que ver {control} (clave CIFRADA) en su pantalla" in salida
    assert "los mensajes viajan CIFRADOS" in salida and "NO cifrados" not in salida
    # La invitación tiene el formato de siempre; la 0.8.1 no la carga porque la clave
    # "no cierra" con su control.
    invitacion = (pen / "invitacion-mate.txt").read_text(encoding="utf-8")
    assert "mate-invitacion: 1" in invitacion
    # El proveedor la acepta SIN biblioteca: queda cargada, y avisado.
    with monkeypatch.context() as sin:
        sin.setattr(mate, "biblioteca_de_cifrado", lambda: None)
        codigo, salida, err = orden(capsys, monkeypatch, proveedor, "socio", "aceptar",
                                    "proveedor.mate", "Cliente", carpeta,
                                    f"--invitacion={pen}")
        assert codigo == 0, err
        assert f"Número de control: {control} (clave CIFRADA)" in salida
        assert "OJO: en ESTA PC falta la biblioteca de cifrado" in salida
        assert "py -m pip install cryptography" in salida
    suya = mate.leer_socios(str(proveedor / "proveedor.mate"))[0]["Cliente"]
    assert suya["clave"] == clave and suya["cifrado"] is True and suya["lado"] == "B"
    # Dictada también: el modo sale de las 44 cifras.
    otro = negocio(tmp_path, "otro", PROVEEDOR, "Cliente", "B", clave=None)
    monkeypatch.chdir(otro)
    mostrado = []
    assert mate.orden_socio(
        ["aceptar", "otro.mate", "Cliente", f"--carpeta={tmp_path / 'compartida'}",
         "--dictar"], mostrado.append, mostrado.append,
        oculto=lambda _: mate.clave_en_grupos(CLAVE)) == 0
    assert mate.leer_socios(str(otro / "otro.mate"))[0]["Cliente"]["cifrado"] is True
    assert any("735 884 (clave CIFRADA)" in r for r in mostrado)


def test_aceptar_una_clave_sin_cifrar_sobre_un_socio_cifrado_no_pasa_sin_pedirlo(
        biblioteca, tmp_path, capsys, monkeypatch):
    """Quien cambia la invitación en el pendrive (o un socio distraído) no baja el modo:
    'socio aceptar' de una clave sin cifrar, con un socio que hoy es cifrado, FRENA. Hace
    falta pedirlo con --sin-cifrar y además decir que si a un OJO que lo nombra."""
    comprador, proveedor, compartida = par(tmp_path)
    pen = tmp_path / "pen"
    pen.mkdir()
    sin_cifrar = mate.nueva_clave_de_socio()
    mate.escribir_invitacion(str(pen / "invitacion-mate.txt"), sin_cifrar)
    aceptar = ("socio", "aceptar", "proveedor.mate", "Cliente", f"--invitacion={pen}")
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, *aceptar,
                                respuestas=["si", "si", "si"])
    assert codigo == 2 and "NO cargué esa clave" in err
    assert "hoy todo va CIFRADO y la clave que te pasaron es SIN CIFRAR" in err
    assert "--sin-cifrar" in err and (pen / "invitacion-mate.txt").exists()
    assert mate.leer_socios(str(proveedor / "proveedor.mate"))[0]["Cliente"]["clave"] == CLAVE
    # Con --sin-cifrar pregunta, nombrando lo que se pierde. Sin el si, nada.
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, *aceptar, "--sin-cifrar",
                                respuestas=["si", "no"])
    assert codigo == 1 and "dejan de ir cifrados" in salida
    assert mate.leer_socios(str(proveedor / "proveedor.mate"))[0]["Cliente"]["clave"] == CLAVE
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, *aceptar, "--sin-cifrar",
                                respuestas=["si", "si"])
    assert codigo == 0, err
    assert "OJO: con esta clave los mensajes con Cliente dejan de ir cifrados" in salida
    assert f"{mate.control_de_socio(sin_cifrar)} (clave SIN CIFRAR)" in salida
    ficha = mate.leer_socios(str(proveedor / "proveedor.mate"))[0]["Cliente"]
    assert ficha["clave"] == sin_cifrar and ficha["sin_cifrar_a_pedido"] is True
    # Dictada, igual: frena.
    comprador2 = negocio(tmp_path, "otro", PROVEEDOR, "Cliente", "B")
    monkeypatch.chdir(comprador2)
    dicho = []
    assert mate.orden_socio(["aceptar", "otro.mate", "Cliente", "--dictar"], dicho.append,
                            dicho.append, entrada=lambda _: "si",
                            oculto=lambda _: sin_cifrar) == 2
    assert any("NO cargué esa clave" in r for r in dicho)
    # Y pedir --cifrado con una clave sin cifrar tampoco carga nada.
    limpio = negocio(tmp_path, "limpio", PROVEEDOR, "Cliente", "B", clave=None)
    monkeypatch.chdir(limpio)
    dicho = []
    assert mate.orden_socio(
        ["aceptar", "limpio.mate", "Cliente", f"--carpeta={compartida}", "--dictar",
         "--cifrado"], dicho.append, dicho.append, oculto=lambda _: sin_cifrar) == 2
    assert any("es SIN CIFRAR, y pediste --cifrado" in r for r in dicho)
    assert not (limpio / "limpio.socios.json").exists()


def test_renovar_un_socio_cifrado_sin_biblioteca_no_genera_una_sin_cifrar_sola(
        biblioteca, tmp_path, capsys, monkeypatch):
    """El caso de verdad: se actualizó Python y se perdió la biblioteca; el socio quedó
    frenado y el dueño prueba 'socio renovar'. Sin opción NO baja a sin cifrar: falla y dice
    cómo instalar. Sin cifrar, solo con --sin-cifrar y el si, que cuenta lo anotado sin
    salir (se escribió cuando el canal era cifrado)."""
    comprador, proveedor, compartida = par(tmp_path)
    pen = tmp_path / "pen"
    pen.mkdir()
    monkeypatch.setattr(mate, "biblioteca_de_cifrado", lambda: None)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    assert len(de_socio(comprador)["en_espera"]) == 1
    renovar = ("socio", "renovar", "comprador.mate", "Proveedor", f"--invitacion={pen}")
    codigo, salida, err = orden(capsys, monkeypatch, comprador, *renovar, respuestas=["si"])
    assert codigo == 1 and "no genero una clave sin cifrar por mi cuenta" in err
    assert "py -m pip install cryptography" in err and "--sin-cifrar" in err
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "socio", "cifrar",
                                "comprador.mate", "Proveedor", respuestas=["si"])
    assert codigo == 0 and "ya van cifrados" in salida  # (ya era cifrado: no toca nada)
    assert mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]["clave"] == CLAVE
    assert list(pen.iterdir()) == []
    codigo, salida, err = orden(capsys, monkeypatch, comprador, *renovar, "--sin-cifrar",
                                respuestas=["no"])
    assert codigo == 1
    assert "OJO: con esta clave los mensajes con Proveedor dejan de ir cifrados" in salida
    assert "1 mensaje que estaba anotado sin salir va a salir SIN cifrar" in salida
    assert "por una nueva SIN CIFRAR" in salida
    assert mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]["clave"] == CLAVE
    codigo, salida, err = orden(capsys, monkeypatch, comprador, *renovar, "--sin-cifrar",
                                respuestas=["si"])
    assert codigo == 0, err
    ficha = mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]
    assert "cifrado" not in ficha and ficha["sin_cifrar_a_pedido"] is True
    assert "clave SIN CIFRAR" in salida
    # Con la clave sin cifrar pedida a propósito, el programa vuelve a andar (firmado).
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones="")
    (sobre,) = sobres(compartida / "de-a")
    assert sobre["mate_buzon"] == 2 and "SIN cifrar" in err


def test_el_pestillo_una_clave_sin_cifrar_que_vuelve_sola_no_se_usa(biblioteca, tmp_path,
                                                                    capsys, monkeypatch):
    """Si con un socio ya se usó una clave cifrada y el archivo de claves aparece con una
    sin cifrar que nadie pidió (una copia vieja restaurada), Mate frena: ni manda ni
    entrega, y dice las dos salidas."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    assert de_socio(comprador)["fue_cifrado"] is True
    mate.guardar_socios(str(comprador / "comprador.mate"), {"Proveedor": {
        "clave": FIRMADA, "lado": "A", "carpeta": str(compartida), "estrenado": False}})
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-2"))
    assert "los mensajes iban CIFRADOS y la clave cargada ahora es sin cifrar" in err
    assert "socio cifrar comprador.mate Proveedor" in err and "--sin-cifrar" in err
    assert len(sobres(compartida / "de-a")) == 1  # (solo el cifrado de antes)
    assert all(s["mate_buzon"] == 3 for s in sobres(compartida / "de-a"))
    assert len(de_socio(comprador)["en_espera"]) == 1


def test_el_import_de_verdad_falla_cerrado_si_el_paquete_no_esta_o_esta_roto(tmp_path):
    """La puerta a la biblioteca, con el import de verdad y en un proceso aparte: con un
    paquete que no se puede importar dice "falta"; con uno que no cifra bien, o que
    revienta, dice "rota". Nunca lo da por bueno sin pasar el caso conocido."""
    def estado(paquete):
        tapa = tmp_path / f"tapa{len(list(tmp_path.iterdir()))}"
        aead = tapa / "cryptography" / "hazmat" / "primitives" / "ciphers"
        aead.mkdir(parents=True)
        for carpeta in (tapa / "cryptography", tapa / "cryptography" / "hazmat",
                        tapa / "cryptography" / "hazmat" / "primitives", aead):
            (carpeta / "__init__.py").write_text("", encoding="utf-8")
        if paquete is None:
            shutil.rmtree(tapa / "cryptography")
            (tapa / "cryptography.py").write_text(
                "raise ModuleNotFoundError(\"No module named 'cryptography'\", "
                "name='cryptography')\n", encoding="utf-8")
        else:
            (aead / "aead.py").write_text(paquete, encoding="utf-8")
        programa = (f"import sys; sys.path.insert(0, {str(tapa)!r}); "
                    f"sys.path.insert(1, {str(RAIZ)!r}); import mate; "
                    "print(mate.estado_del_cifrado()[0], mate.biblioteca_de_cifrado(), "
                    "'upgrade' in mate.como_instalar_cifrado())")
        return subprocess.run([sys.executable, "-c", programa], capture_output=True,
                              text=True, timeout=120).stdout.strip()

    assert estado(None) == "falta None False"
    assert estado("raise ImportError('no encuentro la DLL')\n") == "rota None True"
    assert estado("raise BaseException('pánico de Rust')\n") == "rota None True"
    assert estado("x = 1\n") == "rota None True"  # (no trae ChaCha20Poly1305)
    assert estado(
        "class ChaCha20Poly1305:\n"
        "    def __init__(self, clave): pass\n"
        "    def encrypt(self, n, claro, a): return claro + bytes(16)\n"
        "    def decrypt(self, n, c, a): return c[:-16]\n") == "rota None True"
    assert estado(
        "class ChaCha20Poly1305:\n"
        "    def __init__(self, clave): raise BaseException('pánico')\n") == "rota None True"


def test_no_hay_otra_puerta_a_la_biblioteca_que_la_funcion():
    """En todo mate.py hay UN solo import de 'cryptography', adentro de estado_del_cifrado."""
    fuente = (RAIZ / "mate.py").read_text(encoding="utf-8")
    imports = [r for r in fuente.splitlines()
               if re.match(r"\s*(import|from)\s+cryptography\b", r)]
    assert len(imports) == 1
    antes = fuente[:fuente.index(imports[0])]
    assert antes.rstrip().endswith("try:") and "def estado_del_cifrado():" in antes[-700:]


def test_una_biblioteca_que_no_pasa_el_caso_conocido_cuenta_como_rota(biblioteca,
                                                                      monkeypatch):
    monkeypatch.setattr(mate, "_CIFRADO_PROBADO", {})
    monkeypatch.setattr(mate, "_vector_de_cifrado", lambda clase: False)
    assert mate.estado_del_cifrado() == ("rota", None) and mate.biblioteca_de_cifrado() is None
    # (qué pasa y cómo se arregla van aparte: nunca "falta" y "está instalada" a la vez)
    assert mate.que_pasa_con_el_cifrado() == "la biblioteca de cifrado está instalada pero no sirve"
    assert mate.como_instalar_cifrado().startswith("Actualizala con:")
    assert "falta" not in mate.que_pasa_con_el_cifrado() + mate.como_instalar_cifrado()
    assert "py -m pip install --upgrade cryptography" in mate.como_instalar_cifrado()
    with pytest.raises(mate.SinBiblioteca):
        mate.cifrar_sobre(INTERIOR_FIJO, CLAVE, QUIEN_FIJO)
    monkeypatch.setattr(mate, "_CIFRADO_PROBADO", {})

    def revienta(clase):
        raise BaseException("pánico")

    monkeypatch.setattr(mate, "_vector_de_cifrado", revienta)
    assert mate.estado_del_cifrado() == ("rota", None)


def test_nuevo_socio_sin_biblioteca_arma_el_ensayo_firmado_y_lo_dice(sin_biblioteca,
                                                                     tmp_path, capsys,
                                                                     monkeypatch):
    impreso, (comprador, proveedor, compartida) = _ensayo(tmp_path, capsys, monkeypatch)
    assert "La clave es SIN CIFRAR: en esta PC falta la biblioteca de cifrado" in impreso
    assert "py -m pip install cryptography" in impreso
    assert "viajan firmados pero NO cifrados" in impreso and "El ensayo anda\nigual." in impreso
    assert "(queda firmado en la carpeta compartida)" in impreso
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "correr", "comprador.mate")
    (pedido,) = sobres(compartida / "de-a")
    assert pedido["mate_buzon"] == 2 and pedido["mensaje"]["tipo"] == "Pedido"
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "correr", "proveedor.mate",
                                respuestas=["si"])
    assert ", SIN cifrar) te manda Pedido" in salida
    assert en_que_anda(proveedor, "A-17") == "abierta: cotizado"  # (los pasos valen igual)


# ── 5. el trato: lo que se controla al cargar ──
def _errores(texto, programa=None):
    programa = programa or (
        'usar socio Proveedor como proveedor\nagente Compras {\n'
        '    al recibir Cotizacion como c { }\n    al recibir Confirmado como c { }\n}\n')
    return [t for _, t in mate.verificar(mate.analizar(texto + programa))]


def _trato(**cambios):
    """El trato de las pruebas con una parte cambiada (el texto de esa parte, tal cual)."""
    partes = {
        "id": '"pedido"', "entre": '["comprador", "proveedor"]', "inicio": '"nuevo"',
        "final": '["confirmado", "sin_stock"]',
        "pasos": TRATO.split("pasos: ")[1].rsplit("}", 1)[0]}
    partes.update(cambios)
    return TRATO.split("contrato conversacion")[0] + "contrato conversacion {\n" + ",\n".join(
        f"    {k}: {v}" for k, v in partes.items() if v is not None) + "\n}\n"


PASO = '{{ estado: "{0}", origen: "{1}", mensaje: "{2}", sigue: "{3}" }}'


def _pasos(*pasos):
    return "[\n" + ",\n".join(PASO.format(*p) for p in pasos) + "\n]"


def test_el_trato_de_las_pruebas_y_el_del_ejemplo_cargan_sin_errores():
    assert _errores(TRATO) == [] and _errores(_trato()) == []
    assert huella_del_trato(_trato()) == huella_del_trato()
    ejemplo = (RAIZ / "ejemplos" / "14_trato.mate").read_text(encoding="utf-8")
    assert huella_del_trato(ejemplo) == huella_del_trato()  # (es el mismo trato)
    trato = mate.Trato.del_programa(mate.analizar(TRATO))
    assert trato.entre == ["comprador", "proveedor"] and trato.campo == "pedido"
    assert trato.manda("comprador") == ["Pedido", "Confirmacion"]
    assert trato.manda("proveedor") == ["Cotizacion", "Confirmado"]
    assert trato.turno("pedido") == "proveedor" and trato.turno("confirmado") is None
    assert trato.paso("pedido", "proveedor", "Cotizacion", {"hay": False}) == "sin_stock"
    assert trato.paso("pedido", "comprador", "Cotizacion", {"hay": False}) is None


@pytest.mark.parametrize("cambios, dice", [
    # una vuelta: de "cotizado" se vuelve a "pedido"
    ({"pasos": _pasos(("nuevo", "comprador", "Pedido", "pedido"),
                      ("pedido", "proveedor", "Cotizacion", "cotizado"),
                      ("pedido", "proveedor", "Confirmado", "confirmado"),
                      ("cotizado", "comprador", "Confirmacion", "pedido")),
      "final": '["confirmado"]'}, "dan una vuelta"),
    # un estado sin salida: "cotizado" no tiene pasos y no es final
    ({"pasos": _pasos(("nuevo", "comprador", "Pedido", "pedido"),
                      ("pedido", "proveedor", "Cotizacion", "cotizado")),
      "final": '["sin_stock"]'}, "el estado 'cotizado' no tiene salida"),
    # un final con pasos
    ({"final": '["confirmado", "sin_stock", "cotizado"]'}, "'cotizado' es un final y tiene pasos"),
    # un estado al que no se llega nunca
    ({"pasos": _pasos(("nuevo", "comprador", "Pedido", "confirmado"),
                      ("suelto", "proveedor", "Confirmado", "confirmado")),
      "final": '["confirmado"]'}, "al estado 'suelto' no se llega nunca"),
    ({"final": '["confirmado", "sin_stock", "otro"]'}, "al estado 'otro' no se llega nunca"),
    # dos orígenes en un mismo estado
    ({"pasos": _pasos(("nuevo", "comprador", "Pedido", "pedido"),
                      ("pedido", "proveedor", "Cotizacion", "confirmado"),
                      ("pedido", "comprador", "Confirmacion", "confirmado")),
      "final": '["confirmado"]'}, "en 'pedido' pueden mandar los dos"),
    # dos pasos seguidos del mismo origen (no alterna)
    ({"pasos": _pasos(("nuevo", "comprador", "Pedido", "pedido"),
                      ("pedido", "comprador", "Confirmacion", "confirmado")),
      "final": '["confirmado"]'}, "le vuelve a tocar a comprador"),
    # un papel que no es ninguno de los dos
    ({"pasos": _pasos(("nuevo", "vendedor", "Pedido", "confirmado")),
      "final": '["confirmado"]'}, "el origen 'vendedor' no es ninguno de los dos papeles"),
    ({"entre": '["comprador"]'}, "'entre' lleva los DOS papeles"),
    ({"entre": '["comprador", "comprador"]'}, "'entre' lleva los DOS papeles"),
    # un mensaje que no existe, o sin el campo del id
    ({"pasos": _pasos(("nuevo", "comprador", "Pedidoo", "confirmado")),
      "final": '["confirmado"]'}, "'Pedidoo' no es un mensaje declarado"),
    ({"id": '"numero_de_pedido"'}, "debe declarar 'numero_de_pedido' como texto obligatorio"),
    # sin final, o con el nombre reservado
    ({"final": "[]"}, "'final' lleva la lista"),
    ({"final": None}, "se espera un mapa con id, entre, inicio, final y pasos"),
    ({"final": '["confirmado", "sin_stock", "rechazado"]'}, "'rechazado' es un nombre reservado"),
    ({"inicio": '"no_existe"'}, "el estado inicial no tiene pasos"),
    # un paso con 'evento' (eso es del contrato de entrecasa) o con el destino mal
    ({"pasos": '[ { estado: "nuevo", evento: "pregunta", origen: "comprador", '
               'mensaje: "Pedido", sigue: "confirmado" } ]', "final": '["confirmado"]'},
     "No lleva 'evento'"),
    ({"pasos": '[ { estado: "nuevo", origen: "comprador", destino: "comprador", '
               'mensaje: "Pedido", sigue: "confirmado" } ]', "final": '["confirmado"]'},
     "el destino solo puede ser el otro papel"),
    ({"pasos": '[ { estado: "nuevo", origen: "comprador", mensaje: "Pedido", '
               'sigue: "confirmado", campos: { color: "rojo" } } ]',
      "final": '["confirmado"]'}, "campos desconocidos"),
    ({"pasos": '[ { estado: "nuevo", origen: "comprador", mensaje: "Pedido", '
               'sigue: "confirmado" }, { estado: "nuevo", origen: "comprador", '
               'mensaje: "Pedido", sigue: "sin_stock" } ]'}, "pasos ambiguos"),
])
def test_cada_error_del_trato_se_dice_al_cargar(cambios, dice):
    errores = _errores(_trato(**cambios))
    assert any("contrato de conversación entre socios" in e and dice in e
               for e in errores), errores


def test_el_como_y_el_acepta_se_controlan_contra_el_trato(tmp_path, capsys, monkeypatch):
    agente = ('agente Compras {\n    al recibir Cotizacion como c { }\n'
              '    al recibir Confirmado como c { }\n    al recibir Pedido como p { }\n}\n')
    # un papel que el trato no tiene
    (error,) = _errores(TRATO, "usar socio Proveedor como vendedor\n" + agente)
    assert "'vendedor' no es ninguno de los dos papeles del trato" in error
    # el 'acepta' escrito a mano tiene que ser exactamente lo que ese papel manda
    (error,) = _errores(TRATO, "usar socio Proveedor como proveedor acepta Cotizacion\n"
                        + agente)
    assert "el 'acepta' de Proveedor no coincide con el trato" in error
    assert "acepta Cotizacion, Confirmado" in error
    (error,) = _errores(TRATO, "usar socio Proveedor como proveedor acepta Cotizacion, "
                               "Confirmado, Pedido\n" + agente)
    assert "no coincide con el trato" in error
    assert _errores(TRATO, "usar socio Proveedor como proveedor acepta Confirmado, "
                           "Cotizacion\n" + agente) == []
    # sin 'acepta', sale del trato
    programa = mate.analizar(TRATO + "usar socio Proveedor como proveedor\n" + agente)
    assert mate.socios_declarados(programa) == {"Proveedor": ["Cotizacion", "Confirmado"]}
    # 'como' sin trato con pasos
    (error,) = _errores(TRATO.split("contrato conversacion")[0],
                        "usar socio Proveedor como proveedor\n" + agente)
    assert "pide un trato con pasos, y este programa no tiene ninguno" in error
    # lo que manda el papel del socio tiene que tener UN agente que lo reciba
    errores = _errores(TRATO, "usar socio Proveedor como proveedor\nagente Compras {\n"
                              "    al recibir Cotizacion como c { }\n}\n")
    assert any("ningún agente tiene 'al recibir Confirmado'" in e for e in errores)
    # mandarle un mensaje que mi papel no manda en ningún paso: error en ese renglón
    errores = mate.verificar(mate.analizar(
        TRATO + "usar socio Proveedor como proveedor\n" + agente
        + 'enviar Confirmado { pedido: "P-1" } a Proveedor\n'))
    ((renglon, error),) = errores
    assert renglon == TRATO.count("\n") + 7
    assert "el trato no tiene ningún paso donde comprador (este programa) le mande" in error
    # 'como' mal escrito
    with pytest.raises(mate.ErrorMate, match="después de 'como' va el papel"):
        mate.analizar(TRATO + "usar socio Proveedor como\n" + agente)
    # un socio sin 'como' cuando hay trato con pasos: aviso, y no queda vigilado
    programa = mate.analizar(TRATO + "usar socio Proveedor acepta Cotizacion, Confirmado\n"
                             + agente)
    assert mate.verificar(programa) == []
    (aviso,) = mate.avisos_de_socios(programa)
    assert "el socio Proveedor no dice qué papel hace" in aviso
    assert mate.trato_y_papeles(programa)[1] == {}


def test_el_trato_no_gasta_palabras_clave_ni_funciones():
    """'entre', 'final', 'acepta' y 'socio' no son palabras reservadas, 'como' ya lo era, y
    no hay funciones nuevas: siguen 36 palabras clave (tope 40) y 48 funciones (tope 48)."""
    assert len(mate.PALABRAS) == 36 and "como" in mate.PALABRAS
    for palabra in ("entre", "final", "acepta", "socio", "pasos", "cifrado", "trato"):
        assert palabra not in mate.PALABRAS
    assert len(mate.FUNCIONES) == 48
    # (se pueden usar como nombres comunes)
    programa = mate.analizar('sea entre = 1\nsea final = 2\nsea trato = entre + final\n')
    assert mate.verificar(programa) == []


def test_la_huella_del_trato_no_depende_de_como_esta_escrito_y_si_de_lo_que_dice():
    base = huella_del_trato()
    assert re.fullmatch(r"[0-9a-f]{32}", base)
    assert re.fullmatch(r"\d{4}-\d{4}", mate.huella_corta_de_trato(base))
    assert mate.huella_corta_de_trato("no es") == "ninguna"
    # Otros comentarios, otros espacios, otro orden de mensajes, de campos y de pasos.
    mensajes, contrato = TRATO.split("contrato conversacion")
    renglones = [r for r in mensajes.splitlines() if r.startswith("mensaje") and "}" in r]
    cotizacion_al_reves = (
        "mensaje Cotizacion {\n  vale_hasta: texto, hay: logico,   total: numero desde 0,\n"
        "  precio_unitario: numero desde 0.0, cantidad: numero desde 1.0 hasta 1000.0,\n"
        "  producto: texto,\n  pedido: texto }\n")
    pasos = [p.strip() for p in TRATO.split("pasos: [\n")[1].split("\n    ]")[0].splitlines()]
    pasos = [p.rstrip(",") for p in pasos]
    al_reves = ("# otro comentario\n" + cotizacion_al_reves + "\n".join(reversed(renglones))
                + "\n\ncontrato conversacion {\n  pasos: [\n" + ",\n".join(reversed(pasos))
                + "\n  ],\n  final: [\"sin_stock\", \"confirmado\"], inicio: \"nuevo\",\n"
                '  entre: ["proveedor", "comprador"],   # al revés\n  id: "pedido"\n}\n')
    assert huella_del_trato(al_reves) == base
    # Cambia con una regla, con un campo, con un tipo, con un paso o con un final.
    distintos = [
        TRATO.replace("mensaje Pedido { pedido: texto, producto: texto, cantidad: numero "
                      "desde 1 hasta 1000 }", "mensaje Pedido { pedido: texto, producto: "
                      "texto, cantidad: numero desde 1 hasta 2000 }"),
        TRATO.replace("mensaje Confirmado { pedido: texto }",
                      "mensaje Confirmado { pedido: texto, nota: texto? }"),
        TRATO.replace("vale_hasta: texto", "vale_hasta: numero"),
        TRATO.replace('sigue: "sin_stock", campos: { hay: falso }',
                      'sigue: "sin_stock", campos: { hay: falso, cantidad: 1 }'),
        TRATO.replace('"sin_stock"', '"no_hay"'),
        TRATO.replace('"comprador"', '"cliente"'),
    ]
    huellas = {huella_del_trato(t) for t in distintos}
    assert len(huellas) == len(distintos) and base not in huellas
    # También entran los mensajes que un mensaje del trato trae adentro.
    con_renglon = TRATO.replace("mensaje Confirmado { pedido: texto }",
                                "mensaje Renglon { n: numero desde 1 }\n"
                                "mensaje Confirmado { pedido: texto, r: lista de Renglon? }")
    assert huella_del_trato(con_renglon) != huella_del_trato(
        con_renglon.replace("n: numero desde 1 }", "n: numero desde 2 }"))


# ── 6. los pasos, vigilados al mandar ──
def test_mandar_fuera_de_orden_es_un_error_en_el_renglon_y_el_agente_vuelve_atras(
        biblioteca, tmp_path, capsys, monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=(
        'enviar Confirmar { pedido: "P-1" } a Compras\n'))
    assert codigo == 1
    assert ("el trato no deja mandar Confirmacion ahora: el pedido P-1 está en 'nuevo' y "
            "ahí le toca a comprador mandar Pedido") in err
    assert "comprador.mate:14:" in err  # el renglón del 'enviar Confirmacion'
    assert sobres(compartida / "de-a") == []
    assert estado_de(comprador, "Compras", "vistos") in (None, [])  # volvió atrás
    assert "charlas" not in de_socio(comprador)
    # El mismo pedido dos veces en una corrida: el segundo ya no toca (cuenta lo que está
    # por salir), y el primero sale igual.
    codigo, salida, err = correr(capsys, monkeypatch, comprador,
                                 renglones=pedir("P-1") + pedir("P-1") + pedir("P-2"))
    assert codigo == 1
    assert "el pedido P-1 está en 'pedido' y ahí le toca a proveedor mandar Cotizacion" in err
    assert len(sobres(compartida / "de-a")) == 2
    assert estado_de(comprador, "Compras", "vistos") == ["pido P-1", "pido P-2"]
    assert en_que_anda(comprador, "P-1") == "abierta: pedido" == en_que_anda(comprador, "P-2")
    # Y en la corrida siguiente tampoco: ahora lo dice la memoria.
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    assert codigo == 1 and "le toca a proveedor mandar Cotizacion" in err
    assert len(sobres(compartida / "de-a")) == 2


def test_un_agente_que_falla_despues_del_enviar_no_deja_el_paso_dado(
        biblioteca, tmp_path, capsys, monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=(
        'enviar Romper { pedido: "P-1" } a Compras\n'))
    assert codigo == 1 and "me arrepentí" in err
    assert sobres(compartida / "de-a") == [] and "charlas" not in de_socio(comprador)
    # El pedido se puede hacer después: el paso no había quedado dado.
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    assert codigo == 0 and len(sobres(compartida / "de-a")) == 1
    assert en_que_anda(comprador, "P-1") == "abierta: pedido"


def test_no_se_contesta_un_mensaje_que_el_dueno_todavia_no_aprobo(biblioteca, tmp_path,
                                                                  capsys, monkeypatch):
    """El si humano vale: con la Cotizacion esperando el si, el agente NO puede mandar la
    Confirmacion que sigue (aunque el orden ya "avanzó" al llegar). Error en el renglón, y
    no sale nada."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    dejar(compartida, del_otro(1, cotizacion(), "B", "proveedor"))
    for viejo in (compartida / "de-a").iterdir():
        viejo.unlink()
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "despues", renglones="")
    assert "¿Lo entrego?" in salida and charla(comprador, "P-1")["espera"] == 1
    assert en_que_anda(comprador, "P-1") == "abierta: cotizado"
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "despues", renglones=(
        'enviar Confirmar { pedido: "P-1" } a Compras\n'))
    assert codigo == 1
    assert "no se puede mandar Confirmacion: Cotizacion de P-1 todavía espera tu si" in err
    assert sobres(compartida / "de-a") == []
    assert estado_de(comprador, "Compras", "vistos") == ["pido P-1"]
    # Con el si, sí: primero se entrega la Cotizacion, y en la corrida siguiente sale.
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si", renglones="")
    assert "espera" not in charla(comprador, "P-1")
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=(
        'enviar Confirmar { pedido: "P-1" } a Compras\n'))
    assert codigo == 0 and len(sobres(compartida / "de-a")) == 1
    assert en_que_anda(comprador, "P-1") == "abierta: confirmando"


def test_el_numero_de_pedido_tiene_tope_al_mandar_y_al_recibir(biblioteca, tmp_path, capsys,
                                                               monkeypatch):
    """El número de pedido es texto del socio y Mate lo usa para llevar la cuenta: hasta 60
    letras, controlado al mandar (en el renglón) y al recibir (se rechaza)."""
    comprador, proveedor, compartida = par(tmp_path)
    largo = "P" * 61
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir(largo))
    assert codigo == 1 and "tiene que ser un texto de hasta 60 letras" in err
    assert sobres(compartida / "de-a") == []
    dejar(compartida, del_otro(1, dict(PEDIDO, campos=dict(PEDIDO["campos"], pedido=largo)),
                               "A", "comprador"))
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "¿Lo entrego?" not in salida
    (motivo,) = rechazados(proveedor).values()
    assert "el pedido tiene que ser un texto de hasta 60 letras" in motivo
    (vuelta,) = sobres(compartida / "de-b")
    abierto = mate.sobre_de_socio(ficha_de("A"), vuelta)[1]
    assert abierto["clase"] == "falla" and abierto["motivo"] == "contrato"
    assert abierto["campo"] == "pedido" and "charlas" not in de_socio(proveedor)
    # Justo 60 sí.
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P" * 60))
    assert codigo == 0 and len(sobres(compartida / "de-a")) == 1


# ── 7. los pasos, vigilados al recibir ──
def test_recibir_fuera_de_orden_se_rechaza_y_los_dos_lados_quedan_rechazado(
        biblioteca, tmp_path, capsys, monkeypatch):
    """El proveedor manda un Confirmado cuando tocaba la Cotizacion: el comprador lo
    rechaza antes de preguntar, le vuelve el código 'orden', y el pedido queda "rechazado"
    en los DOS lados."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    correr(capsys, monkeypatch, proveedor, "si")
    # El proveedor "se saltea" un paso: se arma a mano lo que mandaría un programa roto. Su
    # memoria dice que ya mandó la Cotizacion (el 1); este es el 2.
    for cotizado in (compartida / "de-b").iterdir():
        cotizado.unlink()
    confirmado = del_otro(2, {"tipo": "Confirmado", "campos": {"pedido": "P-1"}}, "B",
                          "proveedor")
    dejar(compartida, confirmado)
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si", renglones="")
    # (falta el 1: no es para rechazar todavía, puede ser un atraso)
    assert "¿Lo entrego?" not in salida and rechazados(comprador) == {}
    assert "todavía no es el paso que toca: falta que llegue un mensaje anterior" in err
    assert len(sobres(compartida / "de-b")) == 1
    assert en_que_anda(comprador, "P-1") == "abierta: pedido"
    # Sin hueco (el 1 llega y es otra cosa), el 2 se rechaza de verdad.
    dejar(compartida, del_otro(1, cotizacion("P-0"), "B", "proveedor"))
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si", renglones="")
    motivos = list(rechazados(comprador).values())
    assert len(motivos) == 2
    assert any("Cotizacion de Proveedor: no era el paso que tocaba (el pedido P-0 está en "
               "'nuevo' y ahí le toca a comprador mandar Pedido)" in m for m in motivos)
    assert any("Confirmado de Proveedor: no era el paso que tocaba (el pedido P-1 está en "
               "'pedido' y ahí le toca a proveedor mandar Cotizacion)" in m for m in motivos)
    assert en_que_anda(comprador, "P-1") == "rechazado"
    assert charla(comprador, "P-1")["motivo"] == "llegó fuera de orden"
    assert en_que_anda(comprador, "P-0") == "rechazado"
    avisos = [mate.sobre_de_socio(ficha_de("B"), s)[1] for s in sobres(compartida / "de-a")]
    avisos = [a for a in avisos if a["clase"] == "falla"]
    assert [a["motivo"] for a in avisos] == ["orden", "orden"]


def test_el_no_del_dueno_y_la_falla_del_agente_cierran_la_conversacion_en_los_dos_lados(
        biblioteca, tmp_path, capsys, monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1") + pedir("P-2"))
    con_renglones(comprador, "")
    # P-1: el dueño del proveedor dice que no. P-2: dice que si.
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "no", "si")
    assert en_que_anda(proveedor, "P-1") == "rechazado"
    assert charla(proveedor, "P-1")["motivo"] == "el dueño lo descartó"
    assert en_que_anda(proveedor, "P-2") == "abierta: cotizado"
    # Al comprador le llega el aviso (autenticado): su P-1 queda rechazado al TRAERLO, antes
    # de su propio si; y la Cotizacion del P-2 espera el si.
    codigo, salida, err = correr(capsys, monkeypatch, comprador)
    assert en_que_anda(comprador, "P-1") == "rechazado"
    # (del lado que mandó se dice de quién fue el no: no se lee como si fuera propio)
    assert charla(comprador, "P-1")["motivo"] == "el dueño de tu socio dijo que no"
    assert en_que_anda(comprador, "P-2") == "abierta: cotizado"
    # Sobre una conversación rechazada no se puede seguir, ni de un lado ni del otro.
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si", "si",
                                 renglones=pedir("P-1"))
    assert codigo == 1 and "el pedido P-1 quedó rechazado: para seguir hace falta otro pedido" in err
    assert estado_de(comprador, "Compras", "vistos")[-2:] == ["rechazado P-1", "cotizado P-2"]
    # La falla del agente del proveedor (un producto que no atiende) también cierra los dos.
    correr(capsys, monkeypatch, comprador, renglones="")
    con_renglones(comprador, COMPRADOR.replace('producto: "yerba", cantidad: p.cantidad',
                                               'producto: "bomba", cantidad: p.cantidad')
                  + pedir("P-3"), fuente="")
    correr(capsys, monkeypatch, comprador)
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert en_que_anda(proveedor, "P-3") == "rechazado"
    assert charla(proveedor, "P-3")["motivo"] == "tu programa falló al atenderlo"
    con_renglones(comprador, "")
    correr(capsys, monkeypatch, comprador)
    assert en_que_anda(comprador, "P-3") == "rechazado"
    assert "falló" in charla(comprador, "P-3")["motivo"]


def test_un_mensaje_sobre_una_conversacion_terminada_se_rechaza(biblioteca, tmp_path, capsys,
                                                                monkeypatch):
    """La rama por los campos: una Cotizacion con hay: falso lleva a "sin_stock", que es un
    final. Ahí la conversación terminó en los dos lados: una Confirmacion sobre ese pedido
    no sale del comprador, y si llega al proveedor igual, se rechaza."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1", 900))
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "después te toca Cotizacion." in salida
    assert en_que_anda(proveedor, "P-1") == "terminó"
    assert charla(proveedor, "P-1")["estado"] == "sin_stock"
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si", renglones="")
    assert "Trato: pedido P-1: Cotizacion; con esto termina ('sin_stock')." in salida
    assert en_que_anda(comprador, "P-1") == "terminó"
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=(
        'enviar Confirmar { pedido: "P-1" } a Compras\n'))
    assert codigo == 1 and "el pedido P-1 ya terminó (quedó en 'sin_stock')" in err
    assert sobres(compartida / "de-a") == []
    # Llega igual (de un programa que no respeta el trato): rechazo con 'orden', y lo
    # terminado no cambia.
    dejar(compartida, del_otro(2, CONFIRMACION, "A", "comprador"))
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "¿Lo entrego?" not in salida
    assert any("el pedido P-1 ya terminó" in m for m in rechazados(proveedor).values())
    assert en_que_anda(proveedor, "P-1") == "terminó"
    (aviso,) = [mate.sobre_de_socio(ficha_de("A"), s)[1]
                for s in sobres(compartida / "de-b")]
    assert aviso["clase"] == "falla" and aviso["motivo"] == "orden"


def test_lo_que_llega_antes_de_tiempo_espera_y_despues_se_entregan_los_dos(
        biblioteca, tmp_path, capsys, monkeypatch):
    """La carpeta sincronizada no garantiza el orden, y quien la ve puede retener un
    archivo. Si llega el 2 (una Confirmacion) y falta el 1 (su Pedido), el 2 NO se rechaza:
    queda en la carpeta, esperando. Cuando llega el 1 se entrega, y después el 2."""
    comprador, proveedor, compartida = par(tmp_path)
    segundo = dejar(compartida, del_otro(2, CONFIRMACION, "A", "comprador"))
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "¿Lo entrego?" not in salida and rechazados(proveedor) == {}
    assert "un mensaje de Cliente (el número 2) todavía no es el paso que toca" in err
    assert "falta que llegue un mensaje anterior de ese socio" in err
    assert segundo.exists() and sobres(compartida / "de-b") == []  # ni rechazo ni aviso
    assert de_socio(proveedor)["vistos"] == {}
    # Llega el 1: se entrega (con el si). El 2 sigue esperando: antes va la Cotizacion.
    dejar(compartida, del_otro(1, PEDIDO, "A", "comprador"))
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si", "si")
    assert salida.count("¿Lo entrego?") == 1 and "te manda Pedido" in salida
    assert "antes hay que contestar lo que espera tu si de el pedido P-1" in err
    assert segundo.exists() and rechazados(proveedor) == {}
    assert en_que_anda(proveedor, "P-1") == "abierta: cotizado"
    # Ahora el 2 es el paso que toca: se entrega también.
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "te manda Confirmacion" in salida and not segundo.exists()
    assert estado_de(proveedor, "Ventas", "anotados") == ["P-1", "confirma P-1"]
    assert rechazados(proveedor) == {} and en_que_anda(proveedor, "P-1") == "terminó"


def test_tratos_distintos_se_notan_en_el_primer_mensaje_y_el_aviso_llega(
        biblioteca, tmp_path, capsys, monkeypatch):
    """Cada negocio tiene su copia de trato.mate. Si no dicen lo mismo, el primer mensaje
    se rechaza con las DOS huellas cortas, vuelve el código 'trato', y ese aviso llega
    (los avisos no pasan por el control de la huella)."""
    otro_trato = TRATO.replace("hasta 1000 }", "hasta 2000 }")
    comprador, proveedor, compartida = par(tmp_path, trato_del_proveedor=otro_trato)
    mia, suya = (mate.huella_corta_de_trato(huella_del_trato(t)) for t in (TRATO, otro_trato))
    assert mia != suya
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "¿Lo entrego?" not in salida
    (motivo,) = rechazados(proveedor).values()
    assert (f"tu socio tiene el trato distinto: vos tenés la huella {suya} y él manda "
            f"{mia}. Comparen trato.mate: tiene que ser el mismo archivo en los dos "
            "negocios") in motivo
    assert en_que_anda(proveedor, "P-1") == "rechazado"
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "buzon", "proveedor.mate")
    assert f"huella {suya}" in salida and f"una DISTINTA ({mia})" in salida
    # El aviso vuelve con el trato del proveedor (distinto del mío) y LLEGA igual.
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si", renglones="")
    assert "avisa que NO atendió Pedido" in salida
    assert "Motivo: tu socio tiene el trato distinto (comparen trato.mate" in salida
    assert en_que_anda(comprador, "P-1") == "rechazado"
    assert estado_de(comprador, "Compras", "vistos")[-1] == "rechazado P-1"
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "buzon", "comprador.mate")
    assert f"huella {mia}" in salida and f"una DISTINTA ({suya})" in salida
    assert "- P-1: rechazado: tu socio tiene el trato distinto" in salida
    # Un sobre sin huella de trato (de un programa sin pasos) tampoco pasa.
    dejar(compartida, del_otro(5, cotizacion("P-7"), "B", "proveedor", trato=None))
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si")
    # (y no se dice "trato distinto": los archivos pueden ser iguales; falta el 'como')
    motivos = list(rechazados(comprador).values())
    assert any("tu socio Proveedor no manda la huella del trato" in m
               and "le falta el 'como comprador', o su Mate es anterior a la 0.9" in m
               for m in motivos)
    assert not any("él manda ninguna" in m for m in motivos)
    assert charla(comprador, "P-7")["motivo"].startswith("tu socio no manda la huella")
    aviso = mate.sobre_de_socio(ficha_de("B"), sobres(compartida / "de-a")[-1])[1]
    assert (aviso["clase"], aviso["motivo"]) == ("falla", "sin_trato")
    assert "le falta el 'como papel'" in mate.MOTIVOS_DE_SOCIO["sin_trato"]


def test_si_los_dos_dicen_ser_el_mismo_papel_se_dice_asi(biblioteca, tmp_path, capsys,
                                                         monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    dejar(compartida, del_otro(1, PEDIDO, "A", "proveedor"))  # (dice ser proveedor)
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    (motivo,) = rechazados(proveedor).values()
    assert "los dos dicen ser proveedor en el trato" in motivo and "¿Lo entrego?" not in salida
    (aviso,) = sobres(compartida / "de-b")
    assert mate.sobre_de_socio(ficha_de("A"), aviso)[1]["motivo"] == "trato"


def test_un_aviso_de_falla_cierra_solo_lo_que_dice_mi_registro(biblioteca, tmp_path, capsys,
                                                               monkeypatch):
    """Qué conversación cierra un aviso de falla lo decide lo que YO anoté al mandar (el id
    del sobre), nunca los campos que repite el aviso. Y solo si era lo último que mandé en
    una conversación que sigue abierta: si ya avanzó, se muestra y no cambia nada."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1") + pedir("P-2"))
    enviados = {c["mio"]: p for p, c in de_socio(comprador)["charlas"].items()}
    de_p1 = next(i for i, p in enviados.items() if p == "P-1")
    for viejo in (compartida / "de-a").iterdir():
        viejo.unlink()
    # El aviso nombra el sobre del P-1, pero "repite" un mensaje que dice P-2.
    mentiroso = del_otro(1, dict(PEDIDO, campos=dict(PEDIDO["campos"], pedido="P-2")), "B",
                         "proveedor", clase="falla", motivo="descartado",
                         en_respuesta_a=de_p1)
    dejar(compartida, mentiroso)
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones="")
    assert en_que_anda(comprador, "P-1") == "rechazado"  # el de MI registro
    assert en_que_anda(comprador, "P-2") == "abierta: pedido"  # el que nombraba, no
    assert "avisa que no atendió Pedido: el dueño lo descartó" in err
    # Un aviso sobre algo que ya avanzó no cierra nada: P-2 recibe su Cotizacion y sigue.
    de_p2 = next(i for i, p in enviados.items() if p == "P-2")
    dejar(compartida, del_otro(2, cotizacion("P-2"), "B", "proveedor"))
    correr(capsys, monkeypatch, comprador, "si")
    assert en_que_anda(comprador, "P-2") == "abierta: cotizado"
    dejar(compartida, del_otro(3, dict(PEDIDO, campos=dict(PEDIDO["campos"], pedido="P-2")),
                               "B", "proveedor", clase="falla", motivo="fallo",
                               en_respuesta_a=de_p2))
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si")
    assert en_que_anda(comprador, "P-2") == "abierta: cotizado"


def test_al_cambiar_la_clave_las_conversaciones_no_desaparecen(biblioteca, tmp_path, capsys,
                                                               monkeypatch):
    """Renovar la clave no borra en qué andaba cada pedido. Los que tenían un mensaje en el
    aire de este lado (uno del socio esperando el si, que con la clave vieja se descarta)
    quedan a la vista como "se cortó"; los demás siguen con la clave nueva."""
    comprador, proveedor, compartida = par(tmp_path)
    pen = tmp_path / "pen"
    pen.mkdir()
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1") + pedir("P-2"))
    correr(capsys, monkeypatch, proveedor, "si", "despues")  # P-1 cotizado; P-2 espera
    assert en_que_anda(proveedor, "P-1") == "abierta: cotizado"
    assert charla(proveedor, "P-2")["espera"] == 2
    assert orden(capsys, monkeypatch, proveedor, "socio", "renovar", "proveedor.mate",
                 "Cliente", f"--invitacion={pen}", respuestas=["si"])[0] == 0
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "1 conversación tenía un mensaje por salir o esperando tu si" in err
    assert "quedó cortada" in err and "¿Lo entrego?" not in salida
    assert en_que_anda(proveedor, "P-1") == "abierta: cotizado"
    assert en_que_anda(proveedor, "P-2") == "cortada"
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "buzon", "proveedor.mate")
    assert "- P-2: se cortó: cambió la clave (estaba en 'pedido')" in salida
    assert "- P-1: enviado el " in salida


def test_olvidar_tambien_olvida_las_conversaciones_de_este_lado(biblioteca, tmp_path, capsys,
                                                                monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    codigo, salida, err = correr(capsys, monkeypatch, comprador, opciones=("--olvidar",))
    assert codigo == 0, err
    assert "--olvidar: también se olvidan las conversaciones del trato" in err
    assert len(sobres(compartida / "de-a")) == 2  # (el pedido salió de nuevo)
    assert de_socio(comprador)["enviado"] == 2  # (la cuenta de los sobres NO se olvida)


# ── 8. lo que se ve: verificar y buzon ──
def test_verificar_muestra_el_trato_y_su_huella(tmp_path, capsys, monkeypatch):
    comprador, proveedor, compartida = par(tmp_path, FIRMADA)
    corta = mate.huella_corta_de_trato(huella_del_trato())
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "verificar", "comprador.mate")
    assert codigo == 0 and "comprador.mate: sin errores" in salida
    assert (f"Trato con Proveedor: vos hacés de comprador, 5 pasos, huella {corta}"
            in salida)
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "verificar", "proveedor.mate")
    assert f"Trato con Cliente: vos hacés de proveedor, 5 pasos, huella {corta}" in salida
    # La huella corta no se confunde con el número de control de la clave (otro formato).
    assert re.fullmatch(r"\d{4}-\d{4}", corta)
    assert re.fullmatch(r"\d{3} \d{3}", mate.control_de_socio(FIRMADA))


def test_buzon_muestra_la_huella_y_cada_estado_de_las_conversaciones(
        biblioteca, tmp_path, capsys, monkeypatch):
    """Los seis: por salir, enviado, espera tu si, el socio contestó, terminó y rechazado.
    Un mensaje perdido se nota: queda "enviado el..." sin avanzar."""
    comprador, proveedor, compartida = par(tmp_path)
    corta = mate.huella_corta_de_trato(huella_del_trato())

    def buzon(carpeta):
        codigo, salida, err = orden(capsys, monkeypatch, carpeta, "buzon",
                                    f"{carpeta.name}.mate")
        assert codigo == 0
        return salida

    assert "Conversaciones: ninguna todavía." in buzon(comprador)
    # A-1 y A-2 y A-3 y A-4 salen; el proveedor contesta: A-1 si (se cotiza), A-2 no
    # (rechazado), A-3 sin stock (termina), A-4 después (ni se entera).
    correr(capsys, monkeypatch, comprador, renglones=(
        pedir("A-1") + pedir("A-2") + pedir("A-3", 900) + pedir("A-4")))
    correr(capsys, monkeypatch, proveedor, "si", "no", "si", "despues")
    visto = buzon(proveedor)
    assert f"Trato: hacés de proveedor; huella {corta} (tu socio tiene que ver la misma)." in visto
    assert "Lo último que mandó tu socio trae la misma." in visto
    assert "Conversaciones (por pedido):" in visto
    assert re.search(r"- A-1: enviado el \d\d/\d\d: Cotizacion; ahora le toca a Cliente", visto)
    assert "- A-2: rechazado: el dueño lo descartó" in visto
    assert "- A-3: terminó (sin_stock)" in visto
    assert "- A-4: espera tu si: Pedido de Cliente (se contesta al correr proveedor.mate)" in visto
    # El comprador trae lo que volvió: a la Cotizacion de A-1 le dice que si, al aviso de
    # A-2 también, y la de A-3 la deja para después.
    correr(capsys, monkeypatch, comprador, "si", "si", "despues", renglones="")
    # ...y manda uno más con la carpeta compartida "desenchufada": queda por salir.
    escondida = tmp_path / "escondida"
    compartida.rename(escondida)
    correr(capsys, monkeypatch, comprador, renglones=pedir("A-5"))
    visto = buzon(comprador)
    assert "Socio Proveedor (control 735 884, CIFRADO):" in visto
    assert f"Trato: hacés de comprador; huella {corta}" in visto
    assert ("- A-1: el socio contestó: Cotizacion, ya con tu si; te toca a vos (Confirmacion)"
            in visto)
    assert "- A-2: rechazado: el dueño de tu socio dijo que no" in visto
    assert "- A-3: espera tu si: Cotizacion de Proveedor (se contesta al correr comprador.mate)" in visto
    assert re.search(r"- A-4: enviado el \d\d/\d\d: Pedido; ahora le toca a Proveedor", visto)
    assert "- A-5: por salir: Pedido (la carpeta compartida no se ve)" in visto
    escondida.rename(compartida)
    assert "- A-5: por salir: Pedido (sale la próxima corrida)" in buzon(comprador)
    correr(capsys, monkeypatch, comprador, "si", renglones="")
    visto = buzon(comprador)
    assert "- A-3: terminó (sin_stock)" in visto and "- A-5: enviado el " in visto
    # Las abiertas van primero, y de las cerradas se ven las últimas.
    assert visto.index("- A-1:") < visto.index("- A-2:")


def test_un_socio_sin_pasos_dice_que_no_se_siguen_las_conversaciones(tmp_path, capsys,
                                                                    monkeypatch):
    local = negocio(tmp_path, "local", RECIBE, "Socio", "A", FIRMADA, trato=None)
    codigo, salida, err = orden(capsys, monkeypatch, local, "buzon", "local.mate")
    assert "Socio Socio (control 663 460, SIN cifrar):" in salida
    assert "Sin pasos declarados: Mate no sigue en qué anda cada conversación" in salida


def test_probar_no_vigila_el_orden_entre_socios_y_los_ejemplos_14_pasan(tmp_path, capsys,
                                                                       monkeypatch):
    """'probar' no lee ni escribe nada de socios, y no lleva la cuenta de las
    conversaciones: una prueba puede mandar una Confirmacion suelta. Lo que sí mira es que
    mi papel mande ese mensaje."""
    for nombre in ("14_comprador.mate", "14_proveedor.mate", "14_trato.mate"):
        shutil.copy(RAIZ / "ejemplos" / nombre, tmp_path)
    for nombre, cuantas in (("14_comprador.mate", 8), ("14_proveedor.mate", 7)):
        codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "probar", nombre)
        assert codigo == 0 and f"{cuantas} de {cuantas} pruebas pasaron" in salida, err
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "14_comprador.mate", "14_proveedor.mate", "14_trato.mate"]
    (tmp_path / "trato.mate").write_text(TRATO, encoding="utf-8")
    (tmp_path / "p.mate").write_text(COMPRADOR + """
prueba "una confirmación suelta sale igual: acá no se lleva la cuenta" {
    enviar Confirmar { pedido: "P-1" } a Compras
    asegurar largo(mensajes_enviados("Confirmacion")) == 1
}
prueba "lo que mi papel no manda, tampoco acá" {
    asegurar falla { enviar Cotizacion { pedido: "P", producto: "x", cantidad: 1, precio_unitario: 1, total: 1, hay: verdadero, vale_hasta: "x" } a Proveedor }
}
""", encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "probar", "p.mate")
    assert codigo == 1 and "el trato no tiene ningún paso donde comprador" in err


# ── 9. la versión y el manual ──
def test_version_0_9_y_el_manual_cuenta_el_cifrado_con_sus_limites(capsys):
    assert mate.VERSION == "0.9"
    leeme = (RAIZ / "README.md").read_text(encoding="utf-8")
    assert "Versión 0.9." in leeme and "[Qué cambió en la 0.9](#qué-cambió-en-la-09)" in leeme
    titulos = re.findall(r"^#{2,4} (.+)$", leeme, re.M)
    assert titulos.index("Qué cambió en la 0.9") < titulos.index("Qué cambió en la 0.8")
    seccion = leeme.split("### Agentes que se hablan en su propio idioma, cifrado")[1]
    seccion = seccion.split("\n### ")[0]
    for titulo in ["#### La clave dice si va cifrado", "#### La biblioteca de cifrado",
                   "#### El trato, con pasos", "#### La huella del trato",
                   "#### En qué anda cada pedido: `buzon`", "#### Lo que el cifrado no hace"]:
        assert titulo in seccion, titulo
    for frase in ["py -m pip install cryptography", "**Mate nunca baja a \"sin cifrar\" por su cuenta.**",
                  "`socio cifrar comprador.mate Proveedor`", "clave CIFRADA", "`--sin-cifrar`",
                  'entre: ["comprador", "proveedor"]', "usar socio Proveedor como proveedor",
                  "huella 7669-4348", "**por salir**", "**espera tu si**", "**rechazado**",
                  "Mate 0.8", "`mate_buzon: 3`"]:
        assert frase in seccion, frase
    # los límites, dichos sin vueltas
    limites = seccion.split("#### Lo que el cifrado no hace")[1]
    for frase in ["**No está revisado por nadie de afuera.**", "cuántos mensajes van",
                  "**En tu PC nada va cifrado.**", "**Si la clave se filtra, se lee todo lo anterior.**",
                  "**La clave es una sola para los dos.**", "borrar, demorar y desordenar",
                  "**La pantalla no va cifrada.**", "**Sin probar en una Windows de verdad ni con una nube real**",
                  "No hay un tercero que arbitre"]:
        assert frase in limites, frase
    # el trato del manual es el de las pruebas (y el del ejemplo 14): la huella mostrada es la suya
    assert mate.huella_corta_de_trato(huella_del_trato()) == "7669-4348"
    # los enlaces de la sección y de las novedades llevan a títulos que existen
    def ancla(titulo):
        return re.sub(r"[^\w\- ]", "", titulo.lower()).replace(" ", "-")
    anclas = {ancla(t) for t in titulos}
    novedades = leeme.split("## Qué cambió en la 0.9")[1].split("\n## ")[0]
    for enlace in re.findall(r"\]\(#([^)]+)\)", seccion + novedades):
        assert enlace in anclas, enlace
    assert "mejora 130" in novedades and "**Lo de la 0.8 se sigue leyendo**" in novedades
    mejoras = (RAIZ / "MEJORAS.md").read_text(encoding="utf-8")
    ficha = mejoras.split("\n**130. ")[1].split("\n\n")[0]
    for frase in ["(0.9)", "ChaCha20-Poly1305", "Nunca baja solo a sin cifrar", "Quedó afuera",
                  "no fue revisado por nadie de\n  afuera", "Estado: hecha"]:
        assert frase in ficha, frase
    # la ayuda y la guía lo cuentan, y la orden figura
    assert mate.main(["ayuda", "socio"]) == 0
    ayuda = capsys.readouterr().out
    assert "py -m pip install cryptography" in ayuda and "socio cifrar" in ayuda
    assert "nunca baja a sin cifrar" in ayuda and "como proveedor" in ayuda
    assert "socio cifrar" in mate.texto_de_ayuda() and "cifrar" in mate.__doc__
    assert mate.main(["guia"]) == 0
    assert "usar socio Proveedor como proveedor" in capsys.readouterr().out


def test_las_pruebas_no_usan_nombres_de_archivo_raros():
    """Windows: ningún archivo de estas pruebas lleva caracteres de control ni los que
    Windows no deja usar en un nombre."""
    fuente = pathlib.Path(__file__).read_text(encoding="utf-8")
    nombres = re.findall(r'"([^" \n]*\.(?:json|mate|txt|py))"', fuente)
    assert nombres
    for nombre in nombres:
        assert not re.search(r'[\x00-\x1f<>:|?*]', re.sub(r"\{[^}]*\}", "", nombre)), nombre


# ── 9. las correcciones de la revisión de la 0.9 ──
def _hasta_la_confirmacion(capsys, monkeypatch, comprador, proveedor):
    """P-1 pedido, cotizado y confirmado por el comprador: falta que el proveedor entregue
    la Confirmacion (con eso manda Confirmado, el ÚLTIMO mensaje del trato)."""
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    correr(capsys, monkeypatch, proveedor, "si")
    correr(capsys, monkeypatch, comprador, "si", renglones="")
    correr(capsys, monkeypatch, comprador, renglones='enviar Confirmar { pedido: "P-1" } a Compras\n')
    con_renglones(comprador, "")


def _buzon(capsys, monkeypatch, carpeta):
    codigo, salida, err = orden(capsys, monkeypatch, carpeta, "buzon", f"{carpeta.name}.mate")
    assert codigo == 0
    return salida


def test_si_el_socio_rechaza_el_ultimo_mensaje_del_trato_no_queda_en_termino(
        biblioteca, tmp_path, capsys, monkeypatch):
    """El último mensaje del trato lo manda el proveedor (Confirmado). Si el dueño del
    comprador le dice que no, la conversación queda rechazada EN LOS DOS LADOS: el
    proveedor no se queda con un "terminó (confirmado)" que no fue."""
    comprador, proveedor, compartida = par(tmp_path)
    _hasta_la_confirmacion(capsys, monkeypatch, comprador, proveedor)
    correr(capsys, monkeypatch, proveedor, "si")
    assert en_que_anda(proveedor, "P-1") == "terminó"
    assert "- P-1: terminó (confirmado)" in _buzon(capsys, monkeypatch, proveedor)
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "no")
    assert en_que_anda(comprador, "P-1") == "rechazado"
    codigo, salida, err = correr(capsys, monkeypatch, proveedor)
    assert "tu socio Cliente avisa que no atendió Confirmado: el dueño lo descartó" in err
    assert en_que_anda(proveedor, "P-1") == "rechazado"
    assert charla(proveedor, "P-1")["motivo"] == "el dueño de tu socio dijo que no"
    visto = _buzon(capsys, monkeypatch, proveedor)
    assert "- P-1: rechazado: el dueño de tu socio dijo que no" in visto
    assert "terminó (confirmado)" not in visto
    assert "- P-1: rechazado: el dueño lo descartó" in _buzon(capsys, monkeypatch, comprador)


def test_una_conversacion_que_termino_bien_no_la_reabre_un_aviso_de_otro_mensaje(
        biblioteca, tmp_path, capsys, monkeypatch):
    """Solo cambia de "terminó" a "rechazado" la que terminó con ESE mensaje mío: un aviso
    (autenticado) por la Cotizacion, que ya quedó atrás, no toca la conversación."""
    comprador, proveedor, compartida = par(tmp_path)
    _hasta_la_confirmacion(capsys, monkeypatch, comprador, proveedor)
    correr(capsys, monkeypatch, proveedor, "si")
    correr(capsys, monkeypatch, comprador, "si")
    assert en_que_anda(comprador, "P-1") == en_que_anda(proveedor, "P-1") == "terminó"
    ids = de_socio(proveedor)["ids"]
    de_la_cotizacion = next(i for i in ids if i != charla(proveedor, "P-1")["mio"])
    dejar(compartida, del_otro(7, cotizacion(), "A", "comprador", clase="falla",
                               motivo="descartado", en_respuesta_a=de_la_cotizacion))
    codigo, salida, err = correr(capsys, monkeypatch, proveedor)
    assert "avisa que no atendió Cotizacion" in err
    assert en_que_anda(proveedor, "P-1") == "terminó"


def test_buzon_no_da_por_terminado_lo_que_todavia_no_salio_ni_calla_un_aviso_pendiente(
        biblioteca, tmp_path, capsys, monkeypatch):
    trato = mate.Trato.del_programa(mate.analizar(TRATO))
    est = {"charlas": {
        "Z-1": {"estado": "confirmado", "ultimo": "Confirmado", "de": "yo", "inicio": "socio",
                "cuando": "01/02", "numero": 3, "mio": "x", "cierre": "terminó"},
        "Z-2": {"estado": "confirmado", "ultimo": "Confirmado", "de": "yo", "inicio": "socio",
                "cuando": "01/02", "numero": 2, "mio": "y", "cierre": "terminó"},
        "Z-3": {"estado": "cotizado", "ultimo": "Cotizacion", "de": "socio", "inicio": "yo",
                "cuando": "01/02", "numero": 1}}}
    renglones = mate.renglones_de_charlas("Cliente", est, trato, "proveedor.mate", False, {3})
    assert "      - Z-1: por salir: Confirmado (la carpeta compartida no se ve)" in renglones
    assert "      - Z-2: terminó (confirmado)" in renglones
    # (un mensaje masculino no queda "entregada")
    assert ("      - Z-3: el socio contestó: Cotizacion, ya con tu si; te toca a vos "
            "(Confirmacion)") in renglones
    assert not any("entregada" in r for r in renglones)
    # El aviso de que el proveedor dijo que no espera el si del comprador: 'buzon' lo dice.
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    correr(capsys, monkeypatch, proveedor, "no")
    correr(capsys, monkeypatch, comprador, "despues", renglones="")
    visto = _buzon(capsys, monkeypatch, comprador)
    assert "Esperan tu si: 1 mensaje" in visto
    assert ("- P-1: rechazado: el dueño de tu socio dijo que no (el aviso de Proveedor espera "
            "tu si: tu programa todavía no se enteró)") in visto
    correr(capsys, monkeypatch, comprador, "si")
    visto = _buzon(capsys, monkeypatch, comprador)
    assert "- P-1: rechazado: el dueño de tu socio dijo que no" in visto
    assert "todavía no se enteró" not in visto


def _cerrar(capsys, monkeypatch, carpeta, socio, *resto, respuestas=("si",)):
    return orden(capsys, monkeypatch, carpeta, "socio", "cerrar", f"{carpeta.name}.mate",
                 socio, *resto, respuestas=list(respuestas))


def test_socio_cerrar_cierra_de_mi_lado_una_conversacion_que_no_va_a_seguir(
        biblioteca, tmp_path, capsys, monkeypatch):
    """Una cotización que el comprador decide no confirmar (el trato no tiene paso para
    decir que no), o un mensaje perdido, ya no queda abierta para siempre."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1") + pedir("P-2"))
    con_renglones(comprador, "")
    visto = _buzon(capsys, monkeypatch, comprador)
    assert "se cierra con:  python3" in visto and "socio cerrar comprador.mate Proveedor PEDIDO)" in visto
    # Sin pedido, con uno que no existe, o sin el si: no cierra nada, y dice qué hay.
    codigo, salida, err = _cerrar(capsys, monkeypatch, comprador, "Proveedor")
    assert codigo == 2 and "lleva el pedido de la conversación" in err and "--todas" in err
    codigo, salida, err = _cerrar(capsys, monkeypatch, comprador, "Proveedor", "P-9")
    assert codigo == 1 and "Las abiertas son: P-1, P-2" in err and "No cerré nada" in err
    codigo, salida, err = _cerrar(capsys, monkeypatch, comprador, "Proveedor", "P-1",
                                  respuestas=["no"])
    assert codigo == 1 and "no cerré nada" in err and "Tu socio NO se entera solo" in salida
    assert en_que_anda(comprador, "P-1") == "abierta: pedido"
    antes = memoria(comprador)
    codigo, salida, err = _cerrar(capsys, monkeypatch, comprador, "Proveedor", "p-1")
    assert codigo == 0 and err == "" and "Listo: cerré 1 conversación con Proveedor" in salida
    assert en_que_anda(comprador, "P-1") == "cerrada"
    assert en_que_anda(comprador, "P-2") == "abierta: pedido"
    # (lo demás de la memoria queda como estaba: los agentes, la cuenta de los sobres)
    despues = memoria(comprador)
    assert despues["agentes"] == antes["agentes"]
    for clave in ("enviado", "huella", "ids", "vistos", "por_salir"):
        assert de_socio(comprador)[clave] == antes["correo"]["socios"]["Proveedor"][clave]
    assert not (comprador / "comprador.memoria.candado").exists()
    assert re.search(r"- P-1: cerrada a mano el \d\d/\d\d con 'socio cerrar' \(estaba en 'pedido'\)",
                     _buzon(capsys, monkeypatch, comprador))
    codigo, salida, err = _cerrar(capsys, monkeypatch, comprador, "Proveedor", "P-1")
    assert codigo == 1 and "ya estaba cerrada" in err
    # De mi lado no sigue: el mismo pedido no se puede mandar de nuevo.
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    assert codigo == 1 and "el pedido P-1 se cerró a mano (con 'socio cerrar')" in err
    con_renglones(comprador, "")
    # El proveedor no se enteró: cotiza los dos. La de P-1 se rechaza por fuera de orden
    # y a él le llega el aviso: su lado también queda cerrado (rechazado).
    correr(capsys, monkeypatch, proveedor, "si", "si")
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si")
    assert "P-1 se cerró a mano" in "".join(rechazados(comprador).values())
    assert en_que_anda(comprador, "P-1") == "cerrada"
    assert en_que_anda(comprador, "P-2") == "abierta: cotizado"
    correr(capsys, monkeypatch, proveedor)
    assert en_que_anda(proveedor, "P-1") == "rechazado"
    assert charla(proveedor, "P-1")["motivo"].startswith("tu socio lo rechazó: para él no era")


def test_socio_cerrar_con_un_mensaje_esperando_el_si_lo_descarta_y_el_socio_se_entera(
        biblioteca, tmp_path, capsys, monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    correr(capsys, monkeypatch, proveedor, "si")
    correr(capsys, monkeypatch, comprador, "despues", renglones="")
    assert charla(comprador, "P-1")["espera"] == 1
    codigo, salida, err = _cerrar(capsys, monkeypatch, comprador, "Proveedor", "--todas")
    assert codigo == 0, err
    assert "1 mensaje de Proveedor que esperaba tu si se descarta en la próxima corrida" in salida
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si")
    assert "¿Lo entrego?" not in salida and "se cerró mientras tanto: no se entrega" in err
    assert de_socio(comprador)["traidos"] == []
    assert estado_de(comprador, "Compras", "vistos") == ["pido P-1"]
    assert "Esperan tu si: ninguno." in _buzon(capsys, monkeypatch, comprador)
    codigo, salida, err = correr(capsys, monkeypatch, proveedor)
    assert "tu socio Cliente avisa que no atendió Cotizacion: el dueño lo descartó" in err
    assert en_que_anda(proveedor, "P-1") == "rechazado"
    # Sin trato con pasos no hay nada que cerrar; y --todas sin abiertas, tampoco.
    codigo, salida, err = _cerrar(capsys, monkeypatch, comprador, "Proveedor", "--todas")
    assert codigo == 1 and "no hay ninguna conversación abierta con Proveedor" in err
    suelto = negocio(tmp_path, "suelto", 'mensaje Dato { n: numero }\nusar socio Otro acepta Dato\n',
                     "Otro", "A", trato=None)
    codigo, salida, err = _cerrar(capsys, monkeypatch, suelto, "Otro", "X-1")
    assert codigo == 1 and "Mate no sigue las conversaciones" in err


def test_el_tope_de_conversaciones_abiertas_dice_como_cerrarlas_y_se_destraba(
        biblioteca, tmp_path, capsys, monkeypatch):
    """250 cotizaciones nunca confirmadas: antes no se podía pedir nada más (salvo con
    --olvidar en los dos negocios). Ahora el error dice la orden, y la orden destraba."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-0"))
    archivo = comprador / "comprador.memoria.json"
    datos = json.loads(archivo.read_text(encoding="utf-8-sig"))
    charlas = datos["correo"]["socios"]["Proveedor"]["charlas"]
    for n in range(1, mate.MAX_CHARLAS_ABIERTAS):
        charlas[f"V-{n}"] = {"estado": "cotizado", "ultimo": "Cotizacion", "de": "socio",
                             "inicio": "yo", "cuando": "01/01"}
    archivo.write_text(json.dumps(datos), encoding="utf-8")
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-251"))
    assert codigo == 1 and "ya hay 250 conversaciones abiertas empezadas por vos" in err
    assert "socio cerrar comprador.mate Proveedor PEDIDO" in err and "--todas" in err
    assert "hay que terminar alguna antes" not in err
    visto = _buzon(capsys, monkeypatch, comprador)
    assert "Hay 250 abiertas, y el tope es 250 empezadas por cada lado" in visto
    codigo, salida, err = _cerrar(capsys, monkeypatch, comprador, "Proveedor", "V-1", "V-2")
    assert codigo == 0 and "cerré 2 conversaciones" in salida
    codigo, salida, err = correr(capsys, monkeypatch, comprador)
    assert codigo == 0 and en_que_anda(comprador, "P-251") == "abierta: pedido"
    # Del lado que recibe: el pedido de más espera en la compartida, y el aviso dice qué hacer.
    archivo = proveedor / "proveedor.memoria.json"
    correr(capsys, monkeypatch, proveedor, "despues", "despues")
    datos = json.loads(archivo.read_text(encoding="utf-8-sig"))
    charlas = datos["correo"]["socios"]["Cliente"]["charlas"]
    for n in range(mate.MAX_CHARLAS_ABIERTAS):
        charlas[f"W-{n}"] = {"estado": "cotizado", "ultimo": "Cotizacion", "de": "yo",
                             "inicio": "socio", "cuando": "01/01"}
    archivo.write_text(json.dumps(datos), encoding="utf-8")
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-300"))
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "despues", "despues")
    assert "ya hay 250 conversaciones abiertas empezadas por Cliente, que es el tope" in err
    assert "socio cerrar proveedor.mate Cliente PEDIDO" in err
    assert len(sobres(compartida / "de-a")) == 1 and rechazados(proveedor) == {}
    assert "250 conversaciones abiertas" in (RAIZ / "README.md").read_text(encoding="utf-8")


def test_la_orden_para_instalar_se_puede_pegar_en_powershell(monkeypatch):
    """En PowerShell un renglón que empieza con un texto entre comillas no es un comando:
    da "Unexpected token '-m'". La ruta va pelada si se puede, y si no con & adelante."""
    assert mate.con_este_python(r"C:\Python312\python.exe", True) == r"C:\Python312\python.exe"
    assert mate.con_este_python(r"C:\Users\Juan Pérez\AppData\python.exe", True) \
        == r"& 'C:\Users\Juan Pérez\AppData\python.exe'"
    assert mate.con_este_python(r"C:\Users\O'Brien y Cía\python.exe", True) \
        == r"& 'C:\Users\O''Brien y Cía\python.exe'"
    assert mate.con_este_python("/opt/mi python/bin/python3", False) == "'/opt/mi python/bin/python3'"
    assert mate.con_este_python("/usr/bin/python3", False) == "/usr/bin/python3"
    monkeypatch.setattr(mate, "biblioteca_de_cifrado", lambda: None)
    monkeypatch.setattr(mate, "estado_del_cifrado", lambda: ("falta", None))
    monkeypatch.setattr(sys, "executable", r"C:\Program Files\Python312\python.exe")
    monkeypatch.setattr(mate, "con_este_python",
                        lambda p=None, w=None, de_verdad=mate.con_este_python: de_verdad(p, True))
    corta, larga = mate.ordenes_para_instalar_cifrado()
    assert corta == "py -m pip install cryptography"
    assert larga == r"& 'C:\Program Files\Python312\python.exe' -m pip install cryptography"
    dicho = mate.como_instalar_cifrado()
    assert dicho.startswith("Instalala con:  py -m pip install cryptography")
    assert larga in dicho and '"' not in dicho


def test_nuevo_socio_sin_biblioteca_da_las_ordenes_en_renglones_aparte_y_cortos(
        sin_biblioteca, tmp_path, capsys, monkeypatch):
    impreso, _ = _ensayo(tmp_path, capsys, monkeypatch)
    arriba = impreso.split("Los pasos que siguen")[0].splitlines()
    assert "    py -m pip install cryptography" in arriba
    assert any(r.startswith("    ") and r.endswith(" -m pip install cryptography") and "py -m" not in r
               for r in arriba)
    assert max(len(r) for r in arriba if "tmp" not in r and "python" not in r) <= 92
    assert "—" not in impreso


def test_una_biblioteca_rota_no_ensucia_la_pantalla_y_no_se_dice_que_falta(tmp_path):
    """Una biblioteca a medio instalar puede escribir por su cuenta en la salida de errores
    (el pánico de su parte compilada) cada vez que se la intenta cargar. No llega a la
    pantalla, y el aviso dice una sola cosa: está y no sirve (no "falta")."""
    tapa = tmp_path / "tapa"
    (tapa / "cryptography").mkdir(parents=True)
    (tapa / "cryptography" / "__init__.py").write_text(
        "import os, sys\n"
        "os.write(2, b\"thread '<unnamed>' panicked at RUIDO-DE-RUST\\n\")\n"
        "sys.stderr.write('RUIDO-DE-PYTHON\\n')\n"
        "raise BaseException('pánico')\n", encoding="utf-8")
    programa = (f"import sys; sys.path.insert(0, {str(tapa)!r}); "
                f"sys.path.insert(1, {str(RAIZ)!r}); import mate; "
                "print(mate.estado_del_cifrado()[0], mate.estado_del_cifrado()[0]); "
                "print(mate.que_pasa_con_el_cifrado()); print(mate.como_instalar_cifrado()); "
                "sys.stderr.write('lo de Mate sigue saliendo\\n')")
    corrida = subprocess.run([sys.executable, "-c", programa], capture_output=True,
                             text=True, timeout=120, encoding="utf-8")
    assert corrida.stdout.splitlines()[:2] == [
        "rota rota", "la biblioteca de cifrado está instalada pero no sirve"]
    assert "Actualizala con:  py -m pip install --upgrade cryptography" in corrida.stdout
    assert "falta" not in corrida.stdout
    assert corrida.stderr == "lo de Mate sigue saliendo\n"


def test_sin_biblioteca_cada_corrida_dice_cuantos_quedaron_sin_salir(biblioteca, tmp_path,
                                                                    capsys, monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    monkeypatch.setattr(mate, "biblioteca_de_cifrado", lambda: None)
    monkeypatch.setattr(mate, "estado_del_cifrado", lambda: ("rota", None))
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    assert "la clave con Proveedor es CIFRADA y en esta PC la biblioteca de cifrado está " \
           "instalada pero no sirve. Actualizala con:  py -m pip install --upgrade" in err
    assert "falta la biblioteca" not in err
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones="")
    assert "Ya hay 1 mensaje para Proveedor anotado que NO salió" in err
    assert sobres(compartida / "de-a") == []
    visto = _buzon(capsys, monkeypatch, comprador)
    assert "en esta PC la biblioteca de cifrado está instalada pero no sirve: no se manda" in visto


def test_el_ejemplo_14_no_dice_que_el_pedido_salio_si_no_salio(tmp_path, capsys, monkeypatch):
    fuente = (RAIZ / "ejemplos" / "14_comprador.mate").read_text(encoding="utf-8")
    assert "ya salió y espera" not in fuente
    assert "ya está hecho y espera la cotización del proveedor (si más arriba Mate avisa" in fuente


def test_un_sobre_repetido_no_se_entrega_de_nuevo_y_se_dice(biblioteca, tmp_path, capsys,
                                                            monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    (archivo,) = (compartida / "de-a").iterdir()
    copia = archivo.read_bytes()
    correr(capsys, monkeypatch, proveedor, "si")
    assert estado_de(proveedor, "Ventas", "anotados") == ["P-1"]
    archivo.write_bytes(copia)
    (compartida / "de-a" / "00000001-copia.json").write_bytes(copia)
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert "había 2 archivos que repiten un mensaje que ya había llegado" in err
    assert "no se entregan de nuevo, los borro de ahí" in err
    assert "¿Lo entrego?" not in salida and "no llegó nada nuevo" not in salida
    assert estado_de(proveedor, "Ventas", "anotados") == ["P-1"]
    assert sobres(compartida / "de-a") == []


def test_un_mensaje_imposible_con_numero_salteado_no_espera_para_siempre(
        biblioteca, tmp_path, capsys, monkeypatch):
    """Un segundo Pedido del mismo pedido, con el número 5 (faltan el 2, 3 y 4): puede ser
    un atraso, así que se espera... un día. Después se rechaza con su motivo y vuelve el
    aviso; no queda en la carpeta compartida avisando en cada corrida."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    correr(capsys, monkeypatch, proveedor, "si")
    ahora = [1_800_000_000.0]
    monkeypatch.setattr(mate, "reloj_local", lambda: ahora[0])
    dejar(compartida, del_otro(5, PEDIDO, "A", "comprador"))
    for _ in range(2):
        codigo, salida, err = correr(capsys, monkeypatch, proveedor)
        assert "todavía no es el paso que toca: falta que llegue un mensaje anterior" in err
        assert rechazados(proveedor) == {} and len(sobres(compartida / "de-a")) == 1
        ahora[0] += 3600
    assert list(de_socio(proveedor)["trabados"]) == ["5"]
    ahora[0] += 86400
    codigo, salida, err = correr(capsys, monkeypatch, proveedor)
    assert "todavía no es el paso que toca" not in err
    (motivo,) = rechazados(proveedor).values()
    assert "Pedido de Cliente: no era el paso que tocaba" in motivo
    assert sobres(compartida / "de-a") == [] and de_socio(proveedor)["trabados"] == {}
    aviso = mate.sobre_de_socio(ficha_de("A"), sobres(compartida / "de-b")[-1])[1]
    assert (aviso["clase"], aviso["motivo"]) == ("falla", "orden")
    # (como todo mensaje fuera de orden que se rechaza, cierra su conversación)
    assert charla(proveedor, "P-1")["motivo"] == "llegó fuera de orden"


def test_con_el_pestillo_puesto_no_se_dice_que_los_mensajes_van_sin_cifrar(
        biblioteca, tmp_path, capsys, monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    mate.guardar_socios(str(comprador / "comprador.mate"), {"Proveedor": {
        "clave": FIRMADA, "lado": "A", "carpeta": str(compartida), "estrenado": False}})
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-2"))
    assert "No mando ni entrego nada con Proveedor" in err
    assert "van firmados pero SIN cifrar" not in err
    # ...y con una clave sin cifrar de verdad (pedida), el renglón de rutina sigue estando.
    mate.guardar_socios(str(comprador / "comprador.mate"), {"Proveedor": {
        "clave": FIRMADA, "lado": "A", "carpeta": str(compartida), "estrenado": False,
        "sin_cifrar_a_pedido": True}})
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones="")
    assert "con Proveedor los mensajes van firmados pero SIN cifrar" in err


def test_aceptar_sin_cifrar_cuenta_lo_anotado_que_va_a_salir_a_la_vista(
        biblioteca, tmp_path, capsys, monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones="")
    monkeypatch.setattr(mate, "biblioteca_de_cifrado", lambda: None)
    correr(capsys, monkeypatch, comprador, renglones=pedir("RESERVADO-1"))
    assert len(de_socio(comprador)["en_espera"]) == 1
    monkeypatch.chdir(comprador)
    dicho = []

    def entrada(texto):
        dicho.append(texto)
        return "no" if "dejan de ir cifrados" in texto else "si"

    codigo = mate.orden_socio(
        ["aceptar", "comprador.mate", "Proveedor", "--dictar", "--sin-cifrar"], dicho.append,
        dicho.append, entrada=entrada, oculto=lambda _: FIRMADA)
    assert codigo == 1
    pregunta = next(r for r in dicho if "dejan de ir cifrados" in r)
    assert "Además, 1 mensaje que estaba anotado sin salir va a salir SIN cifrar" in pregunta
    assert mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]["clave"] == CLAVE


def test_un_pendiente_cuyo_archivo_se_borro_no_traba_la_conversacion_para_siempre(
        biblioteca, tmp_path, capsys, monkeypatch):
    """Antes: 'buzon' decía "Esperan tu si: ninguno" y a la vez "P-1: espera tu si", y el
    agente no podía seguir nunca. Ahora sale de la cuenta, se cierra y se avisa."""
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    correr(capsys, monkeypatch, proveedor, "si")
    correr(capsys, monkeypatch, comprador, "despues", renglones="")
    (pendiente,) = (comprador / "comprador.buzon" / "pendientes").iterdir()
    pendiente.unlink()
    visto = _buzon(capsys, monkeypatch, comprador)
    assert "Esperan tu si: ninguno." in visto
    assert "OJO: de 1 mensaje más que esperaba tu si ya no está el archivo" in visto
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si")
    assert "OJO: 1 mensaje de Proveedor que esperaba tu si ya no está en" in err
    assert "su conversación quedó RECHAZADA de tu lado" in err and "avisale" in err
    assert "¿Lo entrego?" not in salida
    assert de_socio(comprador)["traidos"] == []
    assert en_que_anda(comprador, "P-1") == "rechazado"
    assert charla(comprador, "P-1")["motivo"] == "se perdió el archivo que esperaba tu si"
    visto = _buzon(capsys, monkeypatch, comprador)
    assert "espera tu si:" not in visto and "ya no está el archivo" not in visto
    # No se repite en cada corrida, y el error del agente ahora dice algo que se puede hacer.
    codigo, salida, err = correr(capsys, monkeypatch, comprador,
                                 renglones='enviar Confirmar { pedido: "P-1" } a Compras\n')
    assert "ya no está en" not in err and "el pedido P-1 quedó rechazado" in err
    # Con la carpeta 'pendientes' entera borrada, lo mismo.
    con_renglones(comprador, pedir("P-2"))
    correr(capsys, monkeypatch, comprador)
    correr(capsys, monkeypatch, proveedor, "si")
    correr(capsys, monkeypatch, comprador, "despues", renglones="")
    shutil.rmtree(comprador / "comprador.buzon" / "pendientes")
    codigo, salida, err = correr(capsys, monkeypatch, comprador, "si")
    assert "que esperaba tu si ya no está en" in err
    assert en_que_anda(comprador, "P-2") == "rechazado"


def test_antes_del_si_se_muestra_el_numero_que_recibe_el_agente():
    assert mate.valor_ajeno(999.9999999999999) == "999.9999999999999"
    assert mate.valor_ajeno(0.30000000000000004) == "0.30000000000000004"
    assert mate.valor_ajeno(1e-7 + 1e-23) == mate.valor_ajeno(1e-7 + 1e-23).replace("e", "")
    assert mate.valor_ajeno(0.3) == "0.3" and mate.valor_ajeno(1000.0) == "1000"
    assert mate.valor_ajeno(2.5) == "2.5" and mate.valor_ajeno(7) == "7"
    assert mate.valor_ajeno([0.1 + 0.2, {"a": 1.0}]) == "[0.30000000000000004, {a: 1}]"
    assert mate.valor_ajeno(True) == "verdadero"
    for numero in (999.9999999999999, 0.30000000000000004, 123456.78, 1e-7 + 1e-23):
        assert float(mate.valor_ajeno(numero)) == numero


def test_el_tope_de_conversaciones_recordadas_vale_tambien_al_rechazar():
    charlas = {f"C-{n}": {"estado": "x", "ultimo": "?", "de": "socio", "inicio": "socio",
                          "cierre": "rechazado"} for n in range(mate.MAX_CHARLAS + 3)}
    charlas["abierta"] = {"estado": "x", "ultimo": "?", "de": "yo", "inicio": "yo"}
    mate.podar_charlas(charlas, salvo="C-0")
    assert len(charlas) == mate.MAX_CHARLAS
    assert "C-0" in charlas and "abierta" in charlas and "C-1" not in charlas
    fuente = (RAIZ / "mate.py").read_text(encoding="utf-8")
    cuerpo = fuente.split("    def cerrar_charla(self")[1].split("\n    def ")[0]
    assert "podar_charlas(charlas, id)" in cuerpo


# Los caminos de la 0.8 y la 0.8.1, con la clave CIFRADA que sale cuando la biblioteca
# está (test_socios.py los corre con la biblioteca tapada, o sea con claves sin cifrar).
def test_socio_carpeta_y_quitar_con_una_clave_cifrada(biblioteca, tmp_path, capsys,
                                                      monkeypatch):
    comprador, proveedor, compartida = par(tmp_path)
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    nueva = tmp_path / "otra letra"
    compartida.rename(nueva)
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-2"))
    assert "no veo la carpeta compartida con Proveedor" in err and "socio carpeta" in err
    assert len(de_socio(comprador)["por_salir"]) == 1
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "socio", "carpeta",
                                "comprador.mate", "Proveedor", f"--carpeta={nueva}")
    assert codigo == 0 and "La clave NO cambió: sigue siendo la de control 735 884" in salida
    ficha = mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]
    assert ficha["clave"] == CLAVE and ficha["cifrado"] is True and ficha["estrenado"] is True
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones="")
    assert [s["mate_buzon"] for s in sobres(nueva / "de-a")] == [3, 3]
    mate.guardar_socios(str(proveedor / "proveedor.mate"), {"Cliente": {
        "clave": CLAVE, "lado": "B", "carpeta": str(nueva), "estrenado": False}})
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si", "si")
    assert estado_de(proveedor, "Ventas", "anotados") == ["P-1", "P-2"]
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "socio", "quitar",
                                "comprador.mate", "Proveedor", respuestas=["si"])
    assert codigo == 0 and not (comprador / "comprador.socios.json").exists()
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-3"))
    assert "falta cargar la clave del socio Proveedor" in err
    assert len(sobres(nueva / "de-b")) == 2  # (lo que mandó el proveedor no se tocó)
    assert b"P-3" not in todo_lo_escrito(nueva)


def test_renovar_una_clave_cifrada_con_sobres_cifrados_en_viaje(biblioteca, tmp_path, capsys,
                                                                monkeypatch):
    """Lo mío que quedó viajando cifrado con la clave anterior se saca y se avisa fuerte;
    lo del socio con la clave vieja no se entrega, no se borra y no se contesta."""
    comprador, proveedor, compartida = par(tmp_path)
    pen = tmp_path / "pen"
    pen.mkdir()
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    correr(capsys, monkeypatch, proveedor, "si")
    correr(capsys, monkeypatch, comprador, "si", renglones=pedir("P-2"))
    correr(capsys, monkeypatch, proveedor, "si")  # (la Cotizacion de P-2 queda viajando)
    con_renglones(comprador, pedir("P-3"))
    correr(capsys, monkeypatch, comprador, "despues")  # (P-3 queda viajando)
    assert len(sobres(compartida / "de-a")) == 1
    codigo, salida, err = orden(
        capsys, monkeypatch, comprador, "socio", "renovar", "comprador.mate", "Proveedor",
        f"--invitacion={pen}", respuestas=["si"])
    assert codigo == 0, err
    assert "por una nueva CIFRADA" in salida and "1 mensaje tuyo que tu socio todavía no trajo" in salida
    nueva = mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]
    assert nueva["cifrado"] is True and nueva["clave"] != CLAVE
    assert nueva["antes"] == [{"huella": mate.huella_de_clave(CLAVE), "lado": "A"}]
    # El proveedor todavía no aceptó y manda algo más con la clave vieja.
    dejar(compartida, del_otro(9, cotizacion("P-9"), "B", "proveedor"))
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones="")
    assert "que le habías mandado a Proveedor seguía en la carpeta compartida" in err
    assert "con otra clave que la que tenés cargada" in err
    assert "necesita Mate 0.9 o más nuevo y la biblioteca de cifrado" in err
    assert sobres(compartida / "de-a") == [] and len(sobres(compartida / "de-b")) == 1
    codigo, salida, err = orden(
        capsys, monkeypatch, proveedor, "socio", "aceptar", "proveedor.mate", "Cliente",
        f"--invitacion={pen}", respuestas=["si"])
    assert codigo == 0 and "(clave CIFRADA)" in salida
    correr(capsys, monkeypatch, comprador, renglones=pedir("P-4"))
    codigo, salida, err = correr(capsys, monkeypatch, proveedor, "si")
    assert ", cifrado) te manda Pedido" in salida
    assert estado_de(proveedor, "Ventas", "anotados")[-1] == "P-4"


def test_onedrive_y_la_clave_de_ensayo_avisan_igual_con_clave_cifrada(biblioteca, tmp_path,
                                                                     capsys, monkeypatch):
    (tmp_path / "nube").mkdir()
    comprador = negocio(tmp_path / "nube", "comprador", COMPRADOR, "Proveedor", "A",
                        ensayo=True)
    monkeypatch.setenv("OneDrive", str(tmp_path / "nube"))
    codigo, salida, err = correr(capsys, monkeypatch, comprador, renglones=pedir("P-1"))
    assert "está adentro de OneDrive" in err and "la clave con Proveedor es de ENSAYO" in err
    assert "SIN cifrar" not in err
    (sobre,) = sobres(tmp_path / "nube" / "compartida" / "de-a")
    assert sobre["mate_buzon"] == 3
    assert "(control 735 884, CIFRADO, clave de ENSAYO)" in _buzon(capsys, monkeypatch, comprador)


def test_el_manual_cuenta_los_limites_y_las_ordenes_que_agrego_la_revision():
    leeme = (RAIZ / "README.md").read_text(encoding="utf-8")
    seccion = leeme.split("### Agentes que se hablan en su propio idioma, cifrado")[1]
    seccion = seccion.split("\n### ")[0]
    limites = seccion.split("#### Lo que el cifrado no hace")[1]
    for frase in ["**Con un socio sin cifrar, la huella del trato y el papel van a la vista.**",
                  "**Los rechazados cifrados no se leen con el Bloc de notas.**",
                  "**La IA de tu agente recibe el texto descifrado.**",
                  "**Si restaurás una copia vieja de la carpeta entera del programa**",
                  "`socio cifrar` antes de correr"]:
        assert frase in limites, frase
    for frase in ["`socio cerrar comprador.mate Proveedor A-17`", "**cerrada a mano**",
                  "250 conversaciones abiertas", "no es una invitación de Mate entera",
                  "en los dos lados"]:
        assert frase in seccion, frase
    assert "socio cerrar" in mate.texto_de_ayuda()
    mejoras = (RAIZ / "MEJORAS.md").read_text(encoding="utf-8")
    assert "socio cerrar" in mejoras.split("\n**130. ")[1].split("\n\n**")[0]
