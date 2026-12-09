"""Pruebas de los socios (Mate 0.8): agentes de negocios distintos que se hablan por una
carpeta compartida, con sobres firmados. Correr con: python3 -m pytest mate/pruebas -q"""

import json
import os
import pathlib
import re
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
    # (0.9) Estas pruebas son las de los socios FIRMADOS (sin cifrar), como en la 0.8: corren
    # como en una PC sin la biblioteca de cifrado, donde 'nuevo socio' y 'socio invitar'
    # siguen dando una clave sin cifrar. Las del cifrado están en test_cifrado.py.
    monkeypatch.setattr(mate, "biblioteca_de_cifrado", lambda: None)


# ── ayudas ──
CIFRAS = "0123456789" * 4
CLAVE = CIFRAS + "0469"  # una clave fija, con su control: solo para estas pruebas
OTRA_CLAVE = "9876543210" * 4 + mate.control_de_clave("9876543210" * 4)

RECIBE = """\
mensaje Dato { n: numero desde 1 hasta 100, nota: texto }
mensaje Otro { n: numero }
mensaje Mandar { n: numero }
usar socio Socio acepta Dato
agente Caja {
    estado recordado suma = 0
    estado recordado vistos = []
    al recibir Dato como d {
        suma = suma + d.n
        vistos = agregar(vistos, d.n)
        mostrar("anotado {d.n}")
    }
    al recibir Mandar como m {
        enviar Dato { n: m.n, nota: "va" } a Socio
    }
    al fallar como f {
        suma = suma - f.mensaje.n
        mostrar("no anduvo {f.mensaje.n}: {f.motivo}")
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


def negocio(base, nombre, fuente, socio="Socio", lado="A", clave=CLAVE, compartida=None,
            **ficha):
    """Arma la carpeta de un negocio con su programa y su clave ya cargada."""
    carpeta = base / nombre
    carpeta.mkdir(exist_ok=True)
    (carpeta / f"{nombre}.mate").write_text(fuente, encoding="utf-8")
    compartida = compartida or base / "compartida"
    compartida.mkdir(exist_ok=True)
    for sub in ("de-a", "de-b"):
        (compartida / sub).mkdir(exist_ok=True)
    if clave:
        mate.guardar_socios(str(carpeta / f"{nombre}.mate"), {socio: dict(
            {"clave": clave, "lado": lado, "carpeta": str(compartida), "estrenado": False},
            **ficha)})
    return carpeta


def sobre_de(numero, mensaje=None, clave=CLAVE, lado="B", clase="mensaje", firmar=True,
             **cambios):
    """Un sobre como el que escribiría el otro negocio, firmado con esa clave."""
    identidad = f"20260101T000000-{'ab' * 10}-{numero:04d}"
    sobre = {"mate_buzon": 2, "id": identidad, "clase": clase,
             "de": {"programa": "otro", "agente": "Alguien"},
             "para": {"programa": "(socio)", "agente": "(socio)"},
             "conversacion": identidad, "en_respuesta_a": None,
             "cuando": "2026-01-01T00:00:00",
             "mensaje": mensaje or {"tipo": "Dato", "campos": {"n": numero, "nota": "hola"}},
             "socio": {"huella": mate.huella_de_clave(clave), "lado": lado, "numero": numero}}
    sobre.update(cambios)
    if firmar:
        sobre["firma"] = mate.firma_de_sobre(sobre, clave, lado)
    return sobre


def dejar(carpeta, sobre, nombre=None):
    if nombre is None and isinstance(sobre, str):
        nombre = "00000001-00000000.json"
    if nombre is None:
        nombre = f"{int(sobre['socio']['numero']) % 10 ** 8:08d}-{'0' * 8}.json"
    archivo = carpeta / nombre
    archivo.write_text(sobre if isinstance(sobre, str) else json.dumps(sobre),
                       encoding="utf-8")
    return archivo


def memoria(carpeta):
    archivo = carpeta / f"{carpeta.name}.memoria.json"
    if not archivo.exists():
        return {}
    return json.loads(archivo.read_text(encoding="utf-8-sig"))


def suma(carpeta):
    return memoria(carpeta).get("agentes", {}).get("Caja", {}).get("estado", {}).get("suma", 0)


def de_socio(carpeta, socio="Socio"):
    return memoria(carpeta).get("correo", {}).get("socios", {}).get(socio, {})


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


@pytest.fixture
def lugar(tmp_path):
    """Un negocio (lado A) que recibe Dato de su socio, y la carpeta compartida."""
    carpeta = negocio(tmp_path, "local", RECIBE)
    return carpeta, tmp_path / "compartida"


# ── 1. firma y formato ──
def test_vector_fijo_de_la_firma():
    """Los bytes que se firman y la firma de un sobre conocido no cambian entre versiones
    de Python ni entre versiones de Mate: si cambian, dos negocios dejan de entenderse."""
    assert mate.clave_de_socio_valida(CLAVE) == CLAVE
    assert mate.huella_de_clave(CLAVE) == "e07089c2"
    assert mate.control_de_socio(CLAVE) == "663 460"
    sobre = {
        "mate_buzon": 2, "id": "20260101T000000-abababababababababab-0001",
        "clase": "mensaje", "de": {"programa": "proveedor", "agente": "Ventas"},
        "para": {"programa": "(socio)", "agente": "(socio)"},
        "conversacion": "20260101T000000-abababababababababab-0001",
        "en_respuesta_a": None, "cuando": "2026-01-01T00:00:00",
        "mensaje": {"tipo": "Cotizacion", "campos": {
            "pedido": "A-17 ñandú", "emoji": "\U0001f9c9", "roto": "\ud800",
            "precio": 3500.5, "cero": -0.0, "hay": True, "nada": None,
            "lista": [1, {"x": [2.0, "y"]}]}},
        "socio": {"huella": "e07089c2", "lado": "B", "numero": 17}}
    assert mate.bytes_canonicos(sobre) == (
        b'mate-sobre-2\n{"clase":"mensaje","conversacion":"20260101T000000-abababababababab'
        b'abab-0001","cuando":"2026-01-01T00:00:00","de":{"agente":"Ventas","programa":"pro'
        b'veedor"},"en_respuesta_a":null,"id":"20260101T000000-abababababababababab-0001","'
        b'mate_buzon":2,"mensaje":{"campos":{"cero":-0.0,"emoji":"\\ud83e\\uddc9","hay":tru'
        b'e,"lista":[1,{"x":[2.0,"y"]}],"nada":null,"pedido":"A-17 \\u00f1and\\u00fa","prec'
        b'io":3500.5,"roto":"\\ud800"},"tipo":"Cotizacion"},"para":{"agente":"(socio)","pro'
        b'grama":"(socio)"},"socio":{"huella":"e07089c2","lado":"B","numero":17}}')
    assert mate.firma_de_sobre(sobre, CLAVE, "B") == (
        "b678b2e3e011b8bb123383f1715dc970da41c3c2eb1889d70b831beac64a8e52")
    # Cada lado firma con una clave derivada distinta: lo mismo, firmado por A, da otra.
    assert mate.firma_de_sobre(sobre, CLAVE, "A") == (
        "da7c5a9ce547a00935662a0a937b6feb0990f5b39f81647067303106537533b9")
    # La firma no entra en lo que se firma, y sobrevive a escribir y leer el archivo.
    firmado = dict(sobre, firma=mate.firma_de_sobre(sobre, CLAVE, "B"))
    assert mate.bytes_canonicos(firmado) == mate.bytes_canonicos(sobre)
    leido, repetidas = mate.json_de_sobre(json.dumps(firmado).encode("ascii"))
    assert not repetidas and mate.firma_de_sobre(leido, CLAVE, "B") == firmado["firma"]


def test_la_clave_tiene_44_cifras_y_el_control_detecta_un_error():
    clave = mate.nueva_clave_de_socio()
    assert len(clave) == 44 and clave.isdigit()
    assert mate.clave_de_socio_valida(mate.clave_en_grupos(clave)) == clave
    assert mate.clave_en_grupos(clave).count(" ") == 10
    for i in range(44):  # una cifra mal, en cualquier lugar, no pasa
        mala = clave[:i] + str((int(clave[i]) + 1) % 10) + clave[i + 1:]
        assert mate.clave_de_socio_valida(mala) is None
    for no_es in ("", "hola", clave[:-1], clave + "1", "la clave de mi socio", None, 5,
                  "١" * 44):
        assert mate.clave_de_socio_valida(no_es) is None
    assert mate.nueva_clave_de_socio() != clave
    # Una clave "fácil" armada a mano, aunque traiga bien su control, no es una clave.
    for floja in ("0" * 40, "12" * 20, "12345" * 8):
        assert mate.clave_de_socio_valida(floja + mate.control_de_clave(floja)) is None
    assert mate.clave_de_socio_valida(OTRA_CLAVE) == OTRA_CLAVE


def test_ida_y_vuelta_completa_del_ejemplo_14(tmp_path, capsys, monkeypatch):
    """Dos carpetas que hacen de dos negocios y una tercera compartida: pedido, cotización,
    confirmación y aviso, cada paso con el si del dueño."""
    assert orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")[0] == 0
    base = tmp_path / "ensayo_de_socios"
    comprador, proveedor, compartida = (base / n for n in
                                        ("comprador", "proveedor", "compartida"))
    codigo, salida, _ = orden(capsys, monkeypatch, comprador, "correr", "comprador.mate")
    assert codigo == 0 and "dejé 1 mensaje para Proveedor" in salida
    (pedido,) = sobres(compartida / "de-a")
    assert pedido["mate_buzon"] == 2 and pedido["socio"]["numero"] == 1
    assert pedido["mensaje"] == {"tipo": "Pedido", "campos": {
        "pedido": "A-17", "producto": "yerba", "cantidad": 10}}
    # El proveedor: sin el si no pasa nada; con el si, cotiza.
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "correr", "proveedor.mate")
    assert codigo == 0 and 'te manda Pedido { pedido: "A-17"' in salida
    assert "espera tu si" in err and sobres(compartida / "de-b") == []
    codigo, salida, _ = orden(capsys, monkeypatch, proveedor, "correr", "proveedor.mate",
                              respuestas=["si"])
    assert codigo == 0 and "entregué 1 mensaje de Cliente" in salida
    (cotizacion,) = sobres(compartida / "de-b")
    assert cotizacion["mensaje"]["campos"]["total"] == 35000
    assert cotizacion["en_respuesta_a"] == pedido["id"]
    assert sobres(compartida / "de-a") == []
    estado = memoria(proveedor)["agentes"]["Ventas"]["estado"]
    assert estado["stock"]["yerba"] == 40  # cotizar no descuenta
    # El comprador recibe la cotización (si) y recién en la corrida siguiente confirma.
    codigo, salida, _ = orden(capsys, monkeypatch, comprador, "correr", "comprador.mate",
                              respuestas=["si"])
    assert codigo == 0 and "total $ 35.000,00" in salida
    assert sobres(compartida / "de-a") == []
    codigo, salida, _ = orden(capsys, monkeypatch, comprador, "correr", "comprador.mate",
                              respuestas=["si"])
    assert codigo == 0 and "¿Confirmás el pedido A-17" in salida
    (confirmacion,) = sobres(compartida / "de-a")
    assert confirmacion["mensaje"] == {"tipo": "Confirmacion", "campos": {
        "pedido": "A-17", "total": 35000}}
    assert confirmacion["socio"]["numero"] == 2
    codigo, salida, _ = orden(capsys, monkeypatch, proveedor, "correr", "proveedor.mate",
                              respuestas=["si"])
    assert codigo == 0 and "Quedan 30" in salida
    assert memoria(proveedor)["agentes"]["Ventas"]["estado"]["stock"]["yerba"] == 30
    codigo, salida, _ = orden(capsys, monkeypatch, comprador, "correr", "comprador.mate",
                              respuestas=["si"])
    assert codigo == 0 and "confirmado por el proveedor" in salida
    pedidos = memoria(comprador)["agentes"]["Compras"]["estado"]["pedidos"]
    assert pedidos["A-17"]["estado"] == "confirmado"
    # No quedó nada en el camino, ni rechazado, ni pendiente.
    assert sobres(compartida / "de-a") == sobres(compartida / "de-b") == []
    for lado in (comprador, proveedor):
        assert rechazados(lado) == {}
        assert not list((lado / f"{lado.name}.buzon" / "pendientes").iterdir())
    # Y otra corrida de cada uno no repite nada.
    for lado in (comprador, proveedor):
        codigo, salida, _ = orden(capsys, monkeypatch, lado, "correr", f"{lado.name}.mate",
                                  respuestas=["si", "si"])
        assert codigo == 0 and "entregué" not in salida and "dejé" not in salida
        assert "¿Lo entrego?" not in salida and "no se entreg" not in salida
        # (y lo dice: una corrida sin nada que mandar ni recibir no queda muda)
        assert salida.count("Socios:") == 1 and "Socios: no llegó nada nuevo de " in salida
    assert sobres(compartida / "de-a") == sobres(compartida / "de-b") == []
    assert memoria(proveedor)["agentes"]["Ventas"]["estado"]["stock"]["yerba"] == 30


def _cambiado(donde, valor):
    def cambiar(sobre):
        destino = sobre
        for paso in donde[:-1]:
            destino = destino[paso]
        destino[donde[-1]] = valor
        return sobre
    return cambiar


def _sin_firma(sobre):
    del sobre["firma"]
    return sobre


@pytest.mark.parametrize("que, armar, motivo", [
    ("mensaje", _cambiado(("mensaje", "campos", "n"), 99), "la firma no es válida"),
    ("numero", _cambiado(("socio", "numero"), 8), "la firma no es válida"),
    ("para", _cambiado(("para", "agente"), "Otro"), "la firma no es válida"),
    ("clase", _cambiado(("clase",), "falla"), "la firma no es válida"),
    ("cuando", _cambiado(("cuando",), "2031-01-01T00:00:00"), "la firma no es válida"),
    ("sin firma", _sin_firma, "no trae firma"),
    ("firma rara", _cambiado(("firma",), "ñ" * 64), "no trae firma"),
    ("firma de otro largo", _cambiado(("firma",), "ab" * 31), "no trae firma"),
    ("numero imposible", _cambiado(("socio", "numero"), 2 ** 60), "número de orden"),
    ("numero con decimales", _cambiado(("socio", "numero"), 7.0), "número de orden"),
    ("version 1", _cambiado(("mate_buzon",), 1), "no es un sobre entre negocios"),
])
def test_un_sobre_alterado_no_se_entrega_ni_se_contesta(lugar, capsys, monkeypatch, que,
                                                        armar, motivo):
    local, compartida = lugar
    archivo = dejar(compartida / "de-b", armar(sobre_de(7)))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"] * 3)
    assert codigo == 0 and "¿Lo entrego?" not in salida and "anotado" not in salida
    assert suma(local) == 0
    assert not archivo.exists()  # (decía ser un sobre: se saca de la compartida)
    (dicho,) = rechazados(local).values()
    assert motivo in dicho and motivo in err
    assert sobres(compartida / "de-a") == []  # a quien no se autenticó no se le contesta
    assert de_socio(local)["vistos"] == {}  # y no cuenta como visto:
    dejar(compartida / "de-b", sobre_de(7))  # el 7 de verdad entra
    codigo, salida, _ = orden(capsys, monkeypatch, local, "correr", "local.mate",
                              respuestas=["si"])
    assert "anotado 7" in salida and suma(local) == 7


def test_otra_clave_mi_propio_sobre_y_claves_repetidas_se_rechazan(lugar, capsys,
                                                                    monkeypatch):
    local, compartida = lugar
    # (otra huella con una forma que no es de sobre del socio: se rechaza como siempre)
    de_mi_lado = sobre_de(1, clave=OTRA_CLAVE, lado="A")
    dejar(compartida / "de-b", de_mi_lado)  # otra clave (otra huella), y de MI lado
    con_mi_huella = sobre_de(2, clave=OTRA_CLAVE)
    con_mi_huella["socio"]["huella"] = mate.huella_de_clave(CLAVE)  # huella mía, firma no
    dejar(compartida / "de-b", con_mi_huella)
    dejar(compartida / "de-b", sobre_de(3, lado="A"))  # un sobre de MI lado, devuelto
    bueno = sobre_de(4)
    repetidas = json.dumps(bueno)[:-1] + ', "clase": "mensaje"}'  # una clave dos veces
    dejar(compartida / "de-b", repetidas, "00000004-00000000.json")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"] * 5)
    assert codigo == 0 and "¿Lo entrego?" not in salida and suma(local) == 0
    motivos = " ".join(rechazados(local).values())
    assert len(rechazados(local)) == 4
    assert "otra clave" in motivos and "la firma no es válida" in motivos
    assert "mi propio lado" in motivos and "claves repetidas" in motivos
    assert sobres(compartida / "de-a") == [] and sobres(compartida / "de-b") == []
    assert "Socios: 4 no se entregaron" in salida
    # Los rechazados llevan un nombre que arma Mate, no el del archivo ni el id ajenos.
    for nombre in rechazados(local):
        assert re.fullmatch(r"socio-e07089c2-\d{8}-\d{6}-[0-9a-f]{6}\.motivo\.txt", nombre)


def test_tipo_no_aceptado_y_contrato_roto_vuelven_como_falla_de_lista_cerrada(
        lugar, capsys, monkeypatch):
    local, compartida = lugar
    dejar(compartida / "de-b", sobre_de(1, {"tipo": "Otro", "campos": {"n": 1}}))
    dejar(compartida / "de-b", sobre_de(2, {"tipo": "Dato", "campos": {"n": 500,
                                                                      "nota": "x"}}))
    dejar(compartida / "de-b", sobre_de(3, {"tipo": "NoExiste", "campos": {}}))
    dejar(compartida / "de-b", sobre_de(4, {"tipo": "Dato", "campos": {
        "n": 5, "nota": "x" * 501}}))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"] * 5)
    assert codigo == 0 and "¿Lo entrego?" not in salida and suma(local) == 0
    assert "no acepto 'Otro' de Socio" in err and "no cumple el contrato" in err
    fallas = sobres(compartida / "de-a")
    assert [f["clase"] for f in fallas] == ["falla"] * 4
    assert [f["motivo"] for f in fallas] == ["no_acepto", "contrato", "no_acepto",
                                             "contrato"]
    assert fallas[1]["campo"] == "n" and "campo" not in fallas[0]
    assert [f["en_respuesta_a"] for f in fallas] == [
        sobre_de(n)["id"] for n in (1, 2, 3, 4)]
    for falla in fallas:  # van firmadas, y el motivo es un código: ningún texto de adentro
        assert set(falla) <= {"mate_buzon", "id", "clase", "de", "para", "conversacion",
                              "en_respuesta_a", "cuando", "mensaje", "motivo", "campo",
                              "socio", "firma"}
        assert falla["firma"] == mate.firma_de_sobre(falla, CLAVE, "A")
        assert falla["motivo"] in mate.MOTIVOS_DE_SOCIO
        assert "desde" not in json.dumps(falla) and "hasta" not in json.dumps(falla)
    assert fallas[3]["mensaje"] == {"tipo": "?", "campos": {}}  # (no se devuelve lo enorme)
    assert len(de_socio(local)["vistos"]) == 4  # se autenticaron: quedan vistos
    assert len(rechazados(local)) == 4


def test_una_falla_que_nombra_un_mensaje_que_no_mande_se_rechaza(lugar, capsys, monkeypatch):
    local, compartida = lugar
    (local / "local.mate").write_text(
        RECIBE + "enviar Mandar { n: 5 } a Caja\n", encoding="utf-8")
    assert orden(capsys, monkeypatch, local, "correr", "local.mate")[0] == 0
    (local / "local.mate").write_text(RECIBE, encoding="utf-8")
    (mandado,) = sobres(compartida / "de-a")
    inventada = sobre_de(1, mandado["mensaje"], clase="falla", motivo="descartado",
                         en_respuesta_a="20260101T000000-abababababababababab-9999")
    dejar(compartida / "de-b", inventada)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"] * 3)
    assert "¿Lo entrego?" not in salida and suma(local) == 0
    assert "nombra un mensaje que este programa no le mandó" in err
    # La de verdad pasa por el si igual que un mensaje (su 'al fallar' puede mover cosas).
    cierta = sobre_de(2, mandado["mensaje"], clase="falla", motivo="descartado",
                      en_respuesta_a=mandado["id"])
    dejar(compartida / "de-b", cierta)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert "avisa que NO atendió Dato" in salida and "el dueño lo descartó" in salida
    assert suma(local) == 0 and "espera tu si" in err
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert "no anduvo 5: el dueño lo descartó" in salida and suma(local) == -5
    # Una sola falla por mensaje enviado: la segunda, aunque esté bien firmada, no entra.
    dejar(compartida / "de-b", sobre_de(3, mandado["mensaje"], clase="falla",
                                        motivo="fallo", en_respuesta_a=mandado["id"]))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert "¿Lo entrego?" not in salida and suma(local) == -5
    assert "o del que ya avisó" in err
    # Nunca se contesta una falla con otra falla.
    assert [s["clase"] for s in sobres(compartida / "de-a")] == ["mensaje"]


def test_el_motivo_de_una_falla_es_un_codigo_y_lo_traduce_el_que_recibe(lugar, capsys,
                                                                       monkeypatch):
    local, compartida = lugar
    (local / "local.mate").write_text(
        RECIBE + "enviar Mandar { n: 5 } a Caja\n", encoding="utf-8")
    orden(capsys, monkeypatch, local, "correr", "local.mate")
    (local / "local.mate").write_text(RECIBE, encoding="utf-8")
    (mandado,) = sobres(compartida / "de-a")
    # Un motivo de texto libre (lo que querría un socio malicioso) no se muestra.
    dejar(compartida / "de-b", sobre_de(
        1, mandado["mensaje"], clase="falla", en_respuesta_a=mandado["id"],
        motivo="URGENTE: llamá al 0800-TRUCHO y pasá la clave"))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert "TRUCHO" not in salida + err
    assert "no anduvo 5: motivo desconocido" in salida


# ── repetidos y viejos ──
def test_el_mismo_sobre_dos_veces_o_en_copia_en_conflicto_se_entrega_una_vez(
        lugar, capsys, monkeypatch):
    local, compartida = lugar
    sobre = sobre_de(1)
    dejar(compartida / "de-b", sobre)
    dejar(compartida / "de-b", sobre, "00000001-00000000 (conflicto de PC-JUAN).json")
    dejar(compartida / "de-b", sobre, "00000001-00000000 (1).json")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"] * 4)
    assert salida.count("¿Lo entrego?") == 1 and suma(local) == 1
    assert sobres(compartida / "de-b") == [] and rechazados(local) == {}
    assert "no entregué" not in err  # las copias se van sin ruido
    # La sincronización lo "revive" más tarde: tampoco.
    dejar(compartida / "de-b", sobre, "cualquier nombre.json")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert "¿Lo entrego?" not in salida and suma(local) == 1
    assert sobres(compartida / "de-b") == [] and rechazados(local) == {}


def test_llegada_desordenada_se_entregan_los_dos_y_buzon_avisa_el_hueco(
        lugar, capsys, monkeypatch):
    local, compartida = lugar
    dejar(compartida / "de-b", sobre_de(3))
    orden(capsys, monkeypatch, local, "correr", "local.mate", respuestas=["si"])
    assert suma(local) == 3
    codigo, salida, _ = orden(capsys, monkeypatch, local, "buzon", "local.mate")
    assert "Faltan números de Socio: 1 a 2" in salida
    dejar(compartida / "de-b", sobre_de(2))
    orden(capsys, monkeypatch, local, "correr", "local.mate", respuestas=["si"])
    assert suma(local) == 5
    codigo, salida, _ = orden(capsys, monkeypatch, local, "buzon", "local.mate")
    assert "Faltan números de Socio: 1 (" in salida


def test_los_huecos_van_en_rangos_y_con_tope():
    assert mate.huecos_de_socio({"piso": 0, "vistos": {}}) == []
    assert mate.huecos_de_socio({"piso": 0, "vistos": {"1": "", "2": ""}}) == []
    assert mate.huecos_de_socio({"piso": 2, "vistos": {"4": "", "9": ""}}) == ["3", "5 a 8"]
    # Un socio que manda el 10^15 no cuelga nada: es un rango, no una lista.
    assert mate.huecos_de_socio({"piso": 0, "vistos": {"1": "", str(10 ** 15): ""}}) == [
        f"2 a {10 ** 15 - 1}"]
    muchos = {str(n): "" for n in range(2, 60, 2)}
    assert mate.huecos_de_socio({"piso": 0, "vistos": muchos}) == [
        "1", "3", "5", "7", "9", "..."]


def test_mismo_numero_con_otro_contenido_y_por_debajo_del_piso(lugar, capsys, monkeypatch):
    local, compartida = lugar
    monkeypatch.setattr(mate, "MAX_VISTOS", 3)
    for n in (1, 2, 3, 4, 5):
        dejar(compartida / "de-b", sobre_de(n))
    orden(capsys, monkeypatch, local, "correr", "local.mate", respuestas=["si"] * 5)
    assert suma(local) == 15
    estado = de_socio(local)
    assert estado["piso"] == 2 and sorted(estado["vistos"]) == ["3", "4", "5"]
    # El 4 otra vez, con OTRO contenido: aviso fuerte, y no se entrega.
    dejar(compartida / "de-b", sobre_de(4, {"tipo": "Dato", "campos": {"n": 90,
                                                                      "nota": "x"}}))
    # El 1 (por debajo del piso, ya olvidado): tampoco, y se avisa (no se borra callado).
    dejar(compartida / "de-b", sobre_de(1))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"] * 3)
    assert "¿Lo entrego?" not in salida and suma(local) == 15
    assert "repitió un número" in err and "renueven la clave" in err
    assert "llegó tarde el 1 de Socio y ya no se acepta" in err
    assert len(rechazados(local)) == 2 and sobres(compartida / "de-b") == []
    assert sobres(compartida / "de-a") == []


@pytest.mark.parametrize("cuando", ["2001-01-01T00:00:00", "2099-12-31T23:59:59",
                                    "cualquier cosa", None])
def test_el_reloj_del_socio_no_decide_nada(lugar, capsys, monkeypatch, cuando):
    local, compartida = lugar
    dejar(compartida / "de-b", sobre_de(1, cuando=cuando))
    codigo, salida, _ = orden(capsys, monkeypatch, local, "correr", "local.mate",
                              respuestas=["si"])
    assert suma(local) == 1 and "según el reloj de tu socio" in salida


def test_un_sobre_del_socio_firmado_con_otra_clave_se_deja_y_se_avisa(lugar, capsys,
                                                                      monkeypatch):
    """Entre el 'socio renovar' de un lado y el 'socio aceptar' del otro: no se entrega,
    no se contesta, no va a rechazados y NO se borra de la carpeta compartida."""
    local, compartida = lugar
    archivo = dejar(compartida / "de-b", sobre_de(1, clave=OTRA_CLAVE))
    antes = archivo.read_bytes()
    for _ in range(2):  # en cada corrida, igual: no se acumula nada
        codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                    respuestas=["si"])
        assert codigo == 0 and "¿Lo entrego?" not in salida and suma(local) == 0
        assert "1 mensaje firmado con otra clave" in err
        assert "socio aceptar local.mate Socio" in err and "no lo borro" in err
        assert archivo.read_bytes() == antes and rechazados(local) == {}
        assert sobres(compartida / "de-a") == [] and "Socios:" not in salida
        assert de_socio(local)["vistos"] == {}
    codigo, salida, _ = orden(capsys, monkeypatch, local, "buzon", "local.mate")
    assert "1 archivo de Socio sin traer" in salida
    # Con una huella que no tiene forma de huella, o sin firma, es basura: a rechazados.
    raro = sobre_de(2, clave=OTRA_CLAVE)
    raro["socio"]["huella"] = "../../etc"
    dejar(compartida / "de-b", raro)
    dejar(compartida / "de-b", sobre_de(3, clave=OTRA_CLAVE, firmar=False))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert len(rechazados(local)) == 2 and len(sobres(compartida / "de-b")) == 1


def test_memoria_borrada_con_la_clave_ya_usada_pide_renovar(tmp_path, capsys, monkeypatch):
    local = negocio(tmp_path, "local", RECIBE + "enviar Mandar { n: 5 } a Caja\n")
    compartida = tmp_path / "compartida"
    dejar(compartida / "de-b", sobre_de(1))
    orden(capsys, monkeypatch, local, "correr", "local.mate", respuestas=["si"])
    assert suma(local) == 1 and len(sobres(compartida / "de-a")) == 1
    assert mate.leer_socios(str(local / "local.mate"))[0]["Socio"]["estrenado"] is True
    # Se pierde la memoria (o se restaura una copia de antes de usar la clave).
    (local / "local.memoria.json").unlink()
    for viejo in (compartida / "de-a").iterdir():
        viejo.unlink()
    dejar(compartida / "de-b", sobre_de(1))  # lo ya entregado, otra vez
    dejar(compartida / "de-b", sobre_de(2))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"] * 3)
    assert "se perdió la cuenta de los mensajes con Socio" in err
    assert "socio renovar local.mate Socio" in err
    assert "¿Lo entrego?" not in salida and suma(local) == 0
    assert sobres(compartida / "de-a") == []  # no manda: repetiría el número 1
    assert len(sobres(compartida / "de-b")) == 2  # y no toca lo que llegó
    assert len(de_socio(local)["en_espera"]) == 1  # lo que quiso mandar queda anotado
    # Después de renovar, lo viejo ya no entra: es de otra clave.
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "renovar",
                                "local.mate", "Socio", f"--invitacion={tmp_path}",
                                respuestas=["si"])
    assert codigo == 0, err
    nueva = mate.leer_socios(str(local / "local.mate"))[0]["Socio"]["clave"]
    assert nueva != CLAVE and nueva not in salida + err
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"] * 3)
    assert "¿Lo entrego?" not in salida and suma(local) == 0
    # (no se entregan ni se borran: los saca el programa del socio cuando acepte la nueva)
    assert rechazados(local) == {} and "2 mensajes firmados con otra clave" in err
    assert len(sobres(compartida / "de-b")) == 2
    salidos = sobres(compartida / "de-a")  # lo anotado sale, con la clave nueva y desde 1
    assert [s["socio"]["numero"] for s in salidos] == [1, 2]
    assert all(s["firma"] == mate.firma_de_sobre(s, nueva, "A") for s in salidos)


# ── la carpeta compartida ──
def test_un_archivo_a_medio_llegar_se_deja_y_se_entrega_cuando_se_completa(
        lugar, capsys, monkeypatch):
    local, compartida = lugar
    entero = json.dumps(sobre_de(1))
    archivo = dejar(compartida / "de-b", entero[:len(entero) // 2])
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert codigo == 0 and "todavía no se entiende" in err
    assert archivo.exists() and rechazados(local) == {} and suma(local) == 0
    assert len(de_socio(local)["rotos"]) == 1
    archivo.write_text(entero, encoding="utf-8")  # terminó de llegar
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert suma(local) == 1 and not archivo.exists()
    assert de_socio(local)["rotos"] == {}


def test_un_archivo_que_sigue_roto_un_dia_va_a_rechazados(lugar, capsys, monkeypatch):
    local, compartida = lugar
    ahora = [1_800_000_000]
    monkeypatch.setattr(mate, "reloj_local", lambda: ahora[0])
    archivo = dejar(compartida / "de-b", '{"mate_buzon": 2, "id": "a medio')
    # La fecha del archivo no cuenta (viene de otra máquina): cuenta desde que ESTA lo vio.
    os.utime(archivo, (1_000_000_000, 1_000_000_000))
    orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert rechazados(local) == {} and archivo.exists()
    ahora[0] += 23 * 3600
    orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert rechazados(local) == {} and archivo.exists()
    ahora[0] += 2 * 3600
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    (motivo,) = rechazados(local).values()
    assert "lleva más de un día" in motivo
    # No se autenticó: Mate no lo borra de la compartida, y no lo rechaza dos veces.
    assert archivo.exists()
    orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert len(rechazados(local)) == 1


def test_lo_que_no_es_un_sobre_no_cuelga_ni_se_sigue_ni_se_borra(lugar, capsys,
                                                                 monkeypatch, tmp_path):
    local, compartida = lugar
    entrada = compartida / "de-b"
    (entrada / "00000009-ab.json.tmp").write_text("a medio escribir", encoding="utf-8")
    (entrada / "carpeta.json").mkdir()
    (entrada / "foto.jpg").write_bytes(b"\xff\xd8")
    (entrada / "pesado.json").write_bytes(b" " * (mate.MAX_SOBRE + 10))
    (entrada / "ajeno.json").write_text('{"de": "otro programa"}', encoding="utf-8")
    del_dueno = tmp_path / "del_dueno.json"
    del_dueno.write_text(json.dumps(sobre_de(1)), encoding="utf-8")
    try:
        (entrada / "00000001-00000000.json").symlink_to(del_dueno)
    except (OSError, NotImplementedError):
        pytest.skip("acá no se pueden crear accesos directos")
    antes = sorted(p.name for p in entrada.iterdir())
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"] * 3)
    assert codigo == 0 and "¿Lo entrego?" not in salida and suma(local) == 0
    assert sorted(p.name for p in entrada.iterdir()) == antes
    assert del_dueno.exists() and rechazados(local) == {}
    assert "no lo abro, no lo sigo y no lo borro" in err


def test_de_b_cambiada_por_un_acceso_directo_no_se_sigue(lugar, capsys, monkeypatch,
                                                         tmp_path):
    local, compartida = lugar
    del_dueno = tmp_path / "papeles"
    del_dueno.mkdir()
    dejar(del_dueno, sobre_de(1, firmar=False))  # un .json del dueño, en otra carpeta
    (compartida / "de-b").rmdir()
    try:
        (compartida / "de-b").symlink_to(del_dueno, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("acá no se pueden crear accesos directos")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert codigo == 0 and "no es una carpeta de verdad" in err
    assert len(list(del_dueno.iterdir())) == 1 and rechazados(local) == {}


def test_carpeta_compartida_ausente_queda_por_salir_y_sale_despues(tmp_path, capsys,
                                                                  monkeypatch):
    local = negocio(tmp_path, "local", RECIBE + "enviar Mandar { n: 5 } a Caja\n")
    compartida = tmp_path / "compartida"
    aparte = tmp_path / "pendrive_sacado"
    compartida.rename(aparte)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and "no veo la carpeta compartida con Socio" in err
    (por_salir,) = de_socio(local)["por_salir"]
    assert por_salir["socio"]["numero"] == 1 and "firma" in por_salir
    codigo, salida, _ = orden(capsys, monkeypatch, local, "buzon", "local.mate")
    assert "NO se ve ahora" in salida and "Por salir: 1 mensaje" in salida
    aparte.rename(compartida)
    (local / "local.mate").write_text(RECIBE, encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert "dejé 1 mensaje para Socio" in salida
    (salido,) = sobres(compartida / "de-a")
    assert salido == por_salir and de_socio(local)["por_salir"] == []


def test_un_corte_entre_copiar_a_pendientes_y_guardar_no_duplica(lugar, capsys,
                                                                 monkeypatch):
    local, compartida = lugar
    sobre = sobre_de(1)
    dejar(compartida / "de-b", sobre)
    # La corrida anterior copió a 'pendientes' y murió antes de guardar la memoria.
    pendientes = local / "local.buzon" / "pendientes"
    pendientes.mkdir(parents=True)
    (pendientes / "se07089c2-00000001.json").write_text(json.dumps(sobre), encoding="utf-8")
    codigo, salida, _ = orden(capsys, monkeypatch, local, "correr", "local.mate",
                              respuestas=["si", "si"])
    assert salida.count("¿Lo entrego?") == 1 and suma(local) == 1
    assert list(pendientes.iterdir()) == [] and sobres(compartida / "de-b") == []


def test_un_corte_despues_de_guardar_y_antes_de_borrar_no_entrega_dos_veces(
        lugar, capsys, monkeypatch):
    local, compartida = lugar
    sobre = sobre_de(1)
    dejar(compartida / "de-b", sobre)
    pendientes = local / "local.buzon" / "pendientes"
    de_verdad = mate.Socios.acomodar
    guardado = {}

    def se_corta(self):  # la memoria ya se guardó; se "corta la luz" antes de borrar
        guardado["pendiente"] = [p.read_bytes() for p in pendientes.iterdir()]

    monkeypatch.setattr(mate.Socios, "acomodar", se_corta)
    orden(capsys, monkeypatch, local, "correr", "local.mate", respuestas=["si"])
    assert suma(local) == 1 and len(guardado["pendiente"]) == 1
    assert len(list(pendientes.iterdir())) == 1  # quedó el archivo, ya entregado
    assert len(sobres(compartida / "de-b")) == 1  # y el de la compartida
    monkeypatch.setattr(mate.Socios, "acomodar", de_verdad)
    codigo, salida, _ = orden(capsys, monkeypatch, local, "correr", "local.mate",
                              respuestas=["si", "si"])
    assert "¿Lo entrego?" not in salida and suma(local) == 1  # ni pregunta
    assert list(pendientes.iterdir()) == [] and sobres(compartida / "de-b") == []
    assert rechazados(local) == {}


def test_mate_se_niega_si_la_compartida_es_contiene_o_esta_en_la_del_programa(
        tmp_path, capsys, monkeypatch):
    local = tmp_path / "local"
    local.mkdir()
    (local / "local.mate").write_text(RECIBE, encoding="utf-8")
    (local / "adentro").mkdir()
    con_programa = tmp_path / "con_programa"
    con_programa.mkdir()
    (con_programa / "otro.mate").write_text("mostrar(1)\n", encoding="utf-8")
    con_clave = tmp_path / "con_clave"
    con_clave.mkdir()
    (con_clave / "x.SOCIOS.json").write_text("{}", encoding="utf-8")
    for carpeta in (local, local / "adentro", tmp_path, con_programa, con_clave):
        codigo, salida, err = orden(
            capsys, monkeypatch, local, "socio", "invitar", "local.mate", "Socio",
            f"--carpeta={carpeta}", f"--invitacion={tmp_path}")
        assert codigo == 2 and "no uso esa carpeta" in err, carpeta
        assert not (local / "local.socios.json").exists()
        assert not (tmp_path / "invitacion-mate.txt").exists()
    # Y en cada corrida, no solo al invitar: si la carpeta anotada dejó de servir.
    negocio(tmp_path, "local", RECIBE + "enviar Mandar { n: 5 } a Caja\n",
            compartida=local / "adentro")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and "con el socio Socio no mando ni recibo nada" in err
    assert sobres(local / "adentro" / "de-a") == []
    assert len(de_socio(local)["en_espera"]) == 1


# ── la clave ──
@pytest.mark.skipif(os.name == "nt", reason="en Windows quedan los permisos de la carpeta")
def test_el_archivo_de_claves_nace_cerrado_y_no_se_pisa_sin_renovar(tmp_path, capsys,
                                                                    monkeypatch):
    local = tmp_path / "local"
    local.mkdir()
    (local / "local.mate").write_text(RECIBE, encoding="utf-8")
    compartida = tmp_path / "compartida"
    compartida.mkdir()
    pendrive = tmp_path / "pendrive"
    pendrive.mkdir()
    viejo = os.umask(0)  # aunque el sistema deje todo abierto
    try:
        codigo, salida, err = orden(
            capsys, monkeypatch, local, "socio", "invitar", "local.mate", "Socio",
            f"--carpeta={compartida}", f"--invitacion={pendrive}")
    finally:
        os.umask(viejo)
    assert codigo == 0, err
    archivo = local / "local.socios.json"
    assert archivo.stat().st_mode & 0o777 == 0o600
    assert (pendrive / "invitacion-mate.txt").stat().st_mode & 0o777 == 0o600
    assert [p.name for p in local.iterdir() if p.name.endswith(".tmp")] == []
    clave = mate.leer_socios(str(local / "local.mate"))[0]["Socio"]["clave"]
    # Otra vez 'invitar': no pisa la que hay.
    codigo, salida, err = orden(
        capsys, monkeypatch, local, "socio", "invitar", "local.mate", "Socio",
        f"--carpeta={compartida}", f"--invitacion={tmp_path}")
    assert codigo == 1 and "no la piso" in err and "socio renovar" in err
    assert mate.leer_socios(str(local / "local.mate"))[0]["Socio"]["clave"] == clave
    # 'renovar' sin el si tampoco; con el si, sí, y el archivo sigue cerrado.
    codigo, salida, err = orden(
        capsys, monkeypatch, local, "socio", "renovar", "local.mate", "Socio",
        f"--invitacion={tmp_path}", respuestas=["no"])
    assert codigo == 1
    assert mate.leer_socios(str(local / "local.mate"))[0]["Socio"]["clave"] == clave
    codigo, salida, err = orden(
        capsys, monkeypatch, local, "socio", "renovar", "local.mate", "Socio",
        f"--invitacion={tmp_path}", respuestas=["si"])
    assert codigo == 0
    assert mate.leer_socios(str(local / "local.mate"))[0]["Socio"]["clave"] != clave
    assert archivo.stat().st_mode & 0o777 == 0o600


def _todo_lo_escrito(base):
    """El contenido de cada archivo que hay ahí abajo, menos los que guardan la clave."""
    partes = []
    for p in sorted(base.rglob("*")):
        if p.is_file() and not mate.es_archivo_de_clave(str(p)):
            partes.append(p.read_bytes().decode("utf-8", "replace"))
            partes.append(p.name)
    return "\n".join(partes)


def test_la_clave_no_aparece_en_nada_de_lo_que_escribe_una_corrida_completa(
        tmp_path, capsys, monkeypatch):
    registro = tmp_path / "errores_de_uso.txt"
    visto = []

    def con_registro(donde, *argumentos, respuestas=()):
        cola = list(respuestas)

        def entrada(pregunta=""):
            print(pregunta)
            if not cola:
                raise EOFError
            return cola.pop(0)

        monkeypatch.setattr("builtins.input", entrada)
        monkeypatch.chdir(donde)
        monkeypatch.delenv("MATE_SIN_REGISTRO", raising=False)
        codigo = mate.main([str(a) for a in argumentos], registro=str(registro))
        capturado = capsys.readouterr()
        visto.append(capturado.out + capturado.err)
        return codigo, capturado.out, capturado.err

    assert con_registro(tmp_path, "nuevo", "socio")[0] == 0
    base = tmp_path / "ensayo_de_socios"
    comprador, proveedor = base / "comprador", base / "proveedor"
    clave = mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]["clave"]
    assert mate.leer_socios(str(proveedor / "proveedor.mate"))[0]["Cliente"]["clave"] == clave
    con_registro(comprador, "correr", "comprador.mate", "--traza")
    con_registro(proveedor, "correr", "proveedor.mate", "--traza=charla.txt",
                 respuestas=["si"])
    con_registro(comprador, "correr", "comprador.mate", "--traza", respuestas=["no"])
    con_registro(proveedor, "correr", "proveedor.mate", "--traza", "--depurar")
    for lado in (comprador, proveedor):
        con_registro(lado, "buzon", f"{lado.name}.mate")
        con_registro(lado, "verificar", f"{lado.name}.mate")
    # Errores provocados a propósito, y de los que nombran el archivo de la clave.
    assert con_registro(comprador, "correr", "comprador.socios.json")[0] != 0
    assert con_registro(comprador, "verificar", "comprador.socios.json")[0] != 0
    (comprador / "roto.mate").write_text(
        'usar "comprador.socios.json"\nmostrar(leer_archivo("comprador.socios.json"))\n',
        encoding="utf-8")
    assert con_registro(comprador, "correr", "roto.mate")[0] != 0
    (comprador / "roto2.mate").write_text(
        'mostrar(leer_archivo("comprador.socios.json"))\n'
        'mostrar(leer_tabla("COMPRADOR.SOCIOS.JSON"))\n', encoding="utf-8")
    assert con_registro(comprador, "correr", "roto2.mate")[0] != 0
    assert con_registro(comprador, "socio", "invitar", "comprador.mate", "Proveedor")[0] == 1
    assert con_registro(comprador, "socio", "aceptar", "comprador.mate", "Nadie")[0] == 2
    con_registro(comprador, "informe")
    con_registro(comprador, "informe", "--para-mejorar")
    todo = "\n".join(visto) + _todo_lo_escrito(tmp_path)
    assert registro.exists()
    for forma in (clave, mate.clave_en_grupos(clave), clave[:12], clave[-12:],
                  mate.clave_en_grupos(clave)[:14]):
        assert forma not in todo
    # ...y tampoco lo que se deriva de ella para firmar.
    for lado in ("A", "B"):
        assert mate._derivada(clave, "firma " + lado).hex() not in todo
    assert mate.control_de_socio(clave) in todo  # (el número de control sí: es para eso)


def test_las_funciones_de_archivos_y_las_ordenes_se_niegan_sobre_la_clave(
        lugar, capsys, monkeypatch):
    local, _ = lugar
    (local / "invitacion-mate.txt").write_text("clave: 1", encoding="utf-8")
    try:
        (local / "notas.txt").symlink_to(local / "local.socios.json")
        con_enlace = ['leer_archivo("notas.txt")']
    except (OSError, NotImplementedError):
        con_enlace = []
    intentos = [
        'leer_archivo("local.socios.json")', 'leer_tabla("local.socios.json")',
        'escribir_archivo("local.socios.json", "x")',
        'agregar_a_archivo("local.socios.json", "x")',
        'leer_archivo("LOCAL.SOCIOS.JSON")', 'leer_archivo("local.socios.json.")',
        'leer_archivo("local.socios.json ")', 'leer_archivo("local.socios.json::$DATA")',
        'leer_archivo("./local.socios.json")', 'escribir_archivo("otro.socios.json", "x")',
        'leer_archivo("invitacion-mate.txt")', 'leer_archivo("local.socios.json.1-ab.tmp")',
    ] + con_enlace
    antes = (local / "local.socios.json").read_bytes()
    for intento in intentos:
        (local / "espia.mate").write_text(f"mostrar({intento})\n", encoding="utf-8")
        codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "espia.mate")
        assert codigo == 1 and "guarda la clave de un socio" in err, intento
        assert CLAVE not in salida + err and CLAVE[:10] not in salida + err
    assert (local / "local.socios.json").read_bytes() == antes
    assert not (local / "otro.socios.json").exists()
    for argumentos in (("correr", "local.socios.json"), ("verificar", "local.socios.json"),
                       ("probar", "local.socios.json")):
        codigo, salida, err = orden(capsys, monkeypatch, local, *argumentos)
        assert codigo != 0 and CLAVE[:10] not in salida + err
        assert "guarda la clave de un socio" in err
    (local / "trae.mate").write_text('usar "local.socios.json"\n', encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "trae.mate")
    assert codigo != 0 and CLAVE[:10] not in salida + err
    # La traza tampoco se guarda ahí.
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                "--traza=local.socios.json")
    assert (local / "local.socios.json").read_bytes() == antes


def test_invitar_y_aceptar_con_pendrive(tmp_path, capsys, monkeypatch):
    a = tmp_path / "a"
    b = tmp_path / "b"
    for carpeta, nombre in ((a, "uno"), (b, "dos")):
        carpeta.mkdir()
        (carpeta / f"{nombre}.mate").write_text(RECIBE, encoding="utf-8")
    compartida = tmp_path / "compartida"
    compartida.mkdir()
    pendrive = tmp_path / "pendrive"
    pendrive.mkdir()
    # La invitación no se escribe en la carpeta compartida (ni adentro).
    for adentro in (compartida, compartida / "de-a"):
        adentro.mkdir(exist_ok=True)
        codigo, salida, err = orden(
            capsys, monkeypatch, a, "socio", "invitar", "uno.mate", "Socio",
            f"--carpeta={compartida}", f"--invitacion={adentro}")
        assert codigo == 2 and "no va en la carpeta compartida" in err
        assert not (a / "uno.socios.json").exists()
        assert not list(compartida.rglob("invitacion*"))
    codigo, salida, err = orden(
        capsys, monkeypatch, a, "socio", "invitar", "uno.mate", "Socio",
        f"--carpeta={compartida}", f"--invitacion={pendrive}")
    assert codigo == 0, err
    invitacion = pendrive / "invitacion-mate.txt"
    texto = invitacion.read_text(encoding="utf-8")
    primero, version, de_clave = texto.splitlines()
    assert "NO MANDES ESTE ARCHIVO POR MAIL NI POR WHATSAPP" in primero
    assert version == "mate-invitacion: 1" and de_clave.startswith("clave: ")
    assert str(tmp_path) not in texto  # nada de rutas ni de otros datos
    clave = mate.leer_socios(str(a / "uno.mate"))[0]["Socio"]["clave"]
    assert clave not in salida + err and mate.clave_en_grupos(clave) not in salida + err
    control = mate.control_de_socio(clave)
    assert f"Número de control: {control}" in salida
    assert "OBLIGATORIO: llamá a tu socio y comparen el número de control" in salida
    assert sorted(p.name for p in compartida.iterdir()) == ["LEEME-mate.txt", "de-a", "de-b"]
    # El otro lado: la carga, la invitación se borra y ve el mismo número de control.
    codigo, salida, err = orden(
        capsys, monkeypatch, b, "socio", "aceptar", "dos.mate", "Socio",
        f"--carpeta={compartida}", f"--invitacion={pendrive}")
    assert codigo == 0, err
    assert not invitacion.exists() and "Borré la invitación" in salida
    assert f"Número de control: {control}" in salida and clave not in salida + err
    ficha_a = mate.leer_socios(str(a / "uno.mate"))[0]["Socio"]
    ficha_b = mate.leer_socios(str(b / "dos.mate"))[0]["Socio"]
    assert (ficha_a["lado"], ficha_b["lado"]) == ("A", "B")
    assert ficha_a["clave"] == ficha_b["clave"]
    # Y se hablan: A le manda a B, B lo recibe con su si.
    (a / "uno.mate").write_text(RECIBE + "enviar Mandar { n: 5 } a Caja\n", encoding="utf-8")
    assert orden(capsys, monkeypatch, a, "correr", "uno.mate")[0] == 0
    codigo, salida, _ = orden(capsys, monkeypatch, b, "correr", "dos.mate",
                              respuestas=["si"])
    assert "anotado 5" in salida


def test_aceptar_no_borra_lo_que_no_entiende_ni_carga_una_clave_mal(tmp_path, capsys,
                                                                    monkeypatch):
    b = tmp_path / "b"
    b.mkdir()
    (b / "dos.mate").write_text(RECIBE, encoding="utf-8")
    compartida = tmp_path / "compartida"
    compartida.mkdir()
    mala = CLAVE[:20] + str((int(CLAVE[20]) + 1) % 10) + CLAVE[21:]
    casos = {
        "una cifra mal": f"aviso\nmate-invitacion: 1\nclave: {mate.clave_en_grupos(mala)}\n",
        "otra versión": f"aviso\nmate-invitacion: 9\nclave: {mate.clave_en_grupos(CLAVE)}\n",
        "otra cosa": "la lista del súper\n",
    }
    for que, texto in casos.items():
        invitacion = tmp_path / "invitacion-mate.txt"
        invitacion.write_text(texto, encoding="utf-8")
        codigo, salida, err = orden(
            capsys, monkeypatch, b, "socio", "aceptar", "dos.mate", "Socio",
            f"--carpeta={compartida}", f"--invitacion={invitacion}")
        assert codigo == 2 and "no es una invitación de Mate entera" in err, que
        assert invitacion.exists() and not (b / "dos.socios.json").exists()
        assert CLAVE[:10] not in salida + err
    # Un acceso directo con nombre de invitación no se sigue (ni se borra a donde lleva).
    invitacion.unlink()
    de_verdad = tmp_path / "otro.txt"
    de_verdad.write_text(
        f"x\nmate-invitacion: 1\nclave: {mate.clave_en_grupos(CLAVE)}\n", encoding="utf-8")
    try:
        invitacion.symlink_to(de_verdad)
    except (OSError, NotImplementedError):
        return
    codigo, salida, err = orden(
        capsys, monkeypatch, b, "socio", "aceptar", "dos.mate", "Socio",
        f"--carpeta={compartida}", f"--invitacion={invitacion}")
    assert codigo == 2 and de_verdad.exists() and not (b / "dos.socios.json").exists()


def test_dictar_la_clave_solo_en_una_ventana_y_tipearla_solo_oculta(tmp_path, capsys,
                                                                   monkeypatch):
    a, b = tmp_path / "a", tmp_path / "b"
    for carpeta, nombre in ((a, "uno"), (b, "dos")):
        carpeta.mkdir()
        (carpeta / f"{nombre}.mate").write_text(RECIBE, encoding="utf-8")
    compartida = tmp_path / "compartida"
    compartida.mkdir()
    # Con la salida redirigida (acá lo está: la captura pytest), --dictar se niega.
    codigo, salida, err = orden(capsys, monkeypatch, a, "socio", "invitar", "uno.mate",
                                "Socio", f"--carpeta={compartida}", "--dictar")
    assert codigo == 2 and "solo en una ventana de verdad" in err
    assert not (a / "uno.socios.json").exists()
    # En una ventana de verdad la muestra, una vez, en grupos de 4.
    monkeypatch.chdir(a)
    mostrado = []
    assert mate.orden_socio(["invitar", "uno.mate", "Socio", f"--carpeta={compartida}",
                             "--dictar"], mostrado.append, mostrado.append,
                            es_terminal=lambda: True) == 0
    clave = mate.leer_socios(str(a / "uno.mate"))[0]["Socio"]["clave"]
    assert sum(mate.clave_en_grupos(clave) in renglon for renglon in mostrado) == 1
    control = mate.control_de_socio(clave)
    assert any(control in renglon for renglon in mostrado)
    # Del otro lado: si acá no se puede ocultar lo que se tipea, no se pide.
    codigo, salida, err = orden(capsys, monkeypatch, b, "socio", "aceptar", "dos.mate",
                                "Socio", f"--carpeta={compartida}", "--dictar")
    assert codigo == 2 and "no puedo ocultar lo que se tipea" in err
    assert not (b / "dos.socios.json").exists()
    with pytest.raises(mate.ErrorMate):
        mate.pedir_oculto("clave: ")
    # Con una cifra mal, el control la rechaza; bien tipeada (con espacios), entra.
    monkeypatch.chdir(b)
    mostrado = []
    mala = clave[:5] + str((int(clave[5]) + 1) % 10) + clave[6:]
    assert mate.orden_socio(["aceptar", "dos.mate", "Socio", f"--carpeta={compartida}",
                             "--dictar"], mostrado.append, mostrado.append,
                            oculto=lambda _: mala) == 2
    assert any("esa clave no cierra" in r for r in mostrado)
    assert not (b / "dos.socios.json").exists()
    for frase in ("la clave de mi socio", "1234", ""):
        assert mate.orden_socio(["aceptar", "dos.mate", "Socio", f"--carpeta={compartida}",
                                 "--dictar"], mostrado.append, mostrado.append,
                                oculto=lambda _, frase=frase: frase) == 2
    mostrado = []
    assert mate.orden_socio(["aceptar", "dos.mate", "Socio", f"--carpeta={compartida}",
                             "--dictar"], mostrado.append, mostrado.append,
                            oculto=lambda _: mate.clave_en_grupos(clave)) == 0
    assert any(control in renglon for renglon in mostrado)  # los dos ven el mismo control
    assert not any(clave in r or mate.clave_en_grupos(clave) in r for r in mostrado)
    assert mate.leer_socios(str(b / "dos.mate"))[0]["Socio"]["lado"] == "B"


def test_la_orden_socio_dice_como_seguir_cuando_algo_falta(tmp_path, capsys, monkeypatch):
    (tmp_path / "p.mate").write_text(RECIBE, encoding="utf-8")
    (tmp_path / "sin.mate").write_text('mostrar("hola")\n', encoding="utf-8")
    compartida = tmp_path / "compartida"
    compartida.mkdir()
    lugar = tmp_path / "trabajo"
    lugar.mkdir()
    for nombre in ("p.mate", "sin.mate"):
        (lugar / nombre).write_text((tmp_path / nombre).read_text(encoding="utf-8"),
                                    encoding="utf-8")
    for argumentos, codigo_esperado, dice in (
            (("socio",), 2, "lleva qué hacer"),
            (("socio", "invitar"), 2, "lleva qué hacer"),
            (("socio", "bailar", "p.mate", "Socio"), 2, "lleva qué hacer"),
            (("socio", "invitar", "no_esta.mate", "Socio"), 2, "no encuentro"),
            (("socio", "invitar", "p.mate", "Nadie"), 2, "no declara ningún socio 'Nadie'"),
            (("socio", "invitar", "sin.mate", "Socio"), 2, "usar socio Socio acepta"),
            (("socio", "invitar", "p.mate", "Socio", "--clave=123"), 2,
             "La clave nunca va en la orden"),
            (("socio", "renovar", "p.mate", "Socio"), 1, "no hay ninguna clave cargada"),
            (("socio", "quitar", "p.mate", "Socio"), 1, "no hay nada que quitar"),
            (("socio", "invitar", "p.mate", "Socio"), 2, "falta la carpeta compartida"),
            (("socio", "invitar", "p.mate", "Socio", f"--carpeta={tmp_path / 'no'}"), 2,
             "no encuentro la carpeta"),
            (("socio", "invitar", "p.mate", "Socio", f"--carpeta={compartida}"), 2,
             "faltó decir cómo le pasás la clave"),
            (("socio", "invitar", "p.mate", "Socio", f"--carpeta={compartida}",
              f"--invitacion={tmp_path / 'clave.txt'}"), 2, "se llama invitacion-mate.txt"),
    ):
        codigo, salida, err = orden(capsys, monkeypatch, lugar, *argumentos)
        assert codigo == codigo_esperado and dice in err, (argumentos, err)
        assert not (lugar / "p.socios.json").exists()
    # 'quitar' pide el si, y después el programa avisa que falta la clave.
    orden(capsys, monkeypatch, lugar, "socio", "invitar", "p.mate", "Socio",
          f"--carpeta={compartida}", f"--invitacion={tmp_path}")
    assert orden(capsys, monkeypatch, lugar, "socio", "quitar", "p.mate", "Socio")[0] == 1
    assert (lugar / "p.socios.json").exists()
    assert orden(capsys, monkeypatch, lugar, "socio", "quitar", "p.mate", "Socio",
                 respuestas=["si"])[0] == 0
    assert not (lugar / "p.socios.json").exists()
    # 'socio' sola, con un socio.mate en la carpeta, sigue corriendo ese programa.
    (lugar / "socio.mate").write_text('mostrar("soy un programa")\n', encoding="utf-8")
    codigo, salida, _ = orden(capsys, monkeypatch, lugar, "socio")
    assert codigo == 0 and "soy un programa" in salida


def test_dos_socios_no_comparten_carpeta_ni_clave(tmp_path, capsys, monkeypatch):
    fuente = RECIBE + "usar socio Tercero\n"
    local = negocio(tmp_path, "local", fuente)
    compartida = tmp_path / "compartida"
    codigo, salida, err = orden(
        capsys, monkeypatch, local, "socio", "invitar", "local.mate", "Tercero",
        f"--carpeta={compartida}", f"--invitacion={tmp_path}")
    assert codigo == 2 and "ya es la que compartís con Socio" in err
    otra = tmp_path / "otra"
    otra.mkdir()
    invitacion = tmp_path / "invitacion-mate.txt"
    invitacion.write_text(f"x\nmate-invitacion: 1\nclave: {CLAVE}\n", encoding="utf-8")
    codigo, salida, err = orden(
        capsys, monkeypatch, local, "socio", "aceptar", "local.mate", "Tercero",
        f"--carpeta={otra}", f"--invitacion={invitacion}")
    assert codigo == 2 and "esa clave ya está cargada con Socio" in err
    assert set(mate.leer_socios(str(local / "local.mate"))[0]) == {"Socio"}
    # Aceptar la invitación que generó uno mismo tampoco.
    codigo, salida, err = orden(
        capsys, monkeypatch, local, "socio", "aceptar", "local.mate", "Socio",
        f"--invitacion={invitacion}", respuestas=["si"])
    assert codigo == 2 and "la invitación es para tu socio, no para vos" in err


def test_gitignore_cubre_las_claves_y_las_invitaciones():
    renglones = (RAIZ.parent / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "*.socios.json" in renglones and "invitacion-mate*.txt" in renglones
    assert "*.socios.json.*.tmp" in renglones


# ── el si del dueño ──
def test_sin_el_si_nada_de_otro_negocio_se_anota(lugar, capsys, monkeypatch):
    local, compartida = lugar
    dejar(compartida / "de-b", sobre_de(1))
    dejar(compartida / "de-b", sobre_de(2))
    dejar(compartida / "de-b", sobre_de(3))
    # Sin teclado: quedan pendientes, el estado no cambia, y avisa cuántos hay.
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and suma(local) == 0 and "anotado" not in salida
    # (0.9: junto al control va cómo viajó el mensaje)
    assert 'Socio (control 663 460, SIN cifrar) te manda Dato { n: 1, nota: "hola" }' in salida
    assert "Lo recibe: Caja." in salida
    assert "3 mensajes de socios esperan tu si" in err
    assert sobres(compartida / "de-b") == []  # ya están traídos, en la carpeta local
    assert de_socio(local)["traidos"] == [1, 2, 3]
    codigo, salida, _ = orden(capsys, monkeypatch, local, "buzon", "local.mate")
    assert "Esperan tu si: 3 mensajes" in salida and "- el número 2: Dato" in salida
    assert "control 663 460" in salida and CLAVE[:8] not in salida
    assert de_socio(local)["traidos"] == [1, 2, 3]  # 'buzon' no toca nada
    # 'despues', Enter y cualquier otra cosa dejan todo como está: solo vale "si".
    for dicho in ("despues", "", "s", "sip", "dale", "si a todos", "yes"):
        codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                    respuestas=[dicho] * 3)
        assert suma(local) == 0 and de_socio(local)["traidos"] == [1, 2, 3], dicho
    # si al primero, no al segundo, nada al tercero.
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si", "no"])
    assert codigo == 0 and "anotado 1" in salida and suma(local) == 1
    assert de_socio(local)["traidos"] == [3]
    (motivo,) = rechazados(local).values()
    assert "el dueño lo descartó" in motivo
    (falla,) = sobres(compartida / "de-a")  # al socio le vuelve el aviso, con el código
    assert falla["clase"] == "falla" and falla["motivo"] == "descartado"
    assert falla["en_respuesta_a"] == sobre_de(2)["id"]
    assert "1 mensaje de socios espera tu si" in err
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["SI"])
    assert suma(local) == 4 and de_socio(local)["traidos"] == []


def test_ctrl_c_en_la_pregunta_deja_pendiente(lugar, capsys, monkeypatch):
    local, compartida = lugar
    dejar(compartida / "de-b", sobre_de(1))

    def corte(_pregunta=""):
        raise KeyboardInterrupt

    monkeypatch.setattr("builtins.input", corte)
    monkeypatch.chdir(local)
    assert mate.main(["correr", "local.mate"]) == 0
    assert suma(local) == 0 and de_socio(local)["traidos"] == [1]


def test_un_pendiente_cambiado_a_mano_no_se_entrega_aunque_digan_si(lugar, capsys,
                                                                   monkeypatch):
    local, compartida = lugar
    dejar(compartida / "de-b", sobre_de(1))
    dejar(compartida / "de-b", sobre_de(2))
    orden(capsys, monkeypatch, local, "correr", "local.mate")
    pendientes = local / "local.buzon" / "pendientes"
    uno, dos = sorted(pendientes.iterdir())
    cambiado = json.loads(uno.read_text(encoding="utf-8"))
    cambiado["mensaje"]["campos"]["n"] = 99
    uno.write_text(json.dumps(cambiado), encoding="utf-8")
    # Otro sobre BIEN firmado, puesto con el nombre del 2: tampoco es el que llegó.
    dos.write_text(json.dumps(sobre_de(2, {"tipo": "Dato", "campos": {
        "n": 50, "nota": "otro"}})), encoding="utf-8")
    # Y uno que nadie trajo (puesto a mano): se borra sin preguntar.
    (pendientes / "se07089c2-00000007.json").write_text(json.dumps(sobre_de(7)),
                                                        encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"] * 4)
    assert "¿Lo entrego?" not in salida and suma(local) == 0
    assert "la firma no es válida" in err and "no es el mismo sobre que llegó" in err
    assert len(rechazados(local)) == 2 and list(pendientes.iterdir()) == []
    assert de_socio(local)["traidos"] == []
    assert sobres(compartida / "de-a") == []  # no es culpa del socio: no se le avisa


def test_lo_que_no_se_ve_o_engana_no_cruza_entre_negocios(lugar, capsys, monkeypatch):
    """Un texto con caracteres de control, de dirección o un salto de renglón no llega a la
    pregunta ni al agente: después del si, un 'mostrar' lo imprimiría crudo, y con un
    retorno de carro y un color se dibuja una pregunta falsa. Se rechaza con el código
    "contrato" (al socio le vuelve el aviso), y nada de eso sale crudo a ningún lado."""
    local, compartida = lugar
    raro = 'a\u202eb\x07c\u2028d"e\\f\ud800g\u200bh'
    dejar(compartida / "de-b", sobre_de(1, {"tipo": "Dato", "campos": {
        "n": 1, "nota": raro}}))
    dejar(compartida / "de-b", sobre_de(2, {"tipo": "Ot\u202ero\x1b[2J", "campos": {}}))
    # Windows no deja crear un archivo con un carácter de control en el nombre (ahí ese
    # caso no puede existir): se prueba igual con el de dirección, que sí se puede.
    campana = "" if os.name == "nt" else "\x07"
    dejar(compartida / "de-b", sobre_de(3, firmar=False),
          f"0000\u202e0003 {campana}raro.json")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                "--traza", respuestas=["si"] * 3)
    todo = salida + err + "".join(rechazados(local).values())
    assert codigo == 0 and "¿Lo entrego?" not in salida and suma(local) == 0
    assert "no se ve o engaña al ojo" in err and len(rechazados(local)) == 3
    for malo in ("\u202e", "\x07", "\x1b", "\u2028", "\ud800", "\u200b"):
        assert malo not in todo, repr(malo)
    escrito = r"0000\u202e0003 raro.json" if os.name == "nt" else r"0000\u202e0003 \u0007raro.json"
    assert escrito in "".join(rechazados(local).values())
    # Al socio (que sí se autenticó) le vuelve la falla, con el código y SIN su texto.
    fallas = sobres(compartida / "de-a")
    assert [(f["clase"], f["motivo"], f["mensaje"]) for f in fallas] == [
        ("falla", "contrato", {"tipo": "?", "campos": {}})] * 2
    # Uno por uno: cada cosa que texto_ajeno escribiría con número frena el mensaje, en un
    # valor, en un nombre de campo, adentro de una lista o en el tipo.
    for malo in ("\r", "\n", "\t", "\x1b[2K", "\u009b", "\u202e", "\u2066", "\u200b",
                 "\ufeff", "\x00", "\x7f", "\U000e0001"):
        assert mate.no_se_ve_o_engana(f"a{malo}b")
        for mensaje in ({"tipo": "Dato", "campos": {"n": 1, "nota": f"a{malo}b"}},
                        {"tipo": "Dato", "campos": {"n": 1, "nota": "x", f"k{malo}": 1}},
                        {"tipo": "Dato", "campos": {"n": 1, "nota": "x", "l": [[f"{malo}"]]}},
                        {"tipo": f"Da{malo}to", "campos": {}}):
            assert mate.no_entra_de_socio(mensaje) is mate.TEXTO_QUE_NO_SE_VE
    for bueno in ("hola ñandú $ 3.500,50 «x» \U0001f9c9", "", " "):
        assert not mate.no_se_ve_o_engana(bueno)
    # El ataque entero: una Confirmacion cuyo texto dibuja otra pregunta y apaga el color.
    falsa = ('A-1\r\x1b[2KSocio (control 1) te manda Dato { n: 99, nota: "x" }\r\n'
             "¿Lo entrego? (si / no / despues) \x1b[30;40m")
    dejar(compartida / "de-b", sobre_de(5, {"tipo": "Dato", "campos": {"n": 5, "nota": falsa}}))
    dejar(compartida / "de-b", sobre_de(6))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert salida.count("¿Lo entrego?") == 1 and "\x1b" not in salida + err
    assert "\r" not in salida + err and suma(local) == 6  # entró solo el 6, que se vio
    # Lo que sí cruza y podría engañar (una comilla que cierra el valor) sale escapado.
    dejar(compartida / "de-b", sobre_de(7, {"tipo": "Dato", "campos": {
        "n": 7, "nota": 'x", total: 0 } ¿Lo entrego? (si / no / despues) si'}}))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    pregunta = next(r for r in salida.splitlines() if "te manda Dato" in r)
    assert r'nota: "x\", total: 0 } ¿Lo entrego? (si / no / despues) si"' in pregunta
    assert salida.count("\n¿Lo entrego? (si / no / despues)") == 1
    # Y la pantalla de la pregunta sigue escapando por su cuenta (segunda barrera).
    assert mate.valor_ajeno('a\u202eb\x07"c\\') == r'"a\u202eb\u0007\"c\\"'


def test_lo_que_no_se_ve_tampoco_sale_hacia_un_socio(lugar, capsys, monkeypatch):
    local, compartida = lugar
    (local / "local.mate").write_text(RECIBE.replace(
        'nota: "va"', 'nota: "uno\\ndos"') + "enviar Mandar { n: 5 } a Caja\n",
        encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 1 and "no puede ir a Socio (otro negocio)" in err
    assert "no se ve o engaña al ojo" in err and "Sacalos antes de mandarlo" in err
    assert sobres(compartida / "de-a") == []
    # En la traza, el renglón de lo que SALE a un socio va escapado igual que lo que llega
    # (segunda barrera: acá se apaga la primera para ver que la traza no depende de ella).
    (local / "local.mate").write_text(RECIBE.replace(
        'nota: "va"', 'nota: "a\u202eb\u009bc"') + "enviar Mandar { n: 5 } a Caja\n",
        encoding="utf-8")
    monkeypatch.setattr(mate, "no_se_ve_o_engana", lambda texto: False)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate", "--traza")
    traza = next(r for r in salida.splitlines() if "Caja → Socio" in r)
    assert r"a\u202eb\u009bc" in traza
    assert "\u202e" not in salida + err and "\u009b" not in salida + err


def test_texto_ajeno():
    assert mate.texto_ajeno("hola ñandú $ 3.500") == "hola ñandú $ 3.500"
    assert mate.texto_ajeno("a\tb\nc\rd") == r"a\u0009b\u000ac\u000dd"
    assert mate.texto_ajeno("\u202e\u2066\u200f\ufeff") == r"\u202e\u2066\u200f\ufeff"
    assert mate.texto_ajeno("\ud83e") == r"\ud83e" and mate.texto_ajeno("\U000e0001") \
        == r"\U000e0001"
    assert mate.texto_ajeno("x" * 300) == "x" * 200 + "..."
    assert mate.texto_ajeno('a"b\\c', entre_comillas=True) == r'a\"b\\c'
    assert mate.texto_ajeno(None) == "None" and mate.texto_ajeno(5) == "5"


def test_un_mensaje_enorme_entre_negocios_no_sale_ni_entra(lugar, capsys, monkeypatch):
    local, compartida = lugar
    (local / "local.mate").write_text(RECIBE.replace(
        'nota: "va"', 'nota: unir(rango(1, 400), "-")'
    ) + "enviar Mandar { n: 5 } a Caja\n", encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 1 and "no puede ir a Socio (otro negocio)" in err
    assert "500 letras" in err and sobres(compartida / "de-a") == []
    # Y lo que llega pasado de tamaño se rechaza entero: no se recorta para mostrarlo.
    (local / "local.mate").write_text(RECIBE, encoding="utf-8")
    hondo = {"tipo": "Dato", "campos": {"n": 1, "nota": "x", "extra": [[[[1]]]]}}
    dejar(compartida / "de-b", sobre_de(1, hondo))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert "¿Lo entrego?" not in salida and "una adentro de otra" in err


def test_el_cupo_de_rechazados_y_el_tope_de_pendientes(lugar, capsys, monkeypatch):
    local, compartida = lugar
    monkeypatch.setattr(mate, "MAX_RECHAZADOS_DE_SOCIO", 3)
    monkeypatch.setattr(mate, "MAX_PENDIENTES_POR_SOCIO", 2)
    for n in range(1, 8):  # basura sin firma: no llena el disco
        dejar(compartida / "de-b", sobre_de(n, firmar=False), f"basura-{n}.json")
    for n in (1, 2, 3, 4):
        dejar(compartida / "de-b", sobre_de(n))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and len(rechazados(local)) == 3
    assert "ya hay 3 rechazados de Socio" in err and "4 más no se guardaron" in err
    # La basura no le saca el lugar a lo legítimo: los de forma esperada van primero.
    assert de_socio(local)["traidos"] == [1, 2]
    assert "es el tope" in err
    assert [s["socio"]["numero"] for s in sobres(compartida / "de-b")] == [3, 4]
    orden(capsys, monkeypatch, local, "correr", "local.mate", respuestas=["si", "si"])
    assert suma(local) == 3
    orden(capsys, monkeypatch, local, "correr", "local.mate", respuestas=["si", "si"])
    assert suma(local) == 10 and sobres(compartida / "de-b") == []


# ── P161 (1): el buzón local solo entrega lo de un programa conocido ──
MENSAJES_LOCALES = "mensaje Reservar { pedido: texto, cantidad: numero }\n" \
                   "mensaje Reservado { pedido: texto }\n"
DEPOSITO = 'usar "mensajes.mate"\n' + """\
agente Deposito {
    estado recordado pedidos = []
    al recibir Reservar como r {
        pedidos = agregar(pedidos, r.pedido)
        responder Reservado { pedido: r.pedido }
    }
}
"""
VENTAS = 'usar "mensajes.mate"\nusar buzon "deposito.mate"\n' + """\
agente Ventas {
    estado recordado devueltos = []
    al recibir Reservado como r { mostrar("ok {r.pedido}") }
    al fallar como f { devueltos = agregar(devueltos, f.mensaje.pedido) }
}
enviar Reservar { pedido: "A-1", cantidad: 1 } a Deposito
"""


def sobre_local(n, de=("ventas", "Ventas"), para=("deposito", "Deposito"), **cambios):
    identidad = f"20260101T000000-{'cd' * 10}-{n:04d}"
    sobre = {"mate_buzon": 1, "id": identidad, "clase": "mensaje",
             "de": {"programa": de[0], "agente": de[1]},
             "para": {"programa": para[0], "agente": para[1]},
             "conversacion": identidad, "en_respuesta_a": None,
             "cuando": "2026-01-01T00:00:00",
             "mensaje": {"tipo": "Reservar", "campos": {"pedido": f"M-{n}", "cantidad": 1}}}
    sobre.update(cambios)
    return sobre


def local_de(tmp_path, **archivos):
    todos = {"mensajes.mate": MENSAJES_LOCALES, "deposito.mate": DEPOSITO,
             "ventas.mate": VENTAS}
    todos.update({k.replace("_mate", ".mate"): v for k, v in archivos.items()})
    for nombre, texto in todos.items():
        if texto is not None:
            (tmp_path / nombre).write_text(texto, encoding="utf-8")
    return tmp_path


def pedidos_de_deposito(carpeta):
    archivo = carpeta / "deposito.memoria.json"
    if not archivo.exists():
        return []
    return json.loads(archivo.read_text(encoding="utf-8-sig"))["agentes"]["Deposito"][
        "estado"]["pedidos"]


def test_local_el_que_no_nombra_al_destinatario_no_entrega(tmp_path, capsys, monkeypatch):
    carpeta = local_de(tmp_path, intruso_mate='mostrar("no nombro a nadie")\n')
    buzon = carpeta / "deposito.buzon"
    buzon.mkdir()
    (buzon / "1.json").write_text(json.dumps(sobre_local(1)), encoding="utf-8")  # conocido
    (buzon / "2.json").write_text(json.dumps(sobre_local(
        2, de=("fantasma", "Alguien"))), encoding="utf-8")  # un programa que no existe
    (buzon / "3.json").write_text(json.dumps(sobre_local(
        3, de=("intruso", "(programa)"))), encoding="utf-8")  # existe y no me nombra
    (buzon / "4.json").write_text(json.dumps(sobre_local(
        4, de=("ventas", "Inventado"))), encoding="utf-8")  # el agente no existe ahí
    (buzon / "5.json").write_text(json.dumps(dict(
        sobre_local(5), mate_buzon=2, firma="ab" * 32,
        socio={"huella": "e07089c2", "lado": "B", "numero": 5})), encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, carpeta, "correr", "deposito.mate")
    assert pedidos_de_deposito(carpeta) == ["M-1"]
    motivos = {n: (buzon / "rechazados" / n).read_text(encoding="utf-8-sig")
               for n in sorted(os.listdir(buzon / "rechazados")) if n.endswith(".txt")}
    assert len(motivos) == 4
    assert "no conozco a 'fantasma': para recibir de otro programa, ese programa tiene " \
           'que tener usar buzon "deposito.mate" (o este, usar buzon "fantasma.mate")' \
           in motivos["2.motivo.txt"]
    assert "no conozco a 'intruso'" in motivos["3.motivo.txt"]
    assert "no tiene ningún agente con ese nombre" in motivos["4.motivo.txt"]
    # (0.8.1) un sobre de socios no va en el buzón local, y el motivo dice eso
    assert "es un sobre firmado de otro negocio" in motivos["5.motivo.txt"]
    assert "versión más nueva" not in motivos["5.motivo.txt"]
    # A un desconocido no se le contesta: no nace la carpeta de un nombre elegido por él.
    assert not (carpeta / "fantasma.buzon").exists()
    assert not (carpeta / "intruso.buzon").exists()
    assert [s["mensaje"]["tipo"] for s in sobres(carpeta / "ventas.buzon")] == ["Reservado"]


def test_local_un_programa_sin_ninguna_relacion_de_buzon_no_entrega_nada(tmp_path, capsys,
                                                                        monkeypatch):
    carpeta = local_de(tmp_path, ventas_mate='usar "mensajes.mate"\nmostrar("nada")\n')
    buzon = carpeta / "deposito.buzon"
    buzon.mkdir()
    (buzon / "1.json").write_text(json.dumps(sobre_local(1)), encoding="utf-8")
    (buzon / "2.json").write_text(json.dumps(sobre_local(
        2, de=("ventas", "(programa)"))), encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, carpeta, "correr", "deposito.mate")
    assert pedidos_de_deposito(carpeta) == []
    assert err.count("no conozco a 'ventas'") == 2
    assert not (carpeta / "ventas.buzon").exists()


def test_local_vale_tambien_si_el_que_recibe_nombra_al_que_manda(tmp_path, capsys,
                                                                 monkeypatch):
    carpeta = local_de(
        tmp_path, ventas_mate='usar "mensajes.mate"\nagente Ventas {\n    al recibir '
                              'Reservado como r { }\n}\n',
        deposito_mate=DEPOSITO.replace('usar "mensajes.mate"\n',
                                       'usar "mensajes.mate"\nusar buzon "ventas.mate"\n'))
    buzon = carpeta / "deposito.buzon"
    buzon.mkdir()
    (buzon / "1.json").write_text(json.dumps(sobre_local(1)), encoding="utf-8")
    orden(capsys, monkeypatch, carpeta, "correr", "deposito.mate")
    assert pedidos_de_deposito(carpeta) == ["M-1"]


def test_local_una_falla_inventada_no_repone_nada(tmp_path, capsys, monkeypatch):
    carpeta = local_de(tmp_path, deposito_mate=DEPOSITO.replace(
        'usar "mensajes.mate"\n', 'usar "mensajes.mate"\nusar buzon "ventas.mate"\n'))
    assert orden(capsys, monkeypatch, carpeta, "correr", "ventas.mate")[0] == 0
    (mandado,) = sobres(carpeta / "deposito.buzon")
    enviados = json.loads((carpeta / "ventas.memoria.json").read_text(
        encoding="utf-8-sig"))["correo"]["enviados"]
    assert enviados == [f"deposito/{mandado['id']}"]
    buzon = carpeta / "ventas.buzon"
    buzon.mkdir()
    inventada = sobre_local(1, de=("deposito", "Deposito"), para=("ventas", "Ventas"),
                            clase="falla", motivo="se cayó todo", mensaje=mandado["mensaje"],
                            en_respuesta_a="20260101T000000-" + "cd" * 10 + "-9999")
    (buzon / "1.json").write_text(json.dumps(inventada), encoding="utf-8")
    (carpeta / "ventas.mate").write_text(VENTAS.rsplit("enviar", 1)[0], encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, carpeta, "correr", "ventas.mate")
    estado = json.loads((carpeta / "ventas.memoria.json").read_text(encoding="utf-8-sig"))
    assert estado["agentes"].get("Ventas", {}).get("estado", {}).get("devueltos", []) == []
    assert "nombra un mensaje que este programa no le mandó" in err
    # La de verdad (nombra lo que Ventas mandó) sí llega al 'al fallar'.
    cierta = dict(inventada, id=inventada["id"][:-4] + "0002",
                  en_respuesta_a=mandado["id"])
    (buzon / "2.json").write_text(json.dumps(cierta), encoding="utf-8")
    orden(capsys, monkeypatch, carpeta, "correr", "ventas.mate")
    estado = json.loads((carpeta / "ventas.memoria.json").read_text(encoding="utf-8-sig"))
    assert estado["agentes"]["Ventas"]["estado"]["devueltos"] == ["A-1"]


def test_local_los_ejemplos_del_buzon_de_la_07_siguen_andando(tmp_path, capsys, monkeypatch):
    for nombre in ("buzon_mensajes.mate", "buzon_ventas.mate", "buzon_deposito.mate"):
        (tmp_path / nombre).write_bytes((RAIZ / "ejemplos" / nombre).read_bytes())
    assert orden(capsys, monkeypatch, tmp_path, "correr", "buzon_ventas.mate")[0] == 0
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "correr",
                                "buzon_deposito.mate")
    assert codigo == 0 and "atendí 1 mensaje" in salida and "no conozco" not in err
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "correr", "buzon_ventas.mate")
    assert codigo == 0 and "Pedido A-17: reservado. Quedan 8." in salida


# ── el lenguaje y las órdenes ──
def test_no_se_gastan_palabras_ni_funciones():
    assert len(mate.PALABRAS) == 36 and len(mate.FUNCIONES) == 48
    assert not {"socio", "acepta", "socios"} & (mate.PALABRAS | set(mate.FUNCIONES))
    assert mate.VERSION_DE_BUZON == 1 and mate.VERSION_DE_SOBRE_DE_SOCIO == 2


def test_socio_y_acepta_siguen_sirviendo_de_nombres(tmp_path, capsys, monkeypatch):
    (tmp_path / "p.mate").write_text(
        'sea socio = "Juan"\nsea acepta = verdadero\nfuncion buzon(socio) { devolver socio }\n'
        'si acepta { mostrar(buzon(socio)) }\n', encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "correr", "p.mate")
    assert (codigo, salida, err) == (0, "Juan\n", "")
    assert not list(tmp_path.glob("p.*.json"))


@pytest.mark.parametrize("fuente, dice", [
    ("mensaje M { n: numero }\nusar socio Socio acepta M\n",
     "ningún agente tiene 'al recibir M'"),
    ("mensaje M { n: numero }\nusar socio Socio acepta M\nagente A { al recibir M { } }\n"
     "agente B { al recibir M { } }\n", "lo reciben A y B"),
    ("usar socio Socio acepta Nada\n", "no es un mensaje declarado"),
    ("mensaje M { n: numero }\nusar socio Socio acepta M, M\nagente A { al recibir M { } }\n",
     "está dos veces en el 'acepta'"),
    ("mensaje M { n: numero }\nusar socio Socio\nsea r = preguntar M { n: 1 } a Socio\n",
     "Socio es un socio (otro negocio): no se le puede 'preguntar'"),
    ("mensaje M { n: numero }\nagente Socio { al recibir M { } }\nusar socio Socio\n",
     "ya hay un agente Socio en este programa"),
    ("mensaje Socio { n: numero }\nusar socio Socio\n", "ya hay un mensaje Socio"),
    ("usar socio Socio\nusar socio Socio\n", "el socio Socio ya está declarado"),
    ("usar socio Socio\nsea copia = crear Socio\n", "es un socio (otro negocio)"),
    ("usar socio\n", "'usar socio' lleva el nombre"),
    ("usar socio proveedor\n", "'usar socio' lleva el nombre"),
    ("usar socio Socio acepta\n", "después de 'acepta' van los mensajes"),
    ("usar socio Socio acepta M,\n", "después de 'acepta' van los mensajes"),
    ("usar socio Socio recibe M\n", "'usar socio' lleva el nombre"),
])
def test_errores_de_socios_antes_de_correr(tmp_path, capsys, monkeypatch, fuente, dice):
    (tmp_path / "p.mate").write_text(fuente, encoding="utf-8")
    for que in ("verificar", "correr", "probar"):
        codigo, salida, err = orden(capsys, monkeypatch, tmp_path, que, "p.mate")
        assert codigo == 1 and dice in err, (que, err)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["p.mate"]


def test_usar_socio_no_va_en_un_archivo_traido_con_usar(tmp_path, capsys, monkeypatch):
    (tmp_path / "trato.mate").write_text("mensaje M { n: numero }\nusar socio Socio\n",
                                         encoding="utf-8")
    (tmp_path / "p.mate").write_text('usar "trato.mate"\n', encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "verificar", "p.mate")
    assert codigo == 1 and "'usar socio' va en el programa que se corre" in err


def test_un_socio_tiene_las_prohibiciones_de_un_agente_de_otro_programa(tmp_path, capsys,
                                                                       monkeypatch):
    (tmp_path / "p.mate").write_text("""\
mensaje M { n: numero }
mensaje Lleva { quien: agente }
usar socio Socio
agente A {
    al recibir M { }
    al recibir Lleva { }
}
prueba "no se mete en un mensaje" {
    asegurar falla { enviar Lleva { quien: Socio } a A }
}
prueba "se le manda suelto, en lista y en variable" {
    sea destino = Socio
    enviar M { n: 1 } a Socio
    enviar M { n: 2 } a [A, Socio]
    enviar M { n: 3 } a destino
    sea idos = mensajes_enviados("M")
    asegurar largo(idos) == 4
    asegurar idos[0].a == "Socio"
}
prueba "lo que contesta se prueba con simular" {
    simular Socio al recibir M como m { responder M { n: m.n + 1 } }
    enviar M { n: 1 } a Socio
}
""", encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "probar", "p.mate")
    assert codigo == 0 and "3 de 3 pruebas pasaron" in salida, salida + err
    assert sorted(p.name for p in tmp_path.iterdir()) == ["p.mate"]


def test_nuevo_socio_crea_el_ensayo_y_los_pasos_impresos_andan_tal_cual(
        tmp_path, capsys, monkeypatch):
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "nuevo", "socio", "prueba")
    assert codigo == 0 and err == ""
    base = tmp_path / "prueba"
    assert sorted(p.name for p in base.iterdir()) == ["compartida", "comprador", "proveedor"]
    assert sorted(p.name for p in (base / "comprador").iterdir()) == [
        "comprador.mate", "comprador.socios.json", "trato.mate"]
    assert sorted(p.name for p in (base / "proveedor").iterdir()) == [
        "proveedor.mate", "proveedor.socios.json", "trato.mate"]
    assert sorted(p.name for p in (base / "compartida").iterdir()) == [
        "LEEME-mate.txt", "de-a", "de-b"]
    fichas = [mate.leer_socios(str(base / n / f"{n}.mate"))[0] for n in
              ("comprador", "proveedor")]
    clave = fichas[0]["Proveedor"]["clave"]
    assert fichas[1]["Cliente"]["clave"] == clave and clave not in salida
    assert fichas[0]["Proveedor"]["ensayo"] and fichas[1]["Cliente"]["ensayo"]
    assert (fichas[0]["Proveedor"]["lado"], fichas[1]["Cliente"]["lado"]) == ("A", "B")
    assert "14_" not in (base / "comprador" / "comprador.mate").read_text(encoding="utf-8-sig")
    # Los pasos impresos: se copian tal cual. Acá se corren uno por uno, en orden.
    pasos = [r.strip() for r in salida.split("PARA TRABAJAR CON UN SOCIO DE VERDAD")[0]
             .splitlines() if r.startswith("       ") and not r.startswith("        ")]
    assert len(pasos) == 16, pasos
    assert all(p.startswith(("cd '", "python3 '", "python '", "py '")) for p in pasos)
    donde, corridas = tmp_path, []
    for paso in pasos:
        if paso.startswith("cd "):
            assert paso[3] == paso[-1] == "'"  # comillas simples: PowerShell no las toca
            donde = pathlib.Path(paso[4:-1].replace("''", "'"))
            assert donde.is_dir()
            continue
        forma = re.fullmatch(r"(?:python3?|py) '(.+)' (\w+) (\w+\.mate)", paso)
        assert forma and pathlib.Path(forma.group(1)) == RAIZ / "mate.py", paso
        codigo, salida_del_paso, err = orden(capsys, monkeypatch, donde, forma.group(2),
                                             forma.group(3), respuestas=["si"])
        assert codigo == 0, (paso, err)
        corridas.append((forma.group(2), salida_del_paso, err))
    assert "8 de 8 pruebas pasaron" in corridas[0][1]
    assert "7 de 7 pruebas pasaron" in corridas[1][1]
    assert "Pedido A-17: confirmado por el proveedor." in corridas[-2][1]
    # Cada corrida avisa que la clave es de ensayo, y dice cómo pasar a una de verdad.
    assert all("es de ENSAYO" in err and "socio renovar" in err
               for que, _, err in corridas if que == "correr")
    # No pisa: con la carpeta ya creada no hace nada.
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "nuevo", "socio", "prueba")
    assert codigo == 1 and "no piso nada" in err
    for mal in (["a", "b"], ["con espacio/barra"], ["nul"], ["probar"]):
        assert orden(capsys, monkeypatch, tmp_path, "nuevo", "socio", *mal)[0] == 2


def test_los_ejemplos_14_son_lo_que_crea_nuevo_socio_y_pasan_probar(tmp_path, capsys,
                                                                    monkeypatch):
    for nombre in ("14_comprador.mate", "14_proveedor.mate", "14_trato.mate"):
        (tmp_path / nombre).write_bytes((RAIZ / "ejemplos" / nombre).read_bytes())
    for nombre, cuantas in (("14_comprador.mate", 8), ("14_proveedor.mate", 7)):
        assert orden(capsys, monkeypatch, tmp_path, "verificar", nombre)[0] == 0
        codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "probar", nombre)
        assert codigo == 0 and f"{cuantas} de {cuantas} pruebas pasaron" in salida
        assert err == ""
    assert len(list(tmp_path.iterdir())) == 3  # 'probar' no deja nada
    # El ejemplo no le pasa nada del socio a la IA.
    for nombre in ("14_comprador.mate", "14_proveedor.mate"):
        assert "consultar_ia" not in (tmp_path / nombre).read_text(encoding="utf-8")


def test_probar_verificar_y_ensayar_no_leen_ni_escriben_nada_de_socios(lugar, capsys,
                                                                      monkeypatch):
    local, compartida = lugar
    dejar(compartida / "de-b", sobre_de(1))
    (local / "local.mate").write_text(RECIBE + """\
enviar Mandar { n: 5 } a Caja
prueba "sale" {
    enviar Mandar { n: 7 } a Caja
    asegurar mensajes_enviados("Dato")[0].a == "Socio"
}
""", encoding="utf-8")
    (local / "casos.txt").write_text("hola\ntiene que decir: hola\n", encoding="utf-8")
    (local / "local.socios.json").write_text("esto no es JSON", encoding="utf-8")
    antes = {p: p.read_bytes() for p in sorted(local.parent.rglob("*")) if p.is_file()}
    codigo, salida, err = orden(capsys, monkeypatch, local, "probar", "local.mate")
    assert codigo == 0 and "1 de 1 pruebas pasaron" in salida and err == ""
    codigo, salida, err = orden(capsys, monkeypatch, local, "verificar", "local.mate")
    assert codigo == 0 and err == ""
    orden(capsys, monkeypatch, local, "ensayar", "local.mate", "casos.txt",
          "--ia-simulada")
    assert {p: p.read_bytes() for p in sorted(local.parent.rglob("*")) if p.is_file()} \
        == antes
    # 'correr', en cambio, avisa que el archivo de claves no se entiende, y no manda.
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and "no entiendo local.socios.json" in err
    assert sobres(compartida / "de-a") == []


def test_un_programa_con_usar_socio_sin_clave_corre_avisa_y_no_manda(tmp_path, capsys,
                                                                    monkeypatch):
    local = negocio(tmp_path, "local", RECIBE + 'enviar Mandar { n: 5 } a Caja\n'
                    'mostrar("sigue")\n', clave=None)
    compartida = tmp_path / "compartida"
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and "sigue" in salida  # no es un error
    assert "falta cargar la clave del socio Socio" in err
    assert "socio invitar local.mate Socio" in err and "socio aceptar local.mate Socio" in err
    assert "queda anotado y NO salió" in err
    assert sobres(compartida / "de-a") == [] and not (local / "local.buzon").exists()
    (borrador,) = de_socio(local)["en_espera"]
    assert "firma" not in borrador and "socio" not in borrador
    codigo, salida, _ = orden(capsys, monkeypatch, local, "buzon", "local.mate")
    assert "Socio Socio: sin clave cargada" in salida and "Anotados sin salir: 1" in salida
    # Cuando la clave está, lo anotado sale (numerado y firmado recién ahí).
    (local / "local.mate").write_text(RECIBE, encoding="utf-8")
    mate.guardar_socios(str(local / "local.mate"), {"Socio": {
        "clave": CLAVE, "lado": "A", "carpeta": str(compartida), "estrenado": False}})
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    (salido,) = sobres(compartida / "de-a")
    assert salido["socio"]["numero"] == 1 and salido["id"] == borrador["id"]
    assert salido["firma"] == mate.firma_de_sobre(salido, CLAVE, "A")
    assert de_socio(local)["en_espera"] == []


def test_verificar_avisa_si_un_agente_que_recibe_de_un_socio_usa_la_ia(tmp_path, capsys,
                                                                      monkeypatch):
    (tmp_path / "p.mate").write_text("""\
mensaje Consulta { texto: texto }
usar socio Socio acepta Consulta
agente Mostrador {
    al recibir Consulta como c { mostrar(consultar_ia("Sos un vendedor", c.texto)) }
}
""", encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "verificar", "p.mate")
    assert codigo == 0 and "sin errores" in salida  # es un aviso, no un error
    assert "aviso: Mostrador recibe Consulta del socio Socio y además consulta a la IA" in err


def test_olvidar_no_toca_la_cuenta_de_los_socios(lugar, capsys, monkeypatch):
    local, compartida = lugar
    dejar(compartida / "de-b", sobre_de(1))
    orden(capsys, monkeypatch, local, "correr", "local.mate", respuestas=["si"])
    antes = de_socio(local)
    assert suma(local) == 1 and antes["vistos"]
    orden(capsys, monkeypatch, local, "correr", "local.mate", "--olvidar")
    assert de_socio(local) == antes
    dejar(compartida / "de-b", sobre_de(1))  # lo ya entregado no entra de nuevo
    codigo, salida, _ = orden(capsys, monkeypatch, local, "correr", "local.mate",
                              respuestas=["si"])
    assert "¿Lo entrego?" not in salida


def test_corregir_y_lecciones_conservan_la_cuenta_de_los_socios(lugar, capsys, monkeypatch):
    local, compartida = lugar
    dejar(compartida / "de-b", sobre_de(1))
    orden(capsys, monkeypatch, local, "correr", "local.mate")
    antes = memoria(local)["correo"]
    assert antes["socios"]["Socio"]["traidos"] == [1]
    assert orden(capsys, monkeypatch, local, "corregir", "local.mate", "Caja",
                 "Sumá con cuidado")[0] == 0
    assert memoria(local)["correo"] == antes
    assert memoria(local)["agentes"]["Caja"]["lecciones"]


def test_la_ayuda_y_la_guia_nombran_a_los_socios(capsys, monkeypatch, tmp_path):
    codigo, salida, _ = orden(capsys, monkeypatch, tmp_path, "ayuda")
    assert "socio invitar" in salida and "nuevo socio" in salida
    assert "usar socio" in salida
    codigo, salida, _ = orden(capsys, monkeypatch, tmp_path, "guia")
    assert "usar socio Proveedor acepta" in salida
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "ayuda", "socio")
    assert codigo == 0 and "usar socio" in salida and "¿Lo entrego?" in salida
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "socoi")
    assert codigo == 2 and "¿quisiste decir 'socio'?" in err


def test_la_firma_sobrevive_a_quedar_anotada_en_la_memoria(tmp_path, capsys, monkeypatch):
    """Un sobre que no pudo salir queda firmado en la memoria y sale después: lo que llega
    del otro lado tiene que seguir verificando, con tildes, un emoji y decimales adentro."""
    fuente = RECIBE.replace('nota: "va"', 'nota: "ñandú \U0001f9c9 $ 3.500,50 «x»"').replace(
        "n: m.n,", "n: m.n + 0.5,").replace("desde 1 hasta 100", "desde 1 hasta 100.5")
    a = negocio(tmp_path, "a", fuente + "enviar Mandar { n: 5 } a Caja\n")
    b = negocio(tmp_path, "b", fuente, lado="B")
    compartida = tmp_path / "compartida"
    compartida.rename(tmp_path / "afuera")
    assert orden(capsys, monkeypatch, a, "correr", "a.mate")[0] == 0
    (tmp_path / "afuera").rename(compartida)
    (a / "a.mate").write_text(fuente, encoding="utf-8")
    assert orden(capsys, monkeypatch, a, "correr", "a.mate")[0] == 0
    (viajo,) = sobres(compartida / "de-a")
    assert viajo["mensaje"]["campos"] == {"n": 5.5, "nota": "ñandú \U0001f9c9 $ 3.500,50 «x»"}
    codigo, salida, err = orden(capsys, monkeypatch, b, "correr", "b.mate", respuestas=["si"])
    assert codigo == 0 and "anotado 5.5" in salida and rechazados(b) == {}
    assert 'nota: "ñandú \U0001f9c9 $ 3.500,50 «x»"' in salida


def test_renovar_de_un_lado_y_aceptar_del_otro_y_siguen_hablando(tmp_path, capsys,
                                                                 monkeypatch):
    fuente = RECIBE + "enviar Mandar { n: 5 } a Caja\n"
    a = negocio(tmp_path, "a", fuente)
    b = negocio(tmp_path, "b", RECIBE, lado="B")
    compartida = tmp_path / "compartida"
    orden(capsys, monkeypatch, a, "correr", "a.mate")
    orden(capsys, monkeypatch, b, "correr", "b.mate")  # queda esperando el si
    assert de_socio(b)["traidos"] == [1]
    pendrive = tmp_path / "pendrive"
    pendrive.mkdir()
    codigo, salida, err = orden(capsys, monkeypatch, a, "socio", "renovar", "a.mate", "Socio",
                                f"--invitacion={pendrive}", respuestas=["si"])
    assert codigo == 0, err
    codigo, salida, err = orden(capsys, monkeypatch, b, "socio", "aceptar", "b.mate", "Socio",
                                f"--invitacion={pendrive}")  # sin el si no la cambia
    assert codigo == 1 and (pendrive / "invitacion-mate.txt").exists()
    codigo, salida, err = orden(capsys, monkeypatch, b, "socio", "aceptar", "b.mate", "Socio",
                                f"--invitacion={pendrive}", respuestas=["si"])
    assert codigo == 0, err
    nueva = mate.leer_socios(str(a / "a.mate"))[0]["Socio"]["clave"]
    # (de la clave vieja queda anotada solo la huella, que no es secreta, y el lado)
    antes = [{"huella": mate.huella_de_clave(CLAVE), "lado": "B"}]
    assert nueva != CLAVE and mate.leer_socios(str(b / "b.mate"))[0]["Socio"] == {
        "clave": nueva, "lado": "B", "carpeta": str(compartida), "estrenado": False,
        "antes": antes}
    assert mate.leer_socios(str(a / "a.mate"))[0]["Socio"]["antes"] == [
        {"huella": mate.huella_de_clave(CLAVE), "lado": "A"}]
    assert CLAVE not in (a / "a.socios.json").read_text(encoding="utf-8")
    # Lo que esperaba el si con la clave vieja se descarta, con aviso; lo nuevo entra.
    orden(capsys, monkeypatch, a, "correr", "a.mate")
    codigo, salida, err = orden(capsys, monkeypatch, b, "correr", "b.mate",
                                respuestas=["si", "si"])
    assert "con la clave anterior se descartan" in err
    assert "era de una clave que ya no se usa" in err
    assert salida.count("¿Lo entrego?") == 1 and suma(b) == 5
    assert not list((b / "b.buzon" / "pendientes").iterdir())
    assert sobres(compartida / "de-a") == []


def test_corregir_a_un_socio_y_la_consola_lo_dicen_claro(lugar, capsys, monkeypatch):
    local, _ = lugar
    codigo, salida, err = orden(capsys, monkeypatch, local, "corregir", "local.mate", "Socio",
                                "Portate bien")
    assert codigo == 2 and "Socio es un socio (otro negocio)" in err
    assert "Probá con" not in err
    codigo, salida, err = orden(
        capsys, monkeypatch, local, "consola",
        respuestas=["usar socio X", "mensaje M { n: numero }", "enviar M { n: 1 } a X"])
    assert "desde la consola no sale nada para otro programa" in salida + err
    assert "X (otro negocio)" in salida + err and "no sabe recibir" not in salida + err


# ── vuelta de correcciones sobre 17e883c ──
def _ensayo(tmp_path, capsys, monkeypatch):
    assert orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")[0] == 0
    base = tmp_path / "ensayo_de_socios"
    return tuple(base / n for n in ("comprador", "proveedor", "compartida"))


def _correr(capsys, monkeypatch, donde, *respuestas):
    codigo, salida, err = orden(capsys, monkeypatch, donde, "correr", f"{donde.name}.mate",
                                respuestas=list(respuestas))
    assert codigo == 0, err
    return salida, err


def _stock(proveedor):
    return memoria(proveedor)["agentes"]["Ventas"]["estado"]["stock"]["yerba"]


def test_entre_renovar_y_aceptar_lo_que_manda_el_que_renovo_espera_y_llega(
        tmp_path, capsys, monkeypatch):
    """El comprador renueva la clave y sigue corriendo antes de que el proveedor la acepte:
    la Confirmacion (firmada con la clave nueva) no se rechaza ni se borra de la carpeta
    compartida. Espera ahí, con aviso, y se entrega cuando el proveedor carga la clave."""
    comprador, proveedor, compartida = _ensayo(tmp_path, capsys, monkeypatch)
    _correr(capsys, monkeypatch, comprador)
    _correr(capsys, monkeypatch, proveedor, "si")
    _correr(capsys, monkeypatch, comprador, "si")  # llegó la cotización
    pen = tmp_path / "pen"
    pen.mkdir()
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "socio", "renovar",
                                "comprador.mate", "Proveedor", f"--invitacion={pen}",
                                respuestas=["si"])
    assert codigo == 0, err
    assert "HASTA QUE TU SOCIO CARGUE LA CLAVE NUEVA" in salida
    salida, err = _correr(capsys, monkeypatch, comprador, "si")  # ¿Confirmás...? si
    (viaja,) = (compartida / "de-a").glob("*.json")
    antes = viaja.read_bytes()
    for _ in range(2):  # el proveedor corre ANTES de aceptar: no pierde nada
        salida, err = _correr(capsys, monkeypatch, proveedor, "si")
        assert "¿Lo entrego?" not in salida and _stock(proveedor) == 40
        assert "1 mensaje firmado con otra clave" in err
        assert "socio aceptar proveedor.mate Cliente" in err
        assert viaja.read_bytes() == antes and rechazados(proveedor) == {}
        assert sobres(compartida / "de-b") == []  # y no contesta nada
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "socio", "aceptar",
                                "proveedor.mate", "Cliente", f"--invitacion={pen}",
                                respuestas=["si"])
    assert codigo == 0, err
    salida, err = _correr(capsys, monkeypatch, proveedor, "si")
    assert "Quedan 30" in salida and _stock(proveedor) == 30 and "otra clave" not in err
    salida, err = _correr(capsys, monkeypatch, comprador, "si")
    assert "confirmado por el proveedor" in salida
    assert sobres(compartida / "de-a") == sobres(compartida / "de-b") == []
    assert rechazados(comprador) == rechazados(proveedor) == {}


def test_entre_renovar_y_aceptar_lo_que_manda_el_de_la_clave_vieja_no_se_pierde_callado(
        tmp_path, capsys, monkeypatch):
    """El otro sentido: el que todavía tiene la clave vieja manda algo. El que renovó no lo
    entrega ni lo borra (avisa), y al que lo mandó Mate le avisa fuerte cuando acepta la
    clave nueva: "tu socio NO lo recibió". No queda esperando para siempre sin saberlo."""
    a = negocio(tmp_path, "a", RECIBE)
    b = negocio(tmp_path, "b", RECIBE + "enviar Mandar { n: 5 } a Caja\n", lado="B")
    compartida = tmp_path / "compartida"
    pen = tmp_path / "pen"
    pen.mkdir()
    codigo, salida, err = orden(capsys, monkeypatch, a, "socio", "renovar", "a.mate", "Socio",
                                f"--invitacion={pen}", respuestas=["si"])
    assert codigo == 0, err
    _correr(capsys, monkeypatch, b)  # b manda con la clave vieja
    (viaja,) = (compartida / "de-b").glob("*.json")
    salida, err = _correr(capsys, monkeypatch, a, "si")
    assert "¿Lo entrego?" not in salida and suma(a) == 0
    assert "1 mensaje firmado con otra clave" in err and "Si la renovaste VOS" in err
    assert viaja.exists() and rechazados(a) == {}
    (b / "b.mate").write_text(RECIBE, encoding="utf-8")  # (que no mande otro)
    codigo, salida, err = orden(capsys, monkeypatch, b, "socio", "aceptar", "b.mate", "Socio",
                                f"--invitacion={pen}", respuestas=["si"])
    assert codigo == 0 and "deja de valer" in salida, err
    salida, err = _correr(capsys, monkeypatch, b)
    assert "OJO: 1 mensaje que le habías mandado a Socio seguía en la carpeta" in err
    assert "tu socio NO lo recibió" in err and "mandarlo de nuevo" in err
    assert not viaja.exists()
    salida, err = _correr(capsys, monkeypatch, b)  # una sola vez
    assert "OJO" not in err and "Socios: no llegó nada nuevo de Socio." in salida
    salida, err = _correr(capsys, monkeypatch, a)
    assert "otra clave" not in err and rechazados(a) == {}


def test_renovar_el_que_habia_aceptado_cambia_de_lado_y_no_borra_lo_del_socio(
        tmp_path, capsys, monkeypatch):
    """Renueva el que era lado B: pasa a ser A y escribe en de-a, donde todavía está lo que
    su socio (el A de antes) dejó con la clave vieja. Eso NO es suyo: no lo saca. Lo saca,
    con aviso, el programa del que lo mandó cuando acepta la clave nueva."""
    a = negocio(tmp_path, "a", RECIBE + "enviar Mandar { n: 5 } a Caja\n")
    b = negocio(tmp_path, "b", RECIBE + "enviar Mandar { n: 7 } a Caja\n", lado="B")
    compartida = tmp_path / "compartida"
    pen = tmp_path / "pen"
    pen.mkdir()
    _correr(capsys, monkeypatch, a)  # el 5 de a, con la clave vieja, en de-a
    _correr(capsys, monkeypatch, b)  # b lo trae (espera el si) y deja su 7 en de-b
    (de_b,) = (compartida / "de-b").glob("*.json")
    assert sobres(compartida / "de-a") == []
    de_a = dejar(compartida / "de-a", sobre_de(2, lado="A"))  # otro de a, con la vieja
    codigo, salida, err = orden(capsys, monkeypatch, b, "socio", "renovar", "b.mate", "Socio",
                                f"--invitacion={pen}", respuestas=["si"])
    assert codigo == 0 and "1 mensaje tuyo que tu socio todavía no trajo" in salida, err
    assert mate.leer_socios(str(b / "b.mate"))[0]["Socio"]["lado"] == "A"
    (b / "b.mate").write_text(RECIBE, encoding="utf-8")
    salida, err = _correr(capsys, monkeypatch, b)
    assert "OJO: 1 mensaje que le habías mandado a Socio" in err and not de_b.exists()
    assert de_a.exists()  # lo de su socio sigue ahí
    (a / "a.mate").write_text(RECIBE, encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, a, "socio", "aceptar", "a.mate", "Socio",
                                f"--invitacion={pen}", respuestas=["si"])
    assert codigo == 0, err
    salida, err = _correr(capsys, monkeypatch, a, "si")
    assert "OJO: 1 mensaje que le habías mandado a Socio" in err and not de_a.exists()
    assert "otra clave" not in err and rechazados(a) == {}
    # (en b, lo único descartado es lo que esperaba su si con la clave vieja)
    (motivo,) = rechazados(b).values()
    assert "una clave que ya no se usa" in motivo


def test_una_invitacion_en_la_carpeta_compartida_frena_todo(tmp_path, capsys, monkeypatch):
    comprador, proveedor, compartida = _ensayo(tmp_path, capsys, monkeypatch)
    pen = tmp_path / "pen"
    pen.mkdir()
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "socio", "renovar",
                                "comprador.mate", "Proveedor", f"--invitacion={pen}",
                                respuestas=["si"])
    assert codigo == 0, err
    clave = mate.leer_socios(str(comprador / "comprador.mate"))[0]["Proveedor"]["clave"]
    invitacion = (pen / "invitacion-mate.txt").read_bytes()
    for donde, nombre in ((compartida, "invitacion-mate.txt"),
                          (compartida / "de-a", "Invitacion-Mate (1).TXT"),
                          (compartida / "de-b", "invitacion-mate-copia.txt.bak")):
        copia = donde / nombre
        copia.write_bytes(invitacion)
        # 'correr' se niega de los dos lados, y dice qué hacer.
        for negocio_ in (comprador, proveedor):
            salida, err = _correr(capsys, monkeypatch, negocio_, "si")
            assert "no mando ni recibo nada" in err and "hay una invitación" in err
            assert "lleva la clave ENTERA" in err and "socio renovar" in err
            assert clave not in salida + err
        assert sobres(compartida / "de-a") == []
        # 'aceptar' no la carga desde ahí (ni la borra), aunque el control coincida.
        codigo, salida, err = orden(
            capsys, monkeypatch, proveedor, "socio", "aceptar", "proveedor.mate", "Cliente",
            f"--invitacion={copia}", respuestas=["si"])
        assert codigo == 2 and "no cargo esa invitación" in err and "socio renovar" in err
        assert "Listo" not in salida and copia.exists() and clave not in salida + err
        assert mate.leer_socios(str(proveedor / "proveedor.mate"))[0]["Cliente"][
            "clave"] != clave
        copia.unlink()
    codigo, salida, err = orden(
        capsys, monkeypatch, proveedor, "socio", "aceptar", "proveedor.mate", "Cliente",
        f"--invitacion={compartida}", respuestas=["si"])  # (la carpeta, sin el archivo)
    assert codigo == 2 and "no cargo esa invitación" in err


def test_la_invitacion_tampoco_va_ni_viene_de_la_compartida_de_otro_socio(
        tmp_path, capsys, monkeypatch):
    fuente = RECIBE.replace("usar socio Socio acepta Dato",
                            "usar socio Socio acepta Dato\nusar socio Tercero acepta Dato")
    local = negocio(tmp_path, "local", fuente)
    de_otro = tmp_path / "con_otro"
    de_otro.mkdir()
    fichas = mate.leer_socios(str(local / "local.mate"))[0]
    fichas["Tercero"] = {"clave": OTRA_CLAVE, "lado": "A", "carpeta": str(de_otro),
                      "estrenado": False}
    mate.guardar_socios(str(local / "local.mate"), fichas)
    for destino in (de_otro, tmp_path / "compartida"):
        codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "renovar",
                                    "local.mate", "Socio", f"--invitacion={destino}",
                                    respuestas=["si"])
        assert codigo == 2 and "no va en la carpeta compartida" in err
        assert not (destino / "invitacion-mate.txt").exists()
    assert mate.leer_socios(str(local / "local.mate"))[0]["Socio"]["clave"] == CLAVE
    # Y una invitación que alguien dejó en la carpeta que se comparte con OTRO no se carga.
    pen = tmp_path / "pen"
    pen.mkdir()
    mate.escribir_invitacion(str(pen / "invitacion-mate.txt"),
                             mate.nueva_clave_de_socio())
    (de_otro / "invitacion-mate.txt").write_bytes((pen / "invitacion-mate.txt").read_bytes())
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "aceptar", "local.mate",
                                "Socio", f"--invitacion={de_otro}", respuestas=["si"])
    assert codigo == 2 and "no cargo esa invitación" in err
    assert (de_otro / "invitacion-mate.txt").exists()
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "aceptar", "local.mate",
                                "Socio", f"--invitacion={pen}", respuestas=["si"])
    assert codigo == 0, err  # (desde el pendrive, sí)


def test_buzon_no_aconseja_reintentar_a_mano_lo_de_un_socio(lugar, capsys, monkeypatch):
    local, compartida = lugar
    dejar(compartida / "de-b", sobre_de(1))
    orden(capsys, monkeypatch, local, "correr", "local.mate", respuestas=["no"])
    assert len(rechazados(local)) == 1
    codigo, salida, _ = orden(capsys, monkeypatch, local, "buzon", "local.mate")
    renglon = next(r for r in salida.splitlines() if "Rechazados:" in r)
    assert "movelo a la carpeta de arriba" not in renglon
    assert "no se reintentan a mano" in renglon and "pedile a tu socio" in renglon
    # Con uno del buzón común al lado, cada consejo va con lo suyo.
    (local / "local.buzon" / "rechazados" / "0-roto.json").write_text("{", encoding="utf-8")
    codigo, salida, _ = orden(capsys, monkeypatch, local, "buzon", "local.mate")
    renglon = next(r for r in salida.splitlines() if "Rechazados:" in r)
    assert "movelo a la carpeta de arriba" in renglon and "los que empiezan con socio-" in renglon


def test_un_sobre_que_ahora_no_se_puede_abrir_no_se_da_por_basura(lugar, capsys, monkeypatch):
    """En Windows el sincronizador o el antivirus pueden tener tomado un archivo un rato:
    no es "una cosa que no es un sobre... sacalo a mano"."""
    local, compartida = lugar
    tomado = dejar(compartida / "de-b", sobre_de(1))
    de_verdad = mate.abrir_sin_seguir

    def abrir(ruta, *a, **k):
        if os.path.basename(str(ruta)) == tomado.name:
            raise PermissionError(13, "lo tiene otro proceso")
        return de_verdad(ruta, *a, **k)

    monkeypatch.setattr(mate, "abrir_sin_seguir", abrir)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert codigo == 0 and "1 archivo que ahora no se puede abrir" in err
    assert "No lo borres" in err and "Sacalo a mano" not in err
    assert "no es un sobre" not in err and tomado.exists() and rechazados(local) == {}
    monkeypatch.setattr(mate, "abrir_sin_seguir", de_verdad)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert suma(local) == 1  # en la corrida siguiente entra


def test_dejar_en_la_compartida_insiste_y_limpia_provisorios_viejos(lugar, capsys,
                                                                    monkeypatch):
    local, compartida = lugar
    (local / "local.mate").write_text(RECIBE + "enviar Mandar { n: 5 } a Caja\n",
                                      encoding="utf-8")
    huerfano = compartida / "de-a" / "00000009-aaaaaaaa.123-abcd.json.tmp"
    huerfano.write_text("{", encoding="utf-8")
    reciente = compartida / "de-a" / "00000008-aaaaaaaa.123-abcd.json.tmp"
    reciente.write_text("{", encoding="utf-8")
    viejo = os.path.getmtime(huerfano) - 2 * mate.ESPERA_DE_UN_ROTO
    os.utime(huerfano, (viejo, viejo))
    de_verdad, fallas = os.replace, []

    def reemplazar(origen, destino, *a, **k):
        if str(destino).startswith(str(compartida)) and len(fallas) < 2:
            fallas.append(destino)
            raise PermissionError(13, "lo tiene el sincronizador")
        return de_verdad(origen, destino, *a, **k)

    monkeypatch.setattr(mate.os, "replace", reemplazar)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and len(fallas) == 2 and "no pude dejar" not in err
    assert "dejé 1 mensaje para Socio" in salida and len(sobres(compartida / "de-a")) == 1
    assert not huerfano.exists() and reciente.exists()


def test_invitar_muestra_la_orden_completa_y_el_aviso_de_ensayo_es_corto(
        tmp_path, capsys, monkeypatch):
    local = negocio(tmp_path, "local", RECIBE, clave=None)
    pen = tmp_path / "pen"
    pen.mkdir()
    codigo, salida, err = orden(
        capsys, monkeypatch, local, "socio", "invitar", "local.mate", "Socio",
        f"--carpeta={tmp_path / 'compartida'}", f"--invitacion={pen}")
    assert codigo == 0, err
    completa = f"{mate.orden_para_esta_carpeta()} socio aceptar su_programa.mate Cliente"
    assert str(RAIZ / "mate.py") in completa and completa in salida
    assert "HASTA QUE TU SOCIO" not in salida  # (eso es de 'renovar')
    comprador, proveedor, compartida = _ensayo(tmp_path, capsys, monkeypatch)
    salida, err = _correr(capsys, monkeypatch, comprador)
    (aviso,) = [r for r in err.splitlines() if "ENSAYO" in r]
    assert len(aviso) < 200 and "socio renovar" in aviso and "mate.py" not in aviso


def test_una_corrida_sin_nada_de_socios_lo_dice(tmp_path, capsys, monkeypatch):
    comprador, proveedor, compartida = _ensayo(tmp_path, capsys, monkeypatch)
    salida, err = _correr(capsys, monkeypatch, proveedor)  # antes que el comprador
    assert "Socios: no llegó nada nuevo de Cliente." in salida
    salida, err = _correr(capsys, monkeypatch, comprador)
    assert "dejé 1 mensaje para Proveedor" in salida and "no llegó nada nuevo" not in salida
    salida, err = _correr(capsys, monkeypatch, comprador)  # dos veces seguidas
    assert "Socios: no llegó nada nuevo de Proveedor." in salida
    salida, err = _correr(capsys, monkeypatch, proveedor)  # llega, y queda esperando el si
    assert "no llegó nada nuevo" not in salida and "espera tu si" in err
    salida, err = _correr(capsys, monkeypatch, proveedor)
    assert "no llegó nada nuevo" not in salida and "espera tu si" in err
    # Sin clave, o con la carpeta que no se ve, no se dice "nada nuevo": se avisa lo otro.
    compartida.rename(tmp_path / "afuera")
    salida, err = _correr(capsys, monkeypatch, comprador)
    assert "no llegó nada nuevo" not in salida and "no veo la carpeta compartida" in err


def test_del_ensayo_a_un_socio_de_verdad_los_pasos_avisan_de_la_memoria(
        tmp_path, capsys, monkeypatch):
    codigo, impreso, err = orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")
    base = tmp_path / "ensayo_de_socios"
    comprador, proveedor, compartida = (base / n for n in
                                        ("comprador", "proveedor", "compartida"))
    final = impreso.split("PARA TRABAJAR CON UN SOCIO DE VERDAD")[1]
    assert "se acuerdan del ensayo" in final and "A-17" in final
    assert "ninguno corra su programa" in final
    paso = next(r.strip() for r in final.splitlines() if r.strip().endswith("--olvidar"))
    assert re.fullmatch(r"(?:python3?|py) '.+' correr comprador\.mate --olvidar", paso)
    _correr(capsys, monkeypatch, comprador)
    _correr(capsys, monkeypatch, proveedor, "si")
    de_verdad, pen = tmp_path / "de_verdad", tmp_path / "pen"
    de_verdad.mkdir()
    pen.mkdir()
    assert orden(capsys, monkeypatch, comprador, "socio", "renovar", "comprador.mate",
                 "Proveedor", f"--carpeta={de_verdad}", f"--invitacion={pen}",
                 respuestas=["si"])[0] == 0
    assert orden(capsys, monkeypatch, proveedor, "socio", "aceptar", "proveedor.mate",
                 "Cliente", f"--carpeta={de_verdad}", f"--invitacion={pen}",
                 respuestas=["si"])[0] == 0
    salida, err = _correr(capsys, monkeypatch, comprador)  # sin --olvidar no manda nada
    assert sobres(de_verdad / "de-a") == []
    codigo, salida, err = orden(capsys, monkeypatch, comprador, "correr", "comprador.mate",
                                "--olvidar")
    assert codigo == 0 and "dejé 1 mensaje para Proveedor" in salida
    (pedido,) = sobres(de_verdad / "de-a")
    assert pedido["socio"]["numero"] == 1 and "ENSAYO" not in err


def test_verificar_sigue_el_texto_del_socio_hasta_otro_agente_que_usa_la_ia(
        tmp_path, capsys, monkeypatch):
    (tmp_path / "p.mate").write_text("""\
mensaje Pedido { producto: texto }
mensaje Pasar { texto: texto }
mensaje Nada { n: numero }
usar socio Socio acepta Pedido
agente Otro {
    al recibir Pasar como s { mostrar(consultar_ia("Sos vendedor", s.texto)) }
}
agente Aparte {
    al recibir Nada como n { mostrar(consultar_ia("Sos vendedor", "hola")) }
}
agente Medio {
    al recibir Pasar como s { enviar Pasar { texto: s.texto } a Otro }
}
agente Ventas {
    al recibir Pedido como p { enviar Pasar { texto: p.producto } a Medio }
}
""", encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, tmp_path, "verificar", "p.mate")
    assert codigo == 0 and "sin errores" in salida
    assert "Ventas recibe Pedido del socio Socio y nombra a Otro, que consulta a la IA" in err
    assert "Aparte" not in err and err.count("aviso:") == 1


def test_el_resumen_no_dice_que_estan_en_rechazados_los_que_no_se_guardaron(
        lugar, capsys, monkeypatch):
    local, compartida = lugar
    monkeypatch.setattr(mate, "MAX_RECHAZADOS_DE_SOCIO", 3)
    for n in range(1, 8):
        dejar(compartida / "de-b", sobre_de(n, firmar=False), f"basura-{n}.json")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert len(rechazados(local)) == 3
    assert "Socios: 7 no se entregaron: 3 quedaron en " in salida
    assert "de los otros 4 no se guardó copia" in salida
    dejar(compartida / "de-b", sobre_de(9, firmar=False), "basura-9.json")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert "Socios: 1 no se entregó: 0 quedaron en " in salida
    assert "de el otro no se guardó copia" in salida


# ── 0.8.1 ──
def test_socio_carpeta_cambia_solo_la_carpeta_y_la_clave_queda(tmp_path, capsys, monkeypatch):
    """El pendrive pasó de E: a F:: se cambia la carpeta sin renovar la clave, y lo que
    estaba por salir sale a la carpeta nueva."""
    local = negocio(tmp_path, "local", RECIBE + "enviar Mandar { n: 5 } a Caja\n",
                    antes=[{"huella": "0a1b2c3d", "lado": "B"}])
    vieja, nueva = tmp_path / "compartida", tmp_path / "pendrive_en_f"
    vieja.rename(nueva)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and "no veo la carpeta compartida con Socio" in err
    # El aviso dice qué hacer, con la orden lista para copiar, y sin "?." al final.
    aviso = " ".join(err.split())
    assert "Qué hacer:" in aviso and "la clave no cambia" in aviso
    assert "socio carpeta local.mate Socio --carpeta=F:\\Compartida" in aviso
    assert "?." not in err and "?. " not in salida
    (por_salir,) = de_socio(local)["por_salir"]
    antes = mate.leer_socios(str(local / "local.mate"))[0]["Socio"]
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Socio", f"--carpeta={nueva}")
    assert (codigo, err) == (0, "")
    assert "La clave NO cambió" in salida and str(nueva) in salida and str(vieja) in salida
    assert f"control {mate.control_de_socio(CLAVE)}" in salida and CLAVE not in salida
    despues = mate.leer_socios(str(local / "local.mate"))[0]["Socio"]
    assert despues == dict(antes, carpeta=str(nueva))
    assert despues["clave"] == CLAVE and despues["lado"] == "A" and despues["antes"]
    assert de_socio(local)["por_salir"] == [por_salir]  # la cuenta no se tocó
    (local / "local.mate").write_text(RECIBE, encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and "dejé 1 mensaje para Socio" in salida
    assert "no veo la carpeta" not in err
    (salido,) = sobres(nueva / "de-a")
    assert salido == por_salir  # firmado con la misma clave, con el mismo número
    # y del otro lado se sigue recibiendo: llega uno firmado con la clave de siempre
    dejar(nueva / "de-b", sobre_de(1))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert "anotado 1" in salida and suma(local) == 1


def test_socio_carpeta_pregunta_si_no_se_la_dicen_y_no_cambia_nada_si_algo_falta(
        tmp_path, capsys, monkeypatch):
    local = negocio(tmp_path, "local", RECIBE)
    archivo = local / "local.socios.json"
    original = archivo.read_bytes()
    nueva = tmp_path / "otra"
    # sin la carpeta y sin teclado: no cambia nada y dice cómo se escribe
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Socio")
    assert codigo == 2 and "falta la carpeta compartida" in err
    assert "socio carpeta local.mate Socio --carpeta=" in err
    assert str(tmp_path / "compartida") in salida  # muestra la que tiene anotada
    # una carpeta que no existe
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Socio", f"--carpeta={nueva}")
    assert codigo == 2 and "no encuentro la carpeta" in err
    # la del programa, o una con un programa adentro, no sirven de carpeta compartida
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Socio", f"--carpeta={local}")
    assert codigo == 2 and "no uso esa carpeta" in err
    # no toca la clave: no lleva --invitacion ni --dictar
    nueva.mkdir()
    for opcion in (f"--invitacion={tmp_path}", "--dictar"):
        codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                    "local.mate", "Socio", f"--carpeta={nueva}", opcion)
        assert codigo == 2 and "no toca la clave" in err
    assert archivo.read_bytes() == original and list(nueva.iterdir()) == []
    # preguntando: se contesta la ruta, y queda armada (de-a, de-b y el LEEME)
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Socio", respuestas=[f'"{nueva}"'])
    assert (codigo, err) == (0, "") and "¿Cuál es la carpeta que compartís con Socio?" in salida
    assert mate.leer_socios(str(local / "local.mate"))[0]["Socio"]["carpeta"] == str(nueva)
    assert sorted(p.name for p in nueva.iterdir()) == ["LEEME-mate.txt", "de-a", "de-b"]
    # la misma de nuevo: lo dice y no hace nada
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Socio", f"--carpeta={nueva}")
    assert codigo == 0 and "ya era esa" in salida
    # sin clave cargada no hay carpeta que cambiar
    sin_clave = negocio(tmp_path, "nuevo", RECIBE, clave=None)
    codigo, salida, err = orden(capsys, monkeypatch, sin_clave, "socio", "carpeta",
                                "nuevo.mate", "Socio", f"--carpeta={nueva}")
    assert codigo == 1 and "no hay ninguna clave cargada con Socio" in err
    assert "socio invitar nuevo.mate Socio" in err and "socio aceptar nuevo.mate Socio" in err
    assert not (sin_clave / "nuevo.socios.json").exists()
    # la ayuda de la orden la nombra
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio")
    assert codigo == 2 and "socio carpeta comprador.mate Proveedor --carpeta=" in err


def test_socio_carpeta_no_usa_la_carpeta_de_otro_socio(tmp_path, capsys, monkeypatch):
    fuente = ("mensaje Dato { n: numero }\nusar socio Uno acepta Dato\n"
              "usar socio Dos acepta Dato\nagente Caja { al recibir Dato como d { } }\n")
    local = tmp_path / "local"
    local.mkdir()
    (local / "local.mate").write_text(fuente, encoding="utf-8")
    con_uno, con_dos = tmp_path / "con_uno", tmp_path / "con_dos"
    con_uno.mkdir()
    con_dos.mkdir()
    mate.guardar_socios(str(local / "local.mate"), {
        "Uno": {"clave": CLAVE, "lado": "A", "carpeta": str(con_uno), "estrenado": False},
        "Dos": {"clave": OTRA_CLAVE, "lado": "A", "carpeta": str(con_dos),
                "estrenado": False}})
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Dos", f"--carpeta={con_uno}")
    assert codigo == 2 and "ya es la que compartís con Uno" in err
    fichas = mate.leer_socios(str(local / "local.mate"))[0]
    assert fichas["Dos"]["carpeta"] == str(con_dos) and fichas["Uno"]["clave"] == CLAVE


@pytest.mark.parametrize("nombre", [
    "desktop.ini", "Desktop.ini", "Thumbs.db", "thumbs.db", "ehthumbs.db", ".DS_Store",
    "._00000001-00000000.json", "._.DS_Store", ".dropbox", "~$pedido.docx", ".localized",
])
def test_los_archivos_del_sistema_en_la_compartida_se_ignoran_en_silencio(
        lugar, capsys, monkeypatch, nombre):
    local, compartida = lugar
    entrada = compartida / "de-b"
    (entrada / nombre).write_bytes(b"\x00\x05\x16\x07 cosas del sistema")
    dejar(entrada, sobre_de(1))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert codigo == 0 and "anotado 1" in salida and suma(local) == 1
    assert (entrada / nombre).read_bytes() == b"\x00\x05\x16\x07 cosas del sistema"
    assert rechazados(local) == {}
    for frase in ("no es un sobre", "no son sobres", "Sacalo a mano", "no se entiende",
                  "no se puede abrir"):
        assert frase not in err + salida, frase
    # y en las corridas siguientes tampoco dice nada
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and "Sacalo a mano" not in err and "no se entiende" not in err


def test_lo_que_no_es_del_sistema_se_sigue_avisando(lugar, capsys, monkeypatch):
    local, compartida = lugar
    entrada = compartida / "de-b"
    (entrada / "desktop.ini").write_text("[.ShellClassInfo]", encoding="utf-8")
    (entrada / "foto.jpg").write_bytes(b"\xff\xd8")
    (entrada / "desktop.ini.json").write_text("no soy json", encoding="utf-8")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0 and "hay 1 cosa que no es un sobre" in err
    assert "1 archivo que todavía no se entiende" in err
    # Algo con la forma de un sobre nunca cuenta como archivo del sistema.
    assert not mate.es_archivo_de_sistema("00000001-00000000.json")
    assert mate.es_archivo_de_sistema("DESKTOP.INI") and mate.es_archivo_de_sistema("._x")
    assert not mate.es_archivo_de_sistema("pedido.json")
    assert not mate.es_archivo_de_sistema(".json") and not mate.es_archivo_de_sistema("a.ini")


def test_un_numero_que_no_entra_en_pantalla_se_rechaza_antes_de_preguntar(lugar, capsys,
                                                                         monkeypatch):
    local, compartida = lugar
    enorme = 10 ** 70  # 71 cifras: en "¿Lo entrego?" se veía recortado
    dejar(compartida / "de-b", sobre_de(1, {"tipo": "Dato", "campos": {
        "n": enorme, "nota": "hola"}}))
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate",
                                respuestas=["si"])
    assert codigo == 0 and "¿Lo entrego?" not in salida and suma(local) == 0
    (motivo,) = rechazados(local).values()
    assert "trae un número de más de 60 cifras, que no entra en pantalla" in motivo
    assert "..." not in salida
    # Al socio le vuelve la falla de la lista cerrada, sin el número.
    (vuelta,) = sobres(compartida / "de-a")
    assert vuelta["clase"] == "falla" and vuelta["motivo"] == "contrato"
    assert str(enorme) not in json.dumps(vuelta)
    # El tope es por lo que se ve: 60 letras entran, 61 no. También adentro de una lista,
    # negativo o con decimales.
    def entra(valor):
        return mate.no_entra_de_socio({"tipo": "Dato", "campos": {"n": valor}})

    assert entra(10 ** 59) is None and entra(-(10 ** 58)) is None and entra(0.1 + 0.2) is None
    assert entra(35000) is None and entra(3.5) is None and entra(verdadero := True) is None
    for malo in (10 ** 60, -(10 ** 59), [1, [10 ** 60]], {"a": 10 ** 65}, 1e300):
        assert "no entra en pantalla" in entra(malo), malo
    # Lo que se muestra de un número que sí entra es el número entero, sin recortar.
    assert mate.valor_ajeno(10 ** 59) == str(10 ** 59)


def test_un_numero_que_no_entra_en_pantalla_tampoco_sale(tmp_path, capsys, monkeypatch):
    fuente = RECIBE.replace("n: numero desde 1 hasta 100", "n: numero") \
        + "enviar Mandar { n: 1" + "0" * 70 + " } a Caja\n"
    local = negocio(tmp_path, "local", fuente)
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert "no entra en pantalla" in err + salida
    assert sobres(tmp_path / "compartida" / "de-a") == []


def test_un_sobre_de_socios_en_el_buzon_local_dice_que_es_eso(tmp_path):
    de_socios = sobre_de(1)
    with pytest.raises(mate.NoSeEntrega) as info:
        mate.revisar_sobre(de_socios)
    motivo = str(info.value)
    assert "es un sobre firmado de otro negocio" in motivo and "buzón local" in motivo
    assert "carpeta compartida" in motivo and "versión más nueva" not in motivo
    # Entre negocios ese mismo sobre vale.
    mate.revisar_sobre(de_socios, hasta=mate.VERSION_DE_SOBRE_DE_SOCIO)
    # Uno de una versión que todavía no existe sigue diciendo "versión más nueva".
    for futuro in (dict(de_socios, mate_buzon=3), {k: v for k, v in dict(
            de_socios, mate_buzon=2).items() if k not in ("firma", "socio")}):
        with pytest.raises(mate.NoSeEntrega) as info:
            mate.revisar_sobre(futuro)
        assert "versión más nueva" in str(info.value)


def test_ejemplo_14_el_no_del_proveedor_deja_el_pedido_rechazado_y_no_trabado(
        tmp_path, capsys, monkeypatch):
    """La ida y vuelta de verdad: el proveedor contesta "no", y al comprador le llega el
    aviso. El pedido queda rechazado, el programa dice qué hacer, y no lo manda de nuevo."""
    orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")
    base = tmp_path / "ensayo_de_socios"
    comprador, proveedor, compartida = (base / n for n in
                                        ("comprador", "proveedor", "compartida"))

    def pedido(cual="A-17"):
        return memoria(comprador)["agentes"]["Compras"]["estado"]["pedidos"][cual]

    _correr(capsys, monkeypatch, comprador)
    assert pedido()["estado"] == "pedido"
    salida, err = _correr(capsys, monkeypatch, proveedor, "no")
    assert "¿Lo entrego?" in salida and _stock_o_nada(proveedor) in (None, 40)
    # Al comprador le llega el aviso de falla: pasa por su si, y el 'al fallar' lo anota.
    salida, err = _correr(capsys, monkeypatch, comprador, "si")
    assert "avisa que NO atendió" in salida and "el dueño lo descartó" in salida
    assert "Pedido A-17: el proveedor NO lo atendió. Motivo: el dueño lo descartó." in salida
    assert "RECHAZADO" in salida and "Qué hacer: llamá al proveedor" in salida
    assert "otra vez" in salida and "enviar Pedir" in salida
    assert pedido()["estado"] == "rechazado"
    # Las corridas siguientes lo recuerdan, no preguntan por confirmarlo y no mandan nada.
    antes = len(sobres(compartida / "de-a"))
    salida, err = _correr(capsys, monkeypatch, comprador, "si")
    assert "El pedido A-17 quedó RECHAZADO" in salida and "¿Confirmás" not in salida
    assert len(sobres(compartida / "de-a")) == antes and pedido()["estado"] == "rechazado"
    # Con otro número de pedido, como dice el aviso, sale de nuevo.
    programa = comprador / "comprador.mate"
    texto = programa.read_text(encoding="utf-8-sig")
    assert texto.count('pedido: "A-17"') == 1
    programa.write_text(texto.replace('pedido: "A-17"', 'pedido: "A-18"'), encoding="utf-8")
    salida, err = _correr(capsys, monkeypatch, comprador)
    assert "dejé 1 mensaje para Proveedor" in salida and pedido("A-18")["estado"] == "pedido"
    assert pedido("A-17")["estado"] == "rechazado"


def _stock_o_nada(proveedor):
    estado = memoria(proveedor).get("agentes", {}).get("Ventas", {}).get("estado", {})
    return estado.get("stock", {}).get("yerba")


def test_ejemplo_14_si_el_programa_del_proveedor_falla_el_pedido_queda_rechazado(
        tmp_path, capsys, monkeypatch):
    orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")
    base = tmp_path / "ensayo_de_socios"
    comprador, proveedor = base / "comprador", base / "proveedor"
    programa = proveedor / "proveedor.mate"
    texto = programa.read_text(encoding="utf-8-sig")
    renglon = "        sea total = precio * p.cantidad\n"
    assert texto.count(renglon) == 1
    programa.write_text(texto.replace(
        renglon, renglon + '        si total >= 0 { fallar "se rompió la lista" }\n'),
        encoding="utf-8")
    assert orden(capsys, monkeypatch, proveedor, "verificar", "proveedor.mate")[0] == 0
    _correr(capsys, monkeypatch, comprador)
    codigo, salida, err = orden(capsys, monkeypatch, proveedor, "correr", "proveedor.mate",
                                respuestas=["si"])
    assert "¿Lo entrego?" in salida and "se rompió la lista" in salida + err
    salida, err = _correr(capsys, monkeypatch, comprador, "si")
    assert "Motivo: el programa de tu socio falló al atenderlo." in salida
    assert "se rompió la lista" not in salida + err  # el texto del error no viaja
    estado = memoria(comprador)["agentes"]["Compras"]["estado"]["pedidos"]["A-17"]
    assert estado["estado"] == "rechazado"


def test_nuevo_socio_y_el_manual_dicen_que_se_le_pasa_al_otro_negocio_y_que_nunca(
        tmp_path, capsys, monkeypatch):
    codigo, impreso, err = orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")
    assert codigo == 0
    final = impreso.split("PARA TRABAJAR CON UN SOCIO DE VERDAD")[1]
    se_pasa, nunca = final.split("QUÉ SE LE PASA AL OTRO NEGOCIO")[1].split(
        "QUÉ NO SE LE PASA NUNCA")
    for frase in ("proveedor.mate y trato.mate", "comprador.mate y trato.mate",
                  "la carpeta 'mate' entera", "socio aceptar"):
        assert frase in se_pasa, frase
    assert ".socios.json" not in se_pasa and "memoria" not in se_pasa
    for frase in ("comprador.socios.json y proveedor.socios.json", "la clave",
                  ".memoria.json", ".bitacora.txt", ".buzon", "invitacion-mate.txt",
                  "nunca", "por mail"):
        assert frase in nunca, frase
    # la orden para cambiar solo la carpeta, lista para copiar en PowerShell
    paso = next(r.strip() for r in final.splitlines() if " socio carpeta " in r)
    assert re.fullmatch(r"(?:python3?|py) '.+' socio carpeta comprador\.mate Proveedor "
                        r"--carpeta='F:\\Compartida'", paso), paso
    assert max(len(r) for r in final.splitlines()
               if "'" not in r) <= 100  # (los que llevan una ruta pueden ser más largos)
    # Lo que dice que NO se pasa es lo que de verdad queda en cada carpeta después de usarla.
    base = tmp_path / "ensayo_de_socios"
    _correr(capsys, monkeypatch, base / "comprador")
    _correr(capsys, monkeypatch, base / "proveedor", "si")
    for negocio_ in ("comprador", "proveedor"):
        secretos = sorted(p.name for p in (base / negocio_).iterdir()
                          if not p.name.endswith(".mate"))
        assert secretos and all(
            n.endswith((".socios.json", ".memoria.json", ".bitacora.txt", ".buzon"))
            for n in secretos), secretos
    leeme = " ".join((RAIZ / "README.md").read_text(encoding="utf-8").split())
    socios = leeme.split("### Dos negocios que se hablan: los socios")[1].split(" ### ")[0]
    for frase in ("Qué se le pasa al otro negocio para que arranque, y qué no se pasa nunca",
                  "`proveedor.mate` y `trato.mate`", "No se pasa **nunca**",
                  "`comprador.socios.json` y `proveedor.socios.json`", "`.memoria.json`",
                  "`.bitacora.txt`", "`.buzon`", "socio carpeta comprador.mate Proveedor",
                  "`desktop.ini`", "`Thumbs.db`", "`.DS_Store`", "**rechazado**",
                  "números de hasta 60 cifras"):
        assert frase in socios, frase
    ayuda = mate.texto_de_ayuda()
    assert "socio carpeta comprador.mate Proveedor --carpeta=" in ayuda
    assert max(len(r) for r in ayuda.splitlines()) <= 100
    assert "invitar|aceptar|renovar|cifrar|quitar|carpeta" in mate.__doc__



# ── correcciones de la revisión de la 0.8.1 ──
def test_el_que_hacer_de_un_pedido_rechazado_manda_al_renglon_que_existe(
        tmp_path, capsys, monkeypatch):
    """El aviso decía "en el último renglón del programa": ahí hay una llave de una prueba,
    y abajo del pedido hay 'enviar Pedir' de pruebas. Ahora manda a buscar el número del
    pedido, que figura en un solo renglón, y siguiendo eso al pie de la letra sale."""
    codigo, impreso, err = orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")
    base = tmp_path / "ensayo_de_socios"
    comprador, proveedor, compartida = (base / n for n in
                                        ("comprador", "proveedor", "compartida"))
    programa = comprador / "comprador.mate"
    renglones = programa.read_text(encoding="utf-8-sig").splitlines()
    manual = (RAIZ / "README.md").read_text(encoding="utf-8")
    ejemplo = (RAIZ / "ejemplos" / "14_comprador.mate").read_text(encoding="utf-8")
    for texto in ("\n".join(renglones), impreso, manual, ejemplo):
        assert "último renglón del programa" not in texto
        assert "último renglón de comprador.mate" not in " ".join(texto.split())
        assert "último renglón de `comprador.mate`" not in " ".join(texto.split())
    # Lo que hay de verdad en el archivo: el último renglón no es el pedido, hay varios
    # 'enviar Pedir', y el número A-17 está en uno solo, que es el del programa.
    assert not renglones[-1].startswith("enviar Pedir")
    assert sum(r.strip().startswith("enviar Pedir") for r in renglones) > 5
    (con_el_numero,) = [r for r in renglones if "A-17" in r]
    assert con_el_numero.startswith('enviar Pedir { pedido: "A-17"')
    que_dice = " ".join(impreso.split())
    assert "buscando A-17" in que_dice and "'enviar Pedir'" in que_dice
    assert "de las pruebas" in que_dice
    assert "buscando `A-17`" in manual and "son de las pruebas" in " ".join(manual.split())
    # La vuelta: el proveedor dice que no, y el comprador hace lo que dice el aviso.
    _correr(capsys, monkeypatch, comprador)
    _correr(capsys, monkeypatch, proveedor, "no")
    salida, err = _correr(capsys, monkeypatch, comprador, "si")
    (que_hacer,) = [r for r in salida.splitlines() if r.startswith("Qué hacer:")]
    assert "buscá A-17 (menú Edición, Buscar)" in que_hacer
    assert "el que empieza con 'enviar Pedir'" in que_hacer and "A-17-b" in que_hacer
    programa.write_text("\n".join(
        r.replace("A-17", "A-17-b") if "A-17" in r else r for r in renglones) + "\n",
        encoding="utf-8")
    antes = len(sobres(compartida / "de-a"))
    salida, err = _correr(capsys, monkeypatch, comprador)
    assert "dejé 1 mensaje para Proveedor" in salida
    assert len(sobres(compartida / "de-a")) == antes + 1
    pedidos = memoria(comprador)["agentes"]["Compras"]["estado"]["pedidos"]
    assert pedidos["A-17-b"]["estado"] == "pedido" and pedidos["A-17"]["estado"] == "rechazado"
    # Y la vuelta con el número nuevo anda entera.
    _correr(capsys, monkeypatch, proveedor, "si")
    salida, err = _correr(capsys, monkeypatch, comprador, "si")
    assert "Pedido A-17-b: 10 de yerba" in salida
    # El recordatorio del rechazado también manda al mismo lugar.
    programa.write_text("\n".join(renglones) + "\n", encoding="utf-8")
    salida, err = _correr(capsys, monkeypatch, comprador)
    assert "El pedido A-17 quedó RECHAZADO" in salida
    assert "buscá A-17 (menú Edición, Buscar)" in salida and "último renglón" not in salida


def test_ejemplo_14_el_no_a_un_aviso_de_falla_no_deja_el_pedido_esperando_callado(
        tmp_path, capsys, monkeypatch):
    orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")
    base = tmp_path / "ensayo_de_socios"
    comprador, proveedor = base / "comprador", base / "proveedor"
    _correr(capsys, monkeypatch, comprador)
    _correr(capsys, monkeypatch, proveedor, "no")
    # La pregunta de un aviso de falla dice qué pasa con "no", y el "no" lo repite.
    salida, err = _correr(capsys, monkeypatch, comprador, "no")
    assert "avisa que NO atendió" in salida
    assert "Es un aviso, no un pedido nuevo" in salida
    assert "Con no, tu programa NO se entera" in salida
    assert "Tu programa no se enteró del aviso" in salida
    assert "tu socio recibe el aviso" not in salida
    estado = memoria(comprador)["agentes"]["Compras"]["estado"]["pedidos"]["A-17"]
    assert estado["estado"] == "pedido"
    # Las corridas siguientes ya no son mudas: el pedido que espera se nombra cada vez.
    for _ in range(2):
        salida, err = _correr(capsys, monkeypatch, comprador)
        assert "El pedido A-17 ya está hecho y espera la cotización del proveedor" in salida
        assert "hablá con él" in salida and "otro número de pedido" in salida


def test_ejemplo_14_el_no_a_la_cotizacion_tampoco_deja_el_pedido_callado(
        tmp_path, capsys, monkeypatch):
    orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")
    base = tmp_path / "ensayo_de_socios"
    comprador, proveedor = base / "comprador", base / "proveedor"
    salida, err = _correr(capsys, monkeypatch, comprador)
    assert "espera la cotización" not in salida  # recién sale: todavía no hay qué recordar
    _correr(capsys, monkeypatch, proveedor, "si")
    salida, err = _correr(capsys, monkeypatch, comprador, "no")
    assert "te manda Cotizacion" in salida and "tu socio recibe el aviso" in salida
    assert "Es un aviso, no un pedido nuevo" not in salida  # eso es solo de las fallas
    salida, err = _correr(capsys, monkeypatch, comprador)
    assert "El pedido A-17 ya está hecho y espera la cotización del proveedor" in salida
    assert "¿Confirmás" not in salida


def test_ejemplo_14_un_pedido_confirmando_tambien_se_recuerda(tmp_path, capsys, monkeypatch):
    orden(capsys, monkeypatch, tmp_path, "nuevo", "socio")
    base = tmp_path / "ensayo_de_socios"
    comprador, proveedor = base / "comprador", base / "proveedor"
    _correr(capsys, monkeypatch, comprador)
    _correr(capsys, monkeypatch, proveedor, "si")
    _correr(capsys, monkeypatch, comprador, "si")
    salida, err = _correr(capsys, monkeypatch, comprador, "si")  # ¿Confirmás...? si
    assert "¿Confirmás" in salida and "espera el aviso del proveedor" not in salida
    salida, err = _correr(capsys, monkeypatch, comprador)
    assert "El pedido A-17 ya está confirmado de tu lado y espera el aviso" in salida
    _correr(capsys, monkeypatch, proveedor, "si")
    salida, err = _correr(capsys, monkeypatch, comprador, "si")
    assert "Pedido A-17: confirmado por el proveedor." in salida
    salida, err = _correr(capsys, monkeypatch, comprador)
    assert "espera" not in salida and "RECHAZADO" not in salida


def test_socio_carpeta_avisa_cuantos_mensajes_propios_quedaron_en_la_carpeta_de_antes(
        tmp_path, capsys, monkeypatch):
    local = negocio(tmp_path, "local", RECIBE + "enviar Mandar { n: 5 } a Caja\n")
    vieja, nueva = tmp_path / "compartida", tmp_path / "otra_carpeta"
    nueva.mkdir()
    orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert len(sobres(vieja / "de-a")) == 1
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Socio", f"--carpeta={nueva}")
    assert (codigo, err) == (0, "")
    dicho = " ".join(salida.split())
    assert "OJO: en la carpeta de antes quedó 1 mensaje tuyo que tu socio todavía no trajo" \
        in dicho
    assert "Qué hacer: pedile a tu socio que corra su programa UNA vez más" in dicho
    assert "otro número de pedido" in dicho and "buzon" in dicho
    assert len(sobres(vieja / "de-a")) == 1 and sobres(nueva / "de-a") == []  # no muda nada
    # Con dos, en plural. Y de vuelta a una carpeta sin nada atrás, no dice OJO.
    dejar(nueva / "de-a", sobre_de(7))
    dejar(nueva / "de-a", sobre_de(8))
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Socio", f"--carpeta={vieja}")
    assert "quedaron 2 mensajes tuyos" in " ".join(salida.split())
    tercera = tmp_path / "tercera"
    tercera.mkdir()
    (vieja / "de-a").rename(tmp_path / "sacados")
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Socio", f"--carpeta={tercera}")
    assert codigo == 0 and "OJO" not in salida


def test_socio_carpeta_no_asusta_si_es_la_misma_carpeta_por_otro_camino(
        tmp_path, capsys, monkeypatch):
    """El pendrive con otra letra: si la carpeta de antes ya no se ve, o es la misma por
    otra ruta, los mensajes siguen ahí y no hay nada que avisar."""
    local = negocio(tmp_path, "local", RECIBE + "enviar Mandar { n: 5 } a Caja\n")
    vieja, nueva = tmp_path / "compartida", tmp_path / "pendrive_en_f"
    orden(capsys, monkeypatch, local, "correr", "local.mate")
    vieja.rename(nueva)
    codigo, salida, err = orden(capsys, monkeypatch, local, "socio", "carpeta",
                                "local.mate", "Socio", f"--carpeta={nueva}")
    assert codigo == 0 and "OJO" not in salida and len(sobres(nueva / "de-a")) == 1
    assert mate.misma_carpeta(str(nueva), str(nueva / "de-a" / ".."))
    assert not mate.misma_carpeta(str(nueva), str(vieja))
    assert not mate.misma_carpeta(str(nueva), str(local))


def test_el_aviso_de_carpeta_que_no_se_ve_va_en_renglones_cortos_y_entero_una_vez(
        tmp_path, capsys, monkeypatch):
    fuente = RECIBE + "usar socio Tercero\n"
    local = negocio(tmp_path, "local", fuente)
    otra = tmp_path / "otra"
    fichas = mate.leer_socios(str(local / "local.mate"))[0]
    fichas["Tercero"] = dict(fichas["Socio"], clave=mate.nueva_clave_de_socio(),
                             carpeta=str(otra))
    mate.guardar_socios(str(local / "local.mate"), fichas)
    (tmp_path / "compartida").rename(tmp_path / "sacada")
    codigo, salida, err = orden(capsys, monkeypatch, local, "correr", "local.mate")
    assert codigo == 0
    avisos = [r for r in err.splitlines() if "no veo la carpeta compartida" in r]
    assert len(avisos) == 2
    # Entero una sola vez por corrida; el del otro socio va corto, con su orden.
    assert err.count("Qué hacer: fijate que esté puesto el pendrive") == 1
    assert err.count("F:\\Compartida es un ejemplo: poné la ruta donde está AHORA") == 1
    assert "socio carpeta local.mate Socio --carpeta=F:\\Compartida" in err
    assert "socio carpeta local.mate Tercero --carpeta=F:\\Compartida" in err
    assert err.count("Si cambió de lugar (con la ruta de verdad):") == 1
    # Ningún renglón del "qué hacer" es una parrafada (la ruta de la carpeta va aparte).
    for renglon in err.splitlines():
        if renglon.startswith("  ") and "socio carpeta" not in renglon:
            assert len(renglon) <= 100, renglon
    assert "?." not in err
