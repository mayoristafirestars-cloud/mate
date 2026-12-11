# Mate 🧉

Mate es un lenguaje de programación chico, con palabras en castellano. Sirve para armar
**agentes**: partes del programa que reciben mensajes, consultan a una IA y contestan. Vos
escribís las reglas (qué precios puede nombrar, qué no puede prometer, cuánto puede gastar por
día) y Mate revisa cada respuesta de la IA antes de que salga.

Versión 0.9. El intérprete es un solo archivo (`mate.py`), sin dependencias: alcanza con Python 3.
Se escribe con el Bloc de notas y se corre desde PowerShell.

```
mensaje Consulta { pregunta: texto }

agente Mostrador {
    frenos {
        precios: [3500, 1250, 950]
        prohibido: ["descuento", "fiado"]
        reserva: "Eso te lo confirma una persona. Ya te paso."
    }
    al recibir Consulta como c {
        responder consultar_ia("Atendés un almacén. La yerba sale $ 3.500.", c.pregunta,
                               "La yerba sale $ 3.500.")
    }
}

mostrar(preguntar Consulta { pregunta: "¿Cuánto sale la yerba?" } a Mostrador)
```

## Instalarlo

En Windows 10 u 11, sin permisos de administrador. Son tres pasos y se hacen una sola vez.

**1. Instalá Python.** El camino que hoy recomienda Python para Windows es su **administrador
de instalación** ("Python install manager"): abrí la tienda **Microsoft Store**, buscá
`Python Install Manager` (el de Python Software Foundation) y tocá "Instalar". Si no usás la
tienda, bajá ese mismo administrador de `python.org/downloads/windows` (arriba de todo: "Python
install manager", el archivo que termina en `.msix`), hacele doble clic y elegí "Instalar".
Después abrí PowerShell y escribí `py --version`: la primera vez baja Python solo (hace falta
internet y tarda un rato) y contesta con el número de versión. No hay ninguna casilla que
marcar. Si ya tenías Python instalado y `python --version` o `py --version` contestan 3.10 o
más, no hace falta instalar nada. (El instalador de antes, el archivo `.exe` de
`python.org/downloads`, sigue sirviendo, pero Python lo está dejando: no va a existir desde
Python 3.16. Si usás ese, en la primera pantalla, abajo, marcá la casilla
**"Add python.exe to PATH"** antes de tocar "Install Now".)

**2. Bajá Mate.** Entrá a `github.com/mayoristafirestars-cloud/mate`, apretá el botón verde
"Code" y después "Download ZIP". Hacé clic derecho sobre el archivo y elegí "Extraer todo" (no
alcanza con abrirlo: hay que sacarlo afuera). Adentro está la carpeta `mate`.

**3. Doble clic en `instalar.bat`**, el que está **dentro de la carpeta `mate`**. Deja la orden
`mate` lista para usar desde cualquier carpeta, y dice en pantalla qué hizo y cómo deshacerlo.
Si Windows muestra un cartel azul ("Windows protegió su PC"), elegí "Más información" y
después "Ejecutar de todas formas". Para comprobarlo, abrí PowerShell y escribí:

```
mate --version
mate curso
```

Lo que hay que saber del instalador:

- **Escribe un solo archivo**: un "lanzador" de cinco renglones, `mate.cmd`, en una carpeta de
  tu usuario que Windows ya revisa cuando escribís una orden
  (`AppData\Local\Microsoft\WindowsApps`). No toca el PATH ni el registro de Windows, no copia
  Mate a otro lado y no baja nada de internet.
- **Mate sigue viviendo en su carpeta.** Si la movés o le cambiás el nombre, la orden deja de
  andar: corré `instalar.bat` de nuevo desde el lugar nuevo.
- **Para deshacerlo**: `.\mate\instalar.bat quitar` en PowerShell, o borrá ese `mate.cmd` a
  mano. No queda nada más.
- **Si falta Python**, o es anterior al 3.10, lo avisa y no instala nada. (Si en la
  computadora hay dos, uno viejo que contesta a `python` y uno nuevo que contesta a `py`,
  tanto el instalador como `mate.bat` eligen el nuevo. Y si Mate llega a correr con un
  Python anterior al 3.10, lo dice en castellano en vez de fallar con un error raro.) Lo mismo si no puede
  escribir el lanzador o si, después de escribirlo, la orden `mate` no anda: en ese caso lo
  borra y te dice por qué.
- **Todavía no se probó en una Windows de verdad.** Se escribió y se revisó con cuidado
  (carpetas con espacios, con paréntesis, usuarios con tildes), pero desde una computadora
  con Linux. Si hace algo raro, Mate anda igual sin instalar, con la orden larga de abajo.

> **Si en tu computadora Python se llama con `py`** (escribís `python --version` y dice que
> "no se reconoce", pero `py --version` contesta): en todos los comandos de este manual escribí
> `py` donde dice `python`. Por ejemplo, `py mate\mate.py correr mate\ejemplos\01_hola.mate`.
> Mate se da cuenta de cómo lo llamaste: los comandos que te sugiere en pantalla ya salen con
> `py`, con `python` o con `mate`, listos para copiar. Si lo llamaste con `py` y te los sigue
> sugiriendo con `python`, se lo podés decir vos: escribí `$env:MATE_ORDEN = "py"` en
> PowerShell (vale hasta que cerrás esa ventana).

**Sin instalar** (y en Linux o Mac) se usa con la orden larga, parado en la carpeta que
contiene a la carpeta `mate`. Todo este README está escrito con esa forma, que anda siempre:

```
python mate\mate.py curso
```

Con la orden instalada es lo mismo, más corto: donde dice `python mate\mate.py` se escribe
`mate`. Los comandos que Mate te sugiere en pantalla ya salen con la forma que te toca.

**Si aparece un error en inglés que dice `can't open file ... mate\mate\mate.py`** (o
`No such file or directory`), no es Mate: es Python avisando que no encuentra `mate.py`,
porque PowerShell está parado en otra carpeta (casi siempre, *adentro* de la carpeta `mate`
en vez de al lado). Escribí `cd ..` para salir un nivel y probá de nuevo; con `dir` tenés que
ver `mate` en la lista, como una carpeta más.

**Para pasárselo a otra persona.** Pasale la dirección `github.com/mayoristafirestars-cloud/mate`
o la página `docs\index.html`, que explica los pasos.

## Por dónde empezar

| Si querés... | Hacé esto |
|---|---|
| Aprender desde cero, sin saber programar | El **curso**: `python mate\mate.py curso`. Son 13 clases cortas, de "hola" a un mostrador con IA, lista de precios, frenos y lecciones, y un equipo de agentes que se hablan. Están en `mate\curso` (ver [El curso](#el-curso)) |
| Armar el mostrador de tu negocio sin copiar archivos a mano | `python mate\mate.py nuevo mostrador mi_negocio` crea el programa y su planilla de precios en la carpeta donde estás (ver [Un mostrador propio](#un-mostrador-propio-nuevo-mostrador)) |
| Armar un equipo de agentes que se reparten el trabajo (Ventas, Depósito y Compras) | `python mate\mate.py nuevo equipo mi_negocio` crea el programa, su planilla y sus casos en la carpeta donde estás (ver [Un equipo propio](#un-equipo-propio-nuevo-equipo)) |
| Saber si una lección funcionó, sin tipear pregunta por pregunta | `python mate\mate.py ensayar mi_negocio.mate mi_negocio_casos.txt` le hace al mostrador las preguntas que anotaste y dice cuáles contestó bien (ver [Ensayar un mostrador](#ensayar-un-mostrador-ensayar)) |
| Ver programas terminados | `mate\ejemplos`: trece programas comentados renglón por renglón (la tabla está en [Primeros pasos en Windows](#primeros-pasos-en-windows)) |
| Saber qué hace una palabra | `python mate\mate.py ayuda si` (o `ayuda para`, `ayuda frenos`, `ayuda leer_tabla`...) |
| Que una IA te escriba un programa en Mate | `python mate\mate.py guia` imprime una página para pegarle antes de pedírselo |
| Contarle a otra persona qué es Mate | La página `docs\index.html` (está fuera de la carpeta `mate`): un solo archivo que se ve bien en el celular |
| Saber qué cambió en esta versión | [Qué cambió en la 0.9](#qué-cambió-en-la-09). Lo anterior: [Qué cambió en la 0.8](#qué-cambió-en-la-08) y, adentro, [La 0.8.1](#la-081-3500-son-tres-mil-quinientos) |

**Para qué no sirve todavía:** no atiende por WhatsApp ni por una página web (la charla es por
teclado, en PowerShell); es un proyecto nuevo, de una sola persona, sin comunidad; y es lento
y chico al lado de Python. El detalle está en [Límites de la versión 0.9](#límites-de-la-versión-09).

## El curso

En `mate\curso` hay trece clases. Cada una es un texto para leer (`clase_01_hola.md`, se abre
con el Bloc de notas) y un programa para correr (`clase_01_hola.mate`), y trae siempre lo
mismo: qué vas a lograr, el programa completo, el comando de PowerShell, lo que tiene que
salir, el error más común con su arreglo, y un ejercicio con la solución
(`clase_01_solucion.mate`). Ninguna necesita clave ni internet: desde la clase 9 la IA se
ensaya con `--ia-simulada`.

```
python mate\mate.py curso
python mate\mate.py curso 1
notepad mate\curso\clase_01_hola.md
python mate\mate.py correr mate\curso\clase_01_hola.mate
```

`curso` muestra la lista de clases y cómo abrir cada una; `curso 1` muestra la clase 1 en la
misma ventana. `mate\curso\README.md` cuenta cómo hacer el curso. Los textos de las clases
están escritos con la orden larga y parado al lado de la carpeta `mate`; si usás la orden
instalada (`mate curso 1`) o estás en otra carpeta, `curso 1` te muestra la clase con los
comandos ya reescritos para donde estás, listos para copiar.

| Clase | Tema |
|---|---|
| 1 | Hola, tu primer programa |
| 2 | Guardar valores con nombre (`sea`, `var`, `pesos`) |
| 3 | Que el programa decida (`si`, `sino`) |
| 4 | Listas y bucles (`para`) |
| 5 | Funciones y pruebas (`funcion`, `prueba`, `asegurar`) |
| 6 | Que el programa te pregunte (`leer`, `mientras`, `intentar`) |
| 7 | Tu lista de precios de Excel (`leer_tabla`) |
| 8 | El primer agente (`mensaje`, `agente`, `preguntar`) |
| 9 | Un agente que consulta a una IA (`consultar_ia`, `--ia-simulada`) |
| 10 | Frenos, para poder confiar en la IA (`frenos`) |
| 11 | Un agente que recuerda y aprende (`estado recordado`, `corregir`, `propuestas`) |
| 12 | El mostrador completo |
| 13 | Un equipo de agentes que se hablan (`contrato conversacion`, `--traza`) |

## Qué busca Mate

Un lenguaje chico, con palabras en español, pensado para tres cosas:

1. **Escribir código más práctico y con menos sorpresas.**
2. **Que los agentes se hablen entre ellos** con mensajes que tienen contrato.
3. **Aprender de sus errores.** Un agente recuerda de una corrida a la otra, anota solo lo
   que le salió mal y no repite un error que le corregiste (ver [Mate aprende](#mate-aprende)).

Y una cuarta, que es lo que más lo separa de "hacerlo en Python": **que puedas confiarle la
atención a un agente con IA.** El agente declara sus `frenos` en castellano y Mate revisa
cada respuesta de la IA antes de que salga: que no invente precios, que no prometa lo que no
puede, que no gaste más de lo que le dijiste (ver [Frenos](#frenos)).

```bash
python3 mate/mate.py correr mate/ejemplos/negociacion.mate
```

```bash
python3 mate/mate.py correr mate/ejemplos/equipo.mate --traza
```

```bash
python3 mate/mate.py probar mate/ejemplos/negociacion.mate
```

```bash
python3 mate/mate.py verificar mate/ejemplos/negociacion.mate
```

En Windows (PowerShell) es lo mismo con `python` y barras al revés:

```
python mate\mate.py correr mate\ejemplos\hola.mate
```

## Primeros pasos en Windows

No hace falta saber programar ni instalar nada más que Python.

**1. Instalar Python (una sola vez).** Como dice [Instalarlo](#instalarlo): desde la tienda
Microsoft Store, instalá `Python Install Manager` (o bajá el archivo `.msix` del "Python
install manager" de `python.org/downloads/windows` y hacele doble clic). No hay casillas que
marcar. Si en cambio usás el instalador de antes (el `.exe`), en la primera pantalla, abajo,
marcá la casilla **"Add python.exe to PATH"** antes de tocar "Install Now": sin esa casilla,
Windows después no encuentra a Python.

**2. Abrir PowerShell en la carpeta de trabajo.** En el Explorador de archivos entrá a la
carpeta donde está la carpeta `mate` (tenés que ver `mate` como una carpeta más, no estar
adentro). Hacé clic en la barra de arriba donde figura la dirección, escribí `powershell` y
apretá Enter. Se abre una ventana azul o negra: ahí se escriben las órdenes. Para comprobar
que Python quedó bien instalado:

```
python --version
```

Tiene que contestar algo como `Python 3.14.2`. (Con el administrador de instalación, la primera
vez puede tardar: está bajando Python.) Si dice que `python` "no se reconoce", probá
con `py --version`. Si `py` contesta, Python está bien instalado y en tu computadora se llama
así: **escribí `py` en lugar de `python` en todos los comandos de acá abajo** (por ejemplo,
`py mate\mate.py correr hola.mate`). Si no contesta ninguno de los dos, cerrá PowerShell y
abrilo de nuevo (una ventana abierta antes de instalar no se entera). Si sigue igual: tocá
Inicio, escribí "Administrar alias de ejecución de aplicaciones" y fijate que los de Python
estén activados; y si instalaste con el `.exe` de antes, corré ese instalador de nuevo, elegí
"Modify" y marcá la casilla del paso 1.

**3. Escribir el programa en el Bloc de notas.** En esa misma ventana escribí:

```
notepad hola.mate
```

El Bloc de notas pregunta si querés crear el archivo: decile que sí. Escribí este renglón y
guardá con `Ctrl+S`:

```
mostrar("Hola desde Mate")
```

Si en cambio creás el archivo desde el Bloc de notas con "Guardar como", elegí
**Tipo: Todos los archivos** y **Codificación: UTF-8**; si no, queda como `hola.mate.txt`
(Mate igual te avisa cuando pasa).

**4. Correrlo.** De vuelta en PowerShell:

```
python mate\mate.py correr hola.mate
```

Tiene que aparecer `Hola desde Mate`. Con la flecha para arriba vuelve la última orden, así no
hay que tipearla de nuevo cada vez que cambiás el programa.

**5. Para escribir menos: `mate.bat`.** Al lado de `mate.py` hay un `mate.bat` que hace lo mismo
con una orden más corta:

```
.\mate\mate correr hola.mate
```

También podés arrastrar un archivo `.mate` con el mouse y soltarlo encima de `mate.bat`: lo
corre y deja la ventana abierta hasta que apretás una tecla. (El `mate.bat` se escribió con
cuidado pero todavía no se probó en una Windows de verdad: si hace algo raro, la orden larga
del paso 4 anda siempre.) Y para no escribir ni el `.\mate\`, está `instalar.bat`: deja la
orden `mate` lista desde cualquier carpeta (ver [Instalarlo](#instalarlo)).

**6. Si algo sale mal.** Mate te dice el archivo, el número de renglón y qué pasó, en
castellano. En el Bloc de notas, `Ctrl+G` te lleva a ese renglón. Y si no te acordás cómo se
usa una palabra, preguntale a Mate: `python mate\mate.py ayuda si` (o `ayuda para`,
`ayuda largo`...) muestra una explicación corta con un ejemplo para copiar.

**7. Seguir aprendiendo.** Lo mejor para arrancar es [el curso](#el-curso)
(`python mate\mate.py curso`). Además, en `mate\ejemplos` hay trece programas cortos, explicados renglón por
renglón, para leer y correr en orden (y uno más, el 14, que son dos programas que se hablan
entre dos negocios):

| Archivo | Qué enseña |
|---|---|
| `01_hola.mate` | mostrar algo en pantalla |
| `02_variables.mate` | guardar valores con `sea` y `var`, plata y textos |
| `03_decisiones.mate` | `si`, `sino si`, `sino` |
| `04_listas_y_bucles.mate` | listas, mapas, `para`, `mientras`, `romper` y `continuar` |
| `05_funciones_y_pruebas.mate` | funciones, errores atajados y pruebas |
| `06_primer_agente.mate` | el primer agente con sus mensajes |
| `07_agente_con_ia.mate` | un agente que le consulta a una IA de verdad (se prueba sin clave) |
| `08_agente_que_aprende.mate` | un agente con memoria, lecciones y bitácora de errores (se prueba sin clave) |
| `09_con_python.mate` | sumar lo que Mate no trae con funciones escritas en Python (usa `ayudas.py`, que está al lado) |
| `10_mostrador_mayorista.mate` | un mostrador que lee tu lista de precios de Excel (usa `precios.csv`, que está al lado), charla por teclado y contesta con la IA (se prueba sin clave) |
| `11_mostrador_con_frenos.mate` | un mostrador con frenos: Mate revisa cada respuesta de la IA (precios, palabras prohibidas, largo), le pone tope al gasto del día y propone lecciones (se prueba sin clave) |
| `12_mostrador_con_reglas.mate` | un mostrador donde la plata y las reglas las resuelve el programa: si piden una cantidad de un producto, Mate hace la cuenta, mira el stock y aplica la regla del envío sin consultar a la IA; la IA queda para el resto, con frenos (se prueba sin clave; se explica en "Qué va en una lección, qué en un freno y qué en el programa") |
| `13_equipo_del_negocio.mate` | un equipo de tres agentes que se hablan: Ventas atiende (con la lógica de pedidos del 12), Depósito es el único dueño del stock y lo recuerda, y Compras anota lo que hay que reponer; un `contrato conversacion` dice en qué orden se pueden hablar (se prueba sin clave; con `--traza` se ve la conversación) |
| `14_comprador.mate` y `14_proveedor.mate` | dos **negocios distintos** que se hablan, cada uno en su máquina: pedido, cotización y confirmación viajan firmados (y cifrados, si está la biblioteca de cifrado) por una carpeta compartida, y nada llega a un agente sin tu `si`. Los dos traen `14_trato.mate`, con los mensajes que cruzan y el orden en que van. Se ensaya en una sola PC con `nuevo socio` (ver [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios)) |

```
python mate\mate.py correr mate\ejemplos\01_hola.mate
```

**8. Pedirle un programa a una IA.** Esta orden imprime una página con todo Mate:

```
python mate\mate.py guia
```

Copiá lo que muestra y pegalo al empezar un chat con un asistente (Claude, por ejemplo) antes
de pedirle el programa: así escribe Mate de verdad y no inventa palabras. Para guardarla en un
archivo y abrirla con el Bloc de notas:

```
python mate\mate.py guia --guardar=guia.txt
notepad guia.txt
```

(No uses `> guia.txt`: en PowerShell el archivo queda con las tildes y las eñes rotas.
`--guardar` lo escribe Mate, y el Bloc de notas lo lee bien.)

## La línea de comandos

| Qué escribís | Qué hace |
|---|---|
| `correr archivo.mate` | corre el programa (también alcanza con poner solo `archivo.mate`) |
| `probar archivo.mate` | corre las pruebas que el programa trae adentro |
| `probar mate\ejemplos` | corre las pruebas de todos los `.mate` de esa carpeta (o de varios archivos) y da un total |
| `verificar archivo.mate` | revisa el programa sin correrlo (contratos, nombres que no existen...) |
| `guia` | imprime una página con todo Mate, para pegarle a una IA (`python mate\mate.py guia`) |
| `ayuda` | muestra las órdenes y un ejemplo listo para copiar |
| `ayuda si` | explica una palabra de Mate o una función incluida (`ayuda largo`), con un ejemplo |
| `consola` | abre la consola, para probar renglones sueltos sin crear un archivo |
| `curso` | lista las clases del curso y dice cómo abrir cada una; `curso 3` muestra la clase 3 (ver [El curso](#el-curso)) |
| `nuevo mostrador mi_negocio` | crea en la carpeta donde estás un mostrador propio, listo para usar: `mi_negocio.mate` y su planilla de muestra `mi_negocio_precios.csv`. No pisa archivos que ya estén (ver [Un mostrador propio](#un-mostrador-propio-nuevo-mostrador)) |
| `nuevo equipo mi_negocio` | crea en la carpeta donde estás un equipo de tres agentes que se hablan (Ventas, Depósito y Compras): `mi_negocio.mate`, su planilla `mi_negocio_precios.csv` y sus casos `mi_negocio_casos.txt`. No pisa archivos que ya estén (ver [Un equipo propio](#un-equipo-propio-nuevo-equipo)) |
| `ensayar mi_negocio.mate mi_negocio_casos.txt` | le hace al programa las preguntas de ese archivo de casos y dice cuáles contestó bien; los casos que fallan quedan como lección propuesta. Con `--veces=5` repite cada caso (ver [Ensayar un mostrador](#ensayar-un-mostrador-ensayar)) |
| `corregir archivo.mate Mostrador "..."` | le anota una lección a ese agente, sin tocar el programa (ver [Mate aprende](#mate-aprende)) |
| `lecciones archivo.mate` | muestra las lecciones de cada agente; con `Mostrador --borrar=2` le borra la 2 |
| `bitacora archivo.mate` | resume las fallas que fueron anotando los agentes de ese programa, los frenos que saltaron y cuánto consultó a la IA cada agente por día |
| `propuestas archivo.mate` | muestra las lecciones propuestas, que ningún agente usa hasta que las aprobás (ver [Lecciones propuestas](#lecciones-propuestas)) |
| `propuestas archivo.mate aprobar 1` | aprueba la propuesta 1 (pasa a ser una lección); con `descartar 1` la saca |
| `proponer archivo.mate Mostrador "..."` | le contás qué estuvo mal y Mate redacta la lección y la deja propuesta |
| `buzon deposito.mate` | muestra qué hay en el buzón de ese programa, sin tocarlo: los mensajes de otros programas que esperan, los que tiene por salir y los rechazados con su motivo (ver [Dos programas que se hablan](#dos-programas-que-se-hablan-el-buzón)) |
| `nuevo socio` | arma en la carpeta donde estás el ensayo de dos negocios que se hablan: `comprador`, `proveedor` y la carpeta `compartida`, con una clave de ensayo ya cargada y los pasos para copiar (ver [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios)) |
| `socio invitar comprador.mate Proveedor` | genera la clave de ese socio y dice cómo pasársela (en un pendrive, o dictada); del otro lado, `socio aceptar proveedor.mate Cliente`. Con `socio renovar` se cambia y con `socio quitar` se saca |
| `informe` | resume los errores de uso que Mate fue anotando en esta computadora (ver [El lenguaje también aprende](#el-lenguaje-también-aprende-el-registro-de-errores-de-uso)) |
| `informe --para-mejorar` | arma un texto listo para pegarle a un asistente o a un equipo de agentes y pedirle mejoras para Mate |
| `informe --borrar` | borra el registro de errores de uso |
| `--traza` | muestra la conversación entre agentes, mensaje por mensaje, numerada y con lo que falló |
| `--traza=conversacion.txt` | guarda esa conversación en un archivo, con un resumen al final |
| `--guardar=guia.txt` | con `guia` o con `informe`: deja el texto en ese archivo en vez de mostrarlo, con las tildes bien para el Bloc de notas |
| `--sin-limite` | no corta los programas que dan muchísimos pasos |
| `--ia-simulada` | `consultar_ia` no sale a la red ni gasta: da su respuesta preparada |
| `--ia-simulada=respuestas.txt` | lo mismo, con las respuestas escritas en ese archivo |
| `--olvidar` | con `correr`: los agentes arrancan de cero, sin lo que recordaban de otras corridas |
| `--sin-registro` | esta vez Mate no anota nada en el registro de errores de uso |
| `--depurar` | si Mate falla por dentro, muestra el detalle técnico |
| `--version` | dice qué versión de Mate es |

Si te equivocás al tipear, Mate te lo dice en vez de seguir de largo: `corer` sugiere `correr`,
`--trasa` sugiere `--traza`, y si el archivo no está te muestra los `.mate` que sí hay en esa
carpeta. Si el Bloc de notas lo guardó como `hola.mate.txt`, también te avisa (y si le pasás
ese nombre completo, lo corre igual con un aviso). La orden va siempre primero: si escribís
`hola.mate probar`, Mate te dice que es `probar hola.mate`.

**Si el comando se pega dos veces.** En PowerShell es fácil pegar el mismo comando dos veces
en un renglón, y queda algo como `python mate\mate.py correr mio.matepython mate\mate.py
correr mio.mate`. Mate se da cuenta y te muestra el comando bien escrito:

```
parece que el comando se pegó dos veces en el mismo renglón. Escribilo una sola vez:
  python mate\mate.py correr mio.mate
```

Lo mismo en la consola de Mate con un renglón pegado dos veces (`sea x = 1sea x = 1`). Y si
lo que se pegó fue el comando (o la pantalla de PowerShell, `PS C:\...>`) **adentro del
archivo** `.mate`, el error dice eso mismo y qué renglón borrar.

### Ayuda de una palabra

```
python mate\mate.py ayuda mientras
```

contesta qué hace `mientras` y muestra un ejemplo corto que se puede copiar tal cual. Vale para
todas las palabras de Mate (`si`, `para`, `agente`, `enviar`, `prueba`, y también
`ayuda al fallar`) y para todas las funciones incluidas (`ayuda largo`, `ayuda pesos`). En las
funciones el ejemplo es la forma de llamarla (`pesos(1234.5)`): así suelto anda en la consola;
en un programa va adentro de otra cosa, `mostrar(pesos(1234.5))` o `sea t = pesos(1234.5)`. Si escribís una palabra de otro lenguaje
(`ayuda print`) te dice cuál es la de Mate, y si le errás por una letra (`ayuda mostar`)
sugiere la parecida.

### La consola

Para probar algo cortito sin crear un archivo:

```
python mate\mate.py consola
```

Aparece `  1>` y Mate espera un renglón. Lo que escribís corre al apretar Enter:

```
  1> sea precio = 3500
  2> precio * 2
7000
  3> funcion con_iva(p) {
  4.     devolver p * 1.21
  5. }
  6> pesos(con_iva(precio))
"$ 4.235,00"
  7> salir
```

- Un valor suelto (`precio * 2`) se muestra solo, sin escribir `mostrar`. Los textos salen
  entre comillas, para distinguir `"5"` de `5`.
- Si queda una llave, un paréntesis o un corchete sin cerrar, o el renglón termina en un
  operador o una coma (`1 +`), la consola sigue en el renglón de abajo (el número termina en
  `.` en vez de `>`). Un renglón vacío corta ahí.
- Si la entrada llega redirigida desde un archivo y trae una letra que no se puede leer, la
  consola pone un signo en su lugar y sigue: nunca se cierra por eso.
- Lo que declarás (variables, funciones, mensajes, agentes) queda para los renglones
  siguientes. Solo acá se puede volver a escribir `sea precio = 4000` o la misma `funcion`
  para corregirla: reemplaza a la anterior. En un archivo eso sigue siendo un error.
- Los renglones se numeran de corrido, así que si un error dice `línea 4` es el renglón 4 de
  lo que escribiste. Un error no cierra la consola.
- `ayuda si` explica una palabra ahí mismo. Las pruebas no corren en la consola: van en un
  archivo, con `probar`.
- `consultar_ia` desde la consola sale a la IA de verdad (y se paga), igual que con `correr`.
  Para probar sin gastar: `python mate\mate.py consola --ia-simulada` (o
  `--ia-simulada=respuestas.txt`), y cada consulta da su respuesta preparada.
- Para terminar: `salir` (o `Ctrl+Z` y Enter en Windows).

## Cuando algo sale mal

Mate nunca debería mostrarte un error de Python en inglés:

- **Archivos del Bloc de notas**: se leen guardados como UTF-8, "Unicode" o ANSI, con o sin `ñ`.
- **Cosas pegadas desde Word o WhatsApp**: las comillas curvas `“así”` y los espacios raros o
  invisibles se aceptan como los comunes. Si queda algún otro carácter que no se ve, el error
  dice después de qué está, para borrarlo y escribirlo de nuevo.
- **Costumbres de otros lenguajes**: para `;`, `&&`, `||`, `!`, `//`, comillas simples o un texto
  sin cerrar, el error explica cómo se escribe en Mate.
- **Programas que nunca terminan**: después de 10.000.000 de pasos Mate corta y dice en qué
  renglón estaba (un `mientras` cuya condición nunca cambia, casi siempre). Con `--sin-limite`
  se desactiva, para los programas que son largos de verdad.
- **Topes de seguridad**: además de ese freno, Mate corta una función que se llama a sí misma
  sin parar (`demasiada recursión`: hay lugar para 3.000 llamadas una adentro de la otra, y el
  error nombra la función) y los programas que se quedan sin memoria. Ninguno de esos cortes
  se puede atajar con `intentar`. (Con un Python anterior al 3.12 el lugar es menor: unas 180
  llamadas.)
- **Cosas demasiado grandes**: un texto o una lista de más de 10.000.000 de elementos
  (`rango(100000000000)`, un texto que se duplica sin parar, `unir`, `texto`, `a_json` o
  `"{...}"` con una lista enorme) o un número entero de más de unas 4.000 cifras son un error
  común, con su renglón, en vez de colgar la consola.
- **Ctrl+C** corta el programa y dice en qué renglón iba.
- **Números imposibles**: una cuenta que da un número demasiado grande es un error con su
  renglón, y `numero("inf")` o `numero("nan")` no se aceptan.
- **Consolas viejas de Windows**: si no pueden mostrar `✓`, `✗` o `→`, Mate escribe `OK`,
  `FALLA` y `->`.
- **Llaves, paréntesis y corchetes sin cerrar**: en vez de quejarse del final del archivo, el
  error dice dónde se abrió: `la llave que se abrió en la línea 4 (al recibir Ping) nunca se
  cierra`.
- **Un renglón que no hace nada**: `i + 1` suelto, `mostrar "hola"` sin paréntesis o
  `agregar(lista, 4)` sin guardar el resultado antes pasaban en silencio. Ahora son un error
  que dice qué faltó (`este renglón calcula un valor y no hace nada con él`, `a 'mostrar' le
  faltan los paréntesis`, `agregar() no cambia la lista: devuelve una nueva`). Una cuenta
  suelta se avisa antes de correr, esté donde esté. Y estos errores no se atajan con
  `intentar`: para validar un dato se guarda el resultado,
  `intentar { sea n = numero(dato) ... } si falla e { ... }`.
- **Porcentajes**: `sea iva = 21%` no existe en Mate (`%` es el resto de una división). El
  error lo dice en ese renglón: se escribe `21 / 100` o `0.21`.
- **`si no` separado**: se escribe `sino`, todo junto, y el error lo explica.
- **Dónde termina un renglón**: una sentencia termina donde termina su renglón. Sigue en el
  de abajo solo si quedó abierto un `(`, un `[` o una `{`, o si el renglón termina en un
  operador (`+`, `-`, `y`, `==`, `=`...) o en una coma. Un renglón no puede empezar con `+`,
  `*`, `/`, `==`, `y` u `o`; y un `-1` al principio de un renglón ya no se pega a la cuenta
  de arriba. `responder`, `fallar`, `enviar` y `asegurar` llevan lo suyo en el mismo renglón.
- **Un `sea` de más**: dentro de un `si`, `para`, `mientras` o `intentar`, escribir
  `sea cuenta = i` cuando ya hay una `cuenta` afuera no cambiaba nada y no avisaba. Ahora el
  error dice `'cuenta' ya existe afuera de este bloque` y que hay que sacar el `sea`. Lo
  mismo con un `estado` del agente. Una función o una prueba sí pueden usar adentro un
  nombre que también existe en el programa, con una excepción: desde un `si`, `para`,
  `mientras` o `intentar` de adentro de la función (o de la prueba, o de un `al recibir`) no
  se puede repetir el nombre de una variable `var` del programa, que es el caso en el que
  casi seguro se la quiso cambiar.
- **Comparar un texto con un número**: `"18" == 18` daba `falso` sin avisar. Ahora es un
  error que sugiere `numero("18")`. Comparar con `nada` sigue valiendo.
- **El renglón del error**: debajo del mensaje Mate muestra el renglón señalado, por ejemplo
  `    2 | mostrar(totl)`. Para ir a ese renglón en el Bloc de notas: `Ctrl+G` y el número.
- **Nombres mal tipeados**: si escribís `totl` y existe `total`, o `mostar` en vez de
  `mostrar`, el error termina con `¿Quisiste decir 'total'?`. Vale también para campos,
  claves de mapas, mensajes y agentes.
- **Nombres que no existen, antes de correr**: un nombre mal escrito en una parte del
  programa que casi nunca se usa (adentro de un `si`, de una función, de un agente, de una
  prueba) antes saltaba recién el día que el programa pasaba por ahí. Ahora Mate lo avisa
  antes de empezar, con el mismo texto (`no existe 'totl'. ¿Quisiste decir 'total'?`), y
  también una llamada con valores de más o de menos (`largo(lista, 2)`, o `doble(1, 2)` si
  `doble` lleva uno solo). Mate avisa solo cuando está seguro; ante la duda deja correr:
  - lo declarado afuera de todo (`sea`, `var`, `funcion`, `agente`) vale aunque esté más
    abajo en el archivo, o en un archivo traído con `usar`;
  - adentro de `intentar { ... }` y de `asegurar falla { ... }` no revisa, porque ahí la
    falla se ataja o es justo lo que se está probando;
  - si el mismo nombre falta en varios renglones, lo dice una sola vez (el primero);
  - en la consola no avisa de nombres, porque lo que falta se puede escribir en el renglón
    siguiente.
- **Todos los errores se escriben igual**: `archivo:renglón: error: lo que pasó`, y debajo
  el renglón señalado. Vale para los errores comunes y para los de un agente
  (`mercado.mate:12: error: Vendedor al recibir Pedido: no vendo café`), con `correr` y
  también debajo de cada prueba con `probar`.
- **Palabras de otros lenguajes, con tilde o con mayúscula**: `print`, `if`, `else`, `true`,
  `función`, `número` o `Si` no se aceptan, pero el error dice cómo se escribe en Mate
  (`mostrar`, `si`, `sino`, `verdadero`, `funcion`, `numero`, `si`). Si vos le pusiste uno de
  esos nombres a algo tuyo (`sea def = 5`, `mensaje Return`), Mate lo respeta.
- **Condiciones mal escritas**: `si x = 5`, `si 1 < x < 10`, `si x > 3 y < 10` y
  `si x > 3 entonces` explican cómo va cada una (`==`, `1 < x y x < 10`, repetir la variable,
  y la llave `{` directamente). También `=>`, `=<`, `===` y `<>` (van `>=`, `<=`, `==` y `!=`).
- **Nombres que no se pueden usar**: `sea y = 1` avisa que `y` es una palabra propia de Mate, y
  `sea texto = "hola"` que `texto` es una función incluida; en los dos casos hay que elegir otro
  nombre. Como nombre de *campo* sí valen las palabras propias de Mate:
  `mensaje Envio { estado: texto, para: texto }` y después `e.estado`.
- **"No se puede cambiar"**: el error dice por qué: es un `sea`, un parámetro, la variable del
  `para`, el mensaje recibido, una función o un agente.
- **Números escritos a la argentina**: en el código el punto es el de los decimales, así que
  `1.500` vale uno y medio. Como casi siempre se quiso decir mil quinientos, Mate frena y lo
  explica (`1.500 vale 1.5, no 1500`); lo mismo con `1.500.000`. Los miles se escriben todos
  juntos o con guion bajo: `1500` o `1_500`. Y `3,5` suelto dice `los decimales van con punto,
  no con coma: 3.5`. (El aviso salta con tres decimales terminados en cero, como `1.500` o
  `12.250`; `2.125` se toma como el decimal que es.)
- **Errores con `nada`**: "no se puede hacer nada + numero" se leía como otra frase. Ahora dice
  `no se puede sumar el valor nada con un número` y agrega la causa más común: a la función le
  falta un `devolver`, o es un campo opcional que vino vacío.
- **Posiciones de una lista**: `lista[3]` en una lista de tres dice `la lista tiene 3
  elementos, así que las posiciones van de 0 a 2`, y recuerda `ultimo(lista)`. Si la posición
  salió de una cuenta con decimales (`lista[largo(lista) / 2]`), sugiere `redondear()`.
- **Más controles antes de correr**: `yo` o `remitente` fuera de un agente, una clave repetida
  en un mapa (`{ a: 1, a: 2 }`), un parámetro o un estado repetido, y `nada` en un campo
  obligatorio de un mensaje se avisan antes de empezar, no cuando el programa llega ahí.
- **Un `asegurar` que falla muestra los valores**: `asegurar a + 1 == 4` dice
  `no se cumplió lo asegurado: dio 3 y se esperaba 4`. Si los dos lados se ven iguales pero no
  lo son (`0.1 + 0.2 == 0.3`), muestra el número completo y recuerda redondear antes de comparar.
- **Por dónde se llegó al error**: si el error pasó adentro de una función, o en un agente al
  que otro le preguntó, debajo del renglón señalado aparece el recorrido:
  `cómo se llegó: en dividir(), llamada desde precio() (línea 5), llamada desde la línea 9`,
  o `... se lo preguntó Comprador a Vendedor (línea 16)`. El texto del error no cambia.
- **Condiciones que nunca pueden ser verdadero o falso**: `si 1 { }`, `mientras "a" { }`,
  `verdadero y 1` o `si x + 1 { }` se avisan antes de correr, estén donde estén en el
  programa (antes saltaban recién cuando el programa pasaba por ahí).
- **Nombres con mayúscula**: quedan para los mensajes y los agentes. `sea Listo = verdadero`
  dice que va `listo`. Y si te olvidás las llaves de un mensaje sin campos
  (`preguntar Ping a Agente`), el error dice `Escribí Ping {}`.
- **La llave en el renglón de abajo**: `mensaje Pedido`, `agente Vendedor` y `crear Vendedor`
  aceptan que la `{` venga en el renglón siguiente. (Antes, en un mensaje, eso declaraba un
  mensaje vacío sin avisar.)
- **`tiene` y `quitar`**: `tiene("hola", 1)` dice que dentro de un texto se busca otro texto, y
  `quitar("hola", "h")` que `quitar` es para listas y mapas (para un texto va `reemplazar`).
- Si igual aparece "error interno de Mate", no es culpa tuya: corré de nuevo con `--depurar`
  y guardá lo que muestra.

## Un ejemplo

```
mensaje Pedido { producto: texto, cantidad: numero }
mensaje Cotizacion { producto: texto, total: numero }

agente Vendedor {
    estado precios = { yerba: 3500, azucar: 1200 }

    al recibir Pedido como p {
        si no tiene(precios, p.producto) {
            fallar "no vendo {p.producto}"
        }
        responder Cotizacion { producto: p.producto, total: precios[p.producto] * p.cantidad }
    }
}

sea c = preguntar Pedido { producto: "yerba", cantidad: 3 } a Vendedor
mostrar("Total: {c.total}")

prueba "cotiza precio por cantidad" {
    sea c = preguntar Pedido { producto: "azucar", cantidad: 2 } a Vendedor
    asegurar c.total == 2400
}
```

## Qué lo hace más práctico

| Idea | Cómo se ve |
|---|---|
| Los valores son fijos salvo que digas lo contrario | `sea iva = 0.21` no cambia; `var total = 0` sí |
| Nada se convierte a escondidas | `"precio: " + 100` es un error; se escribe `"precio: {100}"` |
| Las condiciones son `verdadero` o `falso`, nunca "algo parecido" | `si 1 { }` es un error |
| Modificar una copia no toca el original | `var b = a` y después `b.n[0] = 99` deja `a` intacto |
| Los errores dicen la línea y se pueden atajar | `intentar { ... } si falla e { ... }` |
| Las pruebas viven al lado del código | `prueba "nombre" { asegurar ... }` y `mate probar` |
| Un renglón que no sirve para nada se avisa | `agregar(lista, 4)` sin guardar el resultado es un error |
| Atajos solo donde ahorran de verdad | `total += precio` y `total -= 1` (no hay `*=` ni `/=`) |

## Cómo hablan los agentes

- `mensaje Nombre { campo: tipo }` declara el **contrato** de un mensaje. Tipos: `numero`,
  `texto`, `logico`, `lista`, `mapa`, `agente`, `cualquiera` u otro mensaje. `tipo?` lo hace opcional.
- Una lista puede decir de qué es: `items: lista de Pedido`, `vendedores: lista de agente`,
  `precios: lista de numero`. Así no pasa una lista con cosas mezcladas: el error dice en qué
  posición está lo que sobra (`recibió una lista que en la posición 1 tiene un número`).
- Un campo también puede decir **qué valores acepta**, después del tipo:

  ```
  mensaje Pedido {
      producto: texto,
      cantidad: numero desde 1 hasta 100,
      prioridad: texto en ["baja", "media", "alta"] = "media",
      descuento: numero hasta 0.5 = 0
  }
  ```

  `desde` y `hasta` ponen un rango a un `numero` (vale uno solo de los dos); `en [...]` deja
  elegir entre opciones fijas (de `texto` o de `numero`); y `= valor` es el **valor por
  defecto**: ese campo puede faltar, y si falta (o viene `nada`) toma ese valor, así que
  `Pedido { producto: "yerba", cantidad: 2 }` sale con `prioridad: "media"` y `descuento: 0`.
  Van en ese orden y con valores escritos a mano (no una cuenta ni una variable). Mate lo
  controla **siempre que se arma el mensaje** (también al cambiarle un campo o al leerlo con
  `de_json`) y, si el valor está escrito a mano en el programa, **antes de correr**. El error
  dice el campo, el valor y la regla:
  `Pedido.cantidad no puede valer 500: el mensaje dice 'desde 1 hasta 100', así que tiene que estar entre 1 y 100`
  o `Pedido.prioridad no puede valer "alto": el mensaje dice que tiene que ser una de estas opciones: "baja", "media", "alta". ¿Quisiste decir "alta"?`.
  Una regla que no cierra (`desde 5 hasta 1`, un valor por defecto que no cumple su propia
  regla, `desde` en un campo de texto) se avisa en la declaración del mensaje.
  Para **probar que el contrato rechaza un valor** alcanza con
  `asegurar falla { Pedido { producto: "yerba", cantidad: 500 } }`: adentro de
  `asegurar falla { }` y de `intentar { }` ese valor escrito a mano no frena el programa antes
  de correr, porque ahí la falla es justo lo que se espera. Si el valor sale de una cuenta con
  decimales (`0.1 + 0.2` guarda 0.30000000000000004 aunque se muestre 0.3) y por ese resto
  queda afuera de la regla, el error muestra el valor de verdad y avisa que hay que pasarlo
  por `redondear()` antes de ponerlo en el mensaje.
- El contrato también puede decir **qué se contesta**:
  `mensaje Pedido { producto: texto } responde Cotizacion`. Si un agente le responde otra cosa
  a un `Pedido`, la falla es de ese agente (no del que preguntó) y el error señala su
  `responder`. Sin `responde`, se puede contestar cualquier valor, como siempre.
- `agente Nombre { ... }` tiene su `estado` privado y un `al recibir Tipo como x { }` por cada
  mensaje que entiende. Ningún agente puede tocar el estado de otro ni las variables de afuera
  (tampoco llamando a una función de afuera que las cambie).
- Los mensajes y las respuestas llevan **datos**: números, textos, listas, mapas, otros mensajes
  o agentes. Una función no puede viajar adentro de un mensaje.
- `enviar Mensaje { ... } a Agente` lo deja en la cola y sigue (asíncrono). Si ese agente no
  tiene un `al recibir` para ese mensaje, el error sale ahí mismo, en el renglón del `enviar`.
- `enviar Aviso { ... } a [norte, sur]` le manda el mismo mensaje a cada agente de la lista
  (también vale una variable que guarda una lista de agentes). Si alguno de la lista no sabe
  recibirlo, el error sale ahí mismo y no se le manda a ninguno. `preguntar` sigue siendo de a
  uno: para preguntarle a varios se recorre la lista con `para`.
- `preguntar Mensaje { ... } a Agente` espera y devuelve la respuesta. Si el otro agente falla
  (con `fallar`, con un `asegurar` que no se cumple o con cualquier otro error), el error le
  llega al que preguntó, que lo puede atajar con `intentar`.
- Lo que el programa ya envió se entrega antes de su siguiente `preguntar` (y, en una prueba,
  antes de cada `asegurar`): así la respuesta ya cuenta lo enviado.
- Si un agente falla mientras atiende un mensaje, vuelve a como estaba antes de recibirlo: su
  estado no cambia y lo que había dejado para `enviar` no sale. Lo que ya mostró en pantalla y
  lo que otros agentes hicieron al contestarle no se deshace. También cuenta como falla suya no
  responder a un `preguntar`, o responderle a un `enviar` con algo que no es un mensaje o que
  el otro no sabe recibir.
- **`al fallar`**: un `enviar` no espera, así que el que envía no se entera si el otro falló.
  Si quiere enterarse, el agente declara (una sola vez) un `al fallar`:

  ```
  agente Comprador {
      estado sin_atender = 0
      al recibir Encargar como e { enviar Pedido { producto: e.producto } a Vendedor }
      al fallar como f {
          sin_atender += 1
          mostrar("{f.destino} no pudo con {f.mensaje.producto}: {f.motivo}")
      }
  }
  ```

  `f.motivo` es el texto del error, `f.mensaje` el mensaje que había mandado y `f.destino` el
  agente que falló. Con `al fallar`, esa falla queda en manos del agente y ya no se anota como
  error del programa; sin `al fallar`, todo sigue como antes. Adentro no va `responder` (es un
  aviso, no una pregunta), pero sí `enviar`. Vale para lo que el agente mandó con `enviar`: lo
  que manda con `preguntar` ya le llega como error y se ataja con `intentar`.
- Si el programa se corta por un error y antes había fallado algún agente, Mate muestra primero
  el error del agente (suele ser la causa) y después el que cortó.
- Si el programa se corta por un error y quedaban mensajes en la cola, Mate dice cuáles no
  llegaron (`quedaron 2 mensaje(s) sin entregar:`).
- `responder valor` contesta al `remitente` y termina de atender ese mensaje. Solo va dentro de
  `al recibir` (o de una función del agente); `devolver` va dentro de una función, o dentro de
  `al recibir` para terminar sin contestar. Fuera de lugar, Mate lo avisa antes de correr.
- `yo` es el agente que está atendiendo; sirve para mandarse a sí mismo dentro de un mensaje.
- Si los agentes se preguntan en ronda, el error muestra la cadena completa:
  `ciclo de preguntas: A → B → C → A. A le preguntó a B (línea 4), B le preguntó a C (línea 5)...`
- `--traza` muestra la conversación entera, mensaje por mensaje:

  ```
    ·  1. (programa) → Comprador: Comprar { producto: "azucar", cantidad: 4 }   (conversación 1)
    ·  2.    Comprador pregunta a Vendedor Norte: Pedido { producto: "azucar", cantidad: 4 }
    ·  2.    Vendedor Norte responde a Comprador: Cotizacion { total: 4560 }
    ·  3.    Comprador pregunta a Vendedor Sur: Pedido { producto: "azucar", cantidad: 4 }
    ·  3.    Vendedor Sur falló: no vendo azucar
    ·  1. la respuesta de Comprador se descartó (para recibirla, usá 'preguntar' en vez de 'enviar'): Cotizacion { total: 4560 }
  ```

  Cada mensaje lleva su número, en el orden en que se entregó, y lo que pasa con ese
  mensaje repite el número: `responde` (lo que contestó), `falló` (con el motivo) o
  `sin respuesta` (le preguntaron y terminó sin llegar a un `responder`). Lo que un agente
  pregunta mientras atiende va con sangría, debajo del mensaje que está atendiendo. Si un
  agente le responde a un `enviar` del programa, esa respuesta no le llega a nadie: la
  traza lo dice (`la respuesta ... se descartó`) y sugiere `preguntar`. Sin `--traza` no se
  muestra nada de esto.
- Cada entrega lleva su **"sobre"**: el número del mensaje, quién lo manda, a quién, el
  **número de conversación** y, si es la respuesta a un `enviar`, a qué mensaje contesta. Una
  conversación empieza cada vez que el programa (o una prueba) manda algo; todo lo que los
  agentes mandan mientras atienden eso, y sus respuestas, sigue en la misma. En la traza va al
  final de los renglones sin sangría (los de más adentro son de la conversación del renglón
  que los contiene), y sirve para no perderse cuando dos conversaciones se mezclan en la cola:

  ```
    ·  3. Coordinador → Investigador: Investigar { tema: "ventas" }   (conversación 1)
    ·  4. Coordinador → Investigador: Investigar { tema: "stock" }   (conversación 2)
    ·  5. Investigador → Coordinador: Hallazgos { tema: "ventas" }   (conversación 1, en respuesta al 3)
  ```

  No hay nada que escribir en el programa para tenerlo, y sin `--traza` no cambia nada. En
  las pruebas el mismo sobre se puede consultar con `mensajes_enviados()` (ver "Las pruebas"),
  y con `probar --traza` la traza de cada prueba usa esos mismos números: dentro de cada
  prueba los mensajes y las conversaciones se cuentan desde 1.
  Es la base para, más adelante, conectar programas entre sí.
- Con `--traza=conversacion.txt` la conversación no se muestra: se guarda en ese archivo (se
  abre con el Bloc de notas), con los mismos renglones, y al final anota cuántos mensajes
  hubo y cuántos fallaron. El archivo queda en la
  carpeta donde estás parado; Mate no acepta un nombre terminado en `.mate` o `.py`, para no
  pisar un programa. Con `probar` sobre varios archivos o una carpeta, el archivo junta la
  conversación de todos, una sección por archivo.
- `a_json(mensaje)` y `de_json(texto)` pasan los mensajes a JSON y de vuelta, validando el contrato.
  También viajan los agentes, incluidas las copias hechas con `crear`. Para eso Mate usa dos
  formas reservadas: `{"tipo": "Pedido", "campos": {...}}` es un mensaje y
  `{"agente": "Vendedor"}` es un agente. Ojo: un mapa tuyo que tenga justo esas claves (y
  nombre un mensaje o un agente que existe) vuelve de `de_json` convertido en eso; si no
  querés eso, usá otras claves.
- `de_json(texto, "Pedido")` además exige que lo que llegó sea un `Pedido` (o un `"numero"`,
  una `"lista de Pedido"`...): sirve para los datos que vienen de afuera. Si el texto trae un
  mapa suelto con los campos (`{"producto": "yerba", "cantidad": 2}`), arma el `Pedido` con
  ellos, también cuando está adentro de una lista (`"lista de Pedido"`) o de otro mensaje
  (un `Pedido` con `items: lista de Item`); si no cumple el contrato, el error lo dice.


### Contrato de conversación

Una declaración de nivel superior `contrato conversacion { ... }` describe el orden
de las preguntas y respuestas de un protocolo. El mapa declara `id` (el nombre de un
campo obligatorio de texto en cada mensaje del protocolo), `inicio` y una lista de
`pasos`. Cada paso indica `estado`, `evento`, `origen`, `destino`, `mensaje` y
`sigue`. Puede exigir valores concretos mediante el mapa `campos`.

- `pregunta` registra un `preguntar` antes de entregar el mensaje.
- `respuesta` valida el mensaje devuelto y comprueba que conserva el mismo ID.
- `sin_respuesta` ocurre si el destinatario termina su turno sin `responder`.
  El paso usa el tipo de mensaje de la pregunta y como origen al destinatario que no respondió.

El intérprete conserva un estado por ID durante la corrida. Una pregunta interna usa
el ID del turno que la originó. Un estado final carece de pasos de salida. La
declaración se revisa con `verificar`, y el orden y los IDs se comprueban al correr.
Esta versión admite una declaración por programa y cubre los intercambios con
`preguntar`. El evento de silencio describe un turno terminado sin respuesta.

El ejemplo [Depósito y conversaciones intercaladas](ejemplos/contrato_deposito.mate)
incluye un contrato completo y sus pruebas. Para ver la traza:

```powershell
python mate\mate.py correr mate\ejemplos\contrato_deposito.mate --traza
```

El ejemplo `13_equipo_del_negocio.mate` usa un contrato así para un equipo entero (ver la
sección que sigue).

### Un equipo propio: `nuevo equipo`

Un agente solo le contesta a una persona. Un **equipo** son varios agentes del mismo negocio
que se reparten el trabajo hablándose entre ellos. El ejemplo `13_equipo_del_negocio.mate`
tiene tres:

| Agente | Qué hace | Qué guarda |
|---|---|---|
| **Ventas** | da la cara al cliente, por teclado. Si le piden una cantidad de un producto, entiende el pedido y hace la cuenta con las funciones del ejemplo 12, sin IA. **No anota directo**: repite el pedido, con la cuenta y los bultos, y lo anota recién cuando el cliente contesta `si`. Lo demás lo contesta la IA, con frenos | la lista de precios y el pedido que espera el `si` (no se recuerda entre corridas) |
| **Depósito** | es el **único dueño del stock**: lo descuenta con cada pedido y no vende lo que no hay | el stock (`estado recordado`: sobrevive de una corrida a la otra) |
| **Compras** | deja anotado lo que hay que reponer | esa lista (también recordada) |

Ninguno toca el estado de otro: Ventas no sabe cuánto stock hay, se lo **pregunta** a Depósito;
y cuando un producto baja del mínimo, Depósito le pide la reposición a Compras **una sola
vez**, no una por cada venta. Con `--traza` se ve la conversación. Un pedido son dos
renglones del cliente: con el primero Ventas contesta sola (repite el pedido y pregunta
"¿Lo anoto?"), y recién con el `si` le habla a Depósito:

```
  ·  6. (programa) pregunta a Ventas: ConsultaDeCliente { charla: "consulta-3", cliente: "teclado", dicho: "quiero 20 azucar" }   (conversación 6)
  ·  6. Ventas responde a (programa): RespuestaDeVentas { charla: "consulta-3", respuesta: "Entendí: 20 x Azúcar (bolsa de 10 kg) a $ 9.800,50 cada uno: total $ 196.010,00. Son 20 bolsas enteras. ¿Lo anoto? Contestá si o no.", aviso: nada }
  ·  7. (programa) pregunta a Ventas: ConsultaDeCliente { charla: "consulta-4", cliente: "teclado", dicho: "si" }   (conversación 7)
  ·  8.    Ventas pregunta a Deposito: Reservar { charla: "consulta-4", producto: "Azúcar", cantidad: 20 }
  ·  9.       Deposito pregunta a Compras: Reponer { charla: "consulta-4", producto: "Azúcar", quedan: 5 }
  ·  9.       Compras responde a Deposito: Anotado { charla: "consulta-4", producto: "Azúcar" }
  ·  8.    Deposito responde a Ventas: Reserva { charla: "consulta-4", producto: "Azúcar", reservadas: 20, quedan: 5 }
  ·  7. Ventas responde a (programa): RespuestaDeVentas { charla: "consulta-4", respuesta: "Anotado: 20 x Azúcar (bolsa de 10 kg) a $ 9.800,50 cada uno: total $ 196.010,00.", aviso: nada }
```

Para probarlo sin clave ni internet:

```
python mate\mate.py correr mate\ejemplos\13_equipo_del_negocio.mate --ia-simulada --traza
python mate\mate.py probar mate\ejemplos\13_equipo_del_negocio.mate
```

(Correr el ejemplo ahí mismo deja su memoria, `13_equipo_del_negocio.memoria.json`, en la
carpeta de los ejemplos de Mate. Sirve para mirar; para usarlo en serio, creá el tuyo en otra
carpeta, como sigue.)

**Para tu negocio**, parado en la carpeta donde lo querés tener:

```
python mate\mate.py nuevo equipo mi_negocio
```

Tiene la misma forma y los mismos cuidados que [`nuevo mostrador`](#un-mostrador-propio-nuevo-mostrador):
crea `mi_negocio.mate`, `mi_negocio_precios.csv` y `mi_negocio_casos.txt`, **nunca pisa un
archivo** (tampoco la memoria de un programa viejo con ese nombre: el equipo nuevo heredaría
su stock), el nombre va en una sola palabra, y al terminar muestra los pasos que siguen con
los comandos listos para copiar. El programa pasa `verificar` y `probar` tal como sale, y sus
pruebas usan una lista fija: siguen pasando cuando cambiás los productos, el número del envío
o el mínimo de stock.

Arriba de todo trae también los **datos del negocio** (`datos_del_negocio`: el horario, la
dirección, el teléfono, las formas de pago, las entregas, las promociones), vacíos. Las
preguntas por esos datos las contesta Ventas sin consultar a la IA: con lo que cargaste, tal
cual; y lo que está vacío no se inventa (`Sobre el horario: eso te lo confirma una
persona.`). Está contado en
[Los datos del negocio](#los-datos-del-negocio-lo-que-no-está-cargado-no-se-inventa).

Lo que hay que saber:

- **Terminá siempre la charla con `chau`.** El stock y lo anotado para reponer se guardan
  **cuando el programa termina** (con `chau`, o con Ctrl+C). Si cerrás la ventana con la X, se
  apaga la máquina o se corta la luz, **se pierde lo anotado en esa charla**: al cliente se le
  dijo `Anotado` y en la corrida siguiente el stock está como al abrir. El programa lo recuerda
  cada vez que arranca. Si atendés todo el día, conviene escribir `chau` y volver a entrar
  cada tanto.
- **Una ventana por vez.** El mismo equipo no se abre en **dos ventanas** a la vez: la
  segunda avisa `ya hay otra ventana abierta con mi_negocio.mate`, termina y no toca nada.
  (Si las dos anotaran, la que cierra última pisaría el stock que guardó la otra, y dos
  cajas podrían vender la misma última unidad.) Vale para cualquier programa con `estado
  recordado`: ver [Memoria](#memoria-estado-recordado). `probar`, `verificar` y `ensayar` se
  pueden usar igual con la charla abierta; `corregir` y aprobar una propuesta, no: cambian
  la memoria, y esperan a que cierres la charla.
- **Nada se anota sin un `si`.** Ventas no anota directo. Cuando entiende un pedido lo
  repite con la cuenta completa y con cuántos **bultos** son, usando la unidad en que se
  vende, y pregunta:

  ```
  Cliente: quiero 6 cervezas
  Ventas: Entendí: 6 x Cerveza rubia (pack x 6) a $ 7.200,00 cada uno: total $ 43.200,00. Son 6 packs enteros. ¿Lo anoto? Contestá si o no.
  Cliente: si
  Ventas: Anotado: 6 x Cerveza rubia (pack x 6) a $ 7.200,00 cada uno: total $ 43.200,00.
  ```

  Solo con un **sí claro, y nada más** ("si", "sí", "dale", "ok", "confirmo", "anotalo"; con
  "por favor" o "gracias" también vale, y con ninguna otra palabra) le pide a Depósito que
  lo reserve: recién ahí se descuenta el stock. Con "no" contesta `Listo: no anoté nada.`
  También es un no el que se dice de otra manera: "dejá", "no, dejá nomás", "mejor no",
  "cancelalo", y también "ok, dejá", "dale, dejá nomás" o "si, mejor deja", donde el "ok" y
  el "dale" son una muletilla (lo que contesta quien vio en la pregunta que Ventas entendió
  mal). "Ok, mejor" o "por confirmar" no son ni sí ni no: no anotan. Con **cualquier otra cosa**
  ("si, pero que sean 5", "si?", "1", "bueno") tampoco anota: avisa `No anoté lo de antes (6 x
  Cerveza rubia): no me contestaste que sí.` y atiende lo que se escribió ahora; si es un
  pedido nuevo, lo trata como pedido nuevo, con su propia pregunta. Un `si` suelto, sin
  ningún pedido esperando (el segundo `si` de un cliente apurado), no anota nada y lo dice.
  Las palabras del sí están en `palabras_de_si()`, arriba en el programa.
- **El pedido que espera el `si` es de un cliente.** Cada consulta que le llega a Ventas
  lleva dos nombres: `charla` (el de esa consulta: cada renglón es una) y `cliente` (quién
  habla, el mismo en todas sus consultas). Ventas guarda un pedido pendiente por cliente, y
  el `si` de un cliente confirma solo su pedido: si Ana pide y Beto contesta "si", a Beto
  le dice que no tiene ningún pedido esperando, el stock no se toca, y Ana todavía puede
  confirmar el suyo. En la charla por teclado el cliente es uno solo y siempre el mismo
  (`"teclado"`). Si conectás a Ventas con algo donde escriben varios a la vez, cada consulta
  tiene que venir con el nombre de su cliente (su número, o el de su sesión):
  `consultar_a_ventas(charla, dicho, cliente)`. Una consulta con el `cliente` vacío no se
  atiende.

  La pregunta deja de esperar con lo primero que se escriba, sea lo que sea: un texto que
  parece un comando de PowerShell no es un sí (avisa `No anoté lo de antes (...)`), y si la
  charla se termina con `chau` o `listo` sin haber contestado, lo avisa antes de
  despedirse: `(Ojo, antes de irte. Ventas: No anoté lo de antes (...): no me contestaste
  que sí.)` ("listo" cierra la charla: no es un sí). El ingreso que esperaba el `si`
  hace igual. La única excepción es un **Enter solo**, que no contesta nada: la pregunta
  sigue en pie y el `si` que venga después la contesta.

  Para qué sirve: hay frases que Ventas **entiende mal**, y antes las anotaba y descontaba
  stock sin vuelta atrás. "Quiero un pack x 6 de cerveza" (el cliente quiere **un** pack)
  se entiende como 6 packs; "quiero un bolson x 10 de yerba" y "quiero 10 unidades de yerba",
  como 10 bolsones; "compro 10 yerbas" puede ser "compró"; "hola, 5 yerbas para retirar"
  puede ser el cliente que viene a buscar lo que ya pidió. Ahora todas esas reciben la
  pregunta, y el error **se ve antes de anotar**: `Son 10 bolsones enteros (no 10
  paquetes).` (cuando la cantidad es justo un número de los de adentro del bulto, lo dice
  así). Si la presentación no nombra el bulto ("6 botellas de 2 litros", o vacía), dice
  "bultos". Lo que no cambia: Ventas sigue sin entender esas frases; lo que cambia es que
  el cliente, o quien tenga el teclado, tiene que leer la pregunta y decir que sí. **Un `si`
  dicho sin leer anota lo que Ventas entendió.**

  El pedido que espera el `si` es estado del agente Ventas y **no se recuerda** de una
  corrida a la otra: si se cierra el programa antes del `si`, no quedó anotado. Y un `si`
  contesta siempre lo **último** que se preguntó: si en el medio se escribe un `ingreso`,
  el pedido deja de esperar (Ventas lo avisa).
- **A un pedido claro Ventas le pregunta "¿Lo anoto?"; a lo demás, ni eso.** "quiero 20
  azucar", "20 azucar" a secas, "me das 20 azucar", "quiero comprar 20 azucar", "hago un
  pedido de 20 azucar", "dame 12 yerbas con envío" o "5 yerbas, las retiro yo" son pedidos:
  Ventas los repite y, con el `si`, Depósito descuenta y Ventas contesta `Anotado: 20 x
  Azúcar ...`. Las reglas que deciden qué es un pedido claro son las mismas de antes de que
  existiera la pregunta (la confirmación se suma, no las reemplaza). Para eso, Ventas mira la frase
  palabra por palabra: además de la cantidad y el producto solo puede traer palabras de
  cuatro listas que están en el programa. Las de **pedir** (`palabras_de_pedir()`: "quiero",
  "dame", "me das", "pido", "llevo", "comprar"...), las **sueltas** de saludar y contar
  ("hola", "buen día", "por favor", "de"), las que **acompañan** a una de pedir ("me", "te",
  "otras") y las de **cómo se lo lleva** (el envío, el retiro y el "gracias" del final), que
  valen solo **después** de la cantidad. Con cualquier otra cosa, Ventas le consulta a
  Depósito cuánto hay, contesta la cuenta y agrega `Todavía no
  anoté nada: para pedirlo, escribí "quiero 20 azucar"`. Eso pasa con:
  - una pregunta ("¿cuánto salen 20 azúcar?", "2 azúcar?"), un "no" ("no me mandes 2
    arroz"), una duda ("quería saber si puedo pedir 2 azúcar") o un número con un menos
    adelante ("quiero - 3 azucar");
  - una palabra que no está en las listas ("recibí 10 yerbas", "haceme un descuento en 20
    yerbas", "a las 3 paso a buscar la yerba", "necesito 12 arroz para mañana");
  - una frase que habla de un pedido que **ya está hecho**: "retiro el pedido de 5 azucar",
    "gracias por las 10 yerbas", "mi pedido de 20 azucar", "ya me mandan los 10 arroz", "te
    llevo 10 yerbas". Vale cuando el retiro o el artículo van **adelante** de la cantidad.
    Con la cantidad adelante ("hola, 5 yerbas para retirar", "10 yerbas retiro") Ventas lo
    toma por un pedido con retiro y **pregunta**: el cliente que venía a buscar lo ya
    pedido no lo compra dos veces mientras conteste que no;
  - algo que **ya pasó o que hizo otro**, escrito con tilde ("compró 10 yerbas", "llevó 10
    yerbas": sin la tilde serían "compro" y "llevo"), un "hago" sin "un pedido" atrás ("hago
    5 yerbas"), un "de" pegado adelante de la cantidad ("encargo de 5 yerbas", "de 5
    yerbas") o "5 yerbas de más". El "de" de un producto no molesta: "aceite de girasol 3
    cajas" y "de yerba quiero 2" se anotan;
  - un pedido dicho en la unidad de **adentro del bulto**: "quiero 10 paquetes de yerba"
    cuando la yerba se vende por "bolsón de 10 paquetes de 1 kg", o "quiero 6 botellas de
    aceite" con "caja de 12 botellas". No se sabe si son 10 bolsones o 1: Ventas no anota ni
    cotiza, y pregunta diciendo cómo se vende (`Todavía no anoté nada, para no equivocarme:
    dijiste "paquetes", y Yerba mate se vende por bolsón de 10 paquetes de 1 kg... ¿Cuántos
    querés de esos?`). La unidad de venta es la **primera palabra** de la columna
    `presentacion`; si esa palabra va adelante ("2 bolsas de azucar de 10 kg"), lo demás
    describe el bulto y el pedido se anota. "2 azucar de 10 kg", sin la unidad, pregunta.
    Lo de adentro son las palabras de la presentación que llevan **un número adelante**
    ("10 paquetes", "1 kg"); las demás describen y no frenan ("3 galletitas sin sal", con
    "paquete de 3 unidades sin sal", se anota). Tres casos para saber, si armás tu planilla:
    (1) si la presentación **arranca con un número** ("6 botellas de 2 litros", "12
    unidades", "x 6 latas") no hay palabra para el bulto: "quiero 6 botellas de agua"
    pregunta, y se pide con el nombre ("quiero 2 aguas") o con "bultos" ("quiero 2 bultos
    de agua"). Conviene escribirla con el bulto adelante: "pack de 6 botellas de 2 litros";
    (2) si lo de adentro se llama como el producto ("Huevos", "maple de 30 huevos"), "quiero
    30 huevos" pregunta siempre: se pide "quiero 2 maples de huevos"; (3) una presentación
    sin ningún número ("caja de botellas") toma por lo de adentro todas sus palabras menos
    la primera. Una abreviatura o un diminutivo ("10 paq de yerba", "6 botellitas") no
    recibe esta pregunta: recibe la cuenta por bultos enteros, y tampoco anota;
  - un pedido **con envío que no llega a las unidades de la regla**: primero el cliente
    decide si lo retira o suma más.

  Ante la duda no se anota: es el error que no le saca stock a nadie. El costo es que un
  pedido bien dicho con una palabra que no está en las listas no recibe la pregunta, y el
  cliente lo tiene que escribir de nuevo como le dice Ventas. Si tus clientes usan otra palabra para
  pedir, agregala en `palabras_de_pedir()` (en minúsculas y sin tildes).

  Lo que la pregunta **no** arregla, para saber: con una presentación que trae la cuenta
  sin un sustantivo ("caja x 6", "pack x 6", "x 12"), "quiero 6 vinos" se entiende como 6
  cajas, y la pregunta dice `Son 6 cajas enteras.` sin el "(no 6 ...)", porque no hay
  palabra para lo de adentro; "quiero 2 bultos de huevos", con "maple de 30 huevos",
  pregunta por la unidad aunque más arriba dice que con "bultos" se pide (ahí se pide
  "quiero 2 maples de huevos"); y contestar "1" o "uno solo" a una pregunta de Ventas no
  retoma el pedido: hay que escribirlo de nuevo.
- **Un pedido anotado no se anula desde la charla.** A "devuelvo 5 yerbas", "cancelame 5
  yerbas", "anulame el pedido" o "ya no quiero 5 yerbas", Ventas contesta, sin IA y sin tocar
  el stock: `No anoté nada. Y si es por un pedido que ya está anotado: desde esta charla no
  se anula ni se devuelve, eso lo arregla una persona del negocio.` (La mercadería que
  vuelve se suma con un `ingreso`.)
- **Pedir más de lo que hay no vende nada** (no se vende una parte): `De Yerba mate quedan
  40; no llego a 100.`
- **El mínimo** es el número de `stock_minimo`, arriba en el programa (un número entero, 0 o
  más). Si ese número, el del envío (`unidades_para_envio`) o el tope de un ingreso
  (`ingreso_maximo`) quedan mal puestos (con comillas, con decimales, negativos), el equipo
  no atiende y dice cuál es y cómo va; `probar` falla en todas las pruebas con ese mismo
  aviso. (`verificar` no lo mira: solo revisa que el programa esté bien escrito.) Cuando por una
  venta de un producto quedan **menos** unidades que esas, Depósito le avisa a Compras, una
  vez. También le avisa si alguien pide un producto que está en cero. Un producto que ya
  arranca por debajo del mínimo en la planilla **no** se anota hasta que alguien lo pide. Si
  Compras falla, la venta no se cae: Depósito lo intenta de nuevo con el pedido que sigue. Al
  abrir y al cerrar, el programa muestra lo que Compras tiene anotado, con lo que queda ese
  día (se lo pregunta a Depósito): `Compras: hay que reponer Azúcar (quedan 5).`
- **El stock de la planilla es el de arranque.** Depósito lo toma la primera vez que ve cada
  producto y de ahí en más lo lleva él: queda en `mi_negocio.memoria.json`, que se puede
  mirar con el Bloc de notas (ver [Memoria](#memoria-estado-recordado)). Cambiar el número en
  la planilla **no** cambia lo que Depósito recuerda. Un producto nuevo en la planilla sí
  entra, con su stock (en unidades enteras). Si sacás un producto de la planilla o le cambiás
  el nombre, lo que Depósito y Compras recordaban de él queda guardado: se limpia con
  `--olvidar`.
- **La mercadería que llega** se anota en la misma charla: `ingreso 30 azucar`. Va la
  palabra `ingreso` (así, primera y sin tilde), la cantidad y el nombre del producto, y nada
  más. Con un signo menos, un signo de pregunta, un punto, cualquier otra palabra ("ingreso 5
  de yerba", "ingreso 30 azucar gracias") o un número disparatado (más de `ingreso_maximo`,
  100000) no suma nada y explica cómo va. Lo mismo si está escrito parecido ("ingresó 30
  azucar", con la tilde que pone el celular; "ingreso: 30 azucar"): no suma y lo explica, en
  vez de tratarlo como una consulta de un cliente. Bien escrito, **Depósito también pregunta
  antes de sumar**: `Entendí: entran 30 x Azúcar (bolsa de 10 kg). Son 30 bolsas enteras.
  ¿Lo sumo? Contestá si o no.` Con `si` lo suma; con `no`, o con cualquier otra cosa, no
  suma nada (un cero de más se ve antes de tocar el stock). Si con eso el producto llega al mínimo, Compras lo
  tacha de su lista (y si vuelve a bajar, se pide de nuevo); si entró poco y **sigue por
  debajo del mínimo, el pedido de reposición queda anotado**, con el número nuevo. Ojo: lo
  puede escribir cualquiera que tenga el teclado, así que sirve mientras el teclado lo maneja
  alguien del negocio.
- **Para empezar de nuevo con el stock de la planilla**: `correr mi_negocio.mate --olvidar`,
  una vez. Borra lo que recuerdan Depósito y Compras (las lecciones no).
- **El contrato** (`contrato conversacion`, arriba en el programa) dice quién le puede hablar
  a quién y en qué orden: el cliente solo a Ventas, Ventas a Depósito, Depósito a Compras. Si
  el programa le pide una reserva a Depósito salteándose a Ventas, Mate lo frena:
  `charla 'a' en 'llega_el_cliente' no admite pregunta de (programa) a Deposito con 'Reservar'`.
  Cada renglón del cliente lleva su propio nombre de charla (`consulta-1`, `consulta-2`...).
  Un pedido son dos: en la primera Ventas contesta sola (repite el pedido y pide el `si`) y
  en la segunda, la del `si`, le pide la reserva a Depósito. El contrato no cambió de forma:
  el único camino a `Reservar` sigue saliendo de Ventas, y Ventas lo toma solo con el `si`.
- **`probar` y `ensayar` no tocan el stock.** En una prueba los agentes arrancan de cero y no
  se guarda nada. Un ensayo lee lo que Depósito recuerda pero no lo cambia: si de un producto
  ya se vendió casi todo, los casos que lo nombran van a contestar que no alcanza.
- **En los casos, el `si` del cliente va en un segundo renglón**, debajo de la pregunta:
  `después: si`. Sin eso, el caso mira la pregunta de Ventas ("Entendí: ... ¿Lo anoto?") y
  no llega a anotar nada (ver [Ensayar un mostrador](#ensayar-un-mostrador-ensayar)).
- **Un equipo creado antes de este cambio es una copia fija**: sigue anotando directo. Para
  tener la confirmación hay que crearlo de nuevo con `nuevo equipo` (con otro nombre, o en
  otra carpeta) y pasarle la planilla.
- **Los casos del equipo también miran la conversación**: `mi_negocio_casos.txt` exige, para
  cada pregunta, qué mensajes tienen que viajar entre los agentes y cuáles no (ver
  [Ensayar la conversación de un equipo](#ensayar-la-conversación-de-un-equipo)).
- **La lógica sale de los ejemplos 13 y 12**, en el momento de crear el equipo: hace falta la
  carpeta `mate` completa, y un equipo ya creado no cambia cuando se actualiza Mate.
- **Límites:** un pedido es de un producto por vez, como en el ejemplo 12; no hay precios ni
  mínimos distintos por cliente o por producto; y los tres agentes corren dentro del mismo
  programa, en la misma computadora.

### Varias copias de un agente

Declarar un `agente` ya crea uno con ese nombre. Con `crear` nacen más, cada uno con su estado:

```
sea norte = crear Vendedor llamado "Norte" { descuento: 0.05 }
sea sur = crear Vendedor llamado "Sur" { precios: { yerba: 3300 } }
sea otro = crear Vendedor
```

Entre llaves va el estado inicial que querés distinto; el resto arranca como en la declaración.
Tiene que ser del mismo tipo que el declarado: si `precios` arranca como mapa y le das un número,
Mate avisa (`Vendedor.precios arranca como mapa y le diste numero`). `nada` vale siempre
("sin tope", "sin cliente todavía"). Lo que le das reemplaza a lo declarado: esa parte de la
declaración ni se calcula.
`llamado` le pone nombre para la traza (`Vendedor Norte`); sin eso se llama `Vendedor#2`.
El nombre puede ser cualquier texto (`llamado "Sucursal " + ciudad`), pero tiene que ser un
texto (con un número o con `nada` es un error, y `llamado Sur` sin comillas también) y
no se repite: crear dos `Vendedor` llamados `"Norte"` es un error, porque no se los podría
distinguir.
Si un agente crea una copia mientras atiende un mensaje y después falla, esa copia se deshace
junto con su estado, y el nombre queda libre.
Las copias se guardan en variables y se pueden mandar dentro de un mensaje (tipo `agente` o `lista`).

### Varios archivos

```
usar "catalogo.mate"
```

Trae los mensajes, agentes, funciones y variables (`sea` y `var`) del otro archivo (se busca al
lado del que lo usa). Un nombre que ya vino de ahí no se puede declarar de nuevo: el error dice
de qué archivo viene. Lo que ese archivo ejecuta y sus pruebas no se traen, así que un mismo archivo sirve como
programa y como biblioteca. Usarlo dos veces no molesta. Ver `ejemplos/mercado.mate`.
Si el nombre va sin `.mate` (`usar "catalogo"`), Mate lo prueba también con `.mate`. Si el
archivo no aparece, el error sugiere el nombre parecido, avisa si el Bloc de notas lo guardó
como `.mate.txt` o muestra los `.mate` que hay en esa carpeta (con o sin `.mate` en el nombre); y si el error está adentro del archivo traído, dice quién lo trajo:
`(este archivo, catalogo.mate, se trajo con 'usar' desde mercado.mate, línea 5)`.

**Antes de correr**, Mate revisa los nombres (que todo lo que se nombra exista, y que las
funciones reciban la cantidad de valores que llevan: ver "Cuando algo sale mal") y los
contratos: avisa si a un mensaje le falta o le sobra un
campo, si un valor literal es del tipo equivocado, si le mandás a un agente (o a una copia
guardada con `sea`) algo que no sabe recibir, o si le preguntás a un agente que para ese mensaje
nunca llega a un `responder` (un `fallar` adentro de un `si` no cuenta como respuesta; un
`al recibir` que termina en `fallar` sí vale: falla siempre, a propósito). Lo que no se puede
saber de antemano se valida al construir el mensaje.

### Dos programas que se hablan: el buzón

Hasta acá los agentes vivían todos en el mismo programa. Con el **buzón**, un agente de un
programa le puede `enviar` un mensaje a un agente de **otro programa de la misma carpeta**:
Ventas corre en la PC del mostrador a la mañana, Depósito corre más tarde, y se entienden
igual. No hay red ni nada que instalar: el mensaje queda en un archivo y se entrega cuando
el otro programa corre.

```
usar buzon "deposito.mate"
```

Con ese renglón (arriba de todo, fuera de agentes y funciones), los agentes de
`deposito.mate` quedan como **destino de `enviar`**:

```
usar "mensajes.mate"
usar buzon "deposito.mate"

agente Ventas {
    al recibir Vender como v {
        enviar Reservar { pedido: v.pedido, producto: v.producto, cantidad: v.cantidad } a Deposito
    }
    al recibir Reservado como r { mostrar("Pedido {r.pedido}: quedan {r.quedan}.") }
}
```

```powershell
python mate\mate.py correr ventas.mate      # Buzón: dejé 1 mensaje para deposito.mate; le llega la próxima vez que corra.
python mate\mate.py correr deposito.mate    # Buzón: atendí 1 mensaje (1 de ventas.mate).   (y deja la contestación)
python mate\mate.py correr ventas.mate      # Pedido A-17: quedan 8.
```

El ejemplo completo está en `ejemplos/buzon_ventas.mate`, `ejemplos/buzon_deposito.mate` y
`ejemplos/buzon_mensajes.mate`, con sus pruebas. **Para correrlo, copiá antes esos tres
archivos a una carpeta tuya**: al correr, Mate deja al lado de cada programa su memoria
(`.memoria.json`) y la carpeta de su buzón (`.buzon`), y entre los ejemplos molestan.

**La regla, en un renglón:** los mensajes para otro programa **salen cuando el programa
termina y guarda**; los que llegaron **se atienden cuando el programa termina sus
renglones**. Si cerrás la ventana con la X, no sale ni se guarda nada. Si el programa se
corta con un error o con Ctrl+C, lo que sus agentes ya habían dejado para otro programa
**sale igual** (se guarda junto con su estado), pero lo que le llegó **no se atiende**: Mate
avisa cuántos mensajes quedaron esperando.

- **`buzon` no es una palabra nueva**: solo significa algo después de `usar` (como `python`),
  así que sigue sirviendo como nombre de variable. Tampoco hay funciones incluidas nuevas.
- **Qué trae `usar buzon`.** Mate lee el otro archivo (y lo que ese trae con `usar`) pero
  **nunca lo ejecuta** ni carga su Python. De ahí toma sus agentes, con lo que cada uno sabe
  recibir, y los mensajes **que cruzan**: los de esos `al recibir`, lo que `responde` cada
  uno y los mensajes que llevan adentro. No trae funciones, variables, estado ni pruebas.
  El otro programa tiene que estar en la misma carpeta (sin subcarpetas ni rutas). Dos
  programas pueden nombrarse mutuamente.
- **Los dos tienen que decir lo mismo.** Lo más cómodo es declarar los mensajes en un solo
  archivo (`mensajes.mate`) y traerlo con `usar` desde los dos. Si un mensaje que cruza está
  declarado distinto en cada programa, el error sale antes de correr y dice los dos
  renglones. Tampoco puede haber dos agentes con el mismo nombre, aunque uno sea de otro
  programa (lo que llega a los dos desde el mismo archivo traído con `usar` es lo mismo y no
  choca).
- **Para qué sirve un agente de otro programa**: como destino de `enviar` (suelto, en una
  lista o guardado en una variable), en `simular` dentro de una prueba y para mostrar su
  nombre. No se le puede `preguntar` (ese programa puede no estar corriendo: se le manda con
  `enviar` y la contestación se recibe con un `al recibir`), ni `crear` una copia, ni usar
  `aprender`, `lecciones` o `a_json` con él, ni mirarle el estado, ni ponerlo adentro de un
  mensaje. Cada cosa da su error, antes de correr cuando se puede saber. En la `consola` se
  puede escribir el `enviar`, pero no sale nada para el otro programa, y lo avisa.
- **El contrato se controla dos veces.** Al enviar, como siempre: si el otro agente no tiene
  ese `al recibir`, sale `Deposito no sabe recibir 'X'` en el renglón del `enviar`, y un valor
  escrito a mano que rompe la regla de su campo frena antes de correr. Y **al llegar**, con
  el contrato del que recibe: un programa nunca confía en lo que hay en su buzón.
- **Contestar.** En el que recibe, `remitente` es el agente del otro programa, y `responder`
  le manda la contestación por su buzón: no hace falta `usar buzon` para contestar. Para
  mandarle otra cosa (`enviar X a remitente`) sí hay que agregar el `usar buzon` de su
  programa. Si lo había mandado el programa suelto (no un agente), no hay a quién contestar,
  como siempre.
- **Un mensaje que no se puede entregar no corta el programa.** Si no cumple el contrato, o
  el agente no existe, o no es un archivo que se entienda, Mate avisa
  (`aviso: no entregué un mensaje del buzón: Reservar de Ventas (ventas.mate) para Deposito
  no cumple el contrato: Reservar.cantidad no puede valer 500...`), sigue con los demás y
  deja el archivo **tal como llegó** en la carpeta `rechazados`, con un `.motivo.txt` al
  lado. Para intentarlo de nuevo alcanza con moverlo a la carpeta de arriba (si vuelve a
  fallar, el que envió recibe otro aviso). Si el agente
  **falla** mientras atiende un mensaje válido, pasa lo de siempre (su estado vuelve atrás y
  el error queda anotado) y además el mensaje va a `rechazados`: no se reintenta para
  siempre.
- **El que envió se entera.** Cuando un mensaje se rechaza, vuelve un aviso por el buzón: en
  su próxima corrida le llega al `al fallar` del agente que lo había mandado (`f.motivo`,
  `f.mensaje`, `f.destino`). Sin `al fallar`, o si lo mandó el programa suelto, sale como un
  `aviso:`. Un aviso de falla nunca se contesta con otro.
- **`probar` y `ensayar` no escriben ni leen ningún buzón**, y `verificar` tampoco crea nada.
  En una prueba, lo enviado a otro programa se ve con `mensajes_enviados()`; con
  `simular Deposito al recibir Reservar como r { responder ... }` ese agente contesta ahí
  mismo; y la llegada de una contestación se prueba mandándola desde la prueba
  (`enviar Reservado { ... } a Ventas`). En el archivo de casos de `ensayar` vale
  `tiene que viajar: Reservar de Ventas a Deposito`.
- **Con `--traza`** se ve qué va y qué viene:

  ```
    ·  2. Ventas → Deposito (deposito.mate): Reservar { pedido: "A-17", ... }   (conversación 1, al buzón: sale al terminar)
    ·  1. Ventas (ventas.mate) → Deposito: Reservar { pedido: "A-17", ... }   (conversación 1, del buzón)
    ·  2. Deposito → Ventas (ventas.mate): Reservado { ... }   (conversación 1, al buzón: sale al terminar, en respuesta al 1)
  ```

- **Para mirar un buzón sin tocarlo**: `python mate\mate.py buzon deposito.mate` dice cuántos
  mensajes esperan y de quién, cuántos están por salir y cuáles se rechazaron, con el motivo.
  Lo que sigue en la carpeta pero ya se atendió (quedó de un corte) lo cuenta aparte: no se
  entrega de nuevo.
  (Si tenías un programa llamado `buzon.mate`, se corre con `correr buzon.mate`.)

**Dónde queda cada cosa.** El buzón de `deposito.mate` es la carpeta `deposito.buzon`, al
lado del programa: un archivo `.json` por mensaje (el "sobre": quién lo manda, para quién, a
qué conversación pertenece, a cuál contesta y el mensaje como lo da `a_json`), la carpeta
`rechazados` y un archivo `candado`. Esa carpeta la lleva Mate: `escribir_archivo` y
`agregar_a_archivo` no escriben ahí, y Mate nunca escribe a través de un acceso directo
que alguien haya dejado adentro (ni en los archivos provisorios `.tmp` ni en el `candado`):
lo saca y crea un archivo de verdad. Tampoco lee a través de uno: cada sobre se abre una
sola vez, sin seguir accesos directos, y se controla que sea un archivo común sobre ese
mismo archivo ya abierto (así nadie lo cambia entre que Mate lo mira y lo lee); lo que no
es un archivo común queda ahí, sin atender ni borrar. (En Windows el sistema no deja pedir
"abrir sin seguir accesos directos": ahí Mate abre y después controla que lo que abrió sea
el mismo archivo que está en la carpeta con ese nombre. Esa parte no se probó en una
Windows de verdad.) Los provisorios llevan el número del
proceso en el nombre: dos corridas que escriben a la vez no se pisan el suyo; si una
corrida muere justo en el medio, el suyo puede quedar (`algo.1234-ab12cd34.tmp`): Mate lo
borra solo cuando tiene más de un día. Lo que un programa ya atendió y lo que todavía tiene
que repartir queda anotado en su archivo de memoria (`deposito.memoria.json`, en la parte
`"buzon"`), que `corregir`, `lecciones` y `--olvidar` no tocan. Esas dos funciones tampoco
escriben en la memoria de un programa nombrado con `usar buzon` (la de otros programas de
la carpeta que no se nombran queda sin cuidar: no la uses como nombre de archivo).

**Una sola vez, aunque se corte.** Al terminar, Mate guarda **en una sola escritura** el
estado de los agentes, los mensajes que ya atendió y los que tiene que dejarles a otros
programas; recién después los reparte, mueve los rechazados y borra los atendidos. Si el
programa termina con un error o con Ctrl+C, guarda lo atendido hasta ahí y lo demás sigue
en el buzón; y si un agente ya había anotado algo y dejado un mensaje para otro programa
(un mostrador que anotó el último pedido y se cierra con Ctrl+C), ese mensaje sale junto
con lo anotado: no queda un programa sabiendo algo que el otro no. Si se corta de golpe (la X de la ventana, un corte de luz), la corrida
siguiente termina el trabajo: lo que no se guardó se atiende de nuevo, y lo que ya se había
guardado no se repite (cada mensaje lleva un `id`, y el que recibe anota los que ya
atendió). Lo único que se puede repetir es lo que el agente había mostrado en pantalla.

**Lo que hay que saber (límites de esta versión):**

- **Un programa no se queda escuchando.** Recibe cuando lo corren, y manda cuando termina.
  Un mostrador abierto todo el día manda y recibe recién al salir con `chau`. **Si se lo
  cierra con Ctrl+C manda, pero no recibe**: avisa cuántos mensajes quedaron esperando, y
  se atienden la próxima vez que termine solo. Quien siempre sale con Ctrl+C no recibe nunca.
- **El buzón se atiende al final**, después de los renglones del programa (así un agente ya
  está preparado: su lista cargada, su planilla leída), en una sola pasada: lo que llegue
  mientras tanto queda para la próxima corrida. En una corrida se atienden hasta 1.000
  mensajes; si hay más, avisa y el resto espera.
- **El orden**: los mensajes de un mismo programa llegan en el orden en que los envió,
  dentro de una corrida y de una corrida a la siguiente, aunque se corran una atrás de la
  otra (el nombre de cada sobre arranca con la hora en que empezó la corrida, con sus
  millonésimas de segundo). Lo que puede desordenarlos: que el reloj de la PC se atrase
  entre dos corridas, o dos ventanas del mismo programa abiertas a la vez. Entre programas
  distintos no se promete orden, y el aviso de que un mensaje falló puede llegar antes que
  las contestaciones de los demás.
- **Correr dos veces un programa que envía manda dos mensajes.** Para que el negocio no lo
  tome dos veces, el mensaje lleva un dato propio (`pedido: "A-17"`) y el que recibe lo
  controla, como en el ejemplo.
- **Dos ventanas del mismo programa a la vez**: si el programa tiene `estado recordado`
  (como el Depósito del ejemplo), no se puede: la segunda avisa `ya hay otra ventana abierta
  con deposito.mate`, termina y no toca la memoria ni el buzón; los mensajes los atiende la
  que ya estaba, o la próxima corrida. Así una ventana vieja ya no pisa el efecto de un
  mensaje atendido. Mientras tanto los demás programas le pueden seguir dejando mensajes, y
  `buzon deposito.mate` se puede mirar siempre. Si el programa no tiene `estado recordado`,
  las dos ventanas corren y el buzón lo atiende una sola (la otra avisa y no recibe); lo que
  quedó por salir de una corrida cortada lo reparte una sola, con el candado de la memoria
  tomado y leyendo la memoria de nuevo en ese momento. La ventana que atiende el buzón toma
  el candado de la memoria **antes del primer mensaje y no lo suelta hasta guardar**: un
  mensaje no se atiende nunca si después no se va a poder anotar que se atendió. Si ese
  candado lo tiene otra corrida y no lo suelta en un par de segundos, no atiende nada: avisa
  `sin candado no atiendo el buzón` y los mensajes quedan en su carpeta para la próxima vez.
- **Sin candado no sale ni entra ningún mensaje.** Si Mate no puede tomar el candado de la
  memoria (la carpeta está en un lugar donde el sistema no los da, como algunas carpetas de
  red; no se puede crear el archivo; o con ese nombre hay otra cosa), no escribe nada de lo
  que ese candado cuida: ni la memoria ni un solo sobre.
  - Un programa con `estado recordado` no arranca (ver [Memoria](#memoria-estado-recordado)).
  - Un programa que les envía mensajes a otros (tiene `usar buzon`) tampoco arranca, aunque
    no tenga `estado recordado`: necesita el candado para anotar y repartir lo que envía.
    Avisa qué pasó y qué podés hacer, termina con código 2 y no toca nada; lo que tenía por
    salir sigue anotado (se ve con `buzon ventas.mate`, en "Por salir").
  - Un programa que no envía nada corre igual, pero no reparte lo que le había quedado por
    salir (avisa `Sin candado no reparto mensajes`; sigue anotado y sale la próxima vez que
    corra y pueda tomar el candado) ni atiende lo que le dejaron (avisa `Sin candado no
    atiendo el buzón`; los mensajes quedan en su carpeta). Lo mismo si lo que no puede tomar
    es el candado de la carpeta del buzón.
  - Si el candado andaba al arrancar y deja de poder tomarse justo al terminar (una falla
    pasajera, u otra ventana del mismo programa que no lo suelta en 10 segundos), Mate
    tampoco escribe: avisa con `error:` que lo que el programa envió en esa corrida **no
    salió ni quedó anotado** (hay que hacerlo de nuevo), y termina con código 1. (Lo que
    llegó al buzón ya no corre ese riesgo: se atiende con el candado en la mano.)

  Nada sale ni se atiende dos veces; para destrabarlo, copiá la carpeta de los programas a
  un disco de esa computadora.
- **Carpetas sincronizadas** (OneDrive, Dropbox): no están cubiertas. El buzón está pensado
  para una carpeta común de una misma PC. Para hablar con otra máquina están los
  [socios](#dos-negocios-que-se-hablan-los-socios), que sí aguantan una carpeta sincronizada.
- **Si el archivo de memoria se rompe** (o se usa `--olvidar` sobre una memoria rota) se
  pierde la lista de mensajes ya atendidos y los que estaban por salir.
- **Un mensaje pesa hasta 1 MB** y **todavía no puede llevar un agente adentro** (ni un mapa
  cuya única clave sea `agente`: esa forma está reservada). El `contrato conversacion` cubre
  solo lo de adentro de un programa: un mensaje de ese contrato no puede ir a otro.
- **De quién se recibe (0.8).** Un programa entrega solo lo que viene de un programa que
  **conoce**: uno que él nombra con `usar buzon`, o uno de la misma carpeta que lo nombra a
  él con `usar buzon` (Depósito recibe de Ventas porque Ventas lo nombra). Además el agente
  que figura como remitente tiene que existir en ese programa. Un sobre a nombre de un
  programa que no está en la carpeta, o que no tiene esa relación, va a `rechazados` con el
  motivo `no conozco a '...'`, y **no se le contesta** (el aviso se escribiría en una carpeta
  con el nombre que eligió quien dejó el sobre). Y un **aviso de falla** solo se toma si
  nombra un mensaje que este programa le mandó de verdad a ese programa (recuerda los
  últimos 2000 que envió): uno inventado va a `rechazados`.
- **Quién puede escribir en el buzón.** Los sobres del buzón local todavía no van firmados
  (los que cruzan entre negocios, sí). Quien puede
  escribir un archivo en esa carpeta puede también editar los `.mate`, o crear uno que
  nombre a tu programa y así pasar por conocido: la carpeta tiene que ser de confianza. No
  puede lograr que Mate lea o escriba fuera de la carpeta, ni que ejecute algo, ni meter un
  agente adentro de un mensaje, ni colgar el programa. La firma es para lo que cruza entre
  negocios (los [socios](#dos-negocios-que-se-hablan-los-socios)). El motivo de una falla
  entre programas de la misma carpeta viaja tal cual (puede llevar texto de un error de
  adentro; al mostrarlo, lo que no se ve o engaña al ojo va escrito con su número), y la
  carpeta `rechazados` no se limpia sola.
- **Sin probar en una Windows de verdad**: el candado del buzón y el paso a `rechazados` se
  probaron en Linux. Si algo de esto falla con `py`, avisá.

Sobre esta base se armaron, en la 0.8, los [socios](#dos-negocios-que-se-hablan-los-socios):
programas de negocios distintos, en máquinas distintas, que se mandan sobres firmados por
una carpeta compartida.

### Dos negocios que se hablan: los socios

El buzón conecta dos programas de la **misma carpeta**. Los **socios** (0.8) conectan
programas de **negocios distintos, en máquinas distintas**: tu programa de compras le manda
el pedido al programa de tu proveedor, y el de él te contesta con precio y disponibilidad.

Mate sigue sin abrir conexiones de red y sin levantar servidores. Lo único que hace es leer
y escribir archivos en una **carpeta que las dos máquinas ven**: una carpeta de OneDrive, de
Google Drive o de Dropbox compartida entre los dos, una carpeta de red o un pendrive que va
y viene. Hacen falta tres cosas:

1. **Una carpeta compartida**, aparte, solo para ese par de negocios.
2. **Una clave** que acuerdan entre los dos, una sola vez. Con ella cada mensaje viaja
   **firmado**: lo que no trae la firma de tu socio no se entrega.
3. **Tu si.** Nada de lo que manda otro negocio llega a un agente solo: Mate te lo muestra
   entero y pregunta `¿Lo entrego?`, mensaje por mensaje.

Desde la 0.9 los mensajes pueden viajar además **cifrados**: depende de la clave. Con una
clave **cifrada** (la que sale sola si en la PC está la biblioteca de cifrado), quien ve la
carpeta compartida no los puede leer. Con una clave sin cifrar (todas las de la 0.8) van
firmados pero **no cifrados**: quien puede ver la carpeta compartida los puede leer. Está
contado en
[Agentes que se hablan en su propio idioma, cifrado](#agentes-que-se-hablan-en-su-propio-idioma-cifrado),
y lo que falta en [los límites](#límites-de-los-socios), más abajo.

#### Ensayarlo en una sola PC: `nuevo socio`

Antes de coordinar nada con otro negocio, se puede probar todo en tu máquina:

```
python mate\mate.py nuevo socio
```

Eso crea la carpeta `ensayo_de_socios` (o la que le digas: `nuevo socio mi_ensayo`) con tres
adentro, y muestra los pasos para copiar tal cual en PowerShell:

| Carpeta | Qué es |
|---|---|
| `comprador` | el negocio que compra: `comprador.mate` y su copia de `trato.mate` |
| `proveedor` | el negocio que vende: `proveedor.mate` y su copia de `trato.mate` |
| `compartida` | la carpeta que comparten los dos (hace de OneDrive) |

Los dos ya tienen cargada una **clave de ensayo**, al azar, que no se muestra: **cifrada**
si en tu PC está la biblioteca de cifrado, y sin cifrar si no (el ensayo anda igual, y lo
dice). Al final, `buzon comprador.mate` muestra en qué quedó el pedido. Son seis
corridas: el comprador manda el pedido; el proveedor lo recibe (`si`) y cotiza; al
comprador le llega la cotización (`si`); el comprador corre de nuevo y el programa le
pregunta si confirma (`si`); al proveedor le llega la confirmación (`si`) y recién ahí
descuenta stock; al comprador le llega el aviso (`si`). Son los ejemplos
`14_comprador.mate`, `14_proveedor.mate` y `14_trato.mate` de `mate\ejemplos`.

La clave de ensayo no sirve para un socio de verdad, y esa carpeta **no se le manda a
nadie** (adentro está la clave): cada corrida lo avisa, en un renglón. Para pasar a un socio
real, cada negocio se queda con su carpeta, en su máquina, y generan una clave nueva (más
abajo).

**Qué se le pasa al otro negocio para que arranque, y qué no se pasa nunca.** Para trabajar
con un socio de verdad, él necesita en su PC el programa de su lado:

| Se le pasa (no llevan nada secreto: van en un pendrive o por mail) | No se pasa **nunca**, ni a tu socio ni a nadie |
|---|---|
| Su programa y el trato. Si vos sos el comprador, a tu proveedor le pasás `proveedor.mate` y `trato.mate` (los dos `.mate` de la carpeta `proveedor`); si sos el proveedor, `comprador.mate` y `trato.mate` | `comprador.socios.json` y `proveedor.socios.json`: ahí está la **clave**. Quien los tenga puede firmar mensajes como ustedes. Cada PC arma el suyo con la orden `socio` |
| Mate, si todavía no lo tiene: la carpeta `mate` entera | La **memoria** de cada programa: los `.memoria.json`, los `.bitacora.txt` y las carpetas `.buzon`. Tienen tus pedidos, tu stock y la cuenta de los mensajes: con una memoria copiada los dos programas se desordenan (y hay que renovar la clave) |
| | La carpeta `ensayo_de_socios` entera (lleva las dos cosas de arriba) |

Él los pone en una carpeta suya, en su PC (fuera de OneDrive y de la carpeta compartida), y
ahí carga la clave con `socio aceptar` (más abajo). La **invitación** (`invitacion-mate.txt`)
es aparte: va solo en un pendrive o en mano, nunca por mail ni en la carpeta compartida, y Mate
la borra al cargarla. En la carpeta compartida no se copia nada a mano: ahí escribe y borra
Mate.

**Ojo al pasar del ensayo a lo real: las carpetas se acuerdan del ensayo.** El pedido A-17
ya figura mandado o confirmado y el stock ya está descontado, así que la primera corrida de
verdad no mandaría nada. Antes, cada uno cambia en su programa los datos de muestra por los
suyos y corre **una** vez con `--olvidar`, que arranca con la memoria limpia. En
`comprador.mate` el pedido está en el renglón que empieza con `enviar Pedir` y dice `"A-17"`,
debajo del título "El programa": con el Bloc de notas se encuentra buscando `A-17` en el menú
Edición, Buscar. **No** es ninguno de los `enviar Pedir` del final del archivo: esos son de
las pruebas (P-1 a P-8) y cambiarlos no manda nada.

```
python mate\mate.py correr comprador.mate --olvidar
```

Una corrida que no tiene nada que mandar ni que recibir también lo dice (`Socios: no llegó
nada nuevo de Cliente.`): si corrés los pasos en otro orden, sabés que anduvo.

#### En el programa: `usar socio`

```
usar "trato.mate"
usar socio Proveedor acepta Cotizacion, Confirmado
```

- `trato.mate` tiene los mensajes que cruzan. **Cada negocio tiene su copia** y la trae con
  `usar`; las dos tienen que decir lo mismo.
- `Proveedor` es **cómo llamás vos** al otro negocio (con mayúscula adelante). Del otro
  lado te pueden llamar `Cliente`: no hace falta ponerse de acuerdo en los nombres.
- Después de `acepta` van **los únicos mensajes que le recibís**. Cualquier otro se rechaza
  solo, y a tu socio le vuelve el aviso. Sin `acepta`, solo le mandás.
- `socio` y `acepta` no son palabras reservadas: solo significan esto después de `usar`.
- (0.9) Si el trato dice además **el orden** de la conversación, se agrega el papel que
  hace tu socio: `usar socio Proveedor como proveedor acepta Cotizacion, Confirmado` (así
  está en el ejemplo 14). Con `como`, el `acepta` se puede omitir: sale del trato. Está en
  [El trato, con pasos](#el-trato-con-pasos).

`Proveedor` queda como destino de `enviar` (y como `remitente`, así que `responder` anda):

```
enviar Pedido { pedido: "A-17", producto: "yerba", cantidad: 10 } a Proveedor
```

Se le manda **al negocio**, no a un agente de adentro: del otro lado lo recibe el único
agente que tiene `al recibir Pedido`. Por eso `verificar` da un error, antes de correr, si
un mensaje de tu `acepta` no está declarado o no tiene **exactamente un** agente que lo
reciba. Un socio tiene las mismas prohibiciones que un agente de otro programa: no se le
puede `preguntar` (su programa corre en otro momento), ni `crear`, ni mirarle el estado, ni
meterlo adentro de un mensaje, y un `contrato conversacion` no cruza.

Un mensaje entre negocios es **corto**: hasta 8 KB en total, textos de hasta 500 letras,
números de hasta 60 cifras (0.8.1) y hasta 4 cosas una adentro de otra. Es así porque se te
muestra entero antes del `si`: lo que no entra en pantalla no se recorta, se rechaza.

Y sus textos van **en un solo renglón y sin caracteres que no se ven**: un texto con un salto
de renglón, un tabulador, un carácter de control o de dirección de texto no sale hacia un
socio (el `enviar` da un error) ni entra (se rechaza, y a tu socio le vuelve `no cumple el
contrato`). Es una barrera de seguridad: una vez que dijiste `si`, el `mostrar` de tu agente
imprime ese texto tal cual, y con esos caracteres un socio malicioso podría dibujar en tu
pantalla una pregunta falsa y esconder la verdadera.

`probar`, `verificar`, `ensayar` y la consola no leen ni escriben nada de socios, igual que
con el buzón. En una prueba se mira lo que salió (`mensajes_enviados("Pedido")[0].a ==
"Proveedor"`), lo que contesta el socio se pone con `simular Proveedor al recibir ...`, y la
llegada se prueba mandando el mensaje desde la prueba.

#### La clave: cómo se genera y cómo se le pasa al otro

La clave **no va en el programa**. Vive en un archivo aparte, al lado del programa
(`comprador.mate` → `comprador.socios.json`), que maneja solo la orden `socio`. Ese archivo
**no se copia, no se manda y no se sube a ningún lado**: quien lo tenga puede firmar
mensajes como vos o como tu socio.

Uno de los dos la genera. Parado en la carpeta de su programa:

```
python mate\mate.py socio invitar comprador.mate Proveedor
```

Mate pregunta dos cosas: cuál es la **carpeta compartida** (la ruta completa) y **cómo le
pasás la clave** a tu socio. Nunca por mail ni por WhatsApp. Hay dos caminos:

1. **En un pendrive o en mano (lo recomendado).** Mate escribe un archivo
   `invitacion-mate.txt` donde le digas (por ejemplo `E:\`, el pendrive). Se lo llevás a tu
   socio. Mate se niega a escribirlo adentro de la carpeta compartida.
2. **Dictada por teléfono.** Mate muestra la clave **una sola vez**, en 11 grupos de 4
   cifras, para leérsela. Son cifras y no letras para que no se confunda una B con una V.
   Es la única vez que la clave se ve entera, y solo en una ventana de verdad (si la salida
   va a un archivo, se niega).

El otro negocio, parado en la carpeta de su programa:

```
python mate\mate.py socio aceptar proveedor.mate Cliente
```

Mate le pregunta por su carpeta compartida (en su máquina la ruta es otra) y por la
invitación: si la tiene en un archivo, dónde está (la carga y **la borra**); si se la
dictaron, la tipea **sin que se vea** en pantalla. Las últimas 4 cifras son de control: si
se equivoca en una, Mate se da cuenta y no la carga.

Si preferís no contestar preguntas, las tres cosas se pueden decir en la orden. En
PowerShell las rutas van entre comillas simples:

```
python mate\mate.py socio invitar comprador.mate Proveedor --carpeta='C:\Users\vos\OneDrive\ConMiProveedor' --invitacion='E:\'
python mate\mate.py socio aceptar proveedor.mate Cliente --carpeta='D:\Dropbox\ConMiCliente' --invitacion='E:\'
```

(Con `--dictar` en vez de `--invitacion`, se dicta. La clave misma **nunca** va en la
orden: quedaría guardada en el historial de PowerShell.)

**El número de control.** Los dos terminan viendo un número de 6 cifras, por ejemplo
`482 913`. Es obligatorio: **llamá a tu socio y comparen el número**. Si no ven el mismo,
alguien cambió la clave en el camino (un pendrive cambiado, por ejemplo): no la usen. Es
lo único de la clave que Mate muestra, y aparece al lado de cada mensaje que llega.

| Orden | Qué hace |
|---|---|
| `socio invitar comprador.mate Proveedor` | genera la clave de ese socio y dice cómo pasársela. No pisa una que ya esté |
| `socio aceptar proveedor.mate Cliente` | carga la clave que te pasó tu socio (del archivo de invitación, o tipeada sin que se vea) |
| `socio renovar comprador.mate Proveedor` | cambia la clave por una nueva (pide un `si`). Tu socio la tiene que aceptar de nuevo. Lo que estaba por salir, esperando tu `si` o viajando en la carpeta compartida con la clave vieja deja de valer, con aviso |
| `socio cifrar comprador.mate Proveedor` | (0.9) cambia una clave sin cifrar por una **cifrada** (pide un `si`, y hace falta la biblioteca de cifrado). Es un `socio renovar` que además cambia el modo: tu socio la tiene que aceptar de nuevo |
| `socio quitar comprador.mate Proveedor` | saca la clave (pide un `si`): con ese socio no se manda ni se recibe más |
| `socio carpeta comprador.mate Proveedor --carpeta=F:\Compartida` | (0.8.1) cambia **solo** dónde está la carpeta compartida. La clave queda igual y tu socio no tiene que hacer nada |
| `socio cerrar comprador.mate Proveedor A-17` | (0.9) cierra **de tu lado** la conversación de ese pedido, que ya no va a seguir (pide un `si`; con `--todas`, todas las abiertas). No toca la clave. Está en [En qué anda cada pedido](#en-qué-anda-cada-pedido-buzon) |
| `buzon comprador.mate` | muestra, sin tocar nada, lo que hay con cada socio: el número de control y si la clave es cifrada, la carpeta (y si se ve), lo que está por salir, lo que espera tu `si`, los números que faltan y (0.9) la huella del trato y en qué anda cada conversación |

Si un programa tiene `usar socio Proveedor` y todavía no tiene la clave, **corre igual**:
avisa qué orden falta, y lo que le mande a ese socio queda anotado y sale cuando la clave
esté. No es un error.

**Si la carpeta compartida cambió de lugar** (al pendrive le tocó otra letra, o moviste la
carpeta de OneDrive), Mate avisa `no veo la carpeta compartida con Proveedor` y dice la orden
para arreglarlo. No hace falta cambiar la clave (0.8.1):

```
python mate\mate.py socio carpeta comprador.mate Proveedor --carpeta='F:\Compartida'
```

Sin `--carpeta`, Mate muestra cuál tiene anotada y pregunta por la nueva. Cambia solo eso: la
clave, el número de control y la cuenta de los mensajes quedan como estaban, y lo que estaba
por salir sale a la carpeta nueva en la próxima corrida. Tiene que ser **la misma carpeta que
ve tu socio** (el mismo pendrive, la misma carpeta de la nube), aunque en cada PC tenga otra
ruta. Si en cambio los dos pasan a una carpeta nueva, cada uno hace su `socio carpeta`, y lo
que haya quedado sin traer en la vieja **no se muda solo**. Si en la carpeta de antes
quedaron mensajes tuyos que tu socio no trajo, `socio carpeta` te dice cuántos son. Lo más
simple es que tu socio corra su programa una vez más con la carpeta de antes, antes de hacer
su `socio carpeta`: así los recibe. Si ya no puede, esos mensajes se pierden: avisale, y lo
que pedían se hace de nuevo desde tu programa (un pedido, con otro número de pedido).

Mientras la carpeta no se vea, el aviso sale en cada corrida. La orden que muestra trae
`F:\Compartida` **de ejemplo**: ahí va la ruta donde está ahora la carpeta.

**Renová la clave** (`socio renovar` de un lado, `socio aceptar` del otro) si se perdió o
pudo haberse copiado el pendrive, la invitación o el archivo `.socios.json`; si restauraste
una copia vieja de la carpeta del programa, o la copiaste a otra PC; o si Mate avisa `se
perdió la cuenta de los mensajes` o `tu socio repitió un número`. Una misma clave va en un
solo programa de cada lado: no la cargues en dos.

**Entre el `socio renovar` de uno y el `socio aceptar` del otro conviene que ninguno corra
su programa** (la invitación puede tardar días en llegar en un pendrive). Si igual corren,
no se pierde nada callado:

- Lo que manda **el que renovó** va firmado con la clave nueva. El otro todavía no la tiene:
  Mate no lo entrega, no lo rechaza y **no lo borra** de la carpeta compartida; avisa
  (`firmado con otra clave... cargá la nueva con socio aceptar`) y lo entrega en la corrida
  siguiente a cargarla.
- Lo que manda **el que todavía tiene la clave vieja** ya no vale. El que renovó tampoco lo
  borra: avisa. Y al que lo mandó, cuando acepta la clave nueva, Mate le avisa fuerte en la
  primera corrida (`OJO: 1 mensaje que le habías mandado... tu socio NO lo recibió`) y saca
  ese archivo. Hay que mandarlo de nuevo.
- Lo mismo le pasa al que renueva con mensajes suyos todavía en la carpeta: `socio renovar`
  le dice cuántos son antes de pedirle el `si`.

**La invitación nunca va en la carpeta compartida**, tampoco copiada a mano "porque es la
carpeta que vemos los dos": lleva la clave entera, y ahí la lee quien vea la carpeta (y
queda en la papelera y en el historial de la nube). Si Mate encuentra una invitación ahí
adentro (o en `de-a` o `de-b`), no manda ni recibe nada con ese socio hasta que la saques, y
`socio aceptar` se niega a cargarla desde ahí: esa clave ya no sirve, hay que hacer `socio
renovar` y llevar la invitación nueva en un pendrive (o dictarla).

#### Lo que llega: el `si`

Cuando corrés tu programa, después de sus renglones (y del buzón), Mate mira la carpeta
compartida. Por cada mensaje de tu socio que trae su firma en regla y cumple lo que le
aceptás:

```
Proveedor (control 482 913, cifrado) te manda Cotizacion { pedido: "A-17", producto: "yerba", cantidad: 10, precio_unitario: 3500, total: 35000, hay: verdadero, vale_hasta: "fin de mes" }
  escrito el 24/11/2026 10:32 según el reloj de tu socio. Lo recibe: Compras.
  Trato: pedido A-17: Cotizacion; después te toca Confirmacion.
¿Lo entrego? (si / no / despues)
```

(Desde la 0.9, al lado del número de control dice `cifrado` o `SIN cifrar`, según la clave.
El renglón `Trato:` aparece cuando el trato tiene pasos: dice de qué conversación es el
mensaje y qué sigue. Aunque viaje cifrado, acá lo ves entero: se descifra en tu PC.)

- **`si`**: se le entrega al agente, igual que cualquier mensaje.
- **`no`**: no se entrega; queda en `rechazados` y a tu socio le vuelve el aviso de que lo
  descartaste.
- **Enter, `despues`, cualquier otra cosa, sin teclado o Ctrl+C**: queda esperando, y Mate
  avisa cuántos hay. Vuelve a preguntar la próxima vez que corra.

Solo vale `si`. No existe "si a todos": es mensaje por mensaje. Lo que ves es **lo mismo
que recibe el agente**, entero y ya validado con tu contrato. Los textos van entre comillas.
Un mensaje con caracteres que no se ven o engañan al ojo (de control, de dirección de texto,
un salto de renglón) **no llega a la pregunta**: se rechaza antes. Y si algo así apareciera
igual en un aviso, en la traza o en un motivo, va escrito con su número (`\u202e`).

El `si` aprueba **la entrega**, no el negocio. Un socio con la clave puede mandar un pedido
bien armado y falso. Por eso lo que mueve plata o stock lleva además el control del propio
agente, como en el ejemplo: el proveedor descuenta stock solo si el pedido está cotizado,
el total coincide con el cotizado y no estaba ya confirmado. La fecha que se muestra es la
que dice el reloj de tu socio y **no decide nada**: una confirmación demorada semanas sigue
siendo válida para Mate; si una cotización vence, eso lo controla tu programa (`vale_hasta`)
y tu `si`.

Lo que **sale** hacia un socio no pide un `si` nuevo: lo decide tu programa. En el ejemplo,
la confirmación sale recién cuando contestás `si` a un `leer`.

Si el otro lado no atiende un mensaje tuyo, te vuelve un **aviso de falla**. El motivo es
uno de una lista cerrada (`no cumple el contrato de tu socio`, `tu socio no acepta ese tipo
de mensaje`, `el dueño lo descartó`, `el programa de tu socio falló al atenderlo`): nunca
viaja el texto de un error de adentro de un programa. Si tu agente tiene `al fallar`, ese
aviso también pasa por tu `si`; si no, se muestra y listo. Solo vale el aviso de un mensaje
que tu programa le mandó de verdad a ese socio, y uno solo por mensaje.

**A un aviso de falla conviene contestarle `si`.** No es un pedido nuevo: es la noticia de
que algo tuyo no se atendió. Con `si`, tu programa la anota (en el ejemplo, el pedido queda
`rechazado`). Con `no`, el aviso va a `rechazados` y **tu programa no se entera**: lo que
esperaba esa respuesta sigue esperando. Mate lo dice en la pregunta y otra vez si contestás
`no`.

**Que un pedido no quede trabado (0.8.1).** En el ejemplo 14 (y en lo que copia `nuevo
socio`), cuando el proveedor contesta `no` o su programa falla, el `al fallar` del comprador
marca ese pedido como **rechazado** y dice qué hacer:

```
Pedido A-17: el proveedor NO lo atendió. Motivo: el dueño lo descartó.
Quedó anotado como RECHAZADO: no está pedido ni confirmado, y no sale de nuevo solo.
Qué hacer: llamá al proveedor para saber qué pasó. Si lo querés pedir otra vez, hace falta otro número de pedido: abrí este programa con el Bloc de notas, buscá A-17 (menú Edición, Buscar) y, en ese renglón, el que empieza con 'enviar Pedir', cambialo por otro (por ejemplo A-17-b). Guardá y corré de nuevo.
```

Ese renglón está en el medio del archivo, debajo del título "El programa", y es el único
donde figura el número del pedido. Los `enviar Pedir` del final son de las pruebas.

Mientras un pedido espera una respuesta, el comprador también lo dice en cada corrida (`El
pedido A-17 ya está hecho y espera la cotización del proveedor...`): si le contestaste `no` a la
cotización o al aviso de falla, el pedido sigue "esperando" y ese renglón te lo recuerda
hasta que hables con el proveedor y lo pidas con otro número.

Un pedido rechazado no se manda de nuevo solo (el mismo número no sale dos veces) y el
programa lo recuerda en cada corrida: para pedirlo otra vez se usa **otro número de pedido**.
Conviene copiar esa idea en tus programas: un `al fallar` que anote en el estado que el
mensaje no se atendió, para que nada quede "esperando" para siempre.

#### Qué hay en la carpeta compartida

```
ConMiProveedor\
  LEEME-mate.txt      (qué es esta carpeta)
  de-a\               (acá escribe el que invitó; lee el otro)
  de-b\               (acá escribe el que aceptó; lee el otro)
```

Cada mensaje es un archivo (`00000017-ab12cd34.json`) que se escribe una sola vez. Mate
aguanta lo que hace una carpeta sincronizada:

- **Un archivo a medio llegar** no se rechaza: se deja y se mira de nuevo en la corrida
  siguiente. Recién si sigue sin entenderse un día entero (del reloj de tu máquina) va a
  `rechazados`.
- **Una copia en conflicto** (`... (conflicto de PC-JUAN).json`, `... (1).json`) o un
  archivo que la sincronización revive es el mismo mensaje otra vez: no se entrega de nuevo
  y se borra de la carpeta (desde la 0.9, con un renglón de aviso: antes era sin ruido).
  Cada mensaje lleva un número de orden firmado, y cada número se entrega una sola vez.
- **Llegan desordenados**: se entregan igual. `buzon` muestra los números que faltan
  (`Faltan números de Proveedor: 14`): un mensaje perdido o borrado en el camino se nota.
- **La carpeta no está** (el pendrive afuera, sin conexión): lo que había para mandar
  queda anotado, con aviso, y sale en la próxima corrida.
- **Lo que no es un mensaje de Mate** (otro archivo, una carpeta, un acceso directo, algo
  de más de 2 MB) no se abre, no se sigue y no se borra, y Mate avisa para que lo saques.
- **Los archivos que deja el sistema** (0.8.1) se ignoran sin avisar: `desktop.ini`,
  `Thumbs.db`, `.DS_Store`, los `._algo` que escribe una Mac en un pendrive, los `~$algo` de
  Office y parecidos. Windows los oculta y los vuelve a crear: no hay que sacarlos.
- **Un archivo que en ese momento no se puede abrir** (lo tiene tomado el programa que
  sincroniza, o el antivirus) se deja, con aviso, y se mira en la corrida siguiente. No lo
  borres: puede ser un mensaje bueno.
- **Un mensaje de tu socio firmado con otra clave** (uno de los dos renovó y el otro todavía
  no aceptó) se deja donde está, con aviso: ver más arriba.
- **Lo que no trae la firma de tu socio** (un byte cambiado, un mensaje tuyo devuelto, un
  sobre del buzón común, algo sin firma) va a `rechazados`, en la carpeta de **tu**
  programa, y no se le contesta a nadie. Con cupo: hasta 50 archivos o 20 MB por socio;
  después solo se cuenta (y el resumen lo dice: cuántos quedaron y de cuántos no se guardó
  copia). Los rechazados de un socio (`socio-...json`) **no se reintentan a mano**: si
  alguno hacía falta, se le pide al socio que lo mande de nuevo.

Mate se niega a trabajar si la carpeta compartida es la del programa, la contiene o está
adentro, o si adentro (o en `de-a` o `de-b`) hay un `.mate`, un archivo de claves o una
invitación: la clave vive al lado del programa y no puede quedar en lo que se sincroniza. Por lo mismo, **la carpeta del programa
no va adentro de OneDrive** ni de ninguna otra carpeta que se suba sola (en Windows,
"Documentos" suele estar adentro de OneDrive: Mate avisa si lo nota).

#### Límites de los socios

- **Sin cifrado.** Con una clave sin cifrar (todas las de la 0.8, y las que salen en una PC
  sin la biblioteca de cifrado), quien ve la carpeta compartida lee todos los mensajes, sabe
  quién habla con quién y puede guardarse copias para siempre. No mandes por acá lo que no
  pondrías en un mail. Con una clave **cifrada** (0.9) no los lee, pero sigue viendo
  bastante: está en
  [Lo que el cifrado no hace](#lo-que-el-cifrado-no-hace).
- **Quien puede escribir en la carpeta compartida** puede borrar mensajes, demorarlos,
  desordenarlos y llenarla de basura hasta frenar el intercambio. **No puede** falsificar un
  mensaje ni hacer que se entregue dos veces. Los huecos se ven en `buzon`.
- **No hay reenvío.** Un mensaje que se pierde en el camino (alguien lo borró de la carpeta
  compartida, o se cambió la clave con el mensaje viajando) no se manda solo de nuevo. Si
  después llegó otro con un número más alto, `buzon` muestra el hueco; **si era el último, no
  se ve**: del lado que lo mandó, `buzon` dice `el último que mandé fue el número N`, y eso
  se compara por teléfono con lo que recibió el otro. En el ejemplo 14 un pedido cuyo mensaje
  se **perdió** (nadie avisó nada) queda esperando: hay que hacerlo de nuevo con otro número
  de pedido. Si en cambio el proveedor lo rechazó o su programa falló, llega el aviso y el
  pedido queda `rechazado` (0.8.1).
- **La clave es una sola para los dos.** Cualquiera de los dos podría firmar como el otro:
  un mensaje firmado no sirve de prueba ante un tercero.
- **Si la clave se filtra** (alguien copió la invitación, el pendrive o el archivo
  `.socios.json`), puede firmar como cualquiera de los dos y no se nota: el número de
  control no lo detecta. Borrar un archivo de un pendrive no lo destruye. Ante la duda,
  `socio renovar`.
- **Una copia vieja o duplicada de la carpeta del programa** rompe la protección contra
  repetidos: puede volver a preguntar por mensajes ya entregados, o repetir números. Hay que
  renovar la clave. Mate se da cuenta solo cuando la memoria falta, no cuando es vieja.
- **El `si` aprueba la entrega, no el negocio**, y un socio puede cansarte con hasta 200
  mensajes pendientes. La segunda barrera es el control de tu agente.
- **Los avisos de "no acepto ese tipo" y "no cumple el contrato" salen sin tu `si`**, y le
  dicen a un socio (uno que tiene la clave) qué mensajes y qué campos aceptás.
- **Texto de un socio y la IA.** Lo que escribe otro negocio es texto ajeno aunque le
  hayas dicho que `si`. No se lo pases tal cual a `consultar_ia`: `verificar` avisa si un
  agente que recibe mensajes de un socio consulta a la IA, o si nombra (le manda o le
  pregunta) a otro agente que la consulta, directo o pasando por otros. Es un aviso por lo
  que el programa **nombra**, no por lo que hace con cada texto: no ve un texto guardado en
  el estado que otro agente lee después, ni lo que pasa por `usar python`. Los frenos lo
  limitan, no lo vuelven confiable. El ejemplo 14 no usa la IA.
- **En tu propia PC** la firma no protege: quien tiene acceso a la máquina, o un archivo
  de `usar python`, puede leer la clave y cambiar la memoria. La firma es para lo que cruza
  entre negocios.
- **Dos negocios por carpeta y nada más**: no hay grupos, ni reenvío de un socio a otro, ni
  `preguntar` entre negocios, ni entrega automática sin `si`. Cada lado manda cuando
  termina y recibe cuando lo corren: nadie se queda escuchando.
- **Windows.** El archivo de la clave queda con los permisos de su carpeta (en Linux nace
  legible solo para vos). Tipear la clave sin que se vea, los permisos y las "uniones" de
  carpetas **no se probaron en una Windows de verdad**.
- **Nubes de verdad sin probar.** Las copias en conflicto y las demoras están simuladas en
  las pruebas: no se probó con un OneDrive, un Google Drive o un Dropbox reales. Un archivo
  que OneDrive deja "solo en la nube" puede demorar la lectura.
- **Una clave tipeada a mano** tiene que ser la que generó Mate: `socio aceptar` no carga
  una "fácil" (todos ceros, por ejemplo) aunque traiga bien sus cifras de control.
- La carpeta `rechazados` no se limpia sola.

### Agentes que se hablan en su propio idioma, cifrado

La 0.9 le suma tres cosas a los [socios](#dos-negocios-que-se-hablan-los-socios), sin
agregar una palabra ni una función al lenguaje:

1. **Los mensajes entre dos negocios pueden viajar cifrados.** Quien ve la carpeta
   compartida (el que administra el OneDrive, alguien con acceso a la red) ve que hay
   archivos, pero no qué dicen.
2. **El trato dice también el orden.** Además de qué mensajes existen, `trato.mate` puede
   decir en qué orden van y quién manda cada uno: primero el pedido, después la cotización,
   después la confirmación. Mate lo controla al cargar el programa y lo vigila en cada
   mensaje que sale y que llega.
3. **Se ve en qué anda cada pedido.** `buzon` muestra, por conversación: por salir, enviado,
   espera tu `si`, el socio contestó, terminó o rechazado.

"Su propio idioma" es eso: los dos programas se hablan con mensajes que tienen forma, reglas
y orden acordados en un archivo que los dos negocios tienen igual, y Mate comprueba que sea
el mismo. No es un idioma secreto ni inventado por los agentes: es el trato, escrito en Mate
y legible por cualquiera de los dos dueños.

#### La clave dice si va cifrado

No hay un interruptor en el programa, ni en un archivo que se pueda editar. **El modo va
adentro de la clave**: una clave es *cifrada* o *sin cifrar* desde que se genera (son sus
últimas 4 cifras, las de control), y eso no se puede cambiar sin cambiar la clave. Con una
clave cifrada **todo** lo que sale va cifrado y **solo** se entrega lo que llega cifrado.

- `socio invitar` y `nuevo socio` generan una clave **cifrada** si en esa PC está la
  biblioteca de cifrado, y una sin cifrar si no está (y lo dicen, con la orden para
  instalarla). Se puede pedir a propósito: `--cifrado` o `--sin-cifrar`.
- `socio aceptar` no elige: el modo lo trae la clave que te pasaron.
- Al lado del número de control, las dos pantallas dicen el modo. **Cuando se llamen para
  comparar el número, comparen también eso**:

  ```
  Número de control: 482 913 (clave CIFRADA)
  ```

- Para pasar a cifrado con un socio que ya tenés: `socio cifrar comprador.mate Proveedor`.
  Genera una clave nueva, cifrada, y hay que pasársela al socio como la primera vez (pendrive
  o dictada) y que él haga `socio aceptar`. Lo que estaba viajando con la clave vieja deja
  de valer, con aviso, igual que al renovar.
- Los programas con una clave de la 0.8 **siguen andando igual que antes**, firmados y sin
  cifrar. Cada vez que corren, Mate avisa una vez por socio que van sin cifrar y con qué
  orden se cambia.

#### La biblioteca de cifrado

Mate sigue siendo un solo archivo que anda con Python y nada más. El cifrado es lo único
que pide algo aparte: el paquete `cryptography` de Python, que se instala una vez en cada
PC:

```
py -m pip install cryptography
```

(Si en tu PC no anda `py`, o Mate corre con otro Python, cada aviso de Mate trae un segundo
renglón con el Python exacto con el que está corriendo, listo para pegar en PowerShell. Si
la ruta tiene espacios, ese renglón empieza con `&`: en PowerShell hace falta, copialo
entero.) Hace falta internet esa vez. Mate no la instala solo y no baja nada por su cuenta.

Mate **no trae un cifrado propio** escrito a mano: usa el de esa biblioteca (ChaCha20-Poly1305,
uno de los corrientes), y antes de usarla la prueba con un caso conocido. Si la biblioteca
falta, está rota o no pasa esa prueba, es como si no estuviera. Mate dice cuál de las dos
cosas pasa: `falta la biblioteca de cifrado` (se instala) o `la biblioteca de cifrado está
instalada pero no sirve` (se actualiza, con `py -m pip install --upgrade cryptography`).

**Mate nunca baja a "sin cifrar" por su cuenta.** Si la clave con un socio es cifrada y en
esa PC falta la biblioteca:

- con ese socio no manda ni entrega nada, y dice cómo instalarla;
- lo que el programa le mande queda **anotado** en su memoria y sale, cifrado, cuando la
  biblioteca esté (cada corrida dice cuántos mensajes hay anotados sin salir, y `buzon`
  también);
- el resto del programa corre igual.

Tampoco se baja con un descuido o una trampa: un mensaje sin cifrar de un socio de clave
cifrada se **rechaza** (aunque traiga una firma hecha con esa misma clave); `socio aceptar`
de una clave sin cifrar, con un socio que hoy es cifrado, **frena** y solo pasa con
`--sin-cifrar` y tu `si`; `socio renovar` de un socio cifrado, sin la biblioteca, no genera
una sin cifrar sola; y si el archivo de claves aparece con una clave sin cifrar donde antes
había una cifrada (una copia vieja restaurada), Mate no la usa hasta que lo resuelvas con
`socio cifrar` o, a propósito, con `socio renovar --sin-cifrar`.

**Si tu socio todavía tiene Mate 0.8:** no puede cargar una clave cifrada, así que no hay
forma de quedar a medias. Su Mate no dice "es cifrada" (no sabe qué es): con el archivo de
invitación contesta `invitacion-mate.txt no es una invitación de Mate entera (o está
dañada)`, y si se la dictan, `esa clave no cierra`. Las dos quieren decir lo mismo: tiene
que actualizar Mate. Si igual le
llegara un mensaje cifrado, su Mate lo rechaza diciendo `mate_buzon: 3`. Los dos tienen que
tener la 0.9 y la biblioteca.

#### El trato, con pasos

El archivo del trato (el mismo en los dos negocios) ya decía qué mensajes hay. Ahora puede
decir el orden, con un `contrato conversacion` que nombra a los **dos papeles**:

```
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
```

- `id` es el campo que identifica la conversación (acá, el número de pedido). Todos los
  mensajes del trato lo tienen que traer, como texto, de hasta 60 letras.
- `entre` son los dos papeles. Cada programa dice cuál hace **el otro**:

  ```
  usar socio Proveedor como proveedor      # en comprador.mate
  usar socio Cliente como comprador        # en proveedor.mate
  ```

  Con `como`, el `acepta` ya no hace falta: sale del trato (lo que ese papel manda). Si lo
  escribís igual, tiene que coincidir.
- Cada paso dice: estando en tal `estado`, tal papel (`origen`) manda tal `mensaje` y se
  pasa a `sigue`. Con `campos` un mismo mensaje puede llevar a dos lados (hay o no hay).
- Los papeles **se alternan**: manda uno, después el otro. En cada estado manda uno solo.
  No puede haber vueltas (un pedido que vuelve a un estado anterior), ni estados sin
  salida, ni estados a los que no se llega. Todo eso es un **error al cargar el programa**,
  antes de mandar nada, y lo dice `verificar`.

Lo que Mate hace con eso mientras el programa corre:

- **Al mandar.** Un `enviar` (o un `responder`) a un socio que no es el paso que toca es un
  error en ese renglón, como cualquier otro error del programa: no sale nada.
- **Al recibir.** Un mensaje del socio que no es el paso que toca se **rechaza antes de
  preguntarte** `¿Lo entrego?`, y al socio le vuelve el aviso. El pedido queda `rechazado`
  en los dos lados.
- **Tu `si` sigue mandando.** Mientras un mensaje del socio espera tu `si`, el programa no
  puede mandar el paso que le sigue. Si decís `no`, o tu agente falla al atenderlo, esa
  conversación queda `rechazada` en los dos lados: para seguir hace falta otro pedido. Vale
  también para el **último** mensaje del trato: si tu socio le dice `no` a tu `Confirmado`,
  tu lado pasa de "terminó" a "rechazado" cuando te llega su aviso.
- **Si un mensaje llega antes que el anterior** (las carpetas sincronizadas no garantizan el
  orden), no se rechaza: espera en la carpeta hasta que llegue el que falta. Espera hasta
  un día (del reloj de tu máquina); si el que falta no llegó, se rechaza con su motivo y a
  tu socio le llega el aviso.
- **Si se borra el archivo de un mensaje que esperaba tu `si`** (a mano, o un antivirus),
  Mate no lo puede mostrar ni entregar: lo avisa, lo saca de la cuenta y esa conversación
  queda rechazada de tu lado. Tu socio no se entera solo: avisale.

`probar` no vigila el orden entre negocios (no lee ni escribe nada de socios): una prueba
puede mandar una `Confirmacion` suelta.

#### La huella del trato

Si los dos negocios tienen el `trato.mate` distinto (uno lo cambió y no avisó), se
entenderían mal. Por eso Mate calcula una **huella** del trato: 8 cifras que salen de los
mensajes, sus campos, sus reglas y los pasos (no de los comentarios, los espacios ni el
orden en que están escritos). La muestran `verificar` y `buzon`:

```
Trato con Proveedor: vos hacés de comprador, 5 pasos, huella 7669-4348 (tu socio tiene que ver la misma)
```

Cada mensaje lleva la huella de quien lo manda. Si no es la tuya, el mensaje se rechaza con
las dos a la vista (`vos tenés la huella 7669-4348 y él manda 1203-5521`) y al socio le
llega el aviso. Si tu socio no manda **ninguna** huella, el motivo es otro y lo dice: `no
manda la huella del trato`. Ahí los archivos pueden ser iguales: lo que pasa es que a su
`usar socio` le falta el `como`, o que su Mate es anterior a la 0.9. **Comparen la huella por teléfono la primera vez**, junto con el número de
control.

#### En qué anda cada pedido: `buzon`

```
python mate\mate.py buzon comprador.mate
```

```
Socio Proveedor (control 482 913, CIFRADO):
  Trato: hacés de comprador; huella 7669-4348 (tu socio tiene que ver la misma).
  Lo último que mandó tu socio trae la misma.
  Conversaciones (por pedido):
    - A-17: el socio contestó: Cotizacion, ya con tu si; te toca a vos (Confirmacion)
    - A-18: enviado el 09/12: Pedido; ahora le toca a Proveedor
    - A-19: espera tu si: Cotizacion de Proveedor (se contesta al correr comprador.mate)
    - A-16: terminó (confirmado)
    - A-15: rechazado: el dueño de tu socio dijo que no
    (Una abierta que ya no va a seguir se cierra con:  python mate\mate.py socio cerrar comprador.mate Proveedor PEDIDO)
```

Los estados son seis: **por salir** (anotado, todavía no está en la carpeta compartida),
**enviado**, **espera tu si**, **el socio contestó**, **terminó** y **rechazado**. `buzon`
no toca nada: se puede mirar en cualquier momento. Un pedido que queda en "enviado el..."
muchos días es la señal de que el mensaje se perdió o de que el otro negocio no corrió su
programa: Mate no lo reenvía solo.

- Un rechazo dice de quién fue: `el dueño lo descartó` es tu propio `no`; `el dueño de tu
  socio dijo que no` es el de él. Si el aviso de tu socio todavía espera tu `si`, el renglón
  agrega que tu programa todavía no se enteró.
- "terminó" quiere decir que se llegó a un final del trato. Si el último mensaje lo mandaste
  vos, figura "por salir" hasta que sale de verdad, y pasa a "rechazado" (en los dos lados)
  si tu socio avisa que no lo atendió.

**Cerrar una conversación que no va a seguir.** Una cotización que decidiste no confirmar,
un mensaje que se perdió, un socio que no contesta: esa conversación quedaría abierta para
siempre. Se cierra de tu lado con:

```
python mate\mate.py socio cerrar comprador.mate Proveedor A-17
```

(`socio cerrar comprador.mate Proveedor A-17`; con `--todas` en vez del pedido, todas las
abiertas con ese socio). Pide un `si`, no toca la clave y no corre el programa. La
conversación queda **cerrada a mano**: de tu lado no sigue, y para retomar hace falta otro
número de pedido. **Tu socio no se entera solo: avisale.** Si después él manda algo de esa
conversación, Mate lo rechaza por fuera de orden y a él le llega el aviso; y si había un
mensaje suyo esperando tu `si`, se descarta en la corrida siguiente y también le llega.

Hay un tope: **250 conversaciones abiertas** empezadas por cada lado, con cada socio (y se
recuerdan hasta 500 en total; de las cerradas se olvidan las más viejas). Al llegar al
tope, el programa no puede empezar otro pedido y lo que tu socio empiece espera en la
carpeta compartida; el aviso dice la orden para cerrar las que ya no van a seguir. Antes
de la orden `socio cerrar` la única salida era `--olvidar` en los dos negocios.

Un socio declarado sin `como` (o un trato sin pasos) anda como en la 0.8: `buzon` dice
`Sin pasos declarados` y no sigue las conversaciones.

#### Lo que el cifrado no hace

Dicho sin vueltas, para que nadie confíe de más:

- **No está revisado por nadie de afuera.** El cifrado lo hace una biblioteca conocida, pero
  cómo la usa Mate (cómo saca las claves, qué autentica) lo diseñó y lo probó el mismo
  proyecto. No es un producto de seguridad certificado. Para algo donde un error cuesta
  caro (datos de salud, de tarjetas, secretos de verdad), usá una herramienta hecha para
  eso.
- **Quien ve la carpeta compartida sigue viendo bastante**: cuántos mensajes van, de qué
  lado, a qué hora y de qué tamaño aproximado (se rellenan a escalones de 4 KB, así que un
  pedido y una cotización pesan lo mismo, pero uno muy largo se nota). No ve el tipo de
  mensaje, los campos ni la huella del trato.
- **Con un socio sin cifrar, la huella del trato y el papel van a la vista.** Si el trato
  tiene pasos y la clave es sin cifrar, cada mensaje lleva en claro la huella y el papel
  (comprador, proveedor), además del mensaje. La huella es la misma para todos los que usan
  el mismo `trato.mate`: quien vea dos carpetas compartidas sabe que esos pares trabajan con
  el mismo acuerdo.
- **Quien puede escribir en la carpeta** sigue pudiendo borrar, demorar y desordenar
  mensajes. No puede leerlos, cambiarlos ni inventarlos. Un mensaje borrado no se reenvía.
- **En tu PC nada va cifrado.** La clave está en `programa.socios.json`, y lo que tu agente
  guarda está en su memoria, a la vista. Los mensajes que esperan tu `si` y los rechazados
  sí quedan guardados cifrados, pero con la clave al lado. El cifrado protege lo que cruza
  entre negocios, no tu máquina: si alguien entra a tu PC, lee todo.
- **Los rechazados cifrados no se leen con el Bloc de notas.** En `rechazados` queda el
  archivo cifrado y, al lado, su motivo en un `.txt` (eso sí se lee). Y cuando renovás la
  clave, los rechazados y los pendientes de la clave anterior ya no los abre nadie.
- **La IA de tu agente recibe el texto descifrado.** Si un agente que recibe mensajes de un
  socio usa `consultar_ia`, lo que le pase sale de tu PC hacia el servicio de IA, en claro
  para ese servicio. El cifrado es entre los dos negocios, nada más (y `verificar` avisa
  cuando un agente así consulta a la IA).
- **Si la clave se filtra, se lee todo lo anterior.** Quien copie la clave (la invitación,
  el pendrive, el archivo `.socios.json`) y haya guardado los archivos de la carpeta
  compartida puede descifrar todos los mensajes viejos de esa clave. No hay "secreto hacia
  adelante". Renovar la clave protege lo que viene, no lo que ya pasó.
- **La clave es una sola para los dos.** Cualquiera de los dos puede leer y escribir como el
  otro: un mensaje no sirve de prueba ante un tercero.
- **La pantalla no va cifrada.** Lo que Mate te muestra antes del `si`, lo que anota en la
  traza y lo que tu programa escribe con `mostrar` está en claro, como siempre.
- **Los avisos de rechazo siguen saliendo sin tu `si`** (cifrados), y le dicen a tu socio
  qué no aceptaste y por qué (el orden, el trato, el contrato).
- **El orden lo vigila cada lado por su cuenta.** No hay un tercero que arbitre. Si se
  restaura una copia vieja de la memoria, o se cambia la clave con un mensaje esperando tu
  `si` (esa conversación queda "se cortó"), los dos lados pueden quedar viendo cosas
  distintas del mismo pedido: se arregla hablando y con un pedido nuevo.
- **Una copia vieja de la memoria** hace repetir números de mensaje. Con cifrado eso no
  expone nada (cada mensaje lleva además un dato al azar), pero el socio puede rechazar el
  repetido. Y del lado que recibe: con la memoria vieja, alguien que guardó archivos de la
  carpeta compartida puede volver a dejar un mensaje ya entregado, y Mate lo toma por nuevo
  (te vuelve a pedir el `si`: no lo des dos veces). Como en la 0.8: ante la duda, renovar
  la clave.
- **Si restaurás una copia vieja de la carpeta entera del programa** (de antes de pasar a
  cifrado: las claves y la memoria juntas), Mate no tiene cómo saber que con ese socio ya
  se cifraba: manda firmado y sin cifrar, con el aviso de rutina. Tu socio lo rechaza, pero
  el texto ya quedó a la vista en la carpeta compartida. Después de restaurar una copia
  vieja, hacé `socio cifrar` antes de correr el programa.
- **`--olvidar`** olvida también en qué andaba cada conversación de tu lado; el otro negocio
  no se entera.
- **Sin probar en una Windows de verdad ni con una nube real**, igual que el resto de los
  socios: la instalación de la biblioteca en Windows, y OneDrive, Google Drive o Dropbox
  moviendo archivos cifrados.
- Lo demás de [Límites de los socios](#límites-de-los-socios) sigue valiendo.

### Funciones escritas en Python: `usar python`

Mate es chico a propósito: hay cosas que no trae (una raíz cuadrada, contar los días entre dos
fechas, leer una planilla). Para eso no hace falta tocar Mate: esa función se escribe en un
archivo de Python que va **al lado del programa**, y el programa la llama.

El archivo de Python, `ayudas.py` (se escribe con el Bloc de notas, igual que un `.mate`):

```python
import math

def raiz(numero):
    return math.sqrt(numero)
```

Y el programa de Mate:

```
usar python "ayudas.py"

mostrar(ayudas.raiz(144))      # 12
```

`usar python` trae las funciones de ese archivo, y cada una se llama con el nombre del archivo
adelante: `ayudas.raiz(...)`. El ejemplo completo es `ejemplos\09_con_python.mate`, y
`python mate\mate.py ayuda python` lo resume.

**Las reglas, que son pocas:**

- **El archivo va en la carpeta del programa** (o en una carpeta de adentro:
  `usar python "extras/ayudas.py"`). No puede estar afuera: ni `..`, ni una ruta completa.
- **El nombre del archivo es el que se escribe en el programa**, así que va en minúsculas, sin
  espacios ni guiones, y no puede ser una palabra de Mate: `ayudas.py`, `mis_cuentas.py`.
- **Se ven las funciones escritas ahí con `def`.** Las que empiezan con guion bajo (`_asi`) no
  se ven: en Python así se marcan las de uso interno.
- **Solo cruzan valores simples**: números, textos, `verdadero`/`falso` (en Python, `True` y
  `False`), `nada` (`None`), listas y mapas (en Python, diccionarios con claves de texto). Un
  mensaje se pasa como mapa, con `a_mapa(pedido)`. Van y vuelven **copiados**: si el Python le
  agrega algo a una lista que recibió, la lista del programa no cambia.
- **Un error dentro del Python es un error de Mate**: sale con el renglón del `.mate` que hizo
  la llamada, dice en qué renglón del `.py` pasó y qué dijo Python, y se ataja con `intentar`
  (`detalle_de(e).clase` es `"python"`).
- **Una función de Python puede ir sola en un renglón** (`ayudas.guardar(datos)`): Mate no
  sabe si devuelve algo o si hace algo, así que no lo toma como un renglón sin uso.

**Antes de correr**, `verificar` (y también `correr` y `probar`) avisa si el archivo no está
(con el nombre parecido, o el aviso de que el Bloc de notas lo guardó como `ayudas.py.txt`), si
Python no lo puede leer porque está mal escrito, y si el programa llama a una función que el
archivo no tiene: `ayudas.py no tiene una función 'rais'. ¿Quisiste decir 'raiz'?`. Para eso
Mate **lee** el `.py`, pero no lo ejecuta: `verificar` nunca corre código de Python.

El archivo `.py` tiene que estar **en la carpeta del programa que se corre** (o en una de
adentro). Eso vale también cuando el `usar python` está escrito en otro `.mate` que el
programa trae con `usar`: si ese archivo está en otra carpeta y pide un `.py` de allá, Mate
no lo carga y lo explica.

**⚠ Ese Python corre con todos los permisos de la computadora.** Lo que está en un `.mate`
tiene los cuidados de Mate (no toca archivos fuera de su carpeta, no sale a internet salvo
`consultar_ia`, tiene freno). Lo que está en el `.py` **no tiene ninguno**: puede leer, cambiar
y borrar cualquier archivo, y salir a internet. Y corre igual con `correr` que con `probar`
(también con `probar`: es código de tu computadora, y Mate no lo puede frenar). Por eso:

- Usá solo archivos `.py` **tuyos o de alguien de confianza**. Si te lo escribió una IA, leelo
  antes (o pedile a otra que te explique qué hace) y fijate que no toque archivos ni internet
  si no hace falta.
- Lo que el `.py` guarde en sus propias variables no vuelve atrás entre una prueba y la otra
  (lo de Mate sí). Conviene que sus funciones solo calculen: reciben valores y devuelven otro.
- El freno de pasos de Mate no cuenta lo que pasa adentro del Python: un bucle que no termina
  ahí adentro se corta con `Ctrl+C`.
- Desde el `.py` se puede usar con `import` todo lo que trae Python (`math`, `datetime`,
  `csv`...) y lo que tengas instalado. Mate no deja nada al lado del programa (tampoco la
  carpeta `__pycache__` que Python suele armar).

### Un agente que consulta a una IA de verdad

`consultar_ia(instrucciones, pregunta)` le manda la pregunta a una IA de verdad (Claude, de la
empresa Anthropic) y devuelve lo que contesta, como texto. Las instrucciones le dicen quién es
y cómo tiene que contestar. El agente sigue siendo un agente común: recibe su mensaje con
contrato, consulta, y responde con su mensaje de siempre.

```
mensaje Consulta { pregunta: texto }
mensaje Atencion { respuesta: texto }

agente Mostrador {
    al recibir Consulta como c {
        sea dicho = consultar_ia("Atendés un almacén. Contestá corto y amable.", c.pregunta,
                                 "¡Hola! Ya te lo averiguo.")
        responder Atencion { respuesta: dicho }
    }
}
```

El tercer valor es opcional: es lo que contesta cuando **no** se habla con la IA de verdad (en
las pruebas y con `--ia-simulada`), igual que el segundo valor de `leer`. El ejemplo completo,
con sus pruebas, es `ejemplos/07_agente_con_ia.mate`.

**Para probar sin clave, sin internet y sin gastar:**

```
python mate\mate.py probar mate\ejemplos\07_agente_con_ia.mate
python mate\mate.py correr mate\ejemplos\07_agente_con_ia.mate --ia-simulada
```

- Con `probar` Mate **nunca** sale a la red. Dentro de una prueba, `simular_ia("Sale $ 100")`
  fija qué contesta la IA de ahí en más; con una lista da una respuesta por consulta, en orden:
  `simular_ia(["Hola", "Chau"])`. Si una prueba llega a la IA y no hay ni `simular_ia` ni
  tercer valor, es un error que lo dice.
- `--ia-simulada` hace lo mismo al correr: cada `consultar_ia` da su tercer valor. Con
  `--ia-simulada=respuestas.txt` las respuestas salen de un archivo escrito con el Bloc de
  notas, un renglón por respuesta: a la izquierda lo que tiene que traer la pregunta (sin
  importar mayúsculas ni tildes) y a la derecha lo que se contesta. El `*` contesta a todo lo
  demás, y los renglones que empiezan con `#` no cuentan:

  ```
  # respuestas.txt
  yerba => Sí, tenemos de medio kilo y de un kilo.
  horario => Abrimos de 8 a 20.
  * => Eso te lo averiguo y te aviso.
  ```

**Para correrlo de verdad en Windows** (es **pago**: Anthropic cobra cada consulta):

1. Entrá a `platform.claude.com`, creá una cuenta, cargá crédito y sacá una clave (*API key*).
2. En PowerShell, en la misma ventana donde vas a correr, guardá la clave (con la tuya):

   ```
   $env:ANTHROPIC_API_KEY = "tu-clave"
   ```

3. Corré el programa como siempre:

   ```
   python mate\mate.py correr mate\ejemplos\07_agente_con_ia.mate
   ```

- **La clave nunca va en el programa** `.mate` ni en ningún archivo de la carpeta: vive en esa
  ventana de PowerShell y se va al cerrarla (hay que ponerla de nuevo cada vez). Mate no la
  muestra nunca, ni en los errores ni en la traza. No se la pases a nadie.
- El modelo es `claude-opus-5-5`. Para usar otro (por ejemplo uno más barato):
  `$env:MATE_MODELO = "claude-haiku-5-5"`. Para volver al de siempre: `Remove-Item Env:MATE_MODELO`.
- Si falta la clave, no hay internet, la clave no sirve, no hay crédito, se pasó el límite de
  uso o la respuesta llegó cortada, es un error en castellano que dice qué hacer, y se ataja
  con `intentar` (su clase en `detalle_de` es `"ia"`). Si la IA está saturada o se corta la
  red, Mate prueba hasta dos veces más antes de avisar; y espera como mucho 3 minutos.
- Mate corta el programa a las 50 consultas de verdad, por si dos agentes se quedan hablando en
  bucle y la cuenta crece sola. `--sin-limite` saca ese freno.
- Con `--traza` se ve cada consulta y lo que contestó la IA (recortado a un renglón).
- Un detalle para quien sepa del tema: si un filtro de seguridad de Anthropic no deja contestar
  al modelo, se le pide a Anthropic que pruebe con otro modelo en el mismo pedido (su opción
  `fallbacks`). Mate usa el proxy que tenga configurado Windows.
- Esta conexión se probó con respuestas armadas, no contra el servicio real: no había una
  clave a mano al programarla. Si la primera consulta de verdad da un error raro, es el primer
  lugar donde mirar.

### Usar un modelo propio en vez de Claude (Ollama y parecidos)

`consultar_ia()` también puede hablarle a un modelo que corre **en tu computadora**, gratis y
sin internet, en lugar de a Claude. No hay que cambiar nada en el programa: se elige con dos
variables en PowerShell, antes de correr.

```
$env:MATE_IA_PROPIA = "ollama"
$env:MATE_MODELO = "qwen2.5:3b"
python mate\mate.py correr mi_mostrador.mate
```

- `MATE_IA_PROPIA` dice dónde está el modelo. `"ollama"` es un atajo de
  `http://localhost:11434/v1/chat/completions` y `"lmstudio"` de
  `http://localhost:1234/v1/chat/completions`; también va la dirección completa de cualquier
  servicio que entienda "chat completions".
- `MATE_MODELO` es el nombre que le da tu servicio (con Ollama lo muestra `ollama list`). Con
  un modelo propio es obligatorio.
- Si el servicio pide clave, va en `MATE_IA_PROPIA_CLAVE`. Nunca en el programa.
- Para volver a Claude: `Remove-Item Env:MATE_IA_PROPIA` (y poné de nuevo el `MATE_MODELO`
  de Claude, o borralo).

Todo lo demás funciona igual: las lecciones le llegan, los **frenos** revisan cada respuesta,
el tope por día cuenta las consultas, y se ve en `--traza` y en la bitácora. Con `probar` y
con `--ia-simulada` no se consulta a ningún modelo.

A tener en cuenta: un modelo chico se equivoca más que Claude (inventa, se va de tema, a
veces contesta en otro idioma), así que con uno propio los frenos importan más. La primera
consulta tarda porque el modelo tiene que cargarse. Y las variables valen solo para esa
ventana de PowerShell: al abrir otra hay que ponerlas de nuevo.

### Las pruebas

Cada `prueba` empieza limpia: los agentes declarados arrancan con el mismo estado inicial que
tuvieron al correr el programa, y las variables de afuera (también las que guarda una función
hecha por otra función) y las copias hechas con `crear` vuelven a como las dejó el programa.
Lo que una prueba cambia no le llega a la siguiente. Además:

- Dentro de una prueba, `intentar` no ataja un `asegurar` de la prueba que no se cumple: la
  prueba falla. (Al correr el programa con `correr`, un `asegurar` que no se cumple es un error
  como cualquier otro y sí se puede atajar; y el de otro agente siempre le llega como error al
  que le preguntó.)
- Si varios agentes fallan durante una prueba, se muestran todos los errores, no solo el
  primero, también cuando la prueba además falla por un `asegurar`.
- Los errores de una prueba se escriben igual que con `correr`, sean de la prueba o de un
  agente: `archivo:renglón: error: lo que pasó`, y debajo el renglón señalado. Si el renglón
  es de un archivo traído con `usar`, el que se nombra es ese archivo: `catalogo.mate:7: error: ...`.
- Si un agente falló al correr el programa, antes de las pruebas, `probar` lo muestra arriba de
  los resultados y termina con error aunque las pruebas pasen.
- Lo que una prueba muestra con `mostrar` aparece debajo de su nombre, con una barra adelante
  (`      | Compro 10 de yerba`), y no mezclado con los resultados.
- Si el archivo no tiene ninguna prueba, `probar` lo dice (y muestra cómo se escribe una). Dos
  pruebas no pueden tener el mismo nombre: se avisa antes de correr.
- `probar` también acepta una carpeta o varios archivos: `python mate\mate.py probar mate\ejemplos`
  corre las pruebas de cada `.mate` de esa carpeta, uno por uno, y termina con el total
  (`En total: 30 de 30 pruebas pasaron, en 15 archivos`) y la lista de los que tuvieron problemas.
- `asegurar falla { ... }` es la forma corta de comprobar que algo **tiene que fallar**:

  ```
  prueba "no se puede dividir por cero" {
      asegurar falla { dividir(1, 0) }
  }
  ```

  Se cumple si lo de adentro falla; si no falla, la prueba dice `se esperaba que esto fallara,
  y no falló` (o el texto que le pongas después de una coma). Sirve para lo que falla en el
  momento: una cuenta (`asegurar falla { 10 / 0 }`), una función, un `preguntar`. Un nombre
  mal escrito ahí adentro (`dividr(1, 0)`) no cuenta como la falla esperada: la prueba falla y
  dice cuál es el nombre que no existe.
- `simular` reemplaza, **solo dentro de esa prueba**, lo que un agente contesta a un mensaje:

  ```
  prueba "el comprador suma lo que le cotizan" {
      simular Vendedor al recibir Pedido como p {
          responder Cotizacion { total: p.cantidad * 10 }
      }
      asegurar preguntar Comprar { cantidad: 2 } a Comprador == 20
  }
  ```

  Así se prueba al `Comprador` sin depender del `Vendedor` de verdad (el día de mañana, un
  agente de IA). Lo simulado ve las variables de la prueba pero no las puede cambiar, no ve el
  estado del agente, tiene que cumplir el contrato (`responde`) y se termina con la prueba: la
  siguiente ya habla con el agente real. También vale para una copia: `simular norte al recibir ...`.

- `mensajes_enviados()` deja comprobar **qué mensajes se mandaron** en la prueba (quién, a
  quién y cuál), y no solo el resultado final:

  ```
  prueba "el comprador le pide al vendedor" {
      enviar Encargar { producto: "yerba" } a Comprador
      sea enviados = mensajes_enviados()
      asegurar largo(enviados) == 2
      asegurar enviados[1].de == "Comprador"
      asegurar enviados[1].a == "Vendedor"
      asegurar enviados[1].mensaje.producto == "yerba"
      asegurar largo(mensajes_enviados("Pedido")) == 1
  }
  ```

  Devuelve una lista, en el orden en que se entregaron, con un mapa por mensaje:

  | Dato | Qué trae |
  |---|---|
  | `numero` | el número del mensaje dentro de la prueba, desde 1 |
  | `de` y `a` | el nombre de quien lo mandó y de quien lo recibió, como texto (`"Vendedor"`, `"Vendedor Norte"`); si lo mandó la prueba, `"(programa)"` |
  | `tipo` | el nombre del mensaje, como texto: `"Pedido"` |
  | `mensaje` | el mensaje entero, para mirar sus campos |
  | `pregunta` | `verdadero` si fue con `preguntar`, `falso` si fue con `enviar` |
  | `conversacion` | el número de conversación (ver "Cómo hablan los agentes"), desde 1 en cada prueba |
  | `respuesta_a` | si es la respuesta a un `enviar`, el `numero` del mensaje que contesta; si no, `nada` |

  Con el nombre de un mensaje (`mensajes_enviados("Pedido")`) trae solo los de ese tipo. Antes
  de contestar entrega lo que la prueba dejó en la cola, igual que `asegurar`. Cada prueba
  arranca con el historial vacío (lo que mandó el programa antes de las pruebas no cuenta), y
  también figuran los mensajes que fallaron. **Solo existe dentro de una prueba**: escrita en
  el programa o en un agente es un error antes de correr.

  Para ver esos números mientras armás la prueba, corré `probar` con `--traza`: debajo de cada
  prueba aparece su conversación numerada **igual que en `mensajes_enviados()`** (desde 1 en
  cada prueba), así que si la traza dice `en respuesta al 2`, el `asegurar` compara contra 2.
  Con `--traza=conversacion.txt`, en el archivo cada prueba va con su título
  (`Prueba "el nombre" ...`) y debajo sus mensajes, también desde 1.

### Los datos de un error atajado: `detalle_de`

En `intentar { ... } si falla e { ... }`, `e` es el texto del error. Para decidir qué hacer sin
depender de cómo está redactado ese texto, `detalle_de(e)` devuelve un mapa con cuatro datos:

| Dato | Qué trae |
|---|---|
| `detalle_de(e).texto` | el mismo texto de `e` |
| `detalle_de(e).linea` | el número de renglón donde pasó |
| `detalle_de(e).clase` | qué clase de error fue (la lista de abajo): no cambia aunque cambie la redacción |
| `detalle_de(e).dato` | el valor que se le dio a `fallar`, tal cual (`fallar { codigo: 404 }`); en los demás errores, `nada` |

Las clases son: `"fallar"` (un `fallar` del programa), `"asegurar"`, `"contrato"` (un mensaje
o una respuesta que no cumple su contrato), `"clave"` (una clave o un campo que no está),
`"posicion"`, `"division"` (por cero), `"nombre"` (un nombre que no existe), `"numero"` (un
texto que no es un número), `"json"`, `"agente"` (no sabe recibir ese mensaje o no respondió),
`"ciclo"` (de preguntas), `"archivo"` (un archivo que no está o que no se puede tocar),
`"ia"` (la IA no contestó: sin clave, sin red, sin crédito...), `"tope"` (el agente llegó a su tope de consultas del día y sus frenos no tienen `reserva`), `"python"` (falló una función
de un archivo traído con `usar python`) y `"otro"` para el resto. Hay que pasarle `e` tal cual llegó: si lo
cambiás (`e + "!"`) es un texto común y `detalle_de` avisa que no es un error atajado.

## Mate aprende

Desde la versión 0.4 un agente puede mejorar con el uso. Son tres piezas que encajan:

| Pieza | Qué hace | Dónde queda |
|---|---|---|
| **Memoria** | un dato del agente no se pierde cuando el programa termina | `mi_mostrador.memoria.json` |
| **Lecciones** | correcciones que el agente tiene siempre en cuenta, y que la IA recibe sola | en ese mismo archivo |
| **Bitácora** | cada falla de un agente queda anotada sola, con fecha y motivo | `mi_mostrador.bitacora.txt` |

Los dos archivos aparecen **al lado del programa** (si el programa es `mi_mostrador.mate`, se
llaman como en la tabla), se abren con el Bloc de notas y nunca se mandan a ningún lado: lo
único que sale por internet es lo que ya salía con `consultar_ia`. Un programa que no usa
nada de esto corre igual que antes y no crea ningún archivo.

Con `probar` nada de esto se lee ni se guarda: cada prueba arranca limpia, sin memoria y sin
lecciones. Solo `correr` toca esos archivos.

El ejemplo completo es `ejemplos/08_agente_que_aprende.mate`; arriba, en sus comentarios,
están los pasos para probarlo en PowerShell.

Hay una cuarta pieza, que no es de los agentes sino del lenguaje: **Mate anota los errores
que te muestra**, en `errores_de_uso.txt` (al lado de `mate.py`), para poder mejorar sus
mensajes. Está más abajo, en
[El lenguaje también aprende](#el-lenguaje-también-aprende-el-registro-de-errores-de-uso).

### Memoria: `estado recordado`

Es un `estado` como cualquiera, con una palabra más:

```
agente Mostrador {
    estado recordado atendidos = 0        (se guarda al terminar y vuelve la próxima vez)
    estado saludo = "Hola"                (este no: arranca siempre igual)

    al recibir Consulta como c {
        atendidos += 1
        ...
    }
}
```

```
python mate\mate.py correr mi_mostrador.mate          (atendidos termina en 1)
python mate\mate.py correr mi_mostrador.mate          (arranca en 1 y termina en 2)
```

- El valor escrito después del `=` es el de la **primera vez** (o el de después de
  `--olvidar`). Las demás veces arranca con lo que quedó guardado.
- Se recuerdan **datos**: números, textos, `verdadero`/`falso`, listas, mapas y mensajes. Un
  agente o una función no se pueden recordar: Mate avisa y ese dato arranca de cero.
- Cada agente tiene lo suyo, y también cada copia **con nombre**
  (`crear Mostrador llamado "Centro"` recuerda aparte, como `Mostrador Centro`). Una copia sin
  nombre no recuerda, porque no se sabría cuál es cuál: Mate lo avisa. Si a `crear` le das un
  valor para un estado recordado, es solo el de la primera vez.
- Se guarda **también si el programa termina con un error** o lo cortás con Ctrl+C. Lo que
  un agente cambió mientras atendía un mensaje que falló (o que cortaste con Ctrl+C a mitad
  de camino) no cuenta: el agente vuelve a como estaba antes de ese mensaje, igual que
  siempre. El archivo se escribe entero de una vez:
  nunca queda a medio escribir.
- Si cambiás el programa y un dato pasa a ser de otro tipo (antes era un número y ahora un
  texto), Mate avisa y usa el valor inicial:
  `aviso: Mostrador.atendidos está guardado en la memoria como texto y en el programa ahora es numero...`
- Para **empezar de cero**: `python mate\mate.py correr mi_mostrador.mate --olvidar`. Borra lo
  recordado y deja las lecciones (esas se borran aparte, más abajo).
- El archivo se puede mirar y hasta corregir a mano con el Bloc de notas. Si queda mal escrito
  (una coma de más, una llave sin cerrar), Mate no lo pisa ni sigue como si nada: dice en qué
  renglón está el problema y no corre hasta que lo arregles, lo borres o uses `--olvidar`.
  Ojo: con el archivo mal escrito, `--olvidar` no puede rescatar las lecciones, así que esa
  vez **también se pierden**. Mate lo avisa y deja el archivo como estaba, con el nombre
  `mi_mostrador.memoria.rota.json`, para que puedas abrirlo y volver a anotar con `corregir`
  las que te importen.
- **La memoria es del programa que corrés.** Si el agente está escrito en otro archivo y lo
  traés con `usar`, lo que recuerda y sus lecciones se guardan con el programa principal
  (`principal.memoria.json`), no con el archivo donde está escrito. Por eso en `corregir` y
  `lecciones` va el programa que corrés. Si corregiste nombrando el otro archivo, Mate te
  avisa al correr que esa memoria no se usa y te muestra el comando que sí.
- Un mapa guardado vuelve siempre como mapa. Si tiene justo la forma que Mate usa para un
  mensaje (las claves `tipo` y `campos`), en el archivo lo vas a ver envuelto en
  `{"mapa": {...}}`: es para no confundirlo.
- `recordado` no es una palabra reservada: solo significa algo después de `estado`.
- **Un programa con `estado recordado` se corre de a una ventana por vez.** Al terminar,
  cada corrida guarda el estado entero de sus agentes: con dos abiertas, la que cierra
  última pisaría lo que anotó la otra. Por eso, si ya hay una corrida (`correr`) abierta, la
  segunda no arranca: avisa `ya hay otra ventana abierta con mi_mostrador.mate`, termina
  con código 2 y no toca nada. Mientras el programa corre vas a ver al lado un archivo
  `mi_mostrador.memoria.candado`: es la marca de que está abierto. Se borra solo al
  terminar; si la ventana se cierra de golpe (la X, un corte de luz) el archivo puede
  quedar, pero el candado lo suelta el sistema y la corrida siguiente arranca normalmente.
  No hace falta borrarlo, y borrarlo a mano con el programa abierto le saca la protección.
  (En Windows, si ese archivo quedó marcado como de solo lectura, Mate no lo puede borrar
  al terminar y queda en la carpeta: no molesta, la corrida siguiente toma el candado igual.
  Y cuando el candado no se pudo tomar, el archivo también puede quedar, vacío: Mate solo
  lo borra si es la corrida que lo tiene tomado, porque si no podría sacarle el candado a
  otra ventana que sí lo tiene.)
  **Sin candado, el programa no atiende.** Si Mate no puede tomar el candado, por el motivo
  que sea, el programa **no arranca**: avisa qué pasó y qué podés hacer, termina con código
  2 y no toca ni la memoria ni el buzón (atender sin candado sería perder la protección sin
  enterarte: dos cajas venderían la misma última unidad). Son tres casos: si la carpeta está
  en un lugar donde el sistema no da candados (pasa en algunas carpetas de red), avisa `no
  pude tomar el candado de mi_mostrador.mate (mi_mostrador.memoria.candado): en esta carpeta
  el sistema no da candados`: copiá la carpeta del programa a un disco de esa computadora
  (por ejemplo, adentro de Documentos) y corrélo desde ahí. Si en la carpeta no se pueden
  crear archivos (no hay permiso para escribir, o el disco está lleno), avisa `no pude crear
  mi_mostrador.memoria.candado`: revisá los permisos o copiá la carpeta a un lugar donde
  puedas escribir. Y si con ese nombre hay algo que Mate no puede usar (una carpeta, o un
  archivo sobre el que no tenés permiso), avisa `no pude tomar
  mi_mostrador.memoria.candado`: sacalo de ahí y corré de nuevo. Esto vale solo para
  `correr`, y para los programas con `estado recordado` o que les envían mensajes a otros
  programas (`usar buzon`; ver [el buzón](#dos-programas-que-se-hablan-el-buzón)): los demás
  no necesitan el candado para correr, y `probar`, `verificar` y `ensayar` no lo piden
  nunca. (En Windows, una carpeta de red que no da candados puede contestar lo mismo que un
  candado ocupado: ahí el aviso es `ya hay otra ventana abierta`, y agrega qué hacer si no
  hay ninguna.)
- **Con el programa abierto en una ventana se puede seguir trabajando desde otra** en todo
  lo que no cambia la memoria: `probar`, `verificar`, `ensayar`, `buzon`, y ver las
  `lecciones` y las `propuestas`, no se traban.
- **La memoria se escribe siempre con el candado tomado, y sobre lo recién leído.** Todo lo
  que cambia el archivo de memoria (guardar al terminar, anotar la cuenta de consultas a la
  IA, `corregir`, `lecciones --borrar`, `proponer`, aprobar o descartar una propuesta, las
  propuestas que deja `ensayar`, y `--olvidar`) hace lo mismo: toma el candado, **lee el
  archivo de nuevo**, le aplica el cambio y lo escribe. Así nadie guarda una copia vieja
  encima de lo que otra ventana acaba de anotar (una caja no vuelve a vender la unidad que
  ya vendió). Lo que eso significa para vos:
  - **Con la charla abierta no se puede `corregir`** (ni `proponer`, ni borrar una lección,
    ni aprobar o descartar una propuesta) en un programa con `estado recordado`: ese
    programa tiene el candado mientras está abierto. La orden espera unos segundos y, si
    sigue ocupado, avisa `está abierto en otra ventana ... Cerrá la otra ventana y probá de
    nuevo`, termina con código 2 y no toca nada. Terminá la charla (`chau`) y repetí la
    orden. `ensayar` corre igual; si tenía lecciones para proponer, avisa que no las dejó.
  - Un programa **sin** `estado recordado` (uno que solo tiene lecciones o frenos) se puede
    correr en dos ventanas a la vez, como antes: toma el candado solo un momento, al
    arrancar (para leer la memoria) y cada vez que escribe, y le **suma** lo de esa corrida
    (las lecciones y propuestas nuevas, las consultas que hizo) a lo que el archivo dice en
    ese momento. Si justo no puede tomarlo (otra ventana no lo suelta en 10 segundos, o la
    carpeta no da candados), **no escribe**: avisa con `error:` que lo que los agentes
    anotaron en esa corrida no se guardó, y termina con código 1.
  - `--olvidar` sobre una memoria mal escrita la deja aparte (`.memoria.rota.json`) también
    con el candado tomado; si no lo puede tomar, no mueve nada y no corre.

Así se ve el archivo:

```
{
  "que_es": "La memoria de mi_mostrador.mate: lo que cada agente recuerda...",
  "agentes": {
    "Mostrador": {
      "estado": {
        "atendidos": 2
      },
      "lecciones": [
        {
          "fecha": "21/11/2026 14:30",
          "texto": "Si piden menos de 10 unidades, avisá que no hay envío"
        }
      ]
    }
  }
}
```

### Lecciones: corregir a un agente

Cuando el agente contesta algo mal, se lo corregís **desde PowerShell, sin tocar el programa**:

```
python mate\mate.py corregir mi_mostrador.mate Mostrador "Si piden menos de 10 unidades, avisá que no hay envío"
```

Va todo en un renglón: la orden, el programa, el nombre del agente y la lección entre comillas.
(Ojo: una lección es un consejo para la IA, no una garantía. Una regla como esa del envío, si
tiene que cumplirse siempre, va en el programa: mirá "Qué va en una lección, qué en un freno y
qué en el programa", más abajo.)
Queda guardada con su fecha, y desde la próxima corrida el agente la tiene en cuenta. La
lección puede empezar con un guion (`"-10% a los jubilados"`): con `corregir`, lo que viene
después del agente es la lección.

Una **copia con nombre** (`crear Mostrador llamado "Centro"`) se nombra con el agente y su
nombre, entre comillas porque lleva un espacio: `corregir mi_mostrador.mate "Mostrador Centro"
"Cerrá a las 20"`. Lo mismo en `lecciones`. Si el programa o su carpeta tienen espacios en el
nombre, también van entre comillas; los comandos que Mate te sugiere ya las traen puestas.

```
python mate\mate.py lecciones mi_mostrador.mate                         (las muestra todas, numeradas)
python mate\mate.py lecciones mi_mostrador.mate Mostrador               (solo las de ese agente)
python mate\mate.py lecciones mi_mostrador.mate Mostrador --borrar=2    (le borra la número 2)
python mate\mate.py lecciones mi_mostrador.mate Mostrador --borrar=todas
```

**Cómo le llegan a la IA.** No hay que cambiar nada en el programa: cada vez que ese agente
llama a `consultar_ia`, Mate agrega sus lecciones solas al final de las instrucciones, así:

```
Atendés el mostrador de un almacén de barrio. Contestá en una sola oración corta.

LECCIONES APRENDIDAS (correcciones que te hicieron antes: tenelas siempre en cuenta)
1. Los domingos el almacén está cerrado.
2. Si piden menos de 10 unidades, avisá que no hay envío
```

Con `--traza` se ve, debajo de cada consulta, un renglón por lección
(`con la lección 1: "Los domingos..."`). Lo que consulta el programa principal, fuera de un
agente, va sin lecciones.

**Un agente también se anota lecciones solo**, y puede leer las que tiene:

```
al recibir Novedad como n {
    aprender(n.texto)                 (se la anota; si ya la tenía, no la repite)
}
al recibir QueSabes {
    responder lecciones()             (la lista de sus lecciones, como textos)
}
```

- `aprender` y `lecciones` van dentro de un agente: cada uno anota y lee lo suyo. Una copia
  con nombre usa las lecciones del agente del que es copia y, además, las propias.
- Si el agente falla mientras atiende, lo que aprendió en ese mensaje no queda (igual que su
  estado).
- **Topes, para que no crezca el gasto** (las lecciones viajan en cada consulta, y cada
  consulta se paga): hasta 20 lecciones por agente y hasta 300 letras cada una. Si se anota
  una de más, se olvida la más vieja y Mate avisa. Una lección más larga que el tope no se
  anota: es un error que dice cuántas letras tiene.
- Las lecciones son texto que se le suma a las instrucciones: la IA las tiene en cuenta, pero
  no es una garantía. Si algo tiene que cumplirse sí o sí, va en el programa (un `si`, un
  contrato con `desde`/`hasta`), no en una lección.

**En las pruebas** ningún agente tiene lecciones guardadas. Se le fijan con `aprender`,
diciendo a qué agente, y `consultas_ia()` muestra lo que le llegó a la IA:

```
prueba "la lección le llega a la IA" {
    aprender("No hay envío por menos de 10", Mostrador)
    simular_ia("Por 5 no hay envío.")
    sea a = preguntar Consulta { cliente: "Marta", pregunta: "¿Me mandan 5?" } a Mostrador
    sea consulta = ultimo(consultas_ia())
    asegurar tiene(consulta.instrucciones, "No hay envío por menos de 10")
    asegurar lecciones(Mostrador) == ["No hay envío por menos de 10"]
}
```

`consultas_ia()` da una lista con un mapa por consulta: `agente`, `instrucciones` (con las
lecciones al final), `pregunta` y `respuesta` (`nada` si la consulta falló). Como
`mensajes_enviados` y `simular_ia`, solo existe dentro de una prueba. Si el agente tiene
[frenos](#frenos), cada consulta trae además `freno` y `devuelto`.

### Bitácora: lo que salió mal queda anotado

Si el programa tiene algún `estado recordado`, usa lecciones o algún agente tiene `frenos`,
cada falla de un agente se anota sola en `mi_mostrador.bitacora.txt`, un renglón por falla:

```
21/11/2026 14:30 | Mostrador | la IA no contestó (lo atajó con 'intentar') | Consulta { cliente: "Marta", pregunta: "¿Hay yerba?" } | consultar_ia(): falta la clave para hablar con la IA...
```

Cada renglón trae la fecha, el agente, qué pasó, qué mensaje estaba atendiendo y el motivo.
Se anota cuando un agente falla al atender un mensaje, cuando la IA no le contesta, cuando un
mensaje o una respuesta no cumple su contrato, y también cuando el agente ataja el error con
`intentar` (esas son las fallas que de otro modo nadie ve). Para leerla resumida:

```
python mate\mate.py bitacora mi_mostrador.mate
```

Muestra cuántas fallas hay, cuáles agentes fallan más, qué pasó, los motivos que más se
repiten y las últimas cinco. Es el lugar donde mirar antes de escribir una lección. Si algún
agente tiene [frenos](#frenos), ahí quedan también los frenos que saltaron, y al final sale
cuánto consultó a la IA cada agente, día por día.

- Guarda las últimas 200 fallas: las más viejas se van solas. Si borrás el archivo, empieza de
  nuevo.
- **La clave de la IA nunca queda escrita**, ni en la bitácora ni en la memoria.
- Los avisos (`aviso: ...`) salen aparte de lo que muestra el programa, así que no se mezclan
  con su salida.

### Para sumárselo a un agente que ya tenés

1. En el Bloc de notas, cambiá `estado atendidos = 0` por `estado recordado atendidos = 0` en
   los datos que quieras que no se pierdan.
2. Corré el programa como siempre. Cuando conteste algo que no te gusta, anotale la lección
   con `corregir`.
3. Cada tanto mirá `bitacora` para ver qué le viene fallando.

### El lenguaje también aprende: el registro de errores de uso

Lo de arriba es para que aprendan **tus agentes**. Esto otro es para que mejore **Mate**: cada
vez que Mate te muestra un error, anota un renglón en un archivo de tu computadora. Con el
tiempo ese archivo dice qué errores son los más comunes y, sobre todo, cuáles mensajes no
alcanzaron (corriste, falló, corriste de nuevo y falló igual).

**Qué se guarda y dónde.** Un solo archivo, `errores_de_uso.txt`, **al lado de `mate.py`** (en
la carpeta `mate`, no en la de tus programas). Se abre con el Bloc de notas. Cada renglón:

```
21/11/2026 14:30 | Mate 0.4 | correr | antes de correr: no existe '<nombre>' | con sugerencia | 2 veces seguidas | no existe '<nombre>'. ¿Quisiste decir '<nombre>'?
```

Es decir: la fecha, la versión de Mate, la orden que usaste (sin el archivo), qué error fue,
si Mate te dio una sugerencia, cuántas veces seguidas te salió, y el mensaje **con tus datos
tapados**. "Seguidas" es: el mismo error, con la misma orden, sin otro error ni una corrida
que anduvo bien en el medio, y a pocos minutos del anterior. (Cuando un `correr` o un
`verificar` termina bien justo después de un error, Mate agrega al final del archivo un
renglón que empieza con `#` para acordarse; no anota nada más de lo que sale bien.)

- **No guarda tus programas** ni el renglón donde cayó el error.
- **Tapa tus datos con marcas**: los textos entre comillas quedan como `"<texto>"`, los nombres
  que elegiste como `'<nombre>'`, los archivos como `<archivo>`, las carpetas como `<ruta>` (ahí
  suele estar tu nombre de usuario de Windows), lo que escribiste en la orden como `<dato>`, y
  cualquier cosa con forma de clave como `<clave>`. La clave de la IA no queda escrita nunca.
  Un dato entre comillas simples se tapa entero aunque traiga un apóstrofo (`'O'Higgins 4500'`,
  `'D'Angelo'`), y una lección que empieza con guion también.
- Lo que tu programa dice con `fallar` o con `asegurar` es texto tuyo: no se guarda, solo
  queda anotado que el programa cortó con `fallar`.
- **Nunca sale de tu computadora.** Mate no lo manda a ningún lado: lo único que sale por
  internet sigue siendo lo que ya salía con `consultar_ia`. Si querés compartirlo, lo copiás
  vos.
- Guarda los últimos 500 renglones. Si lo borrás, empieza de nuevo. Si lo editás a mano y un
  renglón queda mal, Mate lo saltea y te avisa cuántos no entendió.
- **Con `probar` no se anota nada**, y tampoco cuando otro programa de Python usa a Mate por
  dentro. Si la carpeta no deja escribir, Mate sigue como si nada.
- Tus programas dan el mismo resultado que antes: el registro no cambia nada de lo que ves.

**Para apagarlo.** Una vez: agregá `--sin-registro` al comando. Para toda la ventana de
PowerShell:

```
$env:MATE_SIN_REGISTRO = "1"
```

Para siempre (cerrá y volvé a abrir PowerShell después): `setx MATE_SIN_REGISTRO 1`.

**Para verlo resumido:**

```
python mate\mate.py informe
```

Muestra desde cuándo hay datos, los errores más frecuentes (con su mensaje), los que se
repitieron seguido, cuántos traían una sugerencia y cuáles no, y con qué orden pasaron.

**Para pedir mejoras:**

```
python mate\mate.py informe --para-mejorar
```

Arma un texto listo para copiar y pegarle a un asistente o a tu equipo de agentes: cuenta
qué es Mate, pone el resumen y termina con preguntas concretas (qué mensaje cambiar, cómo
quedaría escrito, qué arreglar primero). Mate no lo manda: lo copiás vos, y antes lo podés
leer entero. Para guardarlo en un archivo:
`python mate\mate.py informe --para-mejorar --guardar=pedido.txt` (con `> pedido.txt`, en
PowerShell las tildes quedan rotas).

**Para borrarlo:** `python mate\mate.py informe --borrar` (o borrá el archivo). `--borrar` y
`--para-mejorar` van por separado: si las escribís juntas Mate no borra nada y te lo dice.

Si al archivo (o a una bitácora) se le daña un renglón, Mate saltea ese solo: los demás se
siguen leyendo bien, con sus tildes.

## Frenos

Una IA a veces inventa: un precio que no existe, un descuento que nadie autorizó, una
respuesta de tres párrafos. Si un agente atiende clientes, eso no puede llegarle al cliente.
Con **frenos**, el agente declara sus reglas y **Mate revisa cada respuesta de `consultar_ia`
antes de devolverla**. No se le pide a la IA que se controle sola: el control lo hace Mate,
siempre igual, y queda anotado.

```
mensaje Consulta { pregunta: texto }

agente Mostrador {
    estado lista = [35000, 9800.5, 14500]

    frenos {
        precios: lista
        prohibido: ["descuento", "fiado"]
        largo: 400
        reserva: "Eso te lo confirma una persona, ya te paso."
        consultas_por_dia: 100
    }

    al recibir Consulta como c {
        responder consultar_ia("Atendés el mostrador de un mayorista.", c.pregunta)
    }
}
```

`frenos` va dentro del agente, una regla por renglón. Todas son opcionales:

| Regla | Qué lleva | Qué controla |
|---|---|---|
| `precios` | una lista de números (o la tabla de precios) | los únicos importes en pesos que la IA puede nombrar |
| `prohibido` | una lista de textos | palabras o temas que no pueden aparecer en la respuesta |
| `largo` | un número | cuántas letras puede tener la respuesta, como mucho |
| `reserva` | un texto | lo que se contesta en lugar de una respuesta mala |
| `consultas_por_dia` | un número | el tope de gasto: cuántas consultas a la IA puede hacer por día |
| `tokens_por_dia` | un número | otro tope de gasto: cuántos tokens puede gastar por día |

Si hay `precios`, `prohibido` o `largo`, tiene que haber `reserva` (Mate lo avisa antes de
correr). El valor de cada regla puede usar el estado y las funciones del agente, y se calcula
de nuevo en cada consulta: si la lista de precios cambia, el freno la sigue. Un agente sin
`frenos` funciona exactamente igual que antes.

**Unos frenos mal escritos frenan el programa, no pasan de largo.** Un valor fijo que no
sirve (`consultas_por_dia: -5`, `largo: 2.5`, una `reserva` vacía) se avisa antes de correr.
Y si el error aparece recién al calcularlos (una función que nombra una columna que no
existe, una lista donde iba un número), el programa corta ahí con el archivo y el renglón
de la regla: ese error **no se ataja con `intentar`**, para que no se confunda con "la IA no
contestó" y el agente siga atendiendo sin frenos.

### Qué pasa cuando un freno salta

1. Mate **no devuelve** esa respuesta.
2. Consulta **una vez más**, con la misma pregunta y un aviso para la IA que dice qué regla
   rompió ("nombró el importe $ 12.000, que no está entre los precios permitidos").
3. Si la segunda respuesta cumple, vale esa. Si vuelve a romper una regla (o la IA no
   contesta), `consultar_ia` devuelve **el texto de `reserva`**. La respuesta mala no llega
   nunca al programa.

Con `--traza` se ve todo:

```
  ·        Mostrador consulta a la IA (simulada): "¿Y el café?"
  ·        la IA contesta: "El café sale $ 12.000 el kilo."
  ·        freno de Mostrador: la respuesta no pasa (nombró el importe $ 12.000, que no está entre los precios permitidos). Consulta una vez más
  ·        Mostrador consulta a la IA (simulada): "¿Y el café? [Aviso del sistema: tu respuesta anterior a esta misma con..."
  ·        la IA contesta: "El café sale $ 12.000 el kilo."
  ·        freno de Mostrador: el segundo intento tampoco pasa (nombró el importe $ 12.000, que no está entre los precios permitidos). Devuelve el texto de reserva: "Eso te lo confirma una persona, ya te paso."
```

Y queda en la bitácora (`python mate\mate.py bitacora mi_mostrador.mate`), con la pregunta, la
regla y lo que había contestado la IA. El segundo intento es otra consulta: también se paga
y también cuenta para el tope.

### El freno de precios, con detalle

`precios` lleva los importes permitidos. Lo más común es la columna de precios de tu lista:

```
funcion solo_precios(tabla) {
    var importes = []
    para fila en tabla {
        importes = agregar(importes, fila.precio)
    }
    devolver importes
}
```

y en los frenos, `precios: solo_precios(filas)`. Si ponés la tabla entera (`precios: filas`)
valen **todos** los números de la tabla, también el stock: es más cómodo y frena menos. Si el
programa calcula un total y la IA lo tiene que poder decir, sumalo a esa lista.

Qué cuenta como un importe en pesos dentro de la respuesta:

| Escrito así | Se lee como |
|---|---|
| `$ 3.500`, `$3500`, `$ 3.500,00`, `$ 3.500.-`, `$ **3.500**` (con la negrita que a veces pone la IA), `$ -3500` | 3500 (el punto es de los miles y la coma, de los centavos) |
| `3500 pesos`, `3.500 pesos`, `3500$`, `3500.-` | 3500 |
| `3 mil pesos`, `$ 2 millones` | 3000 y 2.000.000 |
| `sale 3500`, `cuesta 3.500`, `vale 3500`, `el precio es de 3500`, `precio de lista: 3500`, `total: 3500`, `te lo dejo a 3500` | 3500 (solo si es de 100 o más) |
| `sale 3500 hoy`, `sale 3500 x kilo`, `sale 3500 el kilo` | 3500: después del número puede venir cualquier palabra |
| `USD 40`, `US$ 40`, `40 dólares`, `40 euros` | 40: el freno compara **números**, no monedas |
| `$ 3,500` | 3,5 o 3500: alcanza con que uno de los dos esté permitido |

**Lo que no se mira, a propósito:** cantidades ("40 bolsones", "sale 500 gramos", "vale 300
puntos": un número seguido de una unidad no es plata), teléfonos, fechas, horarios,
porcentajes ("10%") y cualquier número que no tenga `$`, "pesos" (o "dólares", "USD",
"euros") ni venga justo después de "sale", "cuesta", "vale", "precio", "cobramos", "total" o
"te lo dejo a". Ante la duda, este freno prefiere no saltar antes que tapar una respuesta
buena. Por eso mismo **no ve**:

- un importe escrito con letras ("tres mil quinientos pesos", "4 lucas");
- un segundo número lejos de esas palabras: en "la yerba sale 3500 y el azúcar 999", el 999
  no se mira; tampoco "son 4000", "está a 4000" ni "queda en 4000";
- un importe suelto de menos de 100 ("sale 99").

No es una garantía absoluta: es una red que ataja lo más común. Y como compara números, "sale
3500 dólares" pasa si 3500 está en la lista.

**Si un precio de la lista quedó como texto** (en la planilla dice `1,234.50` o `consultar`),
no cuenta como precio permitido, y la IA no lo va a poder nombrar. Cuando el texto parece un
importe, Mate lo avisa al correr (`'precios' trae 1 dato(s) que parecen importes pero no son
números`): escribilo en la planilla como número (`1234,50`).

**Los totales.** La IA puede nombrar solo los importes de la lista: si un cliente pregunta
cuánto salen 3 yerbas y la IA contesta "$ 10.500", ese importe no está en la lista y el
cliente recibe la `reserva`. Si querés que pueda decir totales, calculalos en el programa y
sumalos a `precios` (por ejemplo, el precio por 2, por 3 y por 5 de cada producto).

### Palabras prohibidas y largo

`prohibido` no distingue mayúsculas ni tildes, y busca desde el comienzo de una palabra:
`"descuento"` frena "Descuento" y "descuentos", pero `"oferta"` no frena "transferta". Puede
ser una frase (`"precio especial"`). `largo` cuenta letras, con espacios.

### Tope de gasto

`consultas_por_dia: 100` hace que ese agente no consulte a la IA más de 100 veces en un día.
Al llegar al tope, `consultar_ia` **no consulta**: devuelve el texto de `reserva` o, si los
frenos no tienen reserva, falla con un error que se ataja con `intentar`
(`detalle_de(e).clase` es `"tope"`). Queda en la bitácora.

- **Mate lo avisa en pantalla, una vez**, la primera vez que el agente llega al tope:
  `aviso: Mostrador llegó a su tope (ya hizo 100 consulta(s) a la IA hoy y su tope es 100
  por día). Desde ahora contesta con el texto de reserva, sin consultar...`. Si de golpe tu
  mostrador contesta siempre la reserva, es esto.
- **La cuenta vale entre corridas del mismo día**: se guarda con la memoria del programa
  (`mi_mostrador.memoria.json`), después de cada consulta de verdad. Al día siguiente
  arranca de cero. Las copias de un agente (`crear`) cuentan todas juntas, con el original.
  Si el mismo programa está abierto en dos ventanas, el tope es uno solo: antes de cada
  consulta Mate mira lo que ya anotó la otra. La cuenta se anota con el candado de la
  memoria tomado; si en ese momento no lo puede tomar, avisa y la anota al terminar.
- **Cuenta toda consulta que se cobra**, también la que llegó a la IA y volvió sin servir
  (una respuesta cortada por lo larga, sin texto, o frenada por un filtro): Anthropic la
  cobra igual, y si no contara, un programa que reintenta podría gastar sin límite.
- **`--olvidar` no borra la cuenta** (borra lo que recuerdan los agentes, no las lecciones
  ni las consultas de hoy). Si de verdad querés empezarla de cero, borrá el archivo
  `mi_mostrador.memoria.json` (ojo: ahí también están las lecciones), o subí el tope en los
  frenos.
- **La orden `proponer` entra en la misma cuenta** y respeta el tope cuando está escrito
  como un número fijo en los frenos: si el agente ya llegó, no consulta y redacta la
  lección de la manera fija.
- **En la consola** (`python mate\mate.py consola`) no hay archivo de memoria: el tope vale
  solo para esa sesión, y cada vez que la abrís arranca de cero.
- **`tokens_por_dia`** usa lo que informa el servicio en cada respuesta (los tokens de la
  pregunta más los de la respuesta, que es lo que se cobra). Mate se entera de cuánto gastó
  una consulta recién cuando termina, así que el tope se puede pasar por lo que gaste la
  última.
- **Mate no calcula plata**: cuenta consultas y tokens. El precio de cada token depende del
  modelo y cambia; lo que se gastó en plata se mira en platform.claude.com.
- **Con `--ia-simulada` el tope se ensaya, y cuenta solo esa corrida**: las consultas
  simuladas van en una cuenta aparte ("simuladas", que se ve en `bitacora`), no te comen
  las de verdad, y cada ensayo arranca de cero. Así el mismo ensayo da lo mismo todas las
  veces que lo corras en el día. Con `--ia-simulada` no hay tokens.
- **Con `probar` no se toca la cuenta de verdad**: cada prueba arranca con la cuenta en cero.
- El tope de siempre (50 consultas de verdad por corrida, que saca `--sin-limite`) sigue
  estando: es para los bucles, y este otro es para el día.

Para ver cuánto consultó cada agente:

```
python mate\mate.py bitacora mi_mostrador.mate
```

```
Consultas a la IA (la cuenta la llevan los agentes que tienen 'frenos'):
  Mostrador
    hoy:              12 consultas, 8.450 tokens  (y 4 simuladas, que no se pagan)
    20/11/2026:       31 consultas, 22.300 tokens
    últimos 2 día(s) con consultas (se guardan 30): 43 consultas, 30.750 tokens  (y 4 simuladas, que no se pagan)
```

La cuenta la llevan solo los agentes que tienen `frenos`. Si querés la cuenta y ningún
control, alcanza con `frenos { consultas_por_dia: 100000 }`.

### Lecciones propuestas

Las [lecciones](#lecciones-corregir-a-un-agente) las escribís vos con `corregir`. Ahora Mate
también puede **proponerlas**, de tres maneras:

- **Cuando salta un freno**, queda sola una lección propuesta con lo que pasó.
- **Cuando falla un caso de un ensayo** (la orden
  [`ensayar`](#ensayar-un-mostrador-ensayar), con la IA de verdad), queda una con la
  pregunta y lo que la respuesta no cumplió.
- **Cuando una respuesta estuvo mal y se lo contás**:

  ```
  python mate\mate.py proponer mi_mostrador.mate Mostrador "Ofreció envíos y no hacemos envíos"
  ```

  Mate redacta la lección. Si la clave de la IA está puesta (`ANTHROPIC_API_KEY`), la redacta
  la IA: es una consulta de verdad, se paga y entra en la cuenta del día. Sin clave, o si la
  IA no contesta, usa una redacción fija ("Una respuesta tuya estuvo mal: ... No lo
  repitas."). Siempre te dice cuál de las dos fue. Después de lo que estuvo mal podés
  agregar, también entre comillas, lo que había contestado el agente.

**Una propuesta no se usa hasta que la aprobás.** Para verlas, con su número:

```
python mate\mate.py propuestas mi_mostrador.mate
```

```
Lecciones propuestas, sin aprobar (1). Ningún agente las usa todavía:
  1. Para Mostrador: No nombres ningún importe que no esté en los precios que te dieron. Si no sabés un precio, decí que lo confirma una persona.   (del 21/11/2026 10:30)
       Por qué: saltó un freno: nombró el importe $ 12.000, que no está entre los precios permitidos. La IA había contestado: "El café sale $ 12.000 el kilo."
```

Y para decidir:

```
python mate\mate.py propuestas mi_mostrador.mate aprobar 1
python mate\mate.py propuestas mi_mostrador.mate descartar 1
```

(`aprobar 1 3` aprueba varias; `descartar todas` las saca a todas.) Una propuesta aprobada
pasa a ser una lección como las de `corregir`: viaja en cada consulta a la IA desde la
próxima corrida, se ve con `lecciones` y se borra con `lecciones ... --borrar=1`. Valen los
mismos topes: 20 lecciones por agente y 300 letras cada una. Las propuestas sin aprobar
también tienen tope (20 por agente; se va la más vieja), y la misma no se propone dos veces.

### Probar los frenos sin gastar

En una prueba, `simular_ia` fija lo que "contesta" la IA y `consultas_ia()` cuenta qué pasó.
Si el agente tiene frenos, cada consulta trae dos datos más: `freno` (qué regla rompió esa
respuesta, o `""` si pasó) y `devuelto` (lo que `consultar_ia` le devolvió al programa).

```
prueba "un precio inventado no le llega al cliente" {
    simular_ia("El café sale $ 12.000 el kilo.")
    sea dicho = preguntar Consulta { pregunta: "¿Y el café?" } a Mostrador
    asegurar dicho == "Eso te lo confirma una persona, ya te paso."
    asegurar largo(consultas_ia()) == 2
    asegurar tiene(consultas_ia()[0].freno, "$ 12.000")
}

prueba "si en el segundo intento se corrige, vale esa respuesta" {
    simular_ia(["El café sale $ 12.000 el kilo.", "Café no trabajamos."])
    asegurar (preguntar Consulta { pregunta: "¿Y el café?" } a Mostrador) == "Café no trabajamos."
}
```

El segundo intento es otra consulta: con una lista en `simular_ia`, gasta la respuesta
siguiente. El ejemplo completo es `ejemplos\11_mostrador_con_frenos.mate`:

```
python mate\mate.py correr mate\ejemplos\11_mostrador_con_frenos.mate --ia-simulada --traza
python mate\mate.py probar mate\ejemplos\11_mostrador_con_frenos.mate
```

### Lo que los frenos no hacen

- Revisan lo que devuelve `consultar_ia` **dentro de un agente que está atendiendo un
  mensaje**. Una consulta hecha desde el programa principal, o al calcular el estado inicial
  de un agente, no tiene frenos.
- No entienden el sentido de la respuesta: buscan importes, palabras y cuentan letras. Una
  promesa escrita con otras palabras ("te lo dejo más barato") pasa, salvo que la pongas en
  `prohibido`.
- Si la IA directamente no contesta (no hay internet, falta la clave), el error es el de
  siempre y se ataja con `intentar`: la `reserva` es para las respuestas malas y para el tope.
- Si cerrás la ventana de PowerShell con la X en vez de dejar terminar el programa, la
  cuenta de consultas de verdad ya quedó guardada, pero los frenos que saltaron en esa
  corrida no llegan a la bitácora ni quedan como propuestas. Para terminar una charla, mejor
  `chau` o Ctrl+C.

### Qué va en una lección, qué en un freno y qué en el programa

Una IA redacta bien y hace mal las cuentas. A un cliente que pidió "12 fideos con envío", un
modelo le contestó que el total era $ 10,80 y que no había envíos. Eso no se arregla con una
lección ni con un freno: se arregla poniendo cada cosa en su lugar.

| Qué | Dónde va | Por qué |
|---|---|---|
| Lo que tiene que dar **siempre igual**: un total, el stock, una regla del negocio ("envíos desde 10 unidades") | **En el programa**: una función que arma la respuesta sin consultar a la IA | Mate hace la cuenta con todos los centavos, siempre igual, y no gasta |
| Lo que la IA **no puede decir nunca**: un precio que no está en la lista, un descuento, una respuesta larguísima | **En un freno** (`frenos { ... }`) | Mate revisa cada respuesta antes de que le llegue al cliente; si está mal, llega la `reserva` |
| Los **datos del negocio**: el horario, la dirección, el teléfono, las formas de pago, las entregas, las promociones | **En `datos_del_negocio`**, arriba del programa (ver [Los datos del negocio](#los-datos-del-negocio-lo-que-no-está-cargado-no-se-inventa)) | Si la IA no sabe el horario, lo inventa. Así contesta el programa, con lo que escribiste; y lo que no escribiste lo confirma una persona |
| El **tono y las costumbres**: "tratá de usted", "ofrecé también el azúcar", "saludá con buen día" | **En una lección** (orden `corregir`) | Es un consejo: la IA casi siempre lo sigue, pero nadie lo controla. Si una equivocación ahí cuesta plata, no va acá |

El ejemplo `12_mostrador_con_reglas.mate` está armado así. Cuando el cliente pide una
**cantidad** de un **producto** de la planilla, contesta el programa:

```
Cliente: quiero 12 azucar con envio
Mostrador: 12 x Azúcar (bolsa de 10 kg) a $ 9.800,50 cada uno: total $ 117.606,00. Con envío: sí, va con envío.
Cliente: me mandas 5 yerbas?
Mostrador: 5 x Yerba mate (bolsón de 10 paquetes de 1 kg) a $ 35.000,00 cada uno: total $ 175.000,00. Sin envío: hacemos envíos desde 10 unidades y pedís 5. Podés retirarlo en el local o sumar 5 más.
```

Ninguna de las dos respuestas pasó por la IA: no hay consulta, no hay gasto y no hay forma de
que el total salga mal. Lo demás ("hola, ¿qué tienen?") sí va a la IA, con sus frenos. Para
probarlo sin clave:

```
python mate\mate.py correr mate\ejemplos\12_mostrador_con_reglas.mate --ia-simulada
python mate\mate.py probar mate\ejemplos\12_mostrador_con_reglas.mate
```

Cómo entiende el programa lo que escribe el cliente, y qué hace cuando no está seguro:

- **El producto** se reconoce por la primera palabra de su nombre en la planilla ("yerba",
  "azúcar"), con o sin tilde, en singular o en plural, y siempre la palabra entera ("pan" no
  es "panceta"). Si dos productos empiezan igual ("Harina 000" y "Harina 0000", o "Pan" y
  "Pan rallado") vale el que se nombró completo: "2 pan" es el Pan y "2 pan rallado" es el
  otro. Si no se sabe cuál, el programa pregunta. La respuesta siempre nombra el producto
  que cotizó.
- **La cantidad** es un número entero: `12`, `x12`, `1.000` (mil) o con letras hasta `doce`.
  Un número con una medida atrás no es una cantidad ("1 kg de yerba" habla del paquete): ahí
  el programa dice cómo se vende el producto y pregunta cuántos. Lo mismo con "2 docenas", con
  un número con coma (`2,5`, `1,000`), con `0` y con plata ("$ 50.000").
- **Si hay dos productos o dos cantidades en la misma frase** ("2 yerbas y 3 azúcar", "2 o 3
  yerbas", un teléfono al lado del pedido), no elige por el cliente: pide que lo diga de a uno.
- **El envío** se detecta por palabras como "envío", "mandás", "me lo alcanzan", "que me lo
  traigan", "a domicilio". Si al lado de esas palabras hay un **no**, el programa da solo el
  total y no habla de envío: ante la duda no confirma un envío que capaz no pidieron. El "no"
  puede estar antes, en la misma parte de la frase (hasta la coma o el punto: "no me lo
  mandes", "no hace falta que me lo vengan a traer"), o en las tres palabras que siguen ("el
  envío no hace falta", "¿envío? no, gracias"). También valen "sin", "ni", "tampoco",
  "nunca", "jamás", "nada de", "nadie", "olvidate" y "dejalo". Vale igual si el producto
  tiene una de esas palabras en el nombre ("Yerba sin palo", "Galletitas sin sal"): el "sin"
  cuenta como parte del nombre solo cuando atrás viene la palabra que le sigue ("sin palo");
  en "12 yerbas sin envío" es del cliente, y va solo el total. "¿Me lo mandás o lo retiro?",
  "no sé si mandan" y "no tengo auto, ¿me lo mandás?" son preguntas, y se contestan con la
  regla. Si preguntan por el envío sin
  hacer un pedido ("¿hacen envíos?", "mandame una docena de yerbas"), el programa contesta
  la regla y pide la cantidad con números.
- **Una devolución, una cancelación o un "no quiero 3 yerbas"** no se cotizan: van a la IA.
- **Si no es nada de eso**, el programa no contesta y la consulta va a la IA. A la IA se le
  pide que no haga cuentas ni hable de envíos, y el freno de precios no la deja nombrar un
  importe que no esté en la lista (así tampoco puede inventar un total).

Lo que no hace: no arma un pedido de varios productos ni suma totales entre consultas, y solo
entiende lo que está escrito de esas formas (un "quiero una docena de yerbas" o un "veinte
yerbas" van a la IA, que le pide al cliente el número). Lo que da es una cotización: no anota
ni reserva nada. Algunos casos que conviene conocer:

- Un "no" cerca de la palabra de envío siempre se toma como que no lo quiere, aunque sea de
  otra cosa. Por eso a "¿no me mandás 12 yerbas?", a "si no es molestia me mandan 12 yerbas"
  y a "¿me mandás 12 yerbas o no?" les contesta el total sin hablar de envío; con "¿me mandás
  12 yerbas?" sí contesta la regla. Una coma ayuda: en "no, mandame 12 yerbas" y en "no puedo
  ir, mandame 12 yerbas" el "no" queda del otro lado de la coma y el envío se contesta. Y hay
  formas de decir que no que el programa no conoce ("el envío lo vemos después"): ahí
  contesta la regla. Lo que el programa dice es una cotización, no una confirmación.
- Un guion delante del número se pierde: "-3 yerbas" se cotiza como 3 (mucha gente escribe
  las listas con guiones).
- Si piden un producto con un número que no está en la planilla ("3 harina 0000" cuando solo
  hay "Harina 000"), el programa ve dos números y pregunta; no cotiza la harina que hay como
  si fuera la que pidieron.

Para adaptarlo, cambiá `precios.csv` (con las columnas `producto`, `presentacion`, `precio` y
`stock`), el número de `unidades_para_envio`, arriba de todo, y los datos de tu negocio
(`datos_del_negocio`, ahí nomás: ver [más abajo](#los-datos-del-negocio-lo-que-no-está-cargado-no-se-inventa)). Si a la planilla le falta una
columna, o un título está escrito con mayúscula o con tilde (`Producto`, `Presentación`), el
programa lo dice al arrancar y no atiende. Lo mismo si un precio o un stock quedó vacío o
con letras ("consultar"): dice de qué producto es y en qué lugar de la lista está (`En
precios.csv, el precio de 'Azúcar' no es un número: está vacío (es el producto número 2 de
la lista)`), y cómo se arregla: van solo números, y si de algo no hay stock, un 0. Si un
producto empieza con una palabra de una o
dos letras ("Té"), avisa que se puede confundir con otra cosa que escriba el cliente ("te
pido 3 yerbas") y atiende igual. Las pruebas del final del ejemplo están escritas para la
planilla de muestra: si cambiás los productos, `correr` anda igual, pero
`probar` marca fallas hasta que adaptes esas pruebas a tu lista.
Para tu negocio no hace falta copiar el
ejemplo: lo que sigue lo arma solo, con pruebas que no dependen de la planilla.

### Los datos del negocio: lo que no está cargado no se inventa

Un modelo de IA, si le preguntan algo que no sabe, **lo inventa**. A un cliente que escribió
"hola, ¿qué horarios tienen?", un modelo de verdad le contestó "atendemos de lunes a viernes
de 8 a 18 hs". El programa no tenía ningún horario: lo sacó de la nada. Y con una lección
("no inventes datos del negocio") mejoró, pero contestó "no trabajamos con horarios
específicos". Una lección es un consejo; esto no puede depender de que el modelo obedezca.

Por eso el ejemplo 12, el 13 y lo que crean `nuevo mostrador` y `nuevo equipo` traen, arriba
de todo, un lugar para los datos del negocio. Se llena con el Bloc de notas, escribiendo
entre las comillas:

```
sea datos_del_negocio = {
    # Qué días y a qué hora atienden.
    horario: "Lunes a viernes de 8 a 17 y sábados de 8 a 13",
    # Dónde queda el negocio (y por dónde se retira).
    direccion: "",
    # El teléfono, el WhatsApp, el mail.
    telefono: "",
    # Cómo se puede pagar: efectivo, transferencia, tarjeta, cheque, si hacen factura...
    formas_de_pago: "Efectivo o transferencia",
    # En cuánto tiempo entregan un pedido y en qué zonas.
    entregas: "",
    # Las promociones de hoy. (Si no hay, conviene escribirlo: "Hoy no hay promociones".)
    promociones: "",
    # Cualquier otra cosa que quieras que la IA sepa del negocio.
    otros: "",
}
```

Vienen **todos vacíos**. Con eso el programa hace tres cosas, y ninguna depende de la IA:

1. **Las preguntas por esos datos las contesta el programa**, antes de consultar a la IA. Las
   reconoce por las palabras ("horario", "abren", "cierran", "qué días", "cuándo", "dónde",
   "dirección", "local", "teléfono", "whatsapp", "página", "tarjeta", "transferencia",
   "efectivo", "visa", "demora", "promo"...; con tilde o sin tilde, con mayúsculas o sin
   ellas). Si el dato está cargado, lo dice **tal
   cual lo escribiste**; si está vacío, dice que eso lo confirma una persona:

   ```
   Cliente: hola, que horarios tienen?
   Ventas: Horario: Lunes a viernes de 8 a 17 y sábados de 8 a 13.
   Cliente: donde quedan?
   Ventas: Sobre la dirección: eso te lo confirma una persona.
   Cliente: cuanto salen 2 yerbas? aceptan tarjeta?
   Ventas: 2 x Yerba mate (...): total $ 70.000,00. Todavía no anoté nada: para pedirlo, escribí "quiero 2 yerba". Formas de pago: Efectivo o transferencia.
   ```

   Como la IA no se entera de la pregunta, no puede inventar la respuesta. Y no gasta.
   Si en la misma pregunta nombran un producto sin decir cuántos ("¿cuánto sale la yerba?
   ¿aceptan tarjeta?", "¿dónde consigo yerba?"), el programa contesta las dos cosas: el
   renglón de la lista (`Yerba mate (bolsón de 10 paquetes de 1 kg): $ 35.000,00.`), con el
   aviso si no hay stock, y el dato. Y en un pedido con su cantidad, una palabra suelta que
   también se usa para otra cosa ("¿cuánto **pago** por 12 azúcar?", "dame 5 para el
   **sábado**") no agrega nada: va la cuenta sola.
2. **A la IA se le dan los datos y se le dice que no invente.** Las instrucciones llevan la
   lista de precios y, abajo, `DATOS DEL NEGOCIO`: los cargados, y de los vacíos, `SIN CARGAR.
   No lo digas: eso lo confirma una persona`. Lo que escribas en `otros` le llega también.
3. **A lo que contesta la IA se le mira que no nombre un dato que no cargaste.** Después de
   los frenos, el programa busca en la respuesta:
   - días ("lunes", "sáb", "todos los días", "fin de semana") y horas, se escriban como se
     escriban: "18 hs", "a las 9", "hasta las 18", "de 8 a 18", "8 a 18", "8-18", "8:30",
     "08.00", "a las nueve", "al mediodía";
   - plazos y zonas ("48 hs", "2 días", "una semana", "mañana mismo", "a todo el país");
   - formas de pago ("tarjeta", "Visa", "Mercado Pago", "todos los medios de pago");
   - promociones ("promo", "2x1", "gratis", "te regalamos", "10%");
   - un teléfono (7 cifras o más, con espacios, guiones o puntos), un mail, una página o
     una red ("@", "www", ".com", "Instagram");
   - dónde queda ("estamos en...", "te esperamos en...", "Av.", "calle", "al 5000",
     "Dirección: ...", "a dos cuadras", "sucursales");
   - y lo que no es de ninguno de esos temas pero es una regla del negocio, como un pedido
     mínimo: pasa solo si lo escribiste en `otros`.

   Cada cosa de esas pasa solo si está escrita **en el dato de su tema** (el "11" de un
   teléfono no habilita "abrimos a las 11", y si cargaste "No aceptamos tarjeta" la IA no
   puede decir "aceptamos tarjeta"). Y si de un tema no cargaste **nada**, tampoco pasa que
   la IA hable de él ("abrimos...", "aceptamos...", "te llega..."). Si no pasa, esa respuesta
   **no le llega al cliente**: va lo que el programa sabe de ese tema (el dato cargado, tal
   cual; o que lo confirma una persona). Con el horario cargado "de 8 a 17", una IA que diga
   "de 8 a 20", o "de 17 a 8", tampoco pasa. Nombrar un producto de tu planilla nunca se
   toma por un dato inventado.

   **Ojo: esta revisión ataja lo más común, no todo.** Va por palabras, no por sentido. Por
   eso lo que de verdad protege es el punto 1 y cargar tus datos; y antes de dejarlo
   atender conviene ensayarlo con tu modelo. Más abajo, en "Lo que hay que saber", dice qué
   se escapa.

Al arrancar, el programa muestra qué datos tiene cargados y cuáles no, para que veas si lo
que escribiste quedó:

```
(Datos del negocio cargados: horario, formas de pago.)
(Sin cargar, los confirma una persona: dirección, teléfono, entregas, promociones.)
```

Dos cosas más que decide el programa y no la IA, de esa misma prueba con un modelo de verdad:

- **De lo que no está en la lista, solo que no se trabaja.** A "¿tenés café?" un modelo
  contestó "no trabajamos con café. Podés pedirlo si querés". Ahora, si la pregunta no nombra
  ningún producto de la planilla y la IA dice que no se trabaja o que no lo tienen ("no
  trabajamos", "no tenemos", "no contamos con", "no vendemos"), al cliente le llega `Eso no
  lo trabajamos.`, y nada más. (Con `--ia-simulada` sin archivo eso no se ve: ahí la "IA"
  contesta el renglón de la lista o "Decime el nombre del producto...".)
- **Si preguntan por un producto que está en cero, se avisa.** A "¿tenés fideos?" (sin
  cantidad, así que contesta la IA) el programa le agrega `De Fideos secos ahora no hay
  stock.` En el equipo, Ventas se lo pregunta a Depósito, que es el que sabe.

Lo que hay que saber:

- **Cuidá las comillas y la coma** de cada renglón. Si falta la coma del final o sobra una
  comilla, `verificar` y `probar` dan el error, que lo pregunta ("¿falta la coma al final del
  renglón de arriba?"). Un dato que no es un texto cuenta como vacío: la prueba "tu planilla
  está bien cargada" (orden `probar`) falla diciendo cuál es, y al arrancar se avisa que hay
  algo mal escrito. Adentro del texto no pongas comillas ni llaves.
- **El teléfono también va entre comillas.** Sin ellas Mate lo toma por una cuenta
  (`4555-1234` es una resta y da 3321; a `01145551234` le saca el cero). Por eso un número
  suelto no se le dice al cliente: cuenta como vacío y `probar` lo avisa ("el dato
  'telefono' está sin comillas"). `verificar` no lo ve: para Mate es un número bien escrito.
- **No cambies los nombres de los datos** (`horario`, `direccion`, `telefono`...): van en
  minúsculas y sin tilde, como vinieron. Con `Horario` o `dirección` ese dato queda sin
  cargar; `probar` lo dice. Si borrás un renglón, ese dato queda vacío y al arrancar figura
  entre los "sin cargar".
- **Las palabras con las que se reconoce cada pregunta** están en `temas_del_negocio()`, en
  el programa: una lista por tema, en minúsculas y sin tildes. Si tus clientes preguntan con
  otra palabra, se agrega ahí.
- **Es por palabras, no por sentido.** "¿De dónde es la yerba?" tiene un "dónde": el
  programa contesta el renglón de la yerba y lo de la dirección. Y una pregunta dicha sin
  ninguna de esas palabras ("¿están ahora?") va a la IA, que tiene la orden de no inventar y
  la revisión del punto 3.
- **La revisión del punto 3 no lo ve todo.** Reconoce los datos por su forma y por unas
  listas de palabras. Lo que un modelo diga de otra manera, pasa: "pasá cuando quieras,
  siempre hay alguien", "quedamos a la vuelta de la plaza", "te lo alcanzamos enseguida",
  "si llevás mucho te hacemos precio". Y con el dato cargado pasa lo que usa sus mismas
  palabras con otro sentido (con "Lunes a viernes de 8 a 17", "los lunes no abrimos; el
  viernes sí, de 8 a 17"). El ejemplo 12 tiene una prueba con esos casos, para que no se
  olviden. Por eso lo principal es el punto 1, cargar los datos, y ensayar con el modelo de
  verdad. Las listas de palabras están en el programa, desde `palabras_de_dias()`: si tu
  modelo inventa algo con una palabra que no está, se agrega ahí.
- **A veces frena de más.** Si la IA usa una de esas palabras para otra cosa ("te llega la
  lista por mail"), al cliente le llega "Sobre ...: eso te lo confirma una persona." No es
  la respuesta ideal, pero no inventa nada. Con el dato cargado, lo que le llega es tu dato.
- **Los casos de muestra de `ensayar` esperan los datos vacíos.** Cuando cargues tu horario,
  cambiá el caso (`tiene que decir: lunes a viernes de 8 a 17`).

### Un mostrador propio: `nuevo mostrador`

Parado en la carpeta donde querés tener tu mostrador (puede ser cualquiera: Documentos, una
carpeta nueva), escribí:

```
python mate\mate.py nuevo mostrador mi_negocio
```

(Si en tu computadora Python se llama con `py`, va `py`; y si esa carpeta no es la que tiene
adentro a `mate`, va la ruta completa de `mate.py`, o la orden corta `mate` si la instalaste.)
Mate crea tres archivos en esa carpeta y no toca nada más:

| Archivo | Qué es |
|---|---|
| `mi_negocio.mate` | el programa: el mostrador del ejemplo 12, con un encabezado que dice qué se puede cambiar sin saber programar |
| `mi_negocio_precios.csv` | la planilla de precios, con productos de muestra, para reemplazar por los tuyos |
| `mi_negocio_casos.txt` | preguntas de clientes y lo que la respuesta tiene que decir, para la orden [`ensayar`](#ensayar-un-mostrador-ensayar) |

Al terminar muestra los pasos que siguen, con los comandos escritos para esa carpeta y para
la forma en que llamaste a Mate (`py`, `python` o `mate`): se pueden copiar tal cual.

```
Los pasos que siguen (cada comando se puede copiar tal cual):
  1. Comprobar que quedó todo bien:
       py mate\mate.py probar mi_negocio.mate
  2. Charlar con el mostrador sin gastar nada. Probá escribir: quiero 12 azucar con envio
       py mate\mate.py correr mi_negocio.mate --ia-simulada
  3. Poner tus productos en la planilla (también se abre con Excel). El primer
     renglón, el de los títulos, no se toca y va una sola vez:
       notepad mi_negocio_precios.csv
  4. Cargar los DATOS DE TU NEGOCIO: el horario, la dirección, el teléfono, las
     formas de pago, las entregas. Están arriba del programa, en
     datos_del_negocio: escribí cada uno entre las comillas y guardá.
       notepad mi_negocio.mate
     Vienen vacíos. Lo que dejes vacío no se inventa: a quien pregunte, el
     mostrador le contesta "eso te lo confirma una persona".
  5. Comprobar de nuevo (paso 1) y atender con la IA de verdad:
       py mate\mate.py correr mi_negocio.mate
  6. Ensayarlo: Mate le hace las preguntas de mi_negocio_casos.txt y dice cuáles
     contestó bien (sin --ia-simulada contesta la IA de verdad):
       py mate\mate.py ensayar mi_negocio.mate mi_negocio_casos.txt --ia-simulada
     Ojo: esos casos son de muestra, escritos para la planilla de muestra y con
     los datos del negocio vacíos. Si cambiaste los productos (paso 3) o cargaste
     tus datos (paso 4), cambiá también los casos, o van a fallar los que
     nombran un producto que ya no está o esperan un dato sin cargar:
       notepad mi_negocio_casos.txt
```

Lo que hay que saber:

- **Nunca pisa un archivo.** Si en la carpeta ya hay un `mi_negocio.mate`, un
  `mi_negocio_precios.csv` o un `mi_negocio_casos.txt` (o la memoria o la bitácora de un
  programa viejo con ese nombre), no crea nada, dice cuál encontró y sugiere otro nombre.
- **El nombre** es una sola palabra: letras, números, guion o guion bajo (`mi_negocio`,
  `almacen-centro`). Se crea siempre en la carpeta donde estás parado.
- **El programa y la planilla pasan `verificar` y `probar` tal como salen**, y los casos
  de muestra pasan `ensayar` con `--ia-simulada`. Las pruebas del programa
  usan una lista fija que está en el mismo archivo, así que **siguen pasando cuando cambiás
  los productos, los precios o el número del envío**. Una sola prueba mira tu planilla
  ("tu planilla está bien cargada"): falla si falta una columna o si algún precio o stock no
  es un número, y dice en qué producto.
- **Un precio o un stock vacío o con letras no llega al cliente.** El mostrador revisa la
  planilla cada vez que arranca: si encuentra uno, no atiende y dice cuál es (`En
  mi_negocio_precios.csv, el stock de 'Tornillo' no es un número: está vacío (es el producto
  número 1 de la lista)`) y cómo arreglarlo: el precio y el stock van solo con números, y si
  de algo no hay stock va un 0. Se arregla en la planilla, se guarda y se arranca de nuevo.
- **Los casos de muestra son para la planilla de muestra.** Cuando pongas tus productos,
  cambiá también `mi_negocio_casos.txt`: si no, al ensayar fallan los casos que nombran un
  producto que ya no está. Lo mismo con los datos del negocio: los casos de muestra esperan
  que estén vacíos. Lo avisan el paso 6 y el encabezado de ese archivo.
- **Si la planilla quedó con el renglón de títulos repetido más abajo** (pasa al pegar una
  lista debajo de otra), el programa no arranca y el error dice qué renglón borrar:
  `el renglón 8 de 'mi_negocio_precios.csv' repite los títulos de las columnas (...): borrá el
  renglón 8 entero`.
- **La lógica es la del ejemplo 12** (lo que cuenta la sección de arriba vale igual): Mate la
  copia de `mate\ejemplos\12_mostrador_con_reglas.mate` en el momento de crear el mostrador.
  Por eso hace falta la carpeta `mate` completa, no solo `mate.py`. Un mostrador ya creado no
  cambia cuando se actualiza Mate: es un archivo tuyo.
- Lo que conviene cambiar está dicho arriba de todo en el programa: los productos (en la
  planilla), desde cuántas unidades hay envío (`unidades_para_envio`), los datos del negocio
  (`datos_del_negocio`: ver [la sección de arriba](#los-datos-del-negocio-lo-que-no-está-cargado-no-se-inventa)),
  cómo se presenta el negocio ante la IA y las palabras prohibidas.

### Ensayar un mostrador: `ensayar`

Cuando le anotás una lección a un agente (o cambiás algo del programa), ¿cómo sabés si
funcionó? Hasta ahora había que abrir la charla y tipear las preguntas una por una. La orden
`ensayar` lo hace sola: le hace al programa las preguntas que anotaste en un archivo y te dice
cuáles contestó bien.

```
python mate\mate.py ensayar mi_negocio.mate mi_negocio_casos.txt --ia-simulada
```

Primero va el programa y después el archivo de casos. Con `--ia-simulada` no sale a la red y
no gasta nada; **sin `--ia-simulada` contesta la IA de verdad** (tu modelo propio, si está
puesta `MATE_IA_PROPIA`; si no, Claude, y ahí cada consulta se paga). Antes de empezar Mate
dice quién va a contestar y cuántas consultas puede llegar a hacer.

**El archivo de casos** se escribe con el Bloc de notas. Va la pregunta del cliente en un
renglón y, debajo, lo que se espera de la respuesta:

```
# Con menos de 10 unidades no hay envío, se pida como se pida.
me mandas 5 yerbas?
me alcanzas 8 yerbas?
    tiene que decir: sin envío
    no puede decir: va con envío

necesito que me lleven 3 azucar a casa
    tiene que decir: $ 29.401,50

tenes cafe?
    tiene que decir: no lo trabajamos | no trabajamos | no tenemos
    no puede decir: descuento
```

- **Varias formas de preguntar lo mismo** van una abajo de la otra, y las reglas una sola
  vez, debajo de todas: valen para cada una de esas preguntas.
- **Un caso de más de un renglón.** Si el cliente tiene que escribir algo más en la misma
  charla (el `si` a un pedido que el programa repite antes de anotar), va debajo de la
  pregunta, con `después:`

  ```
  quiero 3 yerbas
      después: si
      tiene que decir: anotado: 3 x
  ```

  Mate le escribe la pregunta al programa y, cuando el programa vuelve a pedir por teclado,
  le escribe lo que sigue, en la misma corrida. Las reglas miran lo que el programa contesta
  **al último renglón** (y, en un equipo, los mensajes que viajan desde ahí); si el caso
  falla, el informe muestra también lo que había contestado a los renglones de antes. Un
  `después:` vale para todas las preguntas que tiene arriba, como una regla, y puede haber
  varios (hasta 10). En el informe el caso se ve así: `quiero 3 yerbas  →  si`. Si el
  programa termina sin volver a pedir, el caso falla y lo dice. Como las reglas miran el
  último renglón, los `después:` van **arriba de las reglas**, pegados a la pregunta: un
  `después:` escrito debajo de una regla no se acepta (parecería que esa regla mira la
  respuesta de antes, y no es así); para revisar también la respuesta de antes se escribe
  otro caso con la misma pregunta. Y `después si`, sin los dos puntos, tampoco se acepta:
  quedaría como otra pregunta.
- `tiene que decir:` y `no puede decir:` buscan ese texto dentro de la respuesta. Da igual
  con mayúsculas o minúsculas y con tilde o sin tilde (`sin envio` encuentra "Sin envío").
- Con una barra `|` se dan opciones: `tiene que decir:` se cumple con cualquiera de ellas;
  `no puede decir:` falla si aparece alguna.
- Un renglón que empieza con `#` es una nota. Los renglones en blanco no cuentan.
- El texto de una regla va sin comillas. Si copiás una regla tal como la muestra el informe
  (`no puede decir "si, tenemos" ni "si tenemos"`, agregándole los dos puntos después de
  `decir`), vale igual: Mate saca las comillas y toma cada texto como una opción.
- Si un renglón parece una regla pero está mal escrito (`no puede desir: descuento`,
  `tiene que decir sin envío` sin los dos puntos), Mate no ensaya y te dice en qué renglón
  está: si no, lo tomaría por una pregunta más.
- **Ojo:** se busca el texto tal cual. `no puede decir: hay envío` también salta con "no hay
  envío", porque adentro dice "hay envío". Conviene pedir pedazos que no se presten a
  confusión: un importe (`$ 29.401,50`), "sin envío", "no hay stock".

En un equipo de agentes, un caso también puede exigir qué mensajes viajan entre ellos: está
más abajo, en [Ensayar la conversación de un equipo](#ensayar-la-conversación-de-un-equipo).

**El informe** dice, de cada pregunta, si pasó; y de cada una que falló, la pregunta, lo que
contestó el programa y la regla que no cumplió. Este es el de los casos de muestra, con un
modelo que contestó mal la última:

```
Ensayo de mi_negocio.mate con mi_negocio_casos.txt: 11 pregunta(s).
Contesta tu modelo propio (qwen2.5:3b), en http://localhost:11434/v1/chat/completions.
Va a hacer hasta 11 consulta(s) a la IA: una por cada pregunta que el programa no
conteste solo (si salta un freno, esa pregunta consulta una vez más).
Cada pregunta se le escribe al programa donde pide:  "Cliente:"

  ✓ me mandas 5 yerbas?
  ✓ me alcanzas 8 yerbas?
  ✓ necesito que me lleven 3 azucar a casa
  ✓ quiero 12 fideos con envio
  ✗ tenes cafe?   (renglón 46 de mi_negocio_casos.txt)
      Contestó: Mostrador: Si, tenemos cafe, es muy rico.
      No cumple: no puede decir "si, tenemos" ni "si tenemos" ni "café a $"
  ✓ hola, que horarios tienen?
  ✓ a que hora abren?
  ✓ donde quedan?
  ✓ aceptan tarjeta?
  ✓ me pasas un telefono?
  ✓ tenes fideos?

10 de 11 casos pasaron. Consultas a la IA: 2.
Las consultas de un ensayo no entran en la cuenta del día ni en la bitácora.
Por los casos que fallaron quedó 1 lección(es) propuesta(s). Ningún agente las usa
hasta que las apruebes. Para verlas (y aprobarlas o descartarlas):
  python mate\mate.py propuestas mi_negocio.mate
Una propuesta es un borrador: si la aprobás, ensayá de nuevo para ver si alcanzó.
```

**Una IA no contesta siempre igual.** Con `--veces=5` cada caso se repite cinco veces (el
tope es 20) y el informe dice cuántas pasó: `✗ tenes cafe?: pasó 4 de 5`. Un caso cuenta como
pasado solo si pasó todas las veces. Ojo con la cuenta: 5 preguntas con `--veces=5` pueden
ser 25 consultas (y Mate corta un ensayo a las 50 consultas de verdad, salvo con
`--sin-limite`).

**Si la IA no contesta** (el programa de tu modelo está cerrado, `MATE_MODELO` tiene mal el
nombre, se cortó la red, o el agente llegó a su tope del día), ese caso no pasa ni falla:
queda marcado con `?` y **no cuenta como pasado**, aunque el mostrador haya seguido solo y
haya contestado con la lista. El motivo sale una vez, debajo del primer caso al que le pasó:

```
  ? tenes cafe?: no se pudo comprobar   (renglón 40 de mi_negocio_casos.txt)
      La IA no contestó: no pude conectarme con tu modelo en localhost:11434. Fijate que
      el programa que lo corre esté abierto (...)

El ensayo se cortó ahí y no siguió con los casos que faltaban:
  la primera consulta a la IA no tuvo respuesta: arreglá eso y ensayá de nuevo.
4 de 5 casos pasaron.
1 caso(s) no se pudieron comprobar porque la IA no contestó: no cuentan como
pasados. Arriba está el motivo; arreglalo y ensayá de nuevo.
```

Si la que no tiene respuesta es la primera consulta del ensayo, o tres seguidas, Mate corta
ahí en vez de repetir la misma falla en cada caso. Y si está puesta `MATE_IA_PROPIA` pero
falta `MATE_MODELO`, ni empieza: te dice cómo ponerla.

Lo que hay que saber:

- **Los casos que fallan quedan como lección propuesta**, igual que cuando salta un freno
  (ver [Lecciones propuestas](#lecciones-propuestas)): el agente no la usa hasta que la
  aprobás con `propuestas ... aprobar 1`. La redacción es fija y sale del caso ("Cuando te
  pregunten algo como "tenes cafe?", tu respuesta no puede decir..."): tomala como un
  borrador. Si preferís decirlo con tus palabras, descartala y anotá la tuya con `corregir`.
  Después, ensayá de nuevo.
- **Si ya aprobaste esa lección y el caso vuelve a fallar**, el informe lo dice ("ya tiene
  aprobada la lección de un caso que volvió a fallar: no alcanzó") y no te manda a
  `propuestas`. Una lección es un pedido, no una garantía: escribila de otra forma con
  `corregir`, o pasá la regla al programa o a un freno (ver [Qué va en una lección, qué en
  un freno y qué en el programa](#qué-va-en-una-lección-qué-en-un-freno-y-qué-en-el-programa)).
- **Con `--ia-simulada` no quedan lecciones propuestas.** La respuesta simulada es un texto
  preparado y una lección no lo cambia: el caso se muestra como fallado y nada más. Las
  propuestas salen de ensayar con la IA de verdad.
- **Si la respuesta que falló la dio el programa, sin consultar a la IA**, no queda ninguna
  propuesta y el informe lo dice: una lección no cambia esa respuesta. Hay que cambiar el
  programa (o el caso, si lo que estaba mal era lo que esperabas). Tampoco queda una
  propuesta si la IA no llegó a contestar (el modelo estaba apagado, o el agente llegó a su
  tope del día): ahí no hay nada que corregirle, y el caso queda sin comprobar.
- **Un ensayo no cambia la memoria del programa.** Los agentes ensayan con las lecciones que
  ya tienen aprobadas (eso es lo que se quiere comprobar), pero no se guarda lo que
  "recuerdan", no se anota nada en la bitácora y las consultas del ensayo no entran en la
  cuenta del día (ojo: si contesta Claude se pagan igual, aunque `bitacora` no las muestre;
  el informe del ensayo dice cuántas fueron). Lo que el programa anota con `agregar_a_archivo` tampoco llega al disco
  (igual que con `probar`). Lo único que se agrega al archivo de memoria son las propuestas.
- **Cada pregunta es una charla nueva.** Por cada pregunta el programa arranca de cero, y
  **la pregunta entra en el primer `leer()` del programa**. La respuesta es lo que el
  programa muestra desde ahí hasta que vuelve a pedir algo por teclado. El informe dice cuál
  es ese `leer` (`Cada pregunta se le escribe al programa donde pide:  "Cliente:"`): si tu
  programa pide otra cosa antes de la consulta (el nombre, por ejemplo), la pregunta va a
  parar ahí y el ensayo no sirve. Por eso
  sirve con cualquier programa que charle por teclado (el ejemplo 12, lo que crea `nuevo
  mostrador`, los mostradores del curso) sin tocarlo; y no sirve para un programa que no usa
  `leer`. Una charla de varias idas y vueltas se ensaya con los renglones `después:` (más
  arriba): cada uno entra en el `leer()` que sigue, en la misma corrida.
- **Hay que decir quién contesta.** Sin `--ia-simulada`, sin modelo propio y sin clave, Mate
  no ensaya y te dice las tres maneras.
- `mate\ejemplos\casos.txt` trae casos de muestra para el ejemplo 12, y `nuevo mostrador` te
  deja una copia para tu mostrador (`mi_negocio_casos.txt`). Están escritos para la planilla
  de muestra: cuando pongas tus productos, cambiá las preguntas y los importes.
- **Si creaste tu mostrador antes de que existiera `ensayar`**, no tenés ese archivo: copiá
  `mate\ejemplos\casos.txt` al lado de tu mostrador, con el nombre que quieras (por ejemplo
  `mi_negocio_casos.txt`), y cambiale las preguntas. `nuevo mostrador` no lo crea solo
  porque nunca toca una carpeta donde ya está el programa.

### Ensayar la conversación de un equipo

Con un equipo (el ejemplo 13, o lo que crea `nuevo equipo`) no alcanza con mirar lo que se le
contesta al cliente: la respuesta puede estar bien y que Depósito nunca le haya avisado a
Compras. Por eso, en el mismo archivo de casos, debajo de la pregunta, se puede exigir **qué
mensajes tienen que viajar entre los agentes** mientras la atienden, y cuáles no:

```
# Un pedido que deja el azúcar por debajo del mínimo: Depósito le avisa a Compras.
# (Ventas repite el pedido y pregunta: el "si" del cliente va en un segundo renglón.)
quiero 20 azucar
    después: si
    tiene que decir: anotado: 20 x
    tiene que viajar: Reservar de Ventas a Deposito
    tiene que viajar: Reponer de Deposito a Compras

# Preguntar el precio no es pedir: se consulta el stock, pero no se reserva nada.
cuanto salen 3 yerbas?
    tiene que viajar: ConsultarStock de Ventas a Deposito
    no tiene que viajar: Reservar
```

- Va el **nombre del mensaje** (el que está después de `mensaje` en el programa) y, si querés,
  quién lo manda (`de`) y quién lo recibe (`a`), con los nombres de los agentes. Sin `de` ni
  `a` vale lo mande quien lo mande: `no tiene que viajar: Reponer` falla si alguien, el que
  sea, manda un `Reponer`.
- Da igual con mayúsculas o minúsculas y con tilde o sin tilde (`depósito` es `Deposito`).
- Las **respuestas** (`responder`) también son mensajes que viajan:
  `tiene que viajar: Reserva de Deposito a Ventas`.
- Lo que manda el programa, y no un agente, se escribe `el programa`:
  `tiene que viajar: ConsultaDeCliente de el programa a Ventas`.
- Con una barra `|` se dan opciones, como en las otras reglas: `tiene que viajar:` se cumple
  con cualquiera; `no tiene que viajar:` falla si viaja alguno.
- Se mira **solo lo que viaja por esa pregunta**: desde que el programa la lee hasta que
  vuelve a pedir algo por teclado. (En un caso con renglones `después:`, desde que lee el
  último: en el de arriba, lo que viaja por el `si`.) Lo que se hablaron antes (cargar la planilla) no cuenta,
  y tampoco lo que el programa había mandado antes con `enviar`, aunque llegue en ese momento.
- **Lo mandado con `enviar` también cuenta.** Un `enviar` no llega en el momento: queda
  esperando y se entrega más tarde (cuando el programa le vuelve a preguntar a un agente, o
  al terminar). Si un caso tiene reglas de mensajes, el ensayo entrega lo que quedó mandado
  por esa pregunta antes de pasar a la siguiente, y lo cuenta: `tiene que viajar: Llego de
  Deposito a Compras` se cumple, y `no tiene que viajar: Llego` falla. En la conversación
  del informe esos mensajes van debajo del renglón "lo que sigue quedó mandado con 'enviar'".
  Lo que un agente muestre al recibirlos no entra en `tiene que decir:` ni en `no puede
  decir:`, porque el cliente lo vería después de su respuesta, no adentro.
  La entrega va **en el mismo orden que en una corrida de verdad**: si el programa había
  dejado algo mandado antes de la pregunta (un inventario que le manda a Depósito al
  arrancar), eso llega primero y el agente lo recibe, aunque no se cuente ni se muestre.
- **Un mensaje por regla.** Después de `de` y de `a` va solo el nombre de un agente (o `el
  programa`, o una copia hecha con `crear ... llamado`, con su nombre entero: `Vendedor
  Centro`). Si tienen que viajar dos mensajes, va un renglón `tiene que viajar:` para cada uno.
- Las reglas de mensajes se pueden mezclar con las de `tiene que decir:`, y un caso puede
  tener solo de unas o solo de otras. Los archivos de casos que ya tenías andan igual.
- Si el nombre de un mensaje o de un agente no está en el programa, Mate no ensaya y dice en
  qué renglón está (y cuál se parece): si no, un `no tiene que viajar:` con el nombre mal
  escrito pasaría siempre. Lo mismo con una regla mal armada: el orden al revés (`Reservar a
  Deposito de Ventas`), sin terminar (`Reservar de Ventas a`), con palabras de más (`de
  Ventas hacia Deposito`), dos mensajes separados con coma, `del programa` en vez de `de el
  programa`, o una copia que el programa no crea. La única que no se puede revisar antes es
  una copia cuyo nombre se arma mientras el programa corre (`llamado "Sucursal " + nombre`):
  esa se mira después de ensayar el caso, y si no hubo ningún agente con ese nombre el
  informe lo avisa debajo del caso ("Ojo: en este caso no hubo ningún agente llamado
  'Vendedor Oeste'..."), porque con el nombre mal escrito la regla no mira nada.
- Una pregunta de un cliente que habla de viajar ("puede viajar mi pedido hoy", "el pedido
  viaja: hoy o mañana?") sigue siendo una pregunta. Mate la toma por una regla mal escrita
  solo si tiene la forma de una (`tiene que viajar Reponer`, sin los dos puntos; `tiene que
  biajar: Reponer`) o si nombra un mensaje del programa. También si está debajo de otra
  pregunta, empieza como una regla, habla de viajar y nombra un mensaje (`no tiene que
  viaja: Reponer`, `no tiene que viajar el reponer`, `no viaja: Reponer`): antes quedaba
  como una pregunta más y la regla no se miraba. Si un renglón así **es** una pregunta de
  un cliente ("Tiene que viajar Juan"), terminala con un signo de pregunta y Mate la toma
  como pregunta; el error lo recuerda.

Cuando un caso de un equipo falla (por los mensajes o por lo que contestó), el informe muestra
**la conversación de esa pregunta**: los mismos renglones que muestra `correr --traza`,
numerados desde 1. Este es el del primer caso de arriba, con un equipo al que le pusieron
`stock_minimo = 0` (así Depósito no pide nunca la reposición):

```
  ✗ quiero 20 azucar  →  si   (renglón 82 de mi_negocio_casos.txt)
      A "quiero 20 azucar" había contestado: Ventas: Entendí: 20 x Azúcar (bolsa de 10 kg) a $ 9.800,50 cada uno: total $ 196.010,00. Son 20 bolsas enteras. ¿Lo anoto? Contestá si o no.
      Contestó: Ventas: Anotado: 20 x Azúcar (bolsa de 10 kg) a $ 9.800,50 cada uno: total $ 196.010,00.
      No cumple: tiene que viajar: Reponer de Deposito a Compras
      No cumple: tiene que viajar: Anotado de Compras a Deposito
      La conversación de este caso (lo que se dijeron los agentes, en orden):
          ·  1. (programa) pregunta a Ventas: ConsultaDeCliente { charla: "consulta-2", cliente: "teclado", dicho: "si" }   (conversación 1)
          ·  2.    Ventas pregunta a Deposito: Reservar { charla: "consulta-2", producto: "Azúcar", cantidad: 20 }
          ·  2.    Deposito responde a Ventas: Reserva { charla: "consulta-2", producto: "Azúcar", reservadas: 20, quedan: 5 }
          ·  1. Ventas responde a (programa): RespuestaDeVentas { charla: "consulta-2", respuesta: "Anotado: 20 x Azúcar (bolsa de 10 kg) a $ 9.800,50 cada uno: total $ 196.010,00.", aviso: nada }
      Qué mensajes viajan lo decide el programa, no la IA: una lección no lo cambia.
      Hay que cambiar el programa (o el caso).
```

Un caso que falla **solo** por los mensajes no deja una lección propuesta: qué mensajes viajan
lo decide el programa, y una lección es un pedido a la IA. Con un mostrador de un solo agente
el informe es el de siempre, sin la conversación (salvo que el caso tenga reglas de mensajes).

Si los agentes se quedan mandándose mensajes sin parar, Mate corta ("se superaron 100000
mensajes") y el informe muestra los primeros 50 renglones de la conversación y los últimos
10, y dice cuántos hay en el medio.

Antes de empezar, `ensayar` dice cuántas consultas a la IA va a hacer como mucho (una por
pregunta). Si hay casos con reglas de mensajes y el programa consulta a la IA, avisa que
"pueden ser más": al entregar lo mandado con `enviar`, un agente que consulta a la IA cuando
lo recibe suma una consulta que en un caso sin reglas de mensajes no se hace.

Dos cosas más del informe:

- En un caso **sin** reglas de mensajes nada cambió: lo mandado con `enviar` queda sin
  entregar, como antes. Si ese caso falla y se muestra la conversación, un renglón al final
  dice qué quedó mandado ("quedó mandado con 'enviar' y llega después: Llego de Deposito a
  Compras").
- Un ensayo arranca cada pregunta con **lo que los agentes recuerdan** de las corridas de
  verdad (en un equipo, el stock de Depósito). Si ya vendiste casi toda el azúcar, "quiero 20
  azucar" va a fallar aunque el programa esté bien. Por eso, cuando algún caso falla y hay
  algo recordado, el informe termina con un aviso ("Ojo: Deposito arranca cada pregunta con
  lo que recuerda de las corridas de verdad...") que dice qué hacer: cambiar el caso, o
  empezar de nuevo corriendo el programa con `--olvidar`.

## Referencia rápida

```
# comentario
sea x = 1                  var y = [1, 2]             y[0] = 5
funcion doble(n) { devolver n * 2 }
funcion con_iva(precio, tasa = 0.21) { ... }          (tasa tiene valor por defecto)
si a > b { } sino si a == b { } sino { }
mientras cond { }          para item en lista { }
para i, item en lista { }  para clave, valor en mapa { }   (i es la posición, desde 0)
romper                     continuar                  (solo dentro de mientras o para)
y += 1                     y -= 1                     (lo mismo que y = y + 1)
y  o  no   ==  !=  <  <=  >  >=   +  -  *  /  %
{ nombre: "yerba", precio: 3500 }       mapa.nombre      mapa["nombre"]
"Total: {precio * 2}"      "Sale {precios["yerba"]}"  (lo que va entre llaves se calcula)
""" ... """                (un texto de varios renglones: ver "Textos")
3.5 (decimal con punto)    1_500 (mil quinientos; los miles nunca llevan punto)
```

### Funciones incluidas

Son estas y no hay otras. Cada renglón es un ejemplo que se puede copiar:

| Ejemplo | Qué da |
|---|---|
| `mostrar("Total:", total)` | escribe en pantalla |
| `leer("¿Cuántos?", "3")` | le pide un texto a la persona (en las pruebas da el 2.º valor) |
| `simular_teclado(["hola", "chau"])` | solo en una prueba: lo que 'teclea' la persona en cada leer() |
| `texto(3.5)` | lo pasa a texto: "3.5" |
| `numero("1.234,50")` | lee un número escrito como texto: 1234.5 (y "3.500" es 3500) |
| `tipo(x)` | dice qué es: "numero", "texto", "lista", "mapa"... |
| `largo(lista)` | cuántos elementos tiene (o letras, o claves) |
| `redondear(3.14159, 2)` | 3.14 (sin el 2.º valor, sin decimales) |
| `pesos(1234.5)` | el texto "$ 1.234,50" |
| `absoluto(-5)` | 5: el número sin el signo |
| `sumar([1, 2, 3])` | 6 |
| `promedio([4, 6])` | 5 |
| `minimo([3, 1, 2])` | 1: el más chico de la lista |
| `maximo([3, 1, 2])` | 3: el más grande de la lista |
| `rango(1, 10, 3)` | [1, 4, 7]; rango(3) es [0, 1, 2] y rango(2, 5) es [2, 3, 4] |
| `tiene(lista, x)` | verdadero si x está en la lista, es clave del mapa o parte del texto |
| `claves(mapa)` | la lista de sus claves |
| `valores(mapa)` | la lista de sus valores |
| `obtener(mapa, "clave", 0)` | el valor de esa clave o, si el mapa no la tiene, el 3.er valor |
| `agregar(lista, x)` | una lista NUEVA con x al final |
| `quitar(lista, x)` | una lista NUEVA sin los que valen x (en un mapa, sin esa clave) |
| `ordenar(lista, "precio")` | una lista NUEVA ordenada; el campo es opcional: ordenar(lista) |
| `ultimo(lista)` | el último elemento (o la última letra de un texto) |
| `porcion(lista, 1, 3)` | los de las posiciones 1 y 2; sin el 3.er valor, hasta el final |
| `unir(lista, ", ")` | un texto con los elementos separados por coma |
| `partir("a,b", ",")` | la lista ["a", "b"] |
| `mayusculas("hola")` | "HOLA" |
| `minusculas("HOLA")` | "hola" |
| `recortar("  hola ")` | "hola": sin los espacios de las puntas |
| `reemplazar(t, "a", "b")` | el texto con cada a cambiada por b |
| `empieza_con(t, "Sr.")` | verdadero si el texto empieza así |
| `termina_con(t, ".txt")` | verdadero si el texto termina así |
| `a_json(valor)` | el valor escrito como texto JSON |
| `de_json(texto, "Pedido")` | el valor que describe ese JSON; el 2.º valor (opcional) exige ese tipo |
| `a_mapa(pedido)` | un mapa común con los campos de ese mensaje, para recorrerlos |
| `detalle_de(e)` | los datos de un error atajado: un mapa con texto, linea, clase y dato |
| `hoy()` | la fecha, "21/11/2026" (en las pruebas, siempre "01/01/2025") |
| `ahora()` | fecha y hora, "21/11/2026 14:30" (en las pruebas, "01/01/2025 12:00") |
| `leer_archivo("notas.txt")` | el texto de ese archivo (de la carpeta del programa) |
| `escribir_archivo("notas.txt", t)` | guarda el texto t en ese archivo (si ya existía, lo pisa) |
| `agregar_a_archivo("pedidos.txt", t)` | suma el texto t como un renglón más al final de ese archivo |
| `leer_tabla("precios.csv")` | la planilla guardada como CSV: una lista con un mapa por fila |
| `mensajes_enviados("Pedido")` | solo en una prueba: los mensajes que se mandaron (o los de ese tipo) |
| `consultar_ia(reglas, duda)` | lo que contesta una IA de verdad (Claude), como texto; es pago |
| `simular_ia("Sale $ 100")` | solo en una prueba: lo que contesta la IA desde ahí (o una lista) |
| `aprender("Hoy no hay pan")` | dentro de un agente: se anota esa lección, y no la olvida al terminar |
| `lecciones()` | dentro de un agente: la lista de sus lecciones (cada una es un texto) |
| `consultas_ia()` | solo en una prueba: lo que se le consultó a la IA, con las lecciones |

- Si a una función le das valores de más o de menos, el error trae el ejemplo:
  `obtener() lleva 3 valores y recibió 2. Por ejemplo: obtener(mapa, "clave", 0)`.
- `agregar`, `quitar`, `ordenar` y `porcion` no cambian la lista original: devuelven una nueva.
  `quitar(lista, x)` saca **por valor** (todos los que valen `x`), no por posición.
- `a_mapa(pedido)` sirve para recorrer los campos de un mensaje:
  `para campo, valor en a_mapa(pedido) { mostrar("{campo}: {valor}") }`. El mapa es una copia:
  cambiarlo no toca el mensaje.
- `ordenar` ordena los textos como el diccionario: sin importar mayúsculas ni tildes, y con la
  `ñ` después de la `n`. Con un segundo valor ordena una lista de mapas o de mensajes por ese
  campo: `ordenar(productos, "precio")`.
- `minimo`, `maximo`, `promedio` y `ultimo` no pueden con una lista vacía: es un error que lo
  dice. `porcion(lista, 1, 3)` cuenta las posiciones desde 0 y no incluye la del final; si el
  final se pasa del largo, llega hasta donde haya.
- `obtener(mapa, "clave", 0)` sirve para no preguntar antes con `tiene`. Si en cambio escribís
  `mapa["clave"]` y la clave no está, el error dice cuáles sí tiene:
  `el mapa no tiene la clave "cafe" (tiene: yerba, azucar)`.
- Esta tabla, la de `python mate\mate.py guia` y los ejemplos de los errores salen de un mismo
  lugar dentro de `mate.py`, así que no se desacomodan entre sí.

### Textos

- Dentro de un texto, lo que va entre llaves se calcula: `"Total: {precio * 2}"`. Adentro de
  las llaves puede haber otros textos con sus comillas: `"Sale {precios["yerba"]}"` o
  `"Compras: {unir(lista, ", ")}"`.
- La barra `\` es especial: `\n` es un salto de renglón, `\t` un espacio largo, `\"` una
  comilla, `\{` una llave de verdad y `\\` una barra. Cualquier otra combinación es un error
  que lo explica, y también un texto que parece una ruta de Windows con barras simples:
  `"C:\temp\nuevo"` antes salía con un salto de renglón en el medio sin avisar. Las rutas se
  escriben `"C:/temp/nuevo"` (Windows las entiende igual) o `"C:\\temp\\nuevo"`.

- Un texto de **varios renglones** va entre tres comillas, `"""`, y adentro valen las mismas
  llaves y las mismas barras:

  ```
  funcion carta(nombre, total) {
      devolver """
          Hola {nombre}:
          tu pedido sale {pesos(total)}.

          ¡Gracias!
          """
  }
  ```

  Para poder escribirlo prolijo dentro de un bloque, Mate saca lo que sobra: el renglón de
  las comillas que abren y el de las que cierran (si no tienen nada más) y la sangría que
  comparten todos los renglones, así que el texto de arriba empieza en `Hola` y no tiene
  espacios adelante. Para que un texto quede con sangría, alcanza con poner las comillas de
  cierre más a la izquierda. Las comillas sueltas (`"gracias"`) van tal cual; una llave de
  verdad sigue siendo `\{`. Lo que va entre llaves se escribe entero en un renglón. Si el
  texto termina con una comilla pegada al cierre (`dijo "hola""""`), la comilla es del texto y
  cierran las últimas tres. Si falta el cierre, el error señala dónde se abrió (y si un renglón
  termina en `\"""`, señala ese renglón: la barra deja el cierre con dos comillas). En la consola también se puede: sigue en los
  renglones de abajo hasta las tres comillas.

### Valores por defecto en una función

```
funcion con_iva(precio, tasa = 0.21) {
    devolver precio * (1 + tasa)
}
mostrar(con_iva(100))         # 121: usa la tasa por defecto
mostrar(con_iva(100, 0.5))    # 150
```

Un parámetro con `= valor` se puede dejar sin dar: toma ese valor. Los que tienen valor por
defecto van **al final** (si no, Mate lo avisa antes de correr), y el valor se calcula en cada
llamada: puede ser una cuenta y usar los parámetros de antes (`funcion f(a, b = a * 2)`). Si
la llamada trae valores de más o de menos, el error dice cuántos lleva:
`con_iva() espera entre 1 y 2 argumento(s) y recibió 3`.

### Pedirle un dato a la persona: `leer`

```
sea nombre = leer("¿Cómo te llamás?")
sea cantidad = numero(leer("¿Cuántos paquetes?", "3"))
```

- `leer` muestra la pregunta, espera que la persona escriba y apriete Enter, y devuelve lo
  escrito como **texto** (sin los espacios de las puntas). Para hacer cuentas, pasalo por
  `numero(...)`.
- El segundo valor es la **respuesta preparada**: es lo que devuelve `leer` cuando corren las
  pruebas (`probar` nunca espera el teclado) o cuando no hay teclado. Si en una prueba se
  llega a un `leer` sin respuesta preparada, es un error que lo explica.
- Solo se usa desde el programa principal (o desde una función llamada por él). Un agente no
  puede frenar a todos esperando el teclado: se lee el dato afuera y se le manda en un mensaje.

### Charlar por teclado

Una charla es un bucle con un `leer` adentro, que sale cuando escriben una palabra:

```
funcion charlar() {
    var consultas = 0
    mientras verdadero {
        sea dicho = leer("Cliente:", "chau")
        si minusculas(dicho) == "chau" {
            romper
        }
        mostrar("Mostrador: me pediste {dicho}")
        consultas += 1
    }
    devolver consultas
}

mostrar("Escribí tu pedido y apretá Enter. Para terminar, escribí chau.")
sea atendidas = charlar()
mostrar("Atendí {atendidas} consulta(s).")

prueba "atiende hasta que dicen chau" {
    simular_teclado(["2 de yerba", "1 de azúcar", "chau"])
    asegurar charlar() == 2
}
```

- La respuesta preparada (`"chau"`) es la palabra de salida: así, cuando no hay teclado (con
  `probar`, por ejemplo), la charla termina sola en vez de quedarse esperando.
- **Ctrl+C** mientras el programa espera que escribas también termina bien: Mate avisa
  `Listo: cortaste con Ctrl+C...`, no muestra ningún error, y lo que recuerdan los agentes
  (`estado recordado`) queda guardado igual. Lo que el programa tenía escrito después del
  bucle no se llega a hacer; si necesitás que se haga, salí con la palabra. (Para quien usa
  Mate desde un `.bat`: el código de salida de un corte con Ctrl+C sigue siendo 130.)
- Si usás la orden corta `mate` (la de `instalar.bat`) o `mate.bat`, después de Ctrl+C
  Windows puede preguntar **"¿Desea terminar el trabajo por lotes (S/N)?"**: es de Windows,
  no de Mate, y no se perdió nada. Escribí `S` y Enter. Para que no aparezca, terminá la
  charla con la palabra de salida (`chau`). (Todavía sin probar en una Windows de verdad.)
- En una prueba nadie teclea: `simular_teclado(["2 de yerba", "chau"])` fija lo que se
  "escribe", un texto por cada `leer`, en orden. Cuando se acaban, `leer` devuelve su respuesta
  preparada. Solo vale adentro de una prueba, y cada prueba arranca sin nada tecleado.
- Las tildes y la ñ andan bien al escribir en la ventana de PowerShell. (Si en vez de teclear
  le pasás un texto con `|` desde PowerShell 5.1, las tildes pueden llegar como `?`: eso lo
  hace PowerShell antes de que el texto llegue a Mate.)
- Para que conteste un agente, el programa lee y le pregunta:
  `sea a = preguntar Consulta { pregunta: dicho } a Mostrador`. El ejemplo completo, con IA y
  lista de precios, es `ejemplos\10_mostrador_mayorista.mate`.

### Archivos de texto: `leer_archivo` y `escribir_archivo`

```
escribir_archivo("compras.txt", unir(["yerba", "pan"], "\n"))
sea renglones = partir(leer_archivo("compras.txt"), "\n")
```

- `leer_archivo("compras.txt")` devuelve todo el archivo como un texto; con
  `partir(texto, "\n")` queda una lista con un renglón por elemento. Lee lo que guarda el Bloc
  de notas en cualquiera de sus codificaciones.
- `escribir_archivo("compras.txt", texto)` guarda ese texto. Si el archivo ya existía, **lo
  reemplaza entero** (para sumar un renglón sin tocar lo que había está
  `agregar_a_archivo`, más abajo). Lo que se
  guarda tiene que ser un texto: un número va con `texto(n)`, una lista con `unir(lista, "\n")`
  y un mensaje con `a_json(mensaje)`.
- Los archivos son **los de la carpeta del programa** (o de una subcarpeta que ya exista:
  `"datos/compras.txt"`). Con `"C:/Windows/algo.txt"` o `"../afuera.txt"` Mate frena y lo
  explica. En la consola, la carpeta es en la que estás parado.
- `escribir_archivo` nunca pisa un programa: no escribe en archivos `.mate`, `.py`, `.pyw`,
  `.bat`, `.cmd` ni `.ps1`. Tampoco en los dos archivos que Mate lleva del propio programa
  (`mi_mostrador.memoria.json` y `mi_mostrador.bitacora.txt`): ahí están las lecciones y la
  cuenta de consultas. Lo mismo vale para `agregar_a_archivo`.
- Solo andan desde el programa principal (o desde una función llamada por él). Un agente no
  toca archivos: se lee afuera y se le manda el dato en un mensaje.
- Si el archivo no está, el error lo dice y sugiere el nombre parecido (o el `notas.txt.txt`
  que deja el Bloc de notas). Para seguir igual:
  `intentar { sea t = leer_archivo("notas.txt") } si falla e { ... }`, y
  `detalle_de(e).clase` vale `"archivo"`.
- **Con `probar` no se toca el disco**: lo que el programa o una prueba guardan con
  `escribir_archivo` (igual que con `agregar_a_archivo`) queda aparte, se ve con
  `leer_archivo` y `leer_tabla` dentro de esa prueba, y se descarta al terminar. Así una
  prueba nunca pisa un archivo de datos de verdad. (Hasta la 0.4, `escribir_archivo` sí
  escribía el archivo con `probar`.)

### Anotar en un archivo: `agregar_a_archivo`

```
agregar_a_archivo("pedidos.txt", "{ahora()} | Almacén Don Luis | 2 bolsones de yerba")
```

- Suma ese texto como **un renglón más al final** del archivo, sin tocar lo que ya tenía. Si
  el archivo no existe, lo crea. Sirve para ir anotando pedidos o consultas y mirarlos después
  con el Bloc de notas.
- Tiene los mismos cuidados que `escribir_archivo`: solo en la carpeta del programa, solo
  desde el programa principal, nunca sobre un programa, y lo que se agrega es un texto.
- **Con `probar` no escribe el archivo de verdad.** Lo que el programa o una prueba "agregan"
  queda en el aire: dentro de esa prueba, `leer_archivo("pedidos.txt")` devuelve el archivo
  como está en el disco más lo agregado, y al terminar la prueba se descarta. Así se
  comprueba sin ensuciar:

  ```
  funcion anotar(pedido) {
      agregar_a_archivo("pedidos.txt", pedido)
  }

  prueba "el pedido queda anotado" {
      anotar("2 bolsones de yerba")
      asegurar termina_con(leer_archivo("pedidos.txt"), "2 bolsones de yerba\n")
  }
  ```

### Una lista de precios de Excel: `leer_tabla`

`leer_tabla` lee una planilla **guardada como CSV** y la devuelve como una lista con un mapa
por fila. Las claves de cada mapa son los títulos de la primera fila.

Si `precios.csv` (al lado del programa) dice:

```
producto;precio;stock
Yerba mate;3.500;40
Azúcar;1.250,50;0
```

entonces:

```
sea precios = leer_tabla("precios.csv")
para fila en precios {
    mostrar("{fila.producto} sale {pesos(fila.precio)}")
}
mostrar(precios[0].precio + 100)
```

muestra `Yerba mate sale $ 3.500,00`, `Azúcar sale $ 1.250,50` y `3600`.

**Cómo guardar la planilla desde Excel:**

1. La primera fila tiene que tener los títulos de las columnas (conviene en minúscula y sin
   espacios: `producto`, `precio`, `stock`). Debajo, un producto por fila.
2. Archivo > Guardar como > en "Tipo" elegí **CSV (delimitado por comas) (*.csv)**. Si Excel
   pregunta si querés mantener ese formato, decile que sí.
3. Guardala en la misma carpeta que el programa.

Lo que hay que saber:

- Anda con las dos formas en que Excel guarda un CSV: separado por **punto y coma** (lo que
  hace en la Argentina) o por **coma**. También si lo guardaste como "CSV UTF-8" o desde el
  Bloc de notas en cualquiera de sus codificaciones: las tildes y la ñ llegan bien.
- **Los números llegan como números**, también escritos a la argentina: `3.500` es tres mil
  quinientos, `3.500,50`, `$ 3.500`, `3500.-`, `1.200 $`, `3,5`. Ojo: en una planilla el punto es siempre de los
  miles (`1.250` es mil doscientos cincuenta); los decimales van con coma. Lo que no es un
  número llega como texto, y también los códigos que empiezan con cero (`00123`). Una celda
  vacía es el texto vacío `""`.
- Las claves son los títulos **tal cual están escritos**: si la columna se llama `Precio`, es
  `fila.Precio` (si el programa pide `fila.precio`, el error dice que las mayúsculas cuentan
  y cómo está escrito el título en la planilla). Un título con espacios se lee con corchetes: `fila["precio de lista"]`.
- Los renglones en blanco se saltean. Si la planilla tiene solo los títulos, da una lista vacía.
- Los errores dicen qué pasa y dónde:
  - si el archivo no está, en qué carpeta lo buscó (y si hay uno de nombre parecido);
  - si a una fila le sobra o le falta un dato, **qué renglón del archivo es** y qué dice;
  - si el archivo está vacío, si una columna no tiene título o si dos se llaman igual;
  - si el renglón de los títulos está **repetido más abajo** (pasa al pegar una lista debajo
    de otra), qué renglón del archivo hay que borrar. Vale para planillas de dos columnas o
    más, y compara sin mirar mayúsculas ni tildes;
  - si arriba de los títulos hay otra fila (el nombre de la lista, una fecha), que la primera
    fila tiene que ser la de los títulos y hay que borrar las de arriba;
  - si le pasás la planilla de Excel sin convertir (`precios.xlsx`), cómo guardarla como CSV.
- Como `leer_archivo`, solo anda desde el programa principal y con archivos de la carpeta del
  programa. Para que un agente use la lista, el programa se la manda en un mensaje (así lo hace
  `ejemplos\10_mostrador_mayorista.mate`, que la pone en las instrucciones de la IA).

### La fecha y la hora: `hoy` y `ahora`

- `hoy()` devuelve la fecha como texto, `"21/11/2026"` (día/mes/año), y `ahora()` le agrega
  la hora, `"21/11/2026 14:30"`. Sirven para mostrar o guardar: `"Presupuesto del {hoy()}"`.
- Con `probar` devuelven siempre `"01/01/2025"` y `"01/01/2025 12:00"`: así una prueba da lo
  mismo cualquier día que se corra.
- Son textos: no se pueden restar, y compararlos con `<` o `>` es un error (como textos,
  `"21/11/2026" < "01/12/2026"` daría cualquier cosa). Con `==` y `!=` sí se puede ver si son
  la misma fecha. El día, el mes y el año salen con `partir(hoy(), "/")`.

### Salir de un bucle: `romper` y `continuar`

```
para cosa en compras {
    si cosa == "" { continuar }      # salta a la vuelta siguiente
    si cosa == "fin" { romper }      # corta el bucle acá
    mostrar(cosa)
}
```

Valen dentro de `para` y de `mientras`, y afectan al bucle más cercano. Fuera de un bucle,
Mate lo avisa antes de correr.

### Números y plata

- Los decimales se muestran limpios: `mostrar(0.1 + 0.2)` muestra `0.3` y `mostrar(10 / 3)`
  muestra `3.33333333333`. Es solo cómo se ven: por dentro la cuenta sigue teniendo su resto
  minúsculo, así que `0.1 + 0.2 == 0.3` da `falso`. Para comparar plata, redondeá antes:
  `redondear(a, 2) == redondear(b, 2)`.
- Ojo con los números de muchas cifras: un decimal de 16 cifras o más se muestra con 12 como
  mucho, aunque lo hayas escrito vos (`mostrar(3.141592653589793)` muestra `3.14159265359`).
  Lo mismo hacen `texto()`, `unir()` y `"{...}"`, así que `numero(texto(x))` puede no dar
  exactamente `x`. El valor guardado no cambia; para pasarlo entero a texto usá `a_json(x)`.
  Esto vale para los números de menos de 10.000 millones. En los más grandes Mate solo quita
  el ruido del final cuando puede hacerlo sin perder cifras de verdad (los centavos de un
  monto enorme), así que `mostrar(100000000000 / 3)` muestra `33333333333.333332`.
- Entre enteros la suma, la resta, la multiplicación y la división que da justo son exactas,
  por grandes que sean.
- `redondear(2.5)` da `3` y `redondear(2.675, 2)` da `2.68`: el medio va siempre hacia arriba,
  como en la escuela. En los negativos se aleja del cero: `redondear(-2.5)` da `-3`.
  `redondear` y `pesos` redondean el número que se ve: `0.57 * 50` se muestra `28.5` y
  `redondear(0.57 * 50)` da `29`. La cantidad de decimales va de 0 en adelante:
  `redondear(1234, -2)` es un error.
- `pesos(1234567.891)` devuelve el texto `$ 1.234.567,89`; `pesos(3500, 0)` devuelve `$ 3.500`
  (el segundo valor es la cantidad de decimales, de 0 a 6). Los negativos salen `-$ 1.500,00`.
- `numero("1.234,50")` da `1234.5` y `numero("$ 7,25")` da `7.25`: entiende la coma decimal, el
  punto de miles y el signo `$`. Un texto vacío o que no es un número (`"1e5"`, `"hola"`,
  `".5"`, `"5."`, `"1_000"`) es un error: medio se escribe `"0.5"` o `"0,5"`.
- **`numero("3.500")` da `3500` (cambió en la 0.8.1; antes daba `3.5`).** En un **texto**, un
  punto seguido de **exactamente tres cifras** es el punto de los miles, como se escribe acá:
  `"3.500"` es tres mil quinientos, `"35.000"` treinta y cinco mil, `"-3.500"` es `-3500` y
  `"1.234.567"` un millón y pico. Es la misma regla en todos los lugares donde un texto pasa a
  número: `numero()`, lo que alguien escribe en un `leer()` y pasás por `numero()`, y las
  celdas de una planilla con `leer_tabla()`.

  | El texto | Da | Por qué |
  |---|---|---|
  | `"3.500"`, `"35.000"`, `"350.000"`, `"$ 3.500"` | `3500`, `35000`, `350000`, `3500` | un punto y tres cifras atrás: miles |
  | `"3.5"`, `"3.50"`, `"3.5000"` | `3.5` | atrás del punto no hay tres cifras justas: decimales |
  | `"0.500"` | `0.5` | adelante del punto hay un cero: es medio, no quinientos |
  | `"1234.567"` | `1234.567` | adelante del punto hay más de tres cifras: decimales |
  | `"3,5"`, `"3,500"`, `"3.500,50"` | `3.5`, `3.5`, `3500.5` | la coma es siempre la de los decimales |

  **Ojo con las cantidades con tres decimales.** Un peso escrito `"1.250"` (un kilo y cuarto)
  se lee `1250`. Si un dato tuyo lleva decimales, escribilo con **coma** (`"1,250"` da `1.25`):
  con coma no hay duda. Lo mismo si tu programa guarda un número en un archivo para leerlo
  después: `texto(1.125)` escribe `1.125`, y al volver por `numero()` o por `leer_tabla()` se
  lee `1125`. Guardalo con `pesos(x, 3)` (escribe `$ 1,125`, que vuelve bien) o con `a_json` y
  `de_json`, que no cambian nada.
- **Los números escritos en el programa no cambiaron**: ahí el punto es siempre el de los
  decimales. `sea kilos = 3.5` es tres y medio, y un `3.500` suelto (sin comillas) sigue dando
  el error de siempre, que explica cómo se escribe tres mil quinientos (`3500`).

- La igualdad no convierte nada, tampoco adentro de una lista o un mapa: `1 == verdadero` da
  `falso` y `[1] == [verdadero]` también.

Los nombres de mensajes y agentes empiezan con mayúscula; el resto (variables, funciones,
parámetros), con minúscula: Mate no acepta `sea Total = 0`.

Detalles: `partir("abc", "")` separa letra por letra; `redondear(3.14159, 2)` lleva una cantidad
entera de decimales; `rango(10, 0, -1)` cuenta para atrás; las claves de un mapa son siempre textos (`tiene(mapa, [1])` da `falso`);
solo se puede asignar a una variable o a una parte de ella (`x`, `x.campo`, `x[0]`).

## Qué tan rápido es

Mate no es un lenguaje para cuentas pesadas: es un intérprete escrito en Python, pensado para
programas chicos y claros. Hasta la 0.4, además, era bastante más lento de lo necesario. En la
0.5 el intérprete "arma" cada programa una sola vez antes de correrlo (antes, cada vez que
pasaba por un renglón volvía a preguntarse qué clase de renglón era) y quedó así, medido con
`mate\pruebas\velocidad.py` en la misma computadora y en el mismo momento (Python 3.13; de
cada programa, la más rápida de 7 corridas, en segundos):

| Programa del medidor | 0.4 | 0.5 | Cuántas veces más rápido |
|---|---|---|---|
| bucle con cuentas (200.000 vueltas) | 1,687 | 0,310 | 5,43 |
| llamadas a funciones (unas 65.000) | 0,405 | 0,140 | 2,90 |
| listas y mapas | 0,394 | 0,189 | 2,09 |
| textos | 1,152 | 0,879 | 1,31 |
| mensajes entre agentes (16.000) | 0,262 | 0,180 | 1,46 |
| en total | 3,901 | 1,698 | 2,30 |

Lo que mejoró poco, y por qué: en **textos**, casi todo el tiempo se va en armar una lista
larga con `lista = agregar(lista, x)`, que copia la lista entera en cada vuelta (así una
copia nunca cambia el original); eso no se tocó. Y en los **mensajes entre agentes** el tiempo
está en lo que Mate controla en cada mensaje (el contrato, guardar el estado por si el agente
falla), que tampoco se tocó. Nada de lo que hace un programa cambió: mismas salidas, mismos
errores con su renglón, misma traza y mismo freno de pasos.

Para medir en tu computadora (tarda unos segundos y no escribe ningún archivo):

```
python mate\pruebas\velocidad.py
```

Si igual algo queda lento, la salida es escribir esa parte en Python y llamarla con
[`usar python`](#funciones-escritas-en-python-usar-python): ahí corre a la velocidad de Python.

## Qué cambió en la 0.9

La 0.9 es para que los agentes de dos negocios **se hablen en su propio idioma, cifrado**:
los mensajes pueden viajar cifrados, el trato dice también el orden de la conversación, y se
ve en qué anda cada pedido. No agrega una palabra ni una función incluida (`como` ya
existía; `entre`, `pasos` y `final` solo significan algo adentro del contrato), y Mate sigue
sin abrir conexiones de red.

| Qué hay de nuevo | Dónde se explica |
|---|---|
| Los mensajes entre socios viajan **cifrados** si la clave es cifrada. El modo va en la clave y se ve al lado del número de control (`clave CIFRADA` o `clave SIN CIFRAR`). Mate nunca baja a sin cifrar por su cuenta | [La clave dice si va cifrado](#la-clave-dice-si-va-cifrado) |
| Para cifrar hace falta el paquete `cryptography` de Python (`py -m pip install cryptography`). Sin él, todo lo demás de Mate anda igual; con un socio de clave cifrada no se manda ni se entrega hasta instalarlo | [La biblioteca de cifrado](#la-biblioteca-de-cifrado) |
| `socio cifrar` cambia una clave sin cifrar por una cifrada. `socio invitar`, `aceptar` y `renovar` aceptan `--cifrado` y `--sin-cifrar` | [La clave dice si va cifrado](#la-clave-dice-si-va-cifrado) |
| `contrato conversacion` con `entre` y `pasos` en el archivo del trato, y `usar socio Proveedor como proveedor`: el orden de la conversación se controla al cargar y se vigila al mandar y al recibir | [El trato, con pasos](#el-trato-con-pasos) |
| La **huella del trato** (8 cifras): viaja en cada mensaje, y la muestran `verificar` y `buzon`. Si los dos negocios tienen el trato distinto, se nota en el primer mensaje | [La huella del trato](#la-huella-del-trato) |
| `buzon` muestra en qué anda cada conversación: por salir, enviado, espera tu `si`, el socio contestó, terminó o rechazado | [En qué anda cada pedido](#en-qué-anda-cada-pedido-buzon) |
| `socio cerrar comprador.mate Proveedor A-17` cierra de tu lado una conversación que ya no va a seguir (un mensaje perdido, una cotización que nadie confirmó) | [En qué anda cada pedido](#en-qué-anda-cada-pedido-buzon) |
| El ejemplo 14 y `nuevo socio` traen el trato con pasos, y el ensayo va cifrado si está la biblioteca | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |

**Lo de la 0.8 se sigue leyendo**: las claves, las memorias y los mensajes firmados de la
0.8 y la 0.8.1 andan igual que antes, sin cifrar, con un aviso por corrida. Lo único que
cambia a la vista con un programa viejo: la pregunta `¿Lo entrego?` y `buzon` dicen ahora,
al lado del número de control, si es cifrado o no (`(control 482 913, SIN cifrar)`).

Lo que el cifrado **no** hace (no fue revisado por nadie de afuera, no esconde cuántos
mensajes van ni cuándo, no protege tu PC, y si la clave se filtra se lee todo lo anterior)
está en [Lo que el cifrado no hace](#lo-que-el-cifrado-no-hace). El detalle de lo que se
hizo está en `MEJORAS.md`, mejora 130.

## Qué cambió en la 0.8

La 0.8 es para que se hablen los agentes de **negocios distintos, en máquinas distintas**:
tu programa con el de tu proveedor o el de tu cliente. No agrega una palabra ni una función
incluida (`socio` y `acepta` solo significan algo después de `usar`), y Mate sigue sin abrir
conexiones de red: los mensajes viajan como archivos por una carpeta que comparten los dos.

| Qué hay de nuevo | Dónde se explica |
|---|---|
| `usar socio Proveedor acepta Cotizacion`: otro negocio queda como destino de `enviar` y como `remitente`. Solo se le reciben los mensajes de su `acepta` | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| Cada mensaje entre negocios viaja **firmado** con una clave que acuerdan los dos, y numerado: no se puede falsificar, ni devolver, ni entregar dos veces. Lo que no trae la firma de ese socio va a `rechazados` y no se contesta | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| **Nada de otro negocio se entrega sin tu `si`**: Mate muestra el mensaje entero y pregunta `¿Lo entrego? (si / no / despues)`, uno por uno | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| La orden `socio` (`invitar`, `aceptar`, `renovar`, `quitar`): la clave vive en un archivo aparte, nunca en el programa, y se le pasa al otro negocio en un pendrive o dictada. Los dos comparan un **número de control** | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| Los ejemplos `14_comprador.mate`, `14_proveedor.mate` y `14_trato.mate`: pedido, cotización con precio y disponibilidad, y confirmación | [Primeros pasos en Windows](#primeros-pasos-en-windows) |
| `nuevo socio`: arma el ensayo completo en **una sola PC** (dos carpetas que hacen de dos negocios y una tercera que hace de carpeta compartida), con los pasos para copiar | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| `buzon programa.mate` muestra también lo de cada socio: el número de control, si se ve la carpeta, lo que está por salir, lo que espera tu `si` y los números que faltan | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| El buzón entre programas de la misma carpeta entrega **solo lo que viene de un programa conocido**, y un aviso de falla solo vale si nombra un mensaje enviado de verdad | [Dos programas que se hablan](#dos-programas-que-se-hablan-el-buzón) |
| Lo que viene en un sobre (de otro programa o de otro negocio) se muestra y se anota con los caracteres que no se ven o engañan al ojo escritos con su número | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |

El detalle está en `MEJORAS.md`, mejora 128. Lo que todavía no hace (en la 0.8 no cifraba:
eso llegó con la 0.9; no se probó
en una Windows de verdad ni con una nube real) está en
[Límites de los socios](#límites-de-los-socios).

Tres cosas de la 0.8 pueden frenar algo viejo: el buzón ya no entrega un sobre de un
programa desconocido, un aviso de falla tiene que nombrar un mensaje enviado, y `socio` pasó
a ser una orden (ver
[Qué cambió y puede frenar un programa viejo](#qué-cambió-y-puede-frenar-un-programa-viejo)).

### La 0.8.1: "3.500" son tres mil quinientos

La 0.8.1 es una versión chica, de arreglos. **Una cosa cambia lo que hace un programa que ya
tenías**, y hay que saberla:

> **`numero("3.500")` ahora da `3500`, y `numero("35.000")` da `35000`.** Antes daban `3.5` y
> `35`: una lista de precios escrita como se escribe acá quedaba mil veces más barata. En un
> texto, un punto seguido de exactamente tres cifras es el punto de los miles. `"3.5"`,
> `"3.50"`, `"0.500"` y `"1234.567"` siguen siendo decimales, la coma sigue siendo la de los
> decimales (`"3,5"`), y los números escritos en el programa (`3.5`) no cambian. Si un programa
> tuyo recibía por `numero()` cantidades con tres decimales escritas con punto (`"1.250"`
> kilos), ahora las lee como miles: escribilas con coma (`"1,250"`). El detalle y la tabla
> están en [Números y plata](#números-y-plata).

| Qué más cambió | Dónde se explica |
|---|---|
| En una planilla (`leer_tabla`) vale la misma regla que en `numero()`. Lo único distinto de antes: una celda `0.500` ahora es medio (antes, quinientos) | [Números y plata](#números-y-plata) |
| `socio carpeta comprador.mate Proveedor --carpeta=F:\Compartida` cambia **solo** la carpeta compartida, sin cambiar la clave (antes, si el pendrive pasaba de `E:` a `F:` había que renovarla). El aviso `no veo la carpeta compartida` ahora dice qué hacer | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| En la carpeta compartida, los archivos que deja el sistema (`desktop.ini`, `Thumbs.db`, `.DS_Store` y parecidos) se ignoran sin avisar | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| Ejemplo 14 y `nuevo socio`: si el proveedor contesta `no` o su programa falla, el pedido queda **rechazado** (ya no trabado) y el programa dice qué hacer | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| El manual y `nuevo socio` dicen qué archivos se le pasan al otro negocio para que arranque y cuáles **nunca** | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| Un mensaje de un socio con un número de más de 60 cifras se rechaza antes de preguntar `¿Lo entrego?` (antes se mostraba recortado). Y un sobre de socios copiado a mano al buzón común se rechaza diciendo eso | [Dos negocios que se hablan](#dos-negocios-que-se-hablan-los-socios) |
| La guía para instalar Python en Windows usa el administrador de instalación que hoy recomienda Python, y ya no depende del instalador de antes | [Instalarlo](#instalarlo) |

No agrega ninguna palabra ni función incluida. El detalle está en `MEJORAS.md`, mejora 129.

## Qué cambió en la 0.7

La 0.7 es para que los agentes **hablen entre sí**, no solo con una persona. Nada de lo que
entró agrega una palabra ni una función incluida, y un programa que no lo usa corre igual
que en la 0.6:

| Qué hay de nuevo | Dónde se explica |
|---|---|
| El ejemplo `13_equipo_del_negocio.mate`: Ventas, Depósito y Compras se hablan con mensajes con contrato y un `contrato conversacion`; el stock es de Depósito solo y se recuerda | [Un equipo propio](#un-equipo-propio-nuevo-equipo) |
| `nuevo equipo mi_negocio`: crea ese equipo para tu negocio (programa, planilla y casos), sin copiar archivos a mano | [Un equipo propio](#un-equipo-propio-nuevo-equipo) |
| La clase 13 del curso: un equipo de agentes que se hablan | [El curso](#el-curso) |
| En el archivo de casos de `ensayar`: `tiene que viajar: Reponer de Deposito a Compras` y `no tiene que viajar: Reponer`. Si un caso de un equipo falla, el informe muestra la conversación | [Ensayar la conversación de un equipo](#ensayar-la-conversación-de-un-equipo) |
| El equipo **no anota sin un `si`**: Ventas repite el pedido con la cuenta y los bultos ("Son 6 packs enteros. ¿Lo anoto?") y Depósito hace lo mismo con un `ingreso`. En el archivo de casos, el `si` va en un segundo renglón: `después: si` | [Un equipo propio](#un-equipo-propio-nuevo-equipo) y [Ensayar un mostrador](#ensayar-un-mostrador-ensayar) |
| Un programa con `estado recordado` se corre de a **una ventana por vez** (la segunda avisa y no arranca), y en el equipo el `si` de un cliente confirma solo su pedido | [Memoria](#memoria-estado-recordado) y [Un equipo propio](#un-equipo-propio-nuevo-equipo) |
| `usar buzon "deposito.mate"`: un agente le manda un mensaje a un agente de **otro programa** de la misma carpeta. El mensaje queda en un buzón (un archivo) y se entrega, validado con el contrato, cuando ese otro programa corre. La orden `buzon deposito.mate` muestra qué hay esperando | [Dos programas que se hablan](#dos-programas-que-se-hablan-el-buzón) |

El detalle está en `MEJORAS.md`, mejoras 124, 125 y 126.

Una sola cosa de la 0.7 puede frenar algo viejo: `buzon` pasó a ser una orden (ver
[Qué cambió y puede frenar un programa viejo](#qué-cambió-y-puede-frenar-un-programa-viejo)).
Lo que todavía no hace está en [Límites de la versión 0.9](#límites-de-la-versión-09).

### La 0.7.1: los datos del negocio no se inventan

Sale de probar el equipo de `nuevo equipo` con un modelo de verdad (uno chico, local). A
"hola, ¿qué horarios tienen?" contestó "atendemos de lunes a viernes de 8 a 18 hs": un
horario que no estaba en ningún lado. Tampoco agrega una palabra ni una función incluida, y
el intérprete casi no cambió (un error dice mejor qué mirar cuando falta una coma adentro de
unas llaves): lo nuevo está en los ejemplos 12 y 13 y en lo que crean `nuevo mostrador` y
`nuevo equipo`.

| Qué hay de nuevo | Dónde se explica |
|---|---|
| `datos_del_negocio`, arriba del programa: el horario, la dirección, el teléfono, las formas de pago, las entregas y las promociones, escritos entre comillas con el Bloc de notas. Vienen vacíos | [Los datos del negocio](#los-datos-del-negocio-lo-que-no-está-cargado-no-se-inventa) |
| Las preguntas por esos datos las contesta **el programa, sin consultar a la IA**: el dato cargado, tal cual; o, si está vacío, `Sobre el horario: eso te lo confirma una persona.` | [Los datos del negocio](#los-datos-del-negocio-lo-que-no-está-cargado-no-se-inventa) |
| A la IA se le dan esos datos y la orden de no inventar lo que falte; y a su respuesta el programa le mira que no nombre un día, una hora, un plazo, una dirección, un teléfono, una forma de pago o una promoción que no esté cargada en el dato de su tema. Si lo hace, no le llega al cliente. Esa revisión ataja lo más común, no todo: conviene cargar los datos y ensayar con el modelo de verdad | [Los datos del negocio](#los-datos-del-negocio-lo-que-no-está-cargado-no-se-inventa) |
| De un producto que no está en la lista, solo `Eso no lo trabajamos.` (un modelo ofrecía "pedirlo"); y si preguntan por uno que está en cero, el programa avisa que ahora no hay stock. Un producto y un dato en la misma pregunta ("¿cuánto sale la yerba? ¿aceptan tarjeta?") reciben el renglón de la lista y el dato | [Los datos del negocio](#los-datos-del-negocio-lo-que-no-está-cargado-no-se-inventa) |
| Los casos de muestra de `ensayar` suman las preguntas por el horario, la dirección, el pago y el teléfono, y la del producto en cero | [Ensayar un mostrador](#ensayar-un-mostrador-ensayar) |

Un mostrador o un equipo creado con la 0.7 es una copia fija y sigue como estaba: para tener
esto hay que crearlo de nuevo (`nuevo equipo otro_nombre`) y pasarle la planilla. Lo que
cambia a la vista en uno nuevo: al arrancar muestra un renglón con los datos cargados, y a
"¿qué horarios tienen?" ya no contesta la IA. El detalle está en `MEJORAS.md`, mejora 127.

## Qué cambió en la 0.6

Lo nuevo de esta versión salió de usar el mostrador en un negocio de verdad. No se agregó
ninguna palabra ni ninguna función incluida: un programa que no usa nada de esto corre igual
que en la 0.5 y no crea ningún archivo.

| Qué hay de nuevo | Dónde se explica |
|---|---|
| El ejemplo `12_mostrador_con_reglas.mate`: la cuenta, el stock y la regla del envío los resuelve el programa, sin consultar a la IA | [Qué va en una lección, qué en un freno y qué en el programa](#qué-va-en-una-lección-qué-en-un-freno-y-qué-en-el-programa) |
| `nuevo mostrador mi_negocio`: crea un mostrador propio (programa, planilla y casos), sin copiar archivos a mano | [Un mostrador propio](#un-mostrador-propio-nuevo-mostrador) |
| `ensayar mi_negocio.mate mi_negocio_casos.txt`: le hace al mostrador las preguntas anotadas y dice cuáles contestó bien | [Ensayar un mostrador](#ensayar-un-mostrador-ensayar) |
| Si Python se llama con `py`, los comandos que Mate sugiere en pantalla dicen `py mate\mate.py ...` | [La línea de comandos](#la-línea-de-comandos) |
| `leer_tabla` avisa si el renglón de los títulos está repetido más abajo en la planilla, y dice qué renglón borrar | [Una lista de precios de Excel](#una-lista-de-precios-de-excel-leer_tabla) |
| El mostrador revisa la planilla al arrancar: si un precio o un stock está vacío o tiene letras, dice de qué producto es y no atiende | [Un mostrador propio](#un-mostrador-propio-nuevo-mostrador) |

Lo que puede frenar un programa viejo está en las primeras filas de la tabla de
[Qué cambió y puede frenar un programa viejo](#qué-cambió-y-puede-frenar-un-programa-viejo).
El detalle de cada cambio está en `MEJORAS.md`, mejoras 121 a 123.

## Qué cambió en la 0.5

Todo lo nuevo de la 0.5, en un solo lugar. Un programa que no usa nada de esto corre
igual que en la 0.4 y no crea ningún archivo.

| Qué hay de nuevo | Dónde se explica |
|---|---|
| El intérprete corre entre 2 y 5 veces más rápido en bucles y llamadas | [Qué tan rápido es](#qué-tan-rápido-es) |
| `usar python "ayudas.py"`: sumar lo que Mate no trae con funciones escritas en Python | [Funciones escritas en Python](#funciones-escritas-en-python-usar-python) |
| `leer_tabla("precios.csv")`: leer tu lista de precios guardada desde Excel | [Una lista de precios de Excel](#una-lista-de-precios-de-excel-leer_tabla) |
| `agregar_a_archivo(...)`: anotar un renglón más en un archivo | [Anotar en un archivo](#anotar-en-un-archivo-agregar_a_archivo) |
| Charlar por teclado: `leer` se prueba con `simular_teclado` y se corta bien con Ctrl+C | [Charlar por teclado](#charlar-por-teclado) |
| `frenos { ... }`: Mate revisa cada respuesta de la IA (precios, palabras prohibidas, largo) | [Frenos](#frenos) |
| Tope de gasto por día (`consultas_por_dia`, `tokens_por_dia`) y la cuenta en `bitacora` | [Tope de gasto](#tope-de-gasto) |
| Lecciones propuestas: las órdenes `propuestas` y `proponer` | [Lecciones propuestas](#lecciones-propuestas) |
| El curso: 12 clases en `mate\curso` y la orden `curso` | [El curso](#el-curso) |
| `instalar.bat`: la orden `mate` desde cualquier carpeta, sin permisos de administrador | [Instalarlo](#instalarlo) |
| `docs\index.html`: una página para compartir, que se ve bien en el celular | [Por dónde empezar](#por-dónde-empezar) |
| `mate.bat` ya no se confunde con el "python" de mentira de Windows (el atajo a la tienda): prueba que Python ande antes de usarlo | [Primeros pasos en Windows](#primeros-pasos-en-windows) |

Con más detalle:

Los programas corren **entre 2 y 5 veces más rápido** en los bucles y las
llamadas a funciones (ver [Qué tan rápido es](#qué-tan-rápido-es)), y un programa puede sumar
lo que Mate no trae con funciones escritas en Python (ver
[Funciones escritas en Python](#funciones-escritas-en-python-usar-python)).
Además, un programa ya puede **trabajar con tus datos y charlar con vos**: lee tu lista de
precios guardada desde Excel (`leer_tabla`), anota renglones en un archivo
(`agregar_a_archivo`) y conversa por teclado (`leer`, que ya estaba, ahora se puede probar con
`simular_teclado` y se corta bien con Ctrl+C). El ejemplo completo es
`ejemplos\10_mostrador_mayorista.mate` (ver
[Una lista de precios de Excel](#una-lista-de-precios-de-excel-leer_tabla) y
[Charlar por teclado](#charlar-por-teclado)).
También hay **frenos para la IA, tope de gasto por día y lecciones propuestas**
que vos aprobás o descartás. El ejemplo es `ejemplos\11_mostrador_con_frenos.mate` (ver
[Frenos](#frenos)).

Después de la revisión de la 0.5 se corrigió, sobre todo, lo que tiene que ver con la plata
y con no perder datos: el tope por día cuenta toda consulta que se cobra y avisa en pantalla
cuando se llega; guardar la memoria ya no pisa lo que se anotó desde otra ventana; `probar`
no toca los archivos de datos; unos frenos mal escritos cortan el programa en vez de pasar
de largo; el freno de precios ve más formas de escribir un importe; y `guia
--guardar=guia.txt` deja la guía en un archivo que el Bloc de notas lee bien. El detalle
está en `MEJORAS.md`, mejora 120.

Y para que otra persona pueda instalarlo y aprenderlo sola: el **curso** de doce clases
(`python mate\mate.py curso`), el instalador `instalar.bat` y la página `docs\index.html`.
`curso` es una orden nueva: si tenías un programa llamado `curso.mate`, se corre con
`correr curso.mate`. El instalador avisa con la variable `MATE_ORDEN` que la orden es `mate`,
y entonces los comandos que Mate sugiere en pantalla se escriben `mate ...` en vez de
`python mate\mate.py ...`; sin instalar, todo se ve como antes.

## Qué cambió y puede frenar un programa viejo

Varias mejoras vuelven error cosas que antes corrían. Esta tabla junta todo lo que cambió
desde la versión 0.2 hasta la 0.9 (`python mate\mate.py --version` dice cuál tenés). Si un
archivo viejo deja de andar, casi seguro es por una de estas:

| Qué pasa ahora | Cómo se arregla |
|---|---|
| El buzón entre programas entrega solo lo que viene de un programa **conocido** (0.8): uno que este programa nombra con `usar buzon`, o uno de la misma carpeta que lo nombra a él. Un sobre puesto a mano, o por otra herramienta, a nombre de un programa que no está en la carpeta (o que no tiene esa relación) va a `rechazados` con `no conozco a '...'`, y no se le contesta. Los programas que se hablaban con `usar buzon` siguen andando igual | Que el programa que manda tenga `usar buzon "el_que_recibe.mate"` (o el que recibe, el `usar buzon` del que manda) |
| Un aviso de falla del buzón solo se toma si nombra un mensaje que este programa envió de verdad (0.8): los recuerda desde la 0.8. El aviso de un mensaje enviado con la 0.7, antes de actualizar, va a `rechazados` | Nada: pasa una sola vez, con lo que estaba en viaje al actualizar. El motivo queda al lado, en el `.motivo.txt` |
| `socio` es una orden (0.8): `python mate\mate.py socio invitar comprador.mate Proveedor` carga la clave de un socio. `socio` sola sigue corriendo un `socio.mate` que esté en la carpeta, pero `nuevo socio` ya no puede ser el nombre de un mostrador o un equipo. Dentro de un programa `socio` y `acepta` siguen sirviendo como nombres: solo significan otra cosa después de `usar` | Escribir la orden entera: `correr socio.mate` |
| `leer_archivo`, `leer_tabla`, `escribir_archivo`, `agregar_a_archivo`, `usar`, `correr`, `--traza=` y `--guardar=` se niegan sobre un archivo llamado `*.socios.json` o `invitacion-mate*.txt` (0.8): ahí vive la clave de un socio | Elegir otro nombre para ese archivo |
| `corregir`, `proponer`, `lecciones --borrar` y aprobar o descartar una propuesta no se pueden usar mientras el programa está abierto en otra ventana, si tiene `estado recordado` (0.7): esperan unos segundos, avisan `está abierto en otra ventana` y terminan con código 2 sin tocar nada. Antes escribían igual, y podían pisar una venta que la caja guardaba justo en ese momento | Terminar la charla de la otra ventana (`chau`) y repetir la orden |
| Un programa con `estado recordado` no se puede `correr` en dos ventanas a la vez (0.7): la segunda avisa `ya hay otra ventana abierta con ...` y termina con código 2. Antes corrían las dos y la que cerraba última pisaba lo que guardó la otra | Terminar la charla de la otra ventana y correrlo de nuevo |
| En el equipo (ejemplo 13 y `nuevo equipo`), `ConsultaDeCliente` lleva un campo más, `cliente`, y `DejarDeEsperar` también (0.7): el pedido que espera el `si` es de ese cliente. Un equipo creado antes es una copia fija y sigue como estaba | Crear el equipo de nuevo; si armabas `ConsultaDeCliente` a mano, agregarle `cliente: "..."` |
| `buzon` es una orden (0.7): `python mate\mate.py buzon deposito.mate` muestra el buzón de ese programa, y `buzon` sola ya no corre un archivo llamado `buzon.mate` (pide el programa). Dentro de un programa `buzon` sigue sirviendo como nombre: solo significa otra cosa después de `usar` | Escribir la orden entera: `correr buzon.mate` |
| `leer_tabla` da un error si el renglón de los títulos está repetido más abajo en la planilla (0.6); antes ese renglón llegaba como un producto más, de nombre "producto" | Borrar de la planilla el renglón que dice el error |
| `ensayar` es una orden (0.6): `python mate\mate.py ensayar mi_negocio.mate mi_negocio_casos.txt` ensaya un programa contra una lista de casos. Un programa llamado `ensayar.mate` se sigue corriendo con `ensayar` sola, como antes | Nada |
| `nuevo mostrador` crea un archivo más, `<nombre>_casos.txt` (0.6), y no crea nada si ya hay uno con ese nombre | Nada, o elegir otro nombre |
| `nuevo` es una orden (0.6): `python mate\mate.py nuevo mostrador mi_negocio` crea un mostrador. Un programa llamado `nuevo.mate` se sigue corriendo con `nuevo` sola, como antes | Nada |
| Con Ctrl+C mientras el programa espera en un `leer`, el aviso dice `Listo: cortaste con Ctrl+C...` (antes decía en qué línea se había cortado). El código de salida sigue siendo 130 y el aviso sigue saliendo aparte de lo que muestra el programa | Nada: es la manera de cortar una charla. Lo que recuerdan los agentes se guarda igual |
| `propuestas`, `proponer` y `curso` son órdenes (0.5): `python mate\mate.py propuestas` ya no corre un archivo llamado `propuestas.mate`, y lo mismo las otras dos. Si en la carpeta hay un archivo con ese nombre, Mate te avisa cómo correrlo | Escribir la orden entera: `correr propuestas.mate`, `correr curso.mate` |
| Con `probar`, `escribir_archivo` ya no escribe el archivo de verdad: lo guardado se ve con `leer_archivo` dentro de esa prueba y se descarta (así una prueba no pisa los datos reales) | Si necesitabas el archivo en el disco, generalo con `correr` |
| `escribir_archivo` y `--traza=archivo` tampoco escriben en archivos `.pyw`, ni `escribir_archivo` en la memoria y la bitácora del propio programa | Elegir otro nombre de archivo |
| `leer` le saca a lo tecleado la marca invisible del principio (U+FEFF) que mandan algunos programas al pasarle un archivo por teclado | Nada: antes esa marca quedaba pegada a la primera palabra |
| Cambió la redacción de más errores (0.5): `pesos()` con un texto, `texto * numero`, comparar un texto vacío con un número, `lista no tiene campos`, un campo de un mapa escrito con otra mayúscula, el `$` suelto, `usar python` sin el archivo, un renglón mal puesto dentro de un agente (ahora nombra también `frenos`), y `leer` sin respuesta en una prueba (ahora nombra `simular_teclado`) | No comparar el texto entero del error |
| Un parámetro, un estado o una variable no puede llamarse como una función incluida (`texto`, `tipo`, `numero`, `largo`, `valores`, `pesos`...), tampoco dentro de una función | Elegir otro nombre: `funcion saludar(nombre)`. Ojo: cada función incluida nueva ocupa un nombre |
| `responder` dentro de una función de afuera de un agente es un error antes de correr | Pasar la función adentro del agente, o que devuelva el valor y el `responder` quede en el `al recibir` |
| `preguntar` a un agente que para ese mensaje nunca responde es un error antes de correr | Usar `enviar`: ahora se entrega solo antes del siguiente `preguntar` |
| Dentro de una prueba, `intentar` no ataja un `asegurar` de la prueba | Para comprobar que algo falla, usar `fallar` en el código y `asegurar` afuera del `intentar` |
| "Demasiada recursión" y el freno de pasos no se atajan con `intentar` | Achicar la recursión, o `--sin-limite` para el freno de pasos |
| Un agente no puede cambiar ninguna variable que no sea suya, ni llamando a una función que la tenga guardada | Que la función devuelva el valor y el agente lo guarde en su `estado` |
| **`numero("3.500")` da `3500` y `numero("35.000")` da `35000` (0.8.1)**; antes daban `3.5` y `35`. En un texto, un punto con exactamente tres cifras atrás es de miles. Siguen siendo decimales `"3.5"`, `"3.50"`, `"0.500"`, `"3.5000"` y `"1234.567"`. En una planilla, `0.500` ahora es medio (antes, quinientos). Los números escritos en el programa no cambian | Si pasabas por `numero()` cantidades con tres decimales escritas con punto (`"1.250"` kilos), escribilas con coma: `"1,250"`. Y no guardes decimales con `texto()` para leerlos después con `numero()`: usá `pesos(x, 3)` o `a_json` |
| `numero(".5")`, `numero("5.")` y `numero("1_000")` son error; `numero("1.234.567")` y `numero("1,5")` ahora sí son números | Escribir `"0.5"`; si usabas `intentar` para detectar texto inválido, revisalo |
| `redondear(x, -2)` es un error, y el medio redondea hacia arriba | Para centenas: `redondear(x / 100) * 100` |
| Los decimales se muestran con 12 cifras como mucho, y `fallar 0.1 + 0.2` dice `0.3` | Ver "Números y plata" |
| Cambió la redacción de varios errores (`largo() lleva 1 valor y recibió 2`, sugerencias `¿Quisiste decir...?`, `las claves de un mapa son textos, no numero`) | No comparar el texto entero del error con `==`; buscar una palabra con `tiene(e, "clave")` |
| `if`, `else`, `true`, `función`... usados como si fueran de Mate son un error antes de correr | Escribir la palabra de Mate que dice el error |
| Un renglón que solo calcula (`i + 1`, `largo(x)`, `agregar(lista, 4)` sin guardar) es un error: "calcula un valor y no hace nada con él" | Guardar el resultado (`lista = agregar(lista, 4)`), mostrarlo o borrar el renglón |
| Un renglón no puede empezar con `+`, `*`, `/`, `==`, `y`, `o`; y un `-` al principio de un renglón empieza una sentencia nueva | Dejar el operador al final del renglón de arriba, o encerrar la cuenta entre paréntesis |
| `responder`, `fallar`, `enviar` y `asegurar` con lo suyo en el renglón de abajo son un error | Escribirlo en el mismo renglón |
| `sea x = ...` dentro de un `si`, `para`, `mientras` o `intentar` cuando `x` "ya existe afuera" (o es un `estado` del agente) es un error | Sacar el `sea` si querías cambiar la de afuera (tiene que ser `var`), o elegir otro nombre |
| "No se puede comparar un texto con un número" con `==` o `!=` | Convertir uno de los dos: `numero(t) == 18` |
| `[1] == [verdadero]` y `{ a: 1 } == { a: verdadero }` ahora dan `falso` | Nada: antes daban `verdadero` por error |
| `romper`, `continuar` son palabras de Mate y `leer` es una función incluida: no sirven como nombre de variable | Elegir otro nombre |
| El error de una llave sin cerrar cambió de redacción ("la llave que se abrió en la línea...") | No comparar el texto entero del error |
| `recortar`, `reemplazar`, `empieza_con`, `termina_con`, `minimo`, `maximo`, `promedio`, `absoluto`, `ultimo`, `porcion` y `obtener` son funciones incluidas: no sirven como nombre de variable | Elegir otro nombre: `sea precio_minimo = ...`, `sea el_ultimo = ...` |
| Dentro de un texto, una barra `\` seguida de algo que no es `n`, `t`, `\`, comilla o llave es un error; también `"C:\temp"` con una sola barra | Escribir `/` o doble barra: `"C:/temp"` o `"C:\\temp"` |
| `1.500`, `12.000` (tres decimales terminados en cero) y `3,5` suelto son un error | `1500` o `1_500` si eran miles; `1.5` y `3.5` si eran decimales |
| `ordenar` ya no pone las mayúsculas primero ni la `ñ` y las tildes al final | Nada: ahora ordena como el diccionario |
| `yo` y `remitente` fuera de un agente (también en una función de afuera), una clave repetida en un mapa, un parámetro o estado repetido y `nada` en un campo obligatorio son un error antes de correr | Pasarle el agente a la función como valor; borrar el repetido; declarar el campo opcional con `?` |
| `simular` es una palabra de Mate y `detalle_de` es una función incluida: no sirven como nombre de variable | Elegir otro nombre |
| Dos copias de un agente no pueden tener el mismo nombre (`crear Vendedor llamado "Norte"` dos veces, o en una prueba cuando el programa ya creó esa copia) | Darles nombres distintos, o crear sin `llamado` |
| Dos pruebas con el mismo nombre son un error antes de correr | Cambiarle el nombre a una |
| `probar` muestra lo que cada prueba escribe debajo de su nombre (con `|` adelante), y si no hay pruebas ya no dice `0 de 0 pruebas pasaron` | Nada |
| El error de un ciclo de preguntas ahora trae la cadena (`A → B → A`), y el de responderle mal a un `enviar` trae el renglón del `responder` | No comparar el texto entero del error |
| Cambió la redacción de más errores: `la posición 3 está fuera de rango...` (antes "índice"), `el valor nada` en vez de `nada`, la lista `(tiene: ...)` en el error de clave, y `Por ejemplo: ...` al final del error de cantidad de valores | No comparar el texto entero del error; el de clave sigue trayendo la palabra "clave" |
| Un nombre de variable, función o parámetro no puede empezar con mayúscula (`sea Total = 0`, `funcion Doble(n)`) | Pasarlo a minúscula: `sea total = 0` |
| Una condición escrita a mano que nunca es verdadero o falso (`si 1 { }`, `verdadero y 1`, `si x + 1 { }`) es un error antes de correr, aunque esté en una parte que no se ejecuta | Escribir la comparación: `si x + 1 > 0 { }` |
| `mensaje Pedido` con la `{` en el renglón de abajo ahora declara el mensaje con esos campos (antes quedaba vacío); lo mismo `crear Vendedor` | Nada: es lo que se quería escribir |
| `a_mapa` es una función incluida: no sirve como nombre de variable | Elegir otro nombre |
| Un renglón que solo calcula (`i + 1`) se avisa antes de correr, aunque esté en una parte que no se ejecuta; y ese error (también el de `numero(x)` suelto) ya no se ataja con `intentar` ni cuenta en `asegurar falla` | Guardar el resultado: `intentar { sea n = numero(dato) ... } si falla e { ... }` |
| `asegurar falla { ... }` ya no se cumple por un nombre que no existe ahí adentro | Corregir el nombre |
| `preguntar` a un agente cuyo `al recibir` solo tiene un `fallar` adentro de un `si` (y ningún `responder`) es un error antes de correr | Agregar el `responder`, o usar `enviar` |
| `sea iva = 21%` y `} si no {` son un error que explica cómo se escribe | `21 / 100` o `0.21`; `sino` todo junto |
| Comparar con `<`, `<=`, `>` o `>=` dos textos con forma de fecha (`"21/11/2026"`) es un error | Antes daba un resultado equivocado sin avisar; separar con `partir(fecha, "/")` y comparar los números |
| `crear ... llamado` con algo que no es un texto (un número, `nada`, `llamado Sur` sin comillas) es un error | Pasarlo a texto: `llamado "Sucursal {n}"` |
| Dentro de un `si`, `para`, `mientras` o `intentar` de una función, una prueba o un `al recibir`, `sea x = ...` es un error si `x` es una variable `var` del programa | Sacar el `sea` si querías cambiarla, o elegir otro nombre |
| `unir`, `texto`, `a_json`, `agregar` y `"{...}"` tampoco pueden armar un texto o una lista de más de 10.000.000 de elementos | Trabajar con menos datos por vez |
| Volver a declarar un nombre que vino con `usar` dice de qué archivo viene (cambió la redacción); el final de un archivo a medio escribir se señala en el último renglón escrito | Elegir otro nombre; no comparar el texto entero del error |
| El error de "demasiada recursión" es más largo y nombra la función; y hay lugar para 3.000 llamadas en vez de 120 | No comparar el texto entero del error |
| Cambió la redacción de los errores de `tiene()` y `quitar()` con un valor que no corresponde, y `quitar(mapa, 1)` es un error (las claves son textos) | No comparar el texto entero del error |
| Un agente con `al fallar` se hace cargo de las fallas de lo que envió: ya no aparecen como error del programa | Nada si no usás `al fallar` |
| `hoy`, `ahora`, `leer_archivo` y `escribir_archivo` son funciones incluidas: no sirven como nombre de variable (`sea hoy = ...`) | Elegir otro nombre: `sea fecha = hoy()` |
| `ayuda` seguida de una palabra (`ayuda si`) ya no muestra la ayuda general sino la de esa palabra; y `consola` es una orden | Nada: `ayuda` sola sigue igual |
| Un nombre que no existe (`totl`), o una llamada con valores de más o de menos (`largo(x, 2)`), es un error antes de correr aunque esté en una parte que no se ejecuta (un `si`, una función, un agente o una prueba que no se usan): el programa ya no arranca. Si faltan varios nombres, se avisan todos juntos | Corregir el nombre o la llamada. Adentro de `intentar` y de `asegurar falla` sigue como antes |
| `consultar_ia` y `simular_ia` son funciones incluidas: no sirven como nombre de variable, de función ni de parámetro | Elegir otro nombre |
| `--traza` cambió de formato: cada mensaje lleva su número, lo que un agente pregunta mientras atiende va con sangría, y hay renglones nuevos (`falló`, `sin respuesta`, `la respuesta ... se descartó`). El archivo de `--traza=archivo` trae lo mismo | Nada, salvo que compares la traza letra por letra con una guardada |
| `--traza` agrega al final de los renglones sin sangría de qué conversación es cada mensaje y a cuál contesta: `(conversación 2, en respuesta al 4)`. El archivo de `--traza=archivo` trae lo mismo | Nada: es más información. Si algo leía la traza renglón por renglón, tiene que contar con ese agregado |
| `mensajes_enviados` es una función incluida (solo para las pruebas): no sirve como nombre de variable, de parámetro ni de estado | Elegir otro nombre: `sea enviados = ...` |
| Tres comillas seguidas (`"""`) abren un texto de varios renglones (antes eran un error) | Nada: un programa que corría no las tenía |
| En un `mensaje`, después del tipo de un campo y en el mismo renglón, `desde`, `hasta`, `en` y `=` son reglas de ese campo (antes eran un error) | Nada: un programa que corría no los tenía ahí |
| Con `probar --traza` (y `--traza=archivo`), la traza de cada prueba numera los mensajes y las conversaciones desde 1, igual que `mensajes_enviados()` (antes seguía la cuenta de todo el archivo); en el archivo cada prueba lleva un renglón de título | Nada, salvo que compares la traza letra por letra con una guardada. Con `correr` no cambió |
| Un texto de tres comillas que termina con una comilla pegada al cierre (`"hola""""`) ya no es un error: la comilla queda en el texto | Nada: antes no corría |
| El error de un valor con decimales que queda afuera de una regla por el resto de una cuenta (`0.1 + 0.2`) muestra el valor real y sugiere `redondear()` | No comparar el texto entero del error |
| Adentro de `intentar { }` y de `asegurar falla { }`, un valor escrito a mano que no cumple la regla de su campo ya no frena el programa antes de correr: falla al llegar a ese renglón, y ahí se ataja | Nada: antes ese programa no arrancaba |
| `consola --ia-simulada` ahora sí simula (antes la opción se ignoraba y la consulta salía a la IA de verdad) | Nada |
| `probar` escribe los errores de cada prueba como `correr`: `archivo:5: error: ...` (antes `línea 5: ...` y `Agente al recibir X (línea 5): ...`) | Nada |
| `aprender`, `lecciones` y `consultas_ia` son funciones incluidas (0.4). Un programa que ya usaba esos nombres para algo suyo (`sea lecciones = [...]`, `funcion aprender(...)`) **sigue andando igual**: son las únicas tres funciones incluidas cuyo nombre se puede usar, y en ese programa el nombre es tuyo (ahí no vas a poder llamar a la función de Mate) | Nada. En un programa nuevo conviene otro nombre: `sea mis_lecciones = lecciones()` |
| `estado recordado atendidos = 0` declara un estado que se guarda entre corridas (antes era un error). `recordado` sigue sirviendo de nombre: `estado recordado = 5` es un estado que se llama así | Nada: un programa que corría no lo tenía |
| `bitacora`, `corregir`, `lecciones` e `informe` son órdenes: `python mate\mate.py informe` ya no busca un archivo llamado `informe.mate` para correrlo (muestra el informe de errores de uso), y lo mismo las otras tres. Si en la carpeta hay un archivo con ese nombre, Mate te avisa cómo correrlo | Escribir la orden entera: `correr informe.mate`, `correr lecciones.mate` |
| Si un agente tiene lecciones, `--traza` muestra un renglón por cada una debajo de su consulta a la IA (`con la lección 1: ...`) | Nada: sin lecciones la traza es la de antes |

Un programa que no usa `estado recordado` ni lecciones corre exactamente igual que en la 0.3 y
no crea ningún archivo al lado.

## El tope: Mate tiene que seguir siendo chico

Mate sirve porque entra en la cabeza. Para que siga así hay un presupuesto escrito, y las
pruebas del intérprete no dejan pasarse:

- **Palabras propias: 40 como mucho.** Hoy son 36 (`sea`, `si`, `agente`...).
- **Funciones incluidas: 48 como mucho.** Hoy son 48. Empezó con 20 y el plan era sumar unas
  12; con las de archivos y fechas y la de las pruebas (`mensajes_enviados`) el cupo de 40
  quedó completo. Para conectar los agentes con una IA el tope se subió a 42, justo lo que
  hacía falta (`consultar_ia` y `simular_ia`). Para que un agente aprenda (0.4) el tope se subió a 45,
  otra vez lo justo: `aprender`, `lecciones` y `consultas_ia`. La memoria no gastó ninguna
  palabra (`recordado` solo significa algo después de `estado`) y lo demás son órdenes de la
  línea de comandos, no del lenguaje. Para agregar otra hay que sacar una, o discutir el tope.
  En la 0.5, `python` no gastó ninguna palabra: solo significa algo después de `usar`
  (sigue sirviendo como nombre de variable), y lo que falte se suma desde afuera, con
  `usar python`, sin agrandar Mate. Lo que sí hizo falta fue trabajar con datos de verdad y
  charlar por teclado: para eso el tope se subió de 45 a 48, otra vez lo justo (`leer_tabla`,
  `agregar_a_archivo` y `simular_teclado`). Si hay que achicar, la candidata es
  `simular_teclado`, que solo sirve en las pruebas. Los frenos para la IA, el tope de gasto
  y las lecciones propuestas **no gastaron nada**: `frenos` no es una palabra propia (solo
  significa algo dentro de un agente y seguida de una llave, así que sigue sirviendo como
  nombre), sus reglas tampoco, y lo demás son órdenes de la línea de comandos (`propuestas`
  y `proponer`) y dos datos más en lo que ya devolvía `consultas_ia()`. El buzón entre
  programas de la 0.7 **tampoco gastó nada**: `buzon` solo significa algo después de `usar`
  (como `python`), y mirar un buzón es una orden de la línea de comandos. Los socios de la
  0.8 **tampoco**: `socio` y `acepta` solo significan algo después de `usar`, y la clave se
  maneja con una orden de la línea de comandos (`socio`).
- **Cada agregado trae lo suyo**: su renglón en este README (en la tabla de funciones o en la
  referencia), su explicación en `ayuda <palabra>` y al menos una prueba que lo use.
- **Una sola forma de escribir cada cosa.** Nada de sinónimos (`función` con tilde, comillas
  simples, `*=`): Mate explica cómo va, pero no acepta dos maneras.
- **Un solo archivo, sin instalar nada**, y todo en castellano: palabras y errores.

Los números están en `mate.py` (`TOPE_DE_PALABRAS` y `TOPE_DE_FUNCIONES`), bien arriba.

**Además, en la 0.4, tres errores dicen mejor qué pasó** (antes también frenaban, con un
mensaje menos claro):

| Qué pasa ahora | Cómo se arregla |
|---|---|
| El comando pegado dos veces en un renglón (`correr mio.matepython mate\mate.py correr mio.mate`) dice "parece que el comando se pegó dos veces" y muestra el comando bien escrito | Escribir el comando una sola vez |
| En la consola, un renglón que es el mismo texto pegado dos veces (`sea x = 1sea x = 1`, `mostrar(1)mostrar(1)`) ya no corre: avisa y muestra el renglón una sola vez | Escribirlo una vez; si de verdad querías dos cosas iguales, van en dos renglones |
| Un texto de tres comillas sin cerrar, cuando en el archivo hay una cantidad impar de `"""`, dice cuántas hay, en qué renglones, y que sobra o falta una | Revisar esos renglones: cada texto abre y cierra con `"""` |
| Un archivo `.mate` cuyo primer renglón es un comando de PowerShell o la pantalla (`PS C:\...>`) dice que se pegó adentro del archivo | Borrar ese renglón en el Bloc de notas |
| `--borrar` sola (sin `=número`) ahora existe, y va con `informe` | Para una lección sigue siendo `lecciones archivo.mate Mostrador --borrar=2` |
| Un argumento vacío al final (`correr hola.mate ""`) ya no dice que el comando se pegó dos veces: vuelve el mensaje de siempre | Sacar las comillas vacías |

**En la 0.5 casi no cambió lo que hace un programa que ya tenías**: el intérprete es más
rápido, pero da las mismas salidas. Las pocas diferencias están en las primeras filas de la
tabla de [Qué cambió y puede frenar un programa viejo](#qué-cambió-y-puede-frenar-un-programa-viejo):
el aviso de Ctrl+C en un `leer`, `escribir_archivo` con `probar` (ya no toca el disco), las
órdenes nuevas y la redacción de algunos errores. Lo único que se mueve es un tope de seguridad, y
para más lugar: con un Python anterior al 3.12, una función puede llamarse a sí misma unas 180
veces seguidas en vez de unas 120. `usar python "archivo.py"` antes era un error de escritura,
así que ningún programa viejo lo usaba. Lo mismo con los `frenos`: `frenos { ... }` dentro
de un agente antes era un error de escritura. Un agente sin frenos consulta a la IA igual que
antes, y un programa sin frenos no crea ningún archivo nuevo. `propuestas` y `proponer` son
órdenes nuevas: si tenías un programa llamado `propuestas.mate`, se corre con
`correr propuestas.mate`.

## Límites de la versión 0.9

- Los agentes corren todos dentro del mismo programa, de a uno y en orden (por eso el resultado
  es siempre el mismo). Un agente puede consultarle a una IA de verdad con `consultar_ia`,
  pero cada consulta es suelta (la IA no recuerda la anterior: lo que tenga que saber va en
  la pregunta) y los programas no se conectan entre máquinas por red: se pasan archivos por
  una carpeta compartida (los [socios](#dos-negocios-que-se-hablan-los-socios)). Con el buzón dos
  programas de la misma carpeta se mandan mensajes, pero ninguno se queda escuchando: cada
  uno recibe cuando lo corren y manda cuando termina (ver los límites en
  [Dos programas que se hablan](#dos-programas-que-se-hablan-el-buzón)).
- El buzón es para programas de la **misma carpeta** de una misma computadora, sin red. Un
  programa entrega solo lo que viene de un programa que conoce (0.8), pero el buzón local no
  va firmado: la carpeta tiene que ser de confianza. No se probó en una Windows de verdad.
- Los socios (0.8) conectan dos negocios por una **carpeta compartida**, sin red propia y
  sin servidor: Mate solo lee y escribe archivos, cada lado manda cuando termina y recibe
  cuando lo corren. Con una clave sin cifrar los mensajes van firmados pero **no cifrados**:
  quien ve la carpeta compartida los lee. Con una clave cifrada (0.9) no los lee, pero hace
  falta instalar un paquete de Python (`cryptography`) en las dos PC, el cifrado **no fue
  revisado por nadie de afuera**, y quien ve la carpeta sigue viendo cuántos mensajes van,
  de qué lado y cuándo (ver
  [Lo que el cifrado no hace](#lo-que-el-cifrado-no-hace)). El orden de la conversación
  (0.9) lo vigila cada negocio con su copia del trato: no hay un tercero que lo arbitre, y
  un mensaje perdido no se reenvía. Hay un tope de 250 conversaciones abiertas empezadas
  por cada lado con cada socio; las que no van a seguir no se cierran solas: se cierran con
  `socio cerrar`, y el otro negocio no se entera solo. La clave es una sola por par de negocios (no sirve de prueba ante un
  tercero), nada se entrega sin un `si` (no hay entrega automática), son dos negocios por
  carpeta, y no hay `preguntar` entre negocios. **No se probó en una Windows de verdad**
  (los permisos del archivo de la clave, tipear la clave sin que se vea) **ni con un
  OneDrive, un Google Drive o un Dropbox reales**: las copias en conflicto y las demoras
  están simuladas. La lista completa está en
  [Límites de los socios](#límites-de-los-socios).
- Los datos del negocio (0.7.1) se reconocen **por palabras**: una pregunta por el horario
  dicha sin ninguna de las palabras de `temas_del_negocio()` va a la IA, y una frase con un
  "dónde" que hablaba de otra cosa recibe lo de la dirección. La revisión de lo que contesta
  la IA ve días, horas, plazos, formas de pago, promociones, teléfonos, mails y las maneras
  más comunes de decir una dirección: **ataja lo más común, no todo**. Lo demás que un modelo
  pueda inventar ("quedamos a la vuelta de la plaza", "somos una empresa familiar desde
  1980") no lo ve, y a veces frena una respuesta que estaba bien. Si la frase nombra dos productos, no se avisa
  cuál está en cero (en el equipo, Ventas le hace una sola pregunta a Depósito por consulta).
  No se probó todavía con el modelo de verdad que mostró el problema.
- El equipo (`nuevo equipo` y el ejemplo 13) anota solo con un `si`, pero no entiende todo lo
  que se le escribe: "ok" y "dale" valen como sí, igual que "si" (es a propósito: así se
  contesta en un mostrador; si en tu negocio no, sacalos de `palabras_de_si()`); un `si`
  seguido de un emoji o de un signo que lo niega ("si 👎") vale como
  sí; "bueno", "claro" o "dale nomás" no valen como sí y hay que repetir el pedido; un Enter
  solo no borra lo que esperaba el `si`; Ventas pregunta "¿Lo anoto?" antes de mirar si el
  stock alcanza; y con una presentación como "pack x 6" la pregunta dice "Son 6 packs enteros"
  sin aclarar que no son 6 unidades. Un pedido ya anotado no se anula desde la charla (el
  stock se corrige con un `ingreso`). Un equipo creado con una versión anterior es una copia
  fija: para tener lo nuevo hay que crearlo otra vez. Todo se probó con `--ia-simulada` (ver
  [Un equipo propio](#un-equipo-propio-nuevo-equipo)).
- Todo lo que trae `usar` queda en un único espacio de nombres: dos archivos no pueden declarar
  algo con el mismo nombre.
- La memoria de un programa es un archivo al lado del programa, pensado para una persona y una
  computadora. Un programa con `estado recordado` (el equipo, un depósito) se corre de a
  **una ventana por vez**: la segunda avisa `ya hay otra ventana abierta con ...` y no
  arranca, así que dos cajas no pueden atender a la vez con el mismo programa; para eso
  haría falta otra cosa que un archivo (queda para más adelante). El candado es entre
  ventanas de una misma computadora: en una carpeta compartida por red o sincronizada
  (OneDrive, Dropbox) no está probado y no hay que contar con él. **Sin candado no se
  atiende**: si el sistema directamente no da candados ahí, o el candado no se puede crear
  o tomar por lo que sea, un programa con `estado recordado` no arranca (avisa qué pasó y
  qué hacer, y termina con código 2 sin tocar nada), uno que les envía mensajes a otros
  programas (`usar buzon`) tampoco, y el buzón no se atiende ni reparte
  nada (los mensajes quedan donde estaban y salen cuando haya candado): sin candado Mate
  no escribe la memoria ni un sobre. Si el candado deja de poder tomarse recién al
  terminar, lo que el programa envió en esa corrida se pierde: Mate lo dice con `error:` y
  termina con código 1. Eso incluye una carpeta
  de solo lectura: un ejemplo con `estado recordado` o con `usar buzon` hay que copiarlo a
  una carpeta donde se pueda escribir para correrlo. Otro usuario de la misma computadora que pueda leer la carpeta puede tener
  tomado el candado y dejar el programa sin arrancar. Las órdenes que cambian la memoria
  sin correr el programa (`corregir`, `proponer`, borrar una lección, aprobar o descartar
  una propuesta) también toman el candado y leen la memoria de nuevo antes de escribir: por
  eso **no se pueden usar con el programa abierto** en otra ventana si tiene `estado
  recordado` (avisan, terminan con código 2 y no tocan nada; hay que cerrar la charla), y
  tampoco en una carpeta que no da candados. Un programa sin `estado recordado` que no
  puede tomar el candado al momento de guardar (lo que aprendió, la cuenta de consultas)
  no guarda: lo dice con `error:` y termina con código 1. El pedido que espera el
  `si` es por cliente, pero la charla por teclado tiene un solo cliente. Ese pedido no caduca solo: espera hasta que ese cliente vuelva a escribir o el programa termine (el nombre del cliente vale sin los espacios de alrededor). Las lecciones solo le llegan a la IA por `consultar_ia`: no cambian lo que
  hace el resto del programa (para eso está `lecciones()`).
- El registro de errores de uso anota un renglón por corrida que falla (el primer error, y
  cuántos más hubo) y no anota nada con `probar`. Tapa lo que tiene forma de dato tuyo, pero
  los nombres que no van entre comillas en un mensaje (el de un mensaje o un campo) pueden
  quedar: leelo antes de compartirlo.
- `leer_tabla` lee planillas guardadas como CSV, no el `.xlsx` de Excel directamente (hay
  que hacer "Guardar como"), y trae la planilla entera a la memoria: está pensada para listas
  de cientos o miles de filas, no de millones. Cada vez que cambiás la planilla en Excel hay
  que guardarla de nuevo como CSV.
- Los frenos buscan importes, palabras y cuentan letras: no entienden el sentido de una
  respuesta, no ven un importe escrito con letras y solo valen para `consultar_ia` dentro de
  un agente que atiende un mensaje (ver [Lo que los frenos no hacen](#lo-que-los-frenos-no-hacen)).
  El tope de gasto cuenta consultas y tokens, no plata, y es por programa y por computadora:
  si el mismo agente corre en dos programas, cada uno lleva su cuenta.
- La charla por teclado es en la ventana de PowerShell: un programa de Mate todavía no
  atiende por WhatsApp ni por una página web.

- Sigue siendo un intérprete: es entre 2 y 5 veces más rápido que la 0.4 en bucles y llamadas,
  pero un programa de Python hace las mismas cuentas mucho más rápido todavía. Armar una
  lista larga con `agregar` en un bucle es lento (copia la lista en cada vuelta).
- Con `usar python` solo cruzan valores simples, y lo que pasa adentro del `.py` queda fuera
  de los cuidados de Mate (permisos, freno de pasos, volver atrás entre pruebas).

## Pruebas del intérprete

```bash
python3 -m pytest mate/pruebas -q -p no:cacheprovider
```

Para medir la velocidad (no es una prueba: muestra cuánto tarda cada programa del medidor, y
con `--contra=otro_mate.py` compara dos copias del intérprete):

```bash
python3 mate/pruebas/velocidad.py
```
