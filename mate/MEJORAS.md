# Las 100 mejoras de Mate

Este documento es el plan de trabajo de Mate: cien mejoras concretas, ordenadas de la más
conveniente a la menos conveniente. Está escrito para leerse sin saber programar.

## Cómo se armó esta lista

Trabajaron seis "cabezas", cada una con un papel distinto:

- **Mirada lenguaje**: usó Mate como lo usaría alguien que escribe programas todos los días y
  anotó todo lo que resultaba incómodo o sorprendente.
- **Mirada agentes**: se concentró en el segundo objetivo de Mate, que los agentes se hablen
  con mensajes con contrato, y buscó dónde esa promesa se rompe.
- **Mirada robustez**: trató de romper el intérprete a propósito, con programas mal escritos,
  archivos raros y números enormes.
- **Mirada principiante**: se puso en el lugar de alguien que no programa, usa Windows,
  PowerShell y el Bloc de notas.
- **El crítico**: leyó las más de 150 propuestas, volvió a probar las que pudo, marcó las
  repetidas, las que se contradecían entre sí y las que agrandaban el lenguaje sin necesidad.
  También sumó cosas que nadie había visto.
- **El moderador**: resolvió cada desacuerdo, fusionó las repetidas y dejó exactamente cien.

Casi todos los problemas de la lista fueron comprobados corriendo Mate de verdad, no
supuestos. Donde algo es una suposición, se dice.

**Criterio del orden**: cuánto le sirve al dueño, dividido por cuánto cuesta hacerlo y cuánto
riesgo hay de romper algo que hoy anda. Por eso arriba hay muchas mejoras "aburridas"
(que nunca aparezca un error en inglés, que los decimales se vean bien) y más abajo las
novedades del lenguaje.

**Reglas que ninguna mejora puede romper**: el intérprete sigue siendo un solo archivo, sin
instalar nada extra, con palabras en español, con errores en español claro, y los ejemplos y
las pruebas que ya existen tienen que seguir funcionando.

**Fuera de alcance por ahora**: conectar Mate con modelos de IA reales o con la red, porque
requiere claves pagas. Esas ideas están al final de la lista, anotadas pero sin programar.

## La discusión

Estos fueron los desacuerdos más interesantes y cómo se resolvieron.

### 1. Los decimales: ¿arreglar cómo se ven o cambiar cómo se calculan?

- **Qué se propuso**: tres miradas (lenguaje, robustez y principiante) encontraron que
  `0.1 + 0.2` muestra `0.30000000000000004`. Robustez propuso además que la comparación `==`
  "perdone" diferencias mínimas, y lenguaje sugirió cambiar todos los números a un sistema
  decimal exacto.
- **Qué objetó el crítico**: que una igualdad que "perdona" deja de ser confiable (dos cosas
  iguales a una tercera pueden no ser iguales entre sí) y que el sistema decimal exacto obliga
  a reescribir medio intérprete.
- **Qué se decidió**: se le da la razón al crítico. Los números se muestran limpios (mejora 13),
  `redondear` redondea como espera una persona (mejora 14) y el README va a decir: "para
  comparar plata, redondeá antes".

### 2. Funciones sin nombre y `filtrar` / `transformar`

- **Qué se propuso**: la mirada lenguaje pidió poder escribir funciones "al paso" y funciones
  que reciben otras funciones, para acortar bucles.
- **Qué objetó el crítico**: es la idea que más le cuesta a un principiante, y choca con otra
  mejora que sí importa: prohibir que las funciones viajen dentro de los mensajes.
- **Qué se decidió**: rechazada. Un `para` con un `si` adentro es más largo pero se lee de
  corrido. No está entre las cien.

### 3. ¿Cuántas funciones nuevas?

- **Qué se propuso**: entre lenguaje y robustez sumaban más de 35 funciones nuevas (texto,
  listas, números, mapas).
- **Qué objetó el crítico**: Mate tiene 20 funciones; triplicarlas es lo contrario de un
  lenguaje chico. Propuso un tope de unas 12.
- **Qué se decidió**: tope aceptado. Entran `recortar`, `reemplazar`, `empieza_con`,
  `termina_con`, `minimo`, `maximo`, `promedio`, `absoluto`, `ultimo`, `porcion`, `obtener`,
  más `pesos` y `leer`. Quedan afuera potencia, raíz, piso, techo, repetir, insertar y varias
  más. Para escribir plata había tres nombres propuestos (`formatear`, `pesos`, `moneda`):
  queda uno solo, `pesos`.

### 4. Una variable que se llama igual que una función incluida (`texto`, `tipo`, `numero`)

- **Qué se propuso**: robustez quería permitirlo ("tapar" la función); lenguaje y principiante
  se conformaban con un mensaje claro.
- **Qué objetó el crítico**: si se permite, tres renglones más abajo `texto(5)` deja de andar
  y hay que explicar qué es "tapar".
- **Qué se decidió**: se prohíbe en todos lados con un mensaje que lo explica (mejora 19).
  En cambio sí se permite usar palabras como `estado`, `tipo` o `para` como nombre de campo
  de un mensaje o de un mapa (mejora 18), que lo pidieron las cuatro miradas.

### 5. El `enviar` del programa que llega tarde

- **Qué se propuso**: agentes y robustez comprobaron que un `enviar` seguido de un
  `preguntar` ve el estado viejo. Hubo tres remedios: una palabra nueva `esperar`, entregar
  antes de cada `preguntar`, o entregar después de cada renglón.
- **Qué objetó el crítico**: entregar después de cada renglón cambia el orden de las
  conversaciones de los ejemplos; y una palabra nueva no hace falta.
- **Qué se decidió**: los mensajes pendientes se entregan solos antes de cada `preguntar`
  hecho por el programa y, dentro de una prueba, antes de cada `asegurar` (mejora 27). Sin
  palabra nueva.

### 6. Errores atajados: ¿texto o algo con más datos?

- **Qué se propuso**: lenguaje y agentes ofrecieron siete variantes distintas para que el
  error atajado con `si falla e` traiga más información.
- **Qué objetó el crítico**: hay que elegir una sola, y sin romper el ejemplo `equipo.mate`,
  que busca la palabra "clave" dentro del texto del error. También corrigió un diagnóstico:
  ese ejemplo no "se salva de casualidad", funciona a propósito.
- **Qué se decidió**: `e` sigue siendo un texto y se agrega una sola función, `detalle(e)`,
  que devuelve los datos del error (mejora 71). Y toda mejora que cambie la redacción de un
  error tiene que conservar la palabra "clave" en el error de clave inexistente.

### 7. `intentar` se traga los `asegurar`

- **Qué se propuso**: agentes y robustez mostraron que una prueba con un `asegurar` falso
  dentro de un `intentar` pasa en verde. Pidieron además una palabra nueva, `asegurar_falla`.
- **Qué objetó el crítico**: de acuerdo con el arreglo, pero no con la palabra nueva con
  guion bajo; si hace falta, que sea `asegurar falla { ... }`, con dos palabras que ya existen.
- **Qué se decidió**: `intentar` deja de atajar los `asegurar` y los topes de seguridad
  (mejora 30). El atajo `asegurar falla { }` queda más abajo (mejora 72).

### 8. Contratos más ricos

- **Qué se propuso**: agentes pidió rangos (`desde 1`), opciones (`uno de [...]`), valores
  por defecto, `lista de Tipo`, `agente Nombre` y declarar qué se responde a cada mensaje.
- **Qué objetó el crítico**: todo junto convierte la línea más simple de Mate en un
  mini-lenguaje. Propuso quedarse con `lista de Tipo` y con el contrato de respuesta escrito
  en el mensaje (`mensaje Pedido { ... } responde Cotizacion`).
- **Qué se decidió**: se acepta el recorte (mejoras 69 y 70). Los rangos, opciones y valores
  por defecto quedan anotados para más adelante (mejora 97, que se hizo en la tanda 10).

### 9. Bucles infinitos y recursión

- **Qué se propuso**: tres miradas pidieron un freno para los `mientras` que nunca terminan,
  con dos mecanismos distintos; robustez pidió además correr Mate en un "hilo" aparte para
  permitir más recursión.
- **Qué objetó el crítico**: alcanza con un solo contador de pasos para todo el programa, y
  el hilo aparte complica Ctrl+C y se comporta distinto en Windows.
- **Qué se decidió**: un solo contador de pasos con un tope alto y la opción `--sin-limite`
  (mejora 12). La recursión se amplía sin hilos (mejora 78). El `preguntar ... con limite N`
  se rechaza.

### 10. Aceptar en silencio o explicar

- **Qué se propuso**: principiante y robustez querían que Mate aceptara `función` con tilde,
  comillas de Word, comillas simples, etc.
- **Qué objetó el crítico**: propuso un criterio: aceptar lo que viene de la herramienta y no
  cambia el significado (comillas curvas, espacios invisibles), y explicar con una pista lo
  que es otra forma de escribir (`función`, `if`, `;`, `&&`).
- **Qué se decidió**: criterio aceptado (mejoras 10 y 20). Así un mismo programa se escribe
  de una sola manera y los ejemplos se parecen entre sí.

### 11. Juntar muchos errores de una vez

- **Qué se propuso**: principiante pidió que Mate informe hasta 10 errores por corrida.
- **Qué objetó el crítico**: después del primer error real suelen aparecer errores falsos en
  cascada, y un principiante no distingue cuál es el verdadero.
- **Qué se decidió**: rechazado. Un error por vez, bien explicado y mostrando el renglón
  (mejora 24). Sí se acepta la otra mitad: que la revisión previa detecte nombres que no
  existen (mejora 59).

### 12. Espiar adentro de los agentes en las pruebas

- **Qué se propuso**: agentes pidió `historial()`, `enviados()`, `estado_de()` y `simular`.
- **Qué objetó el crítico**: `estado_de()` rompe a propósito la garantía de que nadie mira
  adentro de otro agente; `simular` es la única que habilita algo nuevo y deja listo el
  enchufe para un futuro agente de IA.
- **Qué se decidió**: entra `simular` (mejora 73). `estado_de()` se rechaza. El historial
  queda para más adelante (mejora 98, que se hizo en la tanda 10).

## Las 100 mejoras

Cada mejora dice de qué mirada salió, cuánto esfuerzo lleva y en qué estado está. Todas
arrancan en "pendiente". Las primeras 36 son las que se programan primero, en tres tandas:

- **Tanda 1 (mejoras 1 a 12)**: que nunca aparezca un error interno en inglés.
- **Tanda 2 (mejoras 13 a 24)**: números que se ven bien y errores que ayudan.
- **Tanda 3 (mejoras 25 a 36)**: cerrar las garantías entre agentes y en las pruebas.
- **Tanda 4 (mejoras 37 a 48)**: renglones sin sorpresas, atajos (`+=`, `romper`, `leer`) y
  primeros pasos en Windows.
- **Tanda 5 (mejoras 49 a 61, salvo la 59)**: comillas dentro de `"{...}"`, avisos para rutas de
  Windows y para `1.500`, la tabla única de funciones, las funciones nuevas y más controles
  antes de correr. La 59 se salteó por ser de esfuerzo grande.
- **Tanda 6 (mejoras 62 a 75, salvo la 63 y la 65)**: `probar` más prolijo, la conversación
  guardada en un archivo, errores que dicen por dónde se llegó, contratos más completos
  (`lista de Tipo`, `responde`), `detalle_de(e)`, `asegurar falla { }`, `simular` y copias con
  nombre único. La 63 y la 65 se saltearon: cada una tiene anotado el motivo.
- **Tanda 9 (mejoras 59, 63, 65 y 93)**: las cuatro que habían quedado salteadas por cambiar
  salidas que las pruebas comparaban letra por letra, o por ser de esfuerzo grande. El dueño
  decidió que esas salidas se podían cambiar.
- **Tanda 10 (mejoras 95 a 99)**: lo que estaba anotado "para más adelante" y el dueño pidió
  terminar: valores por defecto en los parámetros, textos de varios renglones, contratos que
  validan valores, el historial de mensajes en las pruebas y el "sobre" con el número de
  conversación.
- **Tanda 11 (mejora 100)**: conectar los agentes con una IA de verdad (Claude), que había
  quedado afuera por ser paga. El dueño pidió hacerla. Se programó con modo simulado para las
  pruebas, pero sin poder probarla contra el servicio real: está dicho en su nota.
- **Después de las 100 (mejoras 101 a 103, versión 0.4)**: que un agente aprenda con el uso:
  memoria entre corridas, bitácora de errores y lecciones. Están al final, en "Lo que vino
  después de las 100".

### Tanda 1: nunca un error interno en inglés

**1. Fijar la salida exacta de los ejemplos antes de tocar nada**
Se guarda lo que hoy imprime cada ejemplo, para que cualquier cambio en esa salida se note enseguida y no pase escondido.
*Mirada: crítico · Esfuerzo: chico · Estado: hecha*

**2. Red de seguridad: nunca mostrar un error interno de Python**
Si algo inesperado falla, o se corta con Ctrl+C, Mate lo dice en español y en un renglón, en vez de mostrar treinta líneas en inglés. Con `--depurar` se ve el detalle técnico.
*Mirada: robustez, principiante, agentes · Esfuerzo: chico · Estado: hecha*

**3. Leer archivos guardados por el Bloc de notas en cualquier codificación**
Un archivo guardado como ANSI o "Unicode" con una `ñ` hoy rompe todo. Mate va a probar las codificaciones comunes y, si no puede, explicar cómo guardarlo.
*Mirada: robustez, principiante · Esfuerzo: chico · Estado: hecha*

**4. Que la consola de Windows no se rompa con ✓, ✗ y →**
En consolas viejas esos símbolos hacen fallar a Mate. Se usa un reemplazo simple (`OK`, `FALLA`, `->`) cuando la consola no los puede mostrar.
*Mirada: robustez, principiante · Esfuerzo: chico · Estado: hecha*

**5. `devolver` y `responder` fuera de lugar se avisan antes de correr**
Hoy un `devolver 5` suelto termina en un error interno. Va a decir "'devolver' solo va dentro de una función".
Nota al hacerla: `devolver` directamente dentro de `al recibir` se dejó permitido (termina de atender sin responder), porque `ejemplos/negociacion.mate` ya lo usa.
*Mirada: lenguaje, robustez, agentes · Esfuerzo: chico · Estado: hecha*

**6. Las funciones incluidas nunca fallan con un error de Python**
`partir("abc", "")` o `redondear(2.5, 1.5)` hoy dan error interno. Cada función va a explicar en español qué valor no le sirvió.
*Mirada: lenguaje, robustez · Esfuerzo: chico · Estado: hecha*

**7. Asignar a algo que no es una variable da un error claro**
Cosas como `(a + b)[0] = 1` hoy terminan en error interno. Va a decir que solo se puede asignar a una variable o a una parte de ella.
*Mirada: robustez · Esfuerzo: chico · Estado: hecha*

**8. Usar una lista o un mapa como clave da un error claro**
`tiene({a: 1}, [1])` hoy rompe con un error interno; lo mismo un JSON raro que llega de afuera. Va a responder bien o explicar que las claves son textos.
*Mirada: robustez · Esfuerzo: chico · Estado: hecha*

**9. Números gigantes, "infinito" y "no es un número" no se cuelan**
Las cuentas con números enormes dejan de dar error interno, y `numero("inf")` deja de aceptarse, para que nunca viaje un número inválido entre agentes.
*Mirada: robustez, lenguaje · Esfuerzo: chico · Estado: hecha*

**10. Comillas de Word, espacios invisibles y símbolos de otros lenguajes**
Las comillas curvas y los espacios raros que se pegan desde Word o WhatsApp se aceptan como si fueran los comunes. Para `;`, `&&`, `//`, comillas simples o un texto sin cerrar, Mate explica cómo se escribe.
*Mirada: principiante, robustez, lenguaje, crítico · Esfuerzo: chico · Estado: hecha*

**11. Línea de comandos que ayuda**
Si falta la orden `correr`, si una opción está mal escrita (`--trasa`), si el archivo no existe o quedó como `hola.mate.txt`, Mate lo dice en español y sugiere el arreglo. Se agregan `--version` y `ayuda`.
*Mirada: principiante, robustez · Esfuerzo: chico · Estado: hecha*

**12. Freno para los programas que nunca terminan**
Un `mientras` que no avanza hoy cuelga la consola para siempre. Mate va a cortar después de muchísimos pasos y decir en qué renglón estaba. Con `--sin-limite` se desactiva.
*Mirada: principiante, robustez, agentes · Esfuerzo: chico · Estado: hecha*

### Tanda 2: números que se ven bien y errores que ayudan

**13. Los decimales se muestran limpios**
`0.1 + 0.2` va a mostrar `0.3` y no `0.30000000000000004`; `10 / 3` muestra `3.33333333333`.
Nota de la revisión: el costo es que un decimal de 16 cifras o más se muestra con 12 aunque esté escrito a mano; quedó avisado en el README. `redondear` y `pesos` ahora redondean el número que se muestra.
*Mirada: lenguaje, robustez, principiante · Esfuerzo: chico · Estado: hecha*

**14. `redondear` redondea como en la escuela**
Hoy `redondear(2.5)` da 2 y `redondear(2.675, 2)` da 2.67. Van a dar 3 y 2.68.
*Mirada: robustez · Esfuerzo: chico · Estado: hecha*

**15. `numero()` entiende los números como se escriben en Argentina**
`numero("1.234,50")` va a dar 1234.5. Un texto vacío o raro da un error claro.
*Mirada: lenguaje, principiante, robustez · Esfuerzo: chico · Estado: hecha*

**16. `pesos(n)` para mostrar plata**
Una función nueva: `pesos(1234567.891)` devuelve `$ 1.234.567,89`.
*Mirada: lenguaje, principiante · Esfuerzo: chico · Estado: hecha*

**17. "¿Quisiste decir...?" cuando un nombre no existe**
Si escribís `totl` y existe `total`, o `mostar` en vez de `mostrar`, Mate sugiere el nombre parecido. También para campos, claves, mensajes y agentes.
*Mirada: lenguaje, robustez, principiante · Esfuerzo: chico · Estado: hecha*

**18. Palabras como `estado`, `tipo` o `para` sirven como nombre de campo**
Hoy `mensaje Envio { estado: texto }` falla. Se van a poder usar las palabras propias de Mate como nombre de campo en mensajes y mapas.
*Mirada: las cuatro · Esfuerzo: chico · Estado: hecha*

**19. Error claro al usar una palabra reservada o una función incluida como nombre**
`sea y = 1` va a decir "'y' es una palabra propia de Mate, elegí otro nombre"; `sea texto = "hola"` va a decir que `texto` es una función incluida.
*Mirada: lenguaje, robustez, principiante · Esfuerzo: chico · Estado: hecha*

**20. Pistas para palabras de otros lenguajes, con tilde o con mayúscula**
`print`, `if`, `else`, `true`, `función`, `Si`, `Mostrar`: en cada caso Mate dice cómo se escribe en Mate.
Nota de la revisión: la pista sale solo si el programa no le puso ese nombre a algo suyo (`sea def = 5` y `mensaje Return` vuelven a andar).
*Mirada: principiante, robustez · Esfuerzo: chico · Estado: hecha*

**21. Pistas en las condiciones mal escritas**
`si x = 5`, `si 1 < x < 10`, `si x > 3 y < 10` y `si x > 3 entonces` van a explicar cómo se escribe cada una.
*Mirada: lenguaje, robustez, principiante · Esfuerzo: chico · Estado: hecha*

**22. `asegurar` muestra los valores cuando falla**
En vez de "no se cumplió lo asegurado", va a decir por ejemplo "dio 3 y se esperaba 4".
*Mirada: principiante, robustez · Esfuerzo: chico · Estado: hecha*

**23. El error de "no se puede cambiar" dice de qué se trata**
Hoy, al querer cambiar un parámetro, Mate habla de un `sea` que nadie escribió. Va a decir "'a' es un parámetro...", "es la variable del 'para'...", etc.
*Mirada: lenguaje, robustez · Esfuerzo: chico · Estado: hecha*

**24. El error muestra el renglón del archivo**
Debajo del mensaje se va a ver el renglón señalado, para no tener que contar líneas a mano en el Bloc de notas.
*Mirada: principiante, crítico · Esfuerzo: chico · Estado: hecha*

### Tanda 3: garantías entre agentes y en las pruebas

**25. Las funciones no pueden viajar dentro de un mensaje**
Hoy un agente puede mandarle a otro una función que le cambia el estado por atrás. Los mensajes y respuestas van a llevar solo datos.
*Mirada: agentes, robustez · Esfuerzo: chico · Estado: hecha*

**26. Un agente no puede cambiar variables de afuera a través de una función**
Se cierra un agujero: hoy un agente puede modificar una variable del programa llamando a una función de afuera.
*Mirada: robustez · Esfuerzo: chico · Estado: hecha*

**27. Los `enviar` del programa se entregan antes del siguiente `preguntar`**
Hoy un `enviar` seguido de un `preguntar` ve el estado viejo. Se va a respetar el orden en que está escrito; en las pruebas, también antes de cada `asegurar`.
*Mirada: agentes, robustez · Esfuerzo: chico · Estado: hecha*

**28. El tope de mensajes se reinicia en cada prueba**
Hoy una tanda larga de pruebas puede fallar con "se superaron 100000 mensajes" sin que haya ningún bucle.
*Mirada: agentes, robustez · Esfuerzo: chico · Estado: hecha*

**29. Cada prueba empieza limpia**
Hoy las copias de agentes y las variables del programa arrastran cambios de una prueba a la otra. Cada prueba va a arrancar igual, sin importar el orden.
*Mirada: agentes, robustez · Esfuerzo: mediano · Estado: hecha*

**30. `intentar` ya no esconde los `asegurar` que fallan**
Hoy una prueba con un `asegurar` falso dentro de un `intentar` pasa en verde. Tampoco va a atajar los topes de seguridad.
Nota de la revisión: vale dentro de las pruebas. Al correr el programa, un `asegurar` que no se cumple se ataja como cualquier error, y el de otro agente le llega como error al que le preguntó.
*Mirada: agentes, robustez · Esfuerzo: chico · Estado: hecha*

**31. Si un agente falla, vuelve a como estaba**
Hoy una venta que falló a mitad de camino queda contada. El agente que falla va a recuperar su estado anterior y no manda lo que había encolado.
*Mirada: agentes · Esfuerzo: chico · Estado: hecha*

**32. Aviso de los mensajes que quedaron sin entregar**
Si el programa se corta por un error, Mate va a decir cuántos mensajes quedaron en espera y cuáles.
*Mirada: agentes, robustez · Esfuerzo: chico · Estado: hecha*

**33. Los errores de agentes nombran el archivo correcto, y se muestran todos**
Hoy un error en un agente traído con `usar` nombra otro archivo, y en `probar` algunos errores se pierden.
*Mirada: agentes, robustez · Esfuerzo: chico · Estado: hecha*

**34. La revisión previa sigue a las copias y detecta al agente que nunca responde**
`sea v = crear Vendedor` seguido de un mensaje que `v` no entiende se va a avisar antes de correr; también preguntarle a un agente que nunca usa `responder`.
*Mirada: agentes, robustez · Esfuerzo: chico · Estado: hecha*

**35. `crear` revisa el estado inicial que le dan**
`crear V { precios: 5 }` cuando `precios` es un mapa va a fallar ahí mismo, y no más tarde adentro del agente.
*Mirada: agentes · Esfuerzo: chico · Estado: hecha*

**36. Un `enviar` de algo que el destino no entiende falla en quien lo envía**
El error aparece en el renglón del `enviar`, se puede atajar con `intentar`, y no llega suelto al final.
*Mirada: agentes · Esfuerzo: chico · Estado: hecha*

### Tanda 4: renglones sin sorpresas y primeros pasos

**37. Llaves, paréntesis y corchetes sin cerrar dicen dónde se abrieron**
"La llave que se abrió en la línea 4 (al recibir Ping) nunca se cierra", en vez de señalar el final del archivo.
Nota al hacerla: el número de renglón del error sigue siendo el del final (donde Mate notó la falta) y el mensaje dice dónde se abrió; así no cambia lo que ya mostraba la mejora 24. Cuando falta una llave en el medio, Mate adivina cuál es por la sangría.
*Mirada: robustez, principiante · Esfuerzo: chico · Estado: hecha*

**38. Un renglón que calcula algo y no lo usa es un error**
`i + 1` suelto, `mostrar "hola"` sin paréntesis o `agregar(lista, 4)` sin guardar el resultado hoy no hacen nada y nadie avisa. Va a ser un error con la pista correcta.
Nota al hacerla: se avisa al llegar a ese renglón, no antes de correr, para que un error de la propia cuenta (`numero("x")` suelto) se siga viendo primero. Llamar a una función propia, `mostrar`, `leer`, `preguntar` y `crear` pueden ir sueltos.
*Mirada: las cuatro · Esfuerzo: mediano · Estado: hecha*

**39. Una sola regla para saber dónde termina un renglón**
Hoy un `-1` al principio de un renglón se pega al renglón de arriba, y `responder` solo se come la línea siguiente. Cada sentencia va a ir en su renglón.
Nota al hacerla: la regla es "un renglón termina donde termina, salvo que quede abierto un `(`, `[` o `{`, o que termine en un operador o una coma". Lo que NO se hizo: prohibir dos sentencias en un mismo renglón (`sea a = 1 sea b = 2`), porque las pruebas que ya existían lo usan; queda permitido aunque no se recomienda.
*Mirada: lenguaje, robustez, crítico · Esfuerzo: mediano · Estado: hecha*

**40. Un `sea` de adentro no puede tapar una variable de afuera**
Escribir `sea cuenta = i` dentro de un bucle cuando ya existe `cuenta` afuera hoy no cambia nada y no avisa. Va a ser un error con la pista "sacá el 'sea'".
Nota al hacerla: vale para los bloques de adentro (`si`, `para`, `mientras`, `intentar`) y para los estados del agente. Una función o una prueba sí pueden repetir un nombre del programa: si no, una función traída con `usar` podría romperse por una variable de otro archivo.
*Mirada: lenguaje, crítico · Esfuerzo: chico · Estado: hecha*

**41. Comparar un texto con un número es un error**
Hoy `"18" == 18` da falso en silencio. Va a avisar y sugerir `numero(...)`. Comparar con `nada` sigue permitido. De paso se corrige que `[1] == [verdadero]` dé verdadero.
*Mirada: principiante, robustez · Esfuerzo: chico · Estado: hecha*

**42. README con "Primeros pasos en Windows"**
Instalar Python, abrir PowerShell, guardar un `.mate` desde el Bloc de notas y correrlo, con los comandos tal como se escriben en Windows.
*Mirada: principiante · Esfuerzo: mediano · Estado: hecha*

**43. Ejemplos graduales, de tres renglones en adelante**
`01_hola.mate`, `02_variables.mate`, hasta `06_primer_agente.mate`, comentados renglón por renglón e incluidos en las pruebas para que no queden viejos.
*Mirada: principiante · Esfuerzo: mediano · Estado: hecha*

**44. Un `mate.bat` para escribir menos**
Permite escribir `mate correr archivo.mate` o arrastrar un archivo encima, y deja la ventana abierta para leer el resultado. (Que la ventana se cierre sola con doble clic es una suposición, no se pudo comprobar.)
Nota al hacerla: `mate.bat` quedó escrito pero NO se pudo probar en una Windows de verdad (se programó en Linux). Falta que el dueño lo pruebe: doble clic, arrastrar un archivo y `.\mate\mate correr archivo.mate` desde PowerShell. El README lo avisa.
*Mirada: principiante, crítico · Esfuerzo: chico · Estado: hecha*

**45. Orden `guia`: una página de Mate para pegarle a una IA**
Imprime la referencia completa y compacta del lenguaje, para copiarla al empezar un chat con un asistente y que escriba Mate sin inventar.
Nota al hacerla: la guía trae un programa completo de ejemplo y una prueba automática lo corre, para que no quede vieja. Cuando salga la tabla única de funciones (mejora 53) conviene armar la lista de funciones desde ahí.
*Mirada: crítico · Esfuerzo: chico · Estado: hecha*

**46. Atajos `+=` y `-=`**
`suma += precio` en vez de `suma = suma + precio`.
*Mirada: lenguaje · Esfuerzo: chico · Estado: hecha*

**47. `romper` y `continuar` en los bucles**
Para salir de un `para` o `mientras` antes de tiempo, o saltar a la vuelta siguiente.
Nota al hacerla: `romper` y `continuar` pasan a ser palabras propias de Mate (ya no sirven como nombre de variable).
*Mirada: lenguaje · Esfuerzo: chico · Estado: hecha*

**48. `leer("pregunta")` para pedirle un dato a la persona**
Solo desde el programa principal (un agente no puede frenar todo esperando el teclado). En las pruebas usa respuestas preparadas.
Nota al hacerla: la "respuesta preparada" es el segundo valor: `leer("¿Cuántos?", "3")`. En `probar` nunca se espera el teclado.
*Mirada: lenguaje, principiante, crítico · Esfuerzo: chico · Estado: hecha*

### Tanda 5: textos y números sin trampas, más funciones y más controles

**49. Comillas dentro de `"{...}"`**
Se va a poder escribir `"valor {m["a"]}"`, que hoy figura como límite en el README.
Nota al hacerla: adentro de las llaves va cualquier cuenta, también con textos que a su vez tengan llaves. Lo que antes era un error (una llave sin cerrar, una comilla de más) lo sigue siendo, con el mismo mensaje.
*Mirada: lenguaje, robustez, principiante · Esfuerzo: mediano · Estado: hecha*

**50. Las barras de las rutas de Windows no se rompen en silencio**
`"C:\temp\nuevo"` hoy sale con un salto de línea en el medio. Mate va a avisar y sugerir `/` o doble barra.
Nota al hacerla: son dos avisos. Un texto que empieza como ruta (`C:\` con una sola barra) es un error aunque sus barras formen `\t` o `\n`; y una barra seguida de una letra que no significa nada (`\a`, `\d`) también, cuando antes la barra desaparecía sin avisar. Valen `\n`, `\t`, `\\`, `\"`, `\{` y `\}`. Una ruta sin letra de disco cuyas barras den justo `\n` o `\t` (`"datos\nuevo.txt"`) no se puede distinguir de un texto con salto de renglón, así que no se avisa.
*Mirada: lenguaje, robustez · Esfuerzo: chico · Estado: hecha*

**51. Aviso para `1.500` y `3,5` escritos en el código**
`1.500` vale uno y medio, no mil quinientos: Mate va a avisar. Para miles se va a poder escribir `1_500`. Y `3,5` va a decir "los decimales van con punto".
Nota al hacerla: se resolvió como error antes de correr, no como aviso (Mate no tiene avisos que dejen seguir). Para no prohibir decimales de verdad, salta solo con una a tres cifras, punto y tres decimales terminados en cero (`1.500`, `12.250`): esos siempre tienen una forma más corta (`1.5`, `12.25`). `2.125` o `1.999` pasan como decimales. `3,5` se avisa cuando la coma no está dentro de paréntesis o corchetes; `mostrar(3,5)` sigue mostrando dos valores.
*Mirada: lenguaje, robustez, principiante · Esfuerzo: chico · Estado: hecha*

**52. Mensajes de error que no se leen como otra frase**
"No se puede hacer nada + numero" pasa a ser "no se puede sumar el valor nada con un número", con la causa probable ("¿a la función le falta un devolver?").
Nota al hacerla: se cambió la redacción solo cuando hay un `nada` de por medio (sumar, comparar, campos, posiciones, condiciones, recorrer, llamar y las funciones incluidas). Los demás mensajes (`no se puede hacer numero + logico`) quedaron como estaban para no mover lo que ya se conoce.
*Mirada: robustez, principiante · Esfuerzo: chico · Estado: hecha*

**53. Una tabla única de funciones incluidas**
Un solo lugar con el nombre, cuántos valores lleva y un ejemplo de cada función. De ahí salen los errores con ejemplo, las sugerencias, la guía y la tabla del README.
Nota al hacerla: la tabla `FUNCIONES` de `mate.py` tiene, por función, cuántos valores lleva, un ejemplo y qué hace. De ahí salen el control de cantidad de valores, el `Por ejemplo: ...` del error, la lista de la guía y la tabla del README (una prueba controla que el README coincida renglón por renglón). Se ajustaron cuatro pruebas viejas que comparaban el texto entero de esos errores.
*Mirada: crítico · Esfuerzo: mediano · Estado: hecha*

**54. Funciones de texto que faltan**
`recortar`, `reemplazar`, `empieza_con` y `termina_con`, para limpiar lo que escribe una persona o devuelve un agente.
Nota al hacerla: con las de la mejora 55 y `obtener` quedan usadas las funciones nuevas del tope acordado en la discusión (punto 3).
*Mirada: lenguaje · Esfuerzo: chico · Estado: hecha*

**55. Funciones de listas y números que faltan**
`minimo`, `maximo`, `promedio`, `absoluto`, `ultimo`, `porcion`, y un tercer valor en `rango` para ir de a saltos.
Nota al hacerla: `minimo` y `maximo` aceptan una lista de números o una toda de textos; con la lista vacía es un error, igual que `promedio` y `ultimo`. `porcion(lista, desde, hasta)` no incluye la posición `hasta` y, si se pasa del final, llega hasta donde haya; `ultimo` y `porcion` también sirven con textos. Ojo: `minimo`, `maximo`, `promedio`, `ultimo`, `absoluto`, `porcion` y `obtener` dejan de servir como nombre de variable (está en "Qué cambió" del README).
*Mirada: lenguaje · Esfuerzo: chico · Estado: hecha*

**56. `obtener(mapa, clave, por_defecto)` y un error que lista lo que sí hay**
Cuando falta una clave, Mate va a decir cuáles tiene el mapa y sugerir la parecida.
Nota al hacerla: `obtener` lleva siempre los tres valores, para que nunca devuelva `nada` sin que se lo pidan. El error de clave muestra la sugerencia si hay una parecida y, si no, hasta ocho claves del mapa; conserva la palabra "clave". Lo mismo para un campo que no está (`mapa.campo`).
*Mirada: lenguaje, robustez · Esfuerzo: chico · Estado: hecha*

**57. `ordenar` por campo y con el abecedario español**
`ordenar(productos, "precio")`, y los textos ordenados sin que las mayúsculas vayan primero ni la ñ al final.
Nota al hacerla: el abecedario español se usa en `ordenar`, `minimo` y `maximo`. Las comparaciones `<` y `>` entre textos no se tocaron: siguen el orden de siempre (mayúsculas primero). Con el campo, todos los valores tienen que ser números o todos textos.
*Mirada: lenguaje, robustez · Esfuerzo: mediano · Estado: hecha*

**58. Errores de posición más claros en las listas**
"La lista tiene 3 elementos: las posiciones van de 0 a 2", y pistas para el último elemento y para posiciones que salieron de una cuenta con decimales.
Nota al hacerla: el mensaje conserva las palabras "fuera de rango". Al asignar (`lista[3] = x`) la pista es `agregar(lista, valor)`.
*Mirada: lenguaje, robustez · Esfuerzo: chico · Estado: hecha*

**59. La revisión previa detecta nombres que no existen**
Hoy un nombre mal escrito dentro de una parte poco usada del programa recién falla el día que se ejecuta. Se va a avisar antes de correr, junto con la cantidad de valores equivocada en una llamada.
Nota (tanda 5): salteada por ser de esfuerzo grande. Necesita seguir, sin correr el programa, qué nombres se ven desde cada bloque, función, agente y archivo traído con `usar`; hecha a medias daría errores falsos, que es peor que no avisar.
Nota al hacerla (tanda 9): hecha completa pero conservadora: ante la duda no avisa. El texto es el mismo que al correr (`no existe 'totl'. ¿Quisiste decir 'total'?`). Lo declarado afuera de todo vale aunque esté más abajo o venga de un `usar`; lo de adentro de un bloque, en ese bloque. No se mira adentro de `intentar { }` ni de `asegurar falla { }` (ahí la falla se ataja o es lo que se prueba), y en la consola no se avisa de nombres (lo que falta se puede escribir después). La cantidad de valores se revisa en las funciones incluidas y en las propias cuyo nombre se usa para una sola cosa. Cada nombre que falta se avisa una vez. Para comprobar que no hay errores falsos se hicieron más de 40.000 corridas de programas rotos al azar, comparando cada aviso con lo que pasaba al correr: ningún aviso cayó sobre un nombre que existía. Ojo: un programa viejo con un nombre mal escrito en una parte que nunca se ejecuta ahora no arranca (está en "Qué cambió"). Si un día cambia cómo se declaran los parámetros (mejora 95), hay que tocar `revisar_nombres`.
*Mirada: robustez, principiante · Esfuerzo: grande · Estado: hecha*

**60. Más controles antes de correr**
`responder`, `remitente` y `yo` fuera de un agente; claves repetidas en un mapa; parámetros o estados repetidos; `nada` en un campo obligatorio.
Nota al hacerla: `responder` fuera de un agente ya se avisaba (mejora 5). `yo` y `remitente` son un error también dentro de una función de afuera de un agente, aunque la llame un agente: hay que pasarle el agente como valor. Se sumó el estado repetido dentro de `crear`.
*Mirada: agentes, robustez · Esfuerzo: mediano · Estado: hecha*

**61. Prueba de bombardeo: "nunca un error interno"**
Una prueba automática que rompe los ejemplos de cientos de maneras y comprueba que Mate siempre contesta en español.
Nota al hacerla: la prueba rompe cada uno de los 11 ejemplos de 60 maneras con un sorteo fijo (siempre las mismas) y los pasa por `correr` y `probar`: 1.320 corridas en un par de segundos. Antes de dejarla así se la corrió una vez con 33.000 variantes y no apareció ningún error interno.
*Mirada: crítico · Esfuerzo: chico · Estado: hecha*

### Tanda 6: pruebas más cómodas, contratos más completos y errores que cuentan el camino

**62. `probar` más prolijo**
No mezcla la salida del programa con los resultados, avisa si el archivo no tiene pruebas y si hay dos pruebas con el mismo nombre.
Nota al hacerla: lo que cada prueba muestra con `mostrar` aparece debajo de su nombre, con una barra `|` adelante. Si no hay pruebas, `probar` lo dice y muestra cómo se escribe una (ya no dice `0 de 0 pruebas pasaron`). Dos pruebas con el mismo nombre son un error antes de correr.
*Mirada: principiante, agentes · Esfuerzo: chico · Estado: hecha*

**63. Una traza que muestra las fallas**
Mensajes numerados, sangría para las preguntas anidadas, y renglones "falló" y "sin respuesta", para seguir la conversación completa.
Nota (tanda 6): salteada. Cualquiera de los tres cambios (números, sangría, renglones "falló") modifica la salida de `--traza` de los ejemplos `mercado.mate` y `negociacion.mate`, que las pruebas existentes comparan letra por letra. Hay que decidir primero si esas salidas se pueden cambiar.
Nota al hacerla (tanda 9): se decidió que sí se podían cambiar. Cada mensaje lleva su número (el último coincide con el total del resumen); lo que pasa con ese mensaje repite el número: `responde`, `falló: motivo` o `sin respuesta`. Lo que un agente pregunta mientras atiende va con sangría. El aviso de `al fallar` va sin número, porque no es un mensaje. El archivo de `--traza=archivo` (mejora 64) trae los mismos renglones. Se actualizaron las salidas fijadas de `equipo`, `mercado` y `negociacion` con `--traza` y cuatro pruebas más que miraban un renglón de la traza. De paso, "Fallaron N" del resumen ahora cuenta también el mensaje que no se pudo ni empezar a atender (un ciclo de preguntas, por ejemplo).
*Mirada: agentes · Esfuerzo: mediano · Estado: hecha*

**64. Guardar la conversación en un archivo**
`--traza=conversacion.txt` deja la conversación en un archivo que se abre con el Bloc de notas, con un resumen al final.
Nota al hacerla: con `--traza=archivo` la conversación no se muestra en pantalla, va al archivo. El resumen dice cuántos mensajes se entregaron, cuántos con `enviar`, cuántos con `preguntar` y cuántos fallaron. Mate no acepta un nombre terminado en `.mate` o `.py`, para no pisar un programa. Como la 63 quedó pendiente, los renglones del archivo son los mismos que muestra `--traza`.
*Mirada: agentes · Esfuerzo: chico · Estado: hecha*

**65. Aviso cuando una respuesta no tiene quién la reciba**
Si un agente responde a un `enviar` del programa, hoy la respuesta desaparece. Mate va a avisar y sugerir `preguntar`.
Nota (tanda 6): se programó y se deshizo. El ejemplo `mercado.mate` hace exactamente esto a propósito (el mismo `al recibir` sirve para un `enviar` del programa y para un `preguntar` de las pruebas), así que pasaba a mostrar un aviso en cada corrida. Antes de hacerla hay que decidir cómo distinguir ese uso, o cambiar el ejemplo.
Nota al hacerla (tanda 9): el aviso sale solo en la traza (en pantalla o en el archivo), como un renglón más: `la respuesta de Comprador se descartó (para recibirla, usá 'preguntar' en vez de 'enviar'): ...`. Con `correr` a secas no se muestra nada nuevo, así que `mercado.mate` sigue igual; con `--traza` ese ejemplo muestra el renglón dos veces, que es lo que de verdad pasa.
*Mirada: agentes · Esfuerzo: chico · Estado: hecha*

**66. El error de "ciclo de preguntas" muestra la cadena**
"A → B → C → A", diciendo quién le preguntó a quién y en qué renglón.
Nota al hacerla: el error sigue empezando con "ciclo de preguntas" y sigue diciendo quién "todavía está atendiendo otro mensaje"; en el medio trae la cadena y los renglones.
*Mirada: agentes · Esfuerzo: chico · Estado: hecha*

**67. Los errores dicen por dónde se llegó**
"En precio (línea 2), llamada desde a (línea 4)" y, entre agentes, "se lo preguntó A (línea 16)".
Nota al hacerla: el recorrido aparece en un renglón aparte, "cómo se llegó: ...", debajo del renglón señalado (en `correr` y en `probar`). El texto del error no cambia, así que lo que ataja `si falla e` es lo mismo de antes. Si una función se llama a sí misma muchas veces, el recorrido se acorta con puntos suspensivos.
*Mirada: agentes, robustez · Esfuerzo: mediano · Estado: hecha*

**68. Responder algo que no es un mensaje a un `enviar` da un error con renglón**
Hoy ese error llega tarde y sin número de línea.
Nota al hacerla: el error ahora señala el renglón del `responder`. También lo trae el de "respondió X a Y, pero Y no tiene 'al recibir X'". Dos pruebas viejas comprobaban justamente que el error señalaba solo el `al recibir`: se actualizaron esos dos renglones.
*Mirada: agentes · Esfuerzo: chico · Estado: hecha*

**69. `lista de Tipo` en los contratos**
`vendedores: lista de agente` o `items: lista de Pedido`, para que no pase una lista con cosas mezcladas.
Nota al hacerla: vale `lista de` cualquier tipo, también `lista de lista de numero`, y se puede marcar opcional (`lista de texto?`). Lo escrito a mano se revisa antes de correr; lo demás, al armar el mensaje, y el error dice en qué posición está lo que no corresponde.
*Mirada: lenguaje, agentes · Esfuerzo: mediano · Estado: hecha*

**70. Contrato de respuesta: `responde`**
`mensaje Pedido { ... } responde Cotizacion` declara qué se contesta, y Mate lo controla del lado de quien responde.
Nota al hacerla: se puede declarar `responde` con un mensaje, un tipo común o una `lista de ...`. Responder otra cosa es una falla del que responde (su estado vuelve atrás) y el error señala su `responder`. Si lo que responde está escrito a mano, se avisa antes de correr. Un mensaje sin `responde` sigue aceptando cualquier respuesta.
*Mirada: agentes, robustez · Esfuerzo: mediano · Estado: hecha*

**71. `detalle(e)`: los datos de un error atajado**
Devuelve el texto, el renglón, una clase de error que no cambia con la redacción, y el dato original de `fallar`.
Nota al hacerla: la función se llama `detalle_de(e)` y no `detalle(e)`, porque el ejemplo `equipo.mate` ya usa `detalle` como nombre de variable y una función incluida ocupa su nombre. Devuelve un mapa con `texto`, `linea`, `clase` y `dato`. Las clases son: fallar, asegurar, contrato, clave, posicion, division, nombre, numero, json, agente, ciclo y otro. `e` sigue siendo un texto.
*Mirada: lenguaje, agentes, crítico · Esfuerzo: mediano · Estado: hecha*

**72. `asegurar falla { ... }`**
Una forma corta de escribir la prueba "esto tiene que fallar".
Nota al hacerla: después de la llave se puede poner una coma y un texto propio. Igual que `intentar`, no cuenta como falla un `asegurar` de la prueba que no se cumple ni el freno de pasos. También funciona fuera de las pruebas.
*Mirada: agentes, robustez, crítico · Esfuerzo: chico · Estado: hecha*

**73. `simular`: reemplazar un agente en una prueba**
Dentro de una prueba se puede decir "en esta prueba, Vendedor contesta esto". Deja listo el enchufe para probar sin un agente de IA real.
Nota al hacerla: se escribe `simular Vendedor al recibir Pedido como p { ... }` y solo va dentro de una prueba. Vale hasta que termina esa prueba. Lo simulado ve las variables de la prueba (no las puede cambiar), no ve el estado del agente y tiene que cumplir el contrato `responde`. Solo se simula un mensaje que el agente ya recibe. Suma una palabra al lenguaje: `simular`.
*Mirada: agentes · Esfuerzo: mediano · Estado: hecha*

**74. Copias de agentes con nombre único**
No se pueden crear dos copias con el mismo nombre, las copias sobreviven al ida y vuelta por JSON, y el apodo acepta cualquier valor de texto.
Nota al hacerla: dos copias con el mismo nombre son un error en el renglón del segundo `crear`; también en una prueba, si el programa ya había creado esa copia. El nombre después de `llamado` puede ser una cuenta de textos (`"Sucursal " + ciudad`) y no puede estar vacío.
*Mirada: agentes, robustez · Esfuerzo: chico · Estado: hecha*

**75. `de_json(texto, "Pedido")` exige el tipo**
El que recibe datos de afuera puede pedir "esto tiene que ser un Pedido" y recibir un error claro si no lo es.
Nota al hacerla: el segundo valor puede ser un mensaje, un tipo común o una `lista de ...`. Si se pide un mensaje y el texto trae un mapa suelto con esos campos, Mate arma el mensaje con ellos (así llegan los datos de programas que no conocen Mate).
*Mirada: agentes · Esfuerzo: chico · Estado: hecha*

### Tanda 7: agentes que se enteran, nombres y condiciones sin trampas, y probar una carpeta

**76. `enviar` a una lista de agentes**
`enviar Aviso { ... } a [norte, sur]` le manda el mismo mensaje a cada uno.
Nota al hacerla: vale una lista escrita ahí mismo o una variable que guarda una lista de agentes. Primero se revisan todos: si alguno no es un agente o no sabe recibir el mensaje, no sale para ninguno. Una lista vacía no manda nada y no es un error. `preguntar` sigue siendo de a uno, y si se le da una lista el error sugiere recorrerla con `para`.
*Mirada: agentes · Esfuerzo: chico · Estado: hecha*

**77. `al fallar`: que el agente se entere si su `enviar` falló**
Un manejador opcional que recibe el aviso cuando un mensaje enviado no pudo atenderse, para no quedarse esperando para siempre.
Nota al hacerla: se escribe `al fallar como f { ... }` dentro del agente, una sola vez. `f` es un mapa con `motivo` (el texto del error), `mensaje` (lo que había mandado) y `destino` (el agente que falló). Con `al fallar`, la falla queda en manos del que envió y ya no se anota como error del programa; si el propio `al fallar` falla, eso sí se anota. Adentro no va `responder`. No suma palabras al lenguaje (`al` y `fallar` ya existían) y no cambia nada para los agentes que no lo declaran. En `--traza` aparece un renglón nuevo, "X se entera de que Y no pudo atender Z", solo en ese caso.
*Mirada: agentes · Esfuerzo: mediano · Estado: hecha*

**78. Más lugar para las funciones que se llaman a sí mismas**
Hoy se cortan cerca de 120 llamadas. Se sube a unas miles, con un error que nombra la función.
Nota al hacerla: hay lugar para 3.000 llamadas una adentro de la otra, y el error dice cuál fue la última función. Se hizo sin hilos: Mate le pide más lugar a Python solo mientras corre el programa y después lo deja como estaba. Vale con Python 3.12 o más nuevo; con uno más viejo queda el tope de antes (unas 120), porque ahí pedir más lugar puede hacer que Python se caiga. La prueba vieja que comparaba el texto entero del error (`demasiada recursión`) ahora mira cómo empieza.
*Mirada: robustez, crítico · Esfuerzo: chico · Estado: hecha*

**79. Los nombres con mayúscula quedan solo para mensajes y agentes**
`sea Listo = verdadero` va a dar un error que lo explica; y `preguntar Ping a A` va a decir "escribí Ping {}".
Nota al hacerla: vale para variables, funciones, parámetros, estados y las variables de `para`, `como` y `si falla`. El error propone el nombre en minúscula (o `mi_estado` si en minúscula es una palabra de Mate). Un mensaje nombrado sin llaves se avisa antes de correr en cualquier lugar, no solo en `preguntar`. Dos pruebas viejas decían que `var Estado` y `funcion Crear` se aceptaban: se actualizaron esos dos renglones.
*Mirada: robustez · Esfuerzo: chico · Estado: hecha*

**80. `mensaje`, `agente` y `crear` aceptan la llave en el renglón de abajo**
Hoy eso declara un mensaje vacío sin avisar.
Nota al hacerla: `agente` ya lo aceptaba; se sumaron `mensaje` y `crear`. No hay confusión posible, porque un renglón nunca empieza con `{` por otro motivo.
*Mirada: robustez, crítico · Esfuerzo: chico · Estado: hecha*

**81. Aviso de condiciones que no son verdadero o falso**
`si 1 { }` o `verdadero y 1` se avisan antes de correr, y no según los datos del momento.
Nota al hacerla: se avisa lo que está escrito a mano y nunca puede dar verdadero o falso: un número, un texto, una lista, un mapa, `nada`, un mensaje o una cuenta (`x + 1`), en `si`, `mientras`, `asegurar` y a los lados de `y`, `o`, `no`. Una variable que resulta no ser lógica se sigue avisando al correr, con el mismo texto. Tres pruebas viejas usaban `si 1` o `asegurar 1` para mirar el control que se hace al correr: ahora guardan el valor en una variable.
*Mirada: lenguaje · Esfuerzo: chico · Estado: hecha*

**82. Mensaje correcto de `tiene()` con textos**
`tiene("hola", 1)` va a decir que en un texto se busca otro texto, en vez de "no aplica a texto".
Nota al hacerla: si lo buscado es un número, el error además muestra cómo pasarlo a texto. Con algo que no es lista, mapa ni texto dice qué espera y qué recibió.
*Mirada: lenguaje · Esfuerzo: chico · Estado: hecha*

**83. `quitar` bien explicado y la pista de textos solo cuando corresponde**
Documentar que `quitar` saca por valor, y no sugerir "usá texto()" cuando la cuenta no tiene ningún texto.
Nota al hacerla: el README y la guía dicen que `quitar` saca por valor y no por posición; `quitar` sobre un texto sugiere `reemplazar`, y `quitar(mapa, 1)` avisa que las claves son textos. La pista "usá texto()" ya salía solo cuando hay un texto en la cuenta: se agregó la prueba que lo cuida.
*Mirada: lenguaje · Esfuerzo: chico · Estado: hecha*

**84. `para posicion, item en lista`**
Recorrer una lista sabiendo la posición, o un mapa con clave y valor a la vez.
Nota al hacerla: en una lista da la posición (desde 0) y el elemento; en un mapa, la clave y el valor; en un texto, la posición y la letra. Los dos nombres son fijos adentro del bucle, igual que en el `para` común.
*Mirada: lenguaje · Esfuerzo: chico · Estado: hecha*

**85. Errores de `usar` con más pistas**
Prueba agregando `.mate` al nombre y dice desde qué archivo y renglón se trajo el archivo con el error.
Nota al hacerla: si el archivo no aparece, el error sugiere el nombre parecido, avisa si el Bloc de notas lo guardó como `.txt`, o muestra los `.mate` que hay en esa carpeta. El "se trajo con 'usar' desde..." se agrega a los errores de escritura del archivo traído; los que pasan al correr ya nombraban el archivo.
*Mirada: principiante, robustez · Esfuerzo: chico · Estado: hecha*

**86. `a_mapa(mensaje)`**
Convierte un mensaje en un mapa común cuando hace falta recorrerlo.
Nota al hacerla: devuelve una copia: cambiar el mapa no toca el mensaje. Si ya es un mapa lo devuelve igual. Suma una función incluida más, y el tope de unas 12 funciones nuevas de la discusión 3 ya estaba pasado: conviene tratar la mejora 90 antes de agregar otra.
*Mirada: lenguaje, crítico · Esfuerzo: chico · Estado: hecha*

**87. `probar` con varios archivos o una carpeta**
`mate probar mate\ejemplos` corre todas las pruebas y da un total general.
Nota al hacerla: de una carpeta toma los `.mate` que tiene directamente adentro (no entra en subcarpetas). Cada archivo corre aparte, con su nombre arriba; al final va el total y la lista de los que tuvieron problemas. Un archivo sin pruebas dice `(sin pruebas)` y no cuenta como problema. `correr` y `verificar` siguen llevando un solo archivo.
*Mirada: principiante · Esfuerzo: chico · Estado: hecha*

### Tanda 8: consola, ayuda por palabra, archivos, fechas y el tope escrito

**88. Consola interactiva**
Orden `consola` para probar renglones sueltos sin crear un archivo.
Nota al hacerla: los renglones se numeran de corrido (`  1>`), así un error que dice "línea 4" se entiende. Un valor suelto (`2 + 3`) se muestra solo; si queda una llave abierta sigue en el renglón de abajo, y un renglón vacío corta. Solo en la consola se puede volver a declarar un `sea`, un `var`, una función o un agente para corregirlo. Un error no la cierra. Las pruebas no corren ahí (lo dice). Se sale con `salir`.
*Mirada: principiante · Esfuerzo: mediano · Estado: hecha*

**89. Versión 0.3 y sección "Qué cambió"**
Varias mejoras vuelven error cosas que hoy corren. El README va a listar cada regla nueva y cómo corregir un archivo viejo.
Nota: después de la revisión de las tandas 1 a 3 el README ya tiene la sección "Qué cambió y puede frenar un programa viejo". Queda pendiente el cambio de número de versión y mantenerla al día.
Nota al hacerla (tanda 8): Mate pasó a decir 0.3 (`--version`, la ayuda, la guía y el README). La sección "Qué cambió" aclara que junta todo lo que va de la 0.2 a la 0.3 y sumó los renglones de esta tanda. Cada mejora que frene un programa viejo tiene que seguir agregando su renglón ahí.
*Mirada: crítico · Esfuerzo: chico · Estado: hecha*

**90. Un tope para que Mate siga siendo chico**
Dejar escrito el presupuesto: pocas palabras nuevas, unas 12 funciones nuevas, y cada agregado con su renglón en el README y su prueba.
Nota al hacerla: el tope quedó en 40 palabras propias y 40 funciones incluidas, escrito arriba de todo en `mate.py` y en la sección "El tope" del README. Hoy hay 36 palabras y 39 funciones: queda lugar para una sola función más. Las pruebas frenan a quien se pase, y controlan que cada función y cada palabra tenga su renglón en el README, su `ayuda` y una prueba que la use (ese control encontró que `valores`, `mayusculas` y `minusculas` no tenían prueba; ya la tienen).
*Mirada: crítico · Esfuerzo: chico · Estado: hecha*

**91. Leer y escribir archivos de texto**
`leer_archivo` y `escribir_archivo`, solo desde el programa principal, solo dentro de la carpeta del programa y sin poder pisar archivos `.mate` ni `.py`.
Nota al hacerla: `escribir_archivo` reemplaza el archivo entero (no hay "agregar al final": se lee, se junta y se guarda). Además de `.mate` y `.py` tampoco pisa `.bat`, `.cmd` ni `.ps1`. Vale una subcarpeta que ya exista, pero nada de afuera de la carpeta del programa. Los errores son de una clase nueva para `detalle_de`: `"archivo"`. Ojo: `probar` corre el programa antes de las pruebas, así que lo que el programa escribe se escribe igual. No se pudo probar en una Windows de verdad.
*Mirada: lenguaje, crítico · Esfuerzo: mediano · Estado: hecha*

**92. `hoy()` y `ahora()`**
La fecha y la hora. En las pruebas devuelven una fecha fija, para que el resultado sea siempre el mismo.
Nota al hacerla: devuelven textos como se escriben acá, `"21/11/2026"` y `"21/11/2026 14:30"`. Con `probar` son siempre `"01/01/2025"` y `"01/01/2025 12:00"`. No hay cuentas con fechas (restar días, comparar): sería otra mejora. `hoy` y `ahora` dejan de servir como nombre de variable; está anotado en "Qué cambió".
*Mirada: lenguaje, crítico · Esfuerzo: chico · Estado: hecha*

**93. Un solo formato para todos los errores**
Los errores de agentes y los comunes se ven igual, con el archivo y el renglón adelante.
Nota (tanda 8): salteada. Con `correr` ya se ven igual (`archivo:renglón: error: ...`, también los de agentes). Lo que queda distinto es `probar`, que debajo de cada prueba escribe `línea 5: ...` para los comunes y `Roto al recibir Ping (línea 2): ...` para los de agentes. Unificarlo cambia renglones que varias pruebas existentes comparan letra por letra (es el mismo problema de la mejora 63). Hay que decidir primero si esa salida de `probar` se puede cambiar.
Nota al hacerla (tanda 9): se decidió que sí. `probar` escribe los errores de cada prueba igual que `correr`: `archivo:renglón: error: ...`, el renglón señalado debajo y, si lo hay, "cómo se llegó"; los de agentes dicen `archivo:2: error: Roto al recibir Ping: ...`. Una sola función arma ese texto para las dos órdenes. Por dentro (lo que devuelve el intérprete a las pruebas) también quedó uno solo: `línea 2: Roto al recibir Ping: ...` en vez de `Roto al recibir Ping (línea 2): ...`. Se actualizaron las pruebas que comparaban esos renglones. La consola sigue diciendo `línea N: error: ...`, porque ahí no hay archivo.
*Mirada: principiante · Esfuerzo: chico · Estado: hecha*

**94. `ayuda <palabra>`**
`mate ayuda si` o `mate ayuda largo` muestra una explicación corta con un ejemplo, tomada de la tabla única de funciones.
Nota al hacerla: las funciones salen de la tabla única; las palabras tienen su propia tabla, y cada ejemplo es un programa entero que las pruebas corren. `ayuda print` dice que en Mate es `mostrar`, y `ayuda mostar` sugiere la parecida. También anda adentro de la consola. `ayuda correr` (una orden) sigue mostrando la ayuda general.
*Mirada: principiante · Esfuerzo: mediano · Estado: hecha*

### Revisión final (después de la tanda 8)

Revisores independientes probaron las 94 mejoras hechas y encontraron fallas. Lo que se corrigió:

- **Mejora 50**: un texto común con dos puntos y salto de renglón (`"Descripción:\n- yerba"`) ya no se confunde con una ruta de Windows.
- **Mejoras 38 y 72**: una cuenta suelta (`i + 1`) se avisa antes de correr. El error de "renglón que no usa el valor" no se ataja con `intentar` ni cuenta en `asegurar falla`; adentro de `asegurar falla { ... }` una cuenta o una función suelta vale (es lo que se prueba), y un nombre mal escrito no cuenta como la falla esperada.
- **Mejora 67**: "cómo se llegó" termina siempre en el origen real, aunque haya muchas llamadas de por medio.
- **Mejoras 64 y 87**: `probar` con varios archivos y `--traza=archivo` guarda todas las conversaciones, una sección por archivo.
- **Mejoras 48 y 88**: una letra que no se puede leer de una entrada redirigida ya no da un error interno; en la consola un renglón que termina en operador sigue abajo, y sus errores no hablan de "el archivo".
- **Mejora 80**: `si x != crear V` con la llave del bloque en el renglón de abajo volvió a andar.
- **Mejoras 45 y 49**: la guía decía al revés lo de los textos adentro de las llaves.
- **Mejora 94**: `ayuda al fallar` existe; el README aclara que el ejemplo de una función es la forma de llamarla.
- **Mejora 85**: `usar "catalgo"` (sin `.mate`) también sugiere el parecido y avisa del `.mate.txt`; repetir un nombre que vino con `usar` dice de qué archivo viene.
- **Mejora 58**: el error de posición ya no dice "dio 2" cuando el 2 salió de una cuenta con decimales. (No se aceptan decimales como posición: esa idea está descartada.)
- **Mejora 74**: `crear ... llamado` exige un texto; `llamado Sur` sin comillas lo explica; una copia creada por un agente que después falla se deshace con su estado.
- **Mejora 91**: si `escribir_archivo` no puede guardar, el archivo queda como estaba.
- **Mejora 40**: un `sea` en un bloque de adentro de una función, prueba o `al recibir` no tapa una variable `var` del programa.
- **Mejora 75**: `de_json(texto, "lista de Pedido")` y los mensajes anidados se arman desde mapas sueltos.
- **Mejora 71**: `numero("")` es de la clase `"numero"`.
- **Mejoras 24 y 37**: el error del final del archivo señala el último renglón escrito.
- **Mejora 10**: un carácter invisible en el medio de una palabra se avisa como tal.
- **Mejora 21**: `21%`, `si no` separado, `al recibir Pedidos` y `precio = 5` sin declarar dan una pista útil.
- **Antes de correr**: un `al recibir` con un `fallar` condicional y sin `responder` cuenta como "nunca responde"; un tipo que no existe ya no arrastra un segundo error falso.
- **Tope de tamaño**: también vale para `unir`, `texto`, `a_json`, `agregar` y `"{...}"`.
- **Fechas**: comparar dos fechas con `<` es un error en vez de un resultado equivocado.

Lo que se dejó como está, y por qué:

- **Decimales de 10.000 millones para arriba**: no se recortan a 12 cifras para no comerse los centavos de un monto grande. El README ahora lo dice.
- **Un mapa con la clave `agente` (o `tipo` y `campos`)** vuelve de `de_json` como agente o mensaje: son las formas reservadas con las que viajan. El README ahora lo avisa.
- **`usar` trae también los `var`**: una función traída puede necesitarlos. Se corrigió la documentación.
- **El freno de 10.000.000 de pasos** tarda unos 20 segundos en saltar. Bajarlo cortaría programas largos de verdad; queda para discutir.
- **Varios errores juntos de la revisión previa**: se siguen mostrando cuando son independientes (tres mensajes sin declarar son tres errores de verdad). Solo se quitó el que salía en cascada.

### Lo que sigue

**95. Valores por defecto en los parámetros (para más adelante)**
`funcion con_iva(precio, tasa = 0.21)`. Postergada para no agrandar el lenguaje todavía.
Nota al hacerla (tanda 10): hecha. Los parámetros con valor van al final (si no, es un error al leer el programa, que muestra cómo quedaría). El valor se calcula en cada llamada, no una sola vez: puede ser una cuenta y usar los parámetros de antes (`funcion f(a, b = a * 2)`), y no hay sorpresas con listas compartidas. El error de cantidad dice el rango (`con_iva() espera entre 1 y 2 argumento(s) y recibió 3`) y para una función sin valores por defecto quedó letra por letra como estaba. La revisión previa (mejora 59) cuenta el mínimo y el máximo y mira los nombres del valor por defecto. Vale también en las funciones de un agente. No se agregó ninguna palabra.
*Mirada: lenguaje · Esfuerzo: chico · Estado: hecha*

**96. Textos de varios renglones (para más adelante)**
Textos con triple comilla. Van a hacer falta cuando los agentes lleven instrucciones largas.
Nota al hacerla (tanda 10): hecha con tres comillas rectas (`"""`), con las mismas llaves `{...}` y las mismas barras que un texto común. Se quita el renglón de las comillas que abren y el de las que cierran (si no tienen nada más) y la sangría que comparten los renglones escritos y el del cierre: así el texto se escribe prolijo dentro de un bloque, y poniendo el cierre más a la izquierda se conserva la sangría que se quiera. El primer renglón, si va pegado a las comillas, no se mide. Lo que va entre llaves se escribe entero en un renglón, y un nombre mal escrito ahí adentro se señala en su renglón, no en el de las comillas. Sin cierre, el error señala dónde se abrió; la consola sigue leyendo renglones hasta el cierre. Las comillas curvas de Word no abren un texto de varios renglones. Antes tres comillas seguidas eran siempre un error, así que ningún programa que corría cambia.
*Mirada: lenguaje · Esfuerzo: mediano · Estado: hecha*

**97. Contratos que validan valores (para más adelante)**
Rangos (`desde 1`), opciones fijas y valores por defecto en los campos de un mensaje.
Nota al hacerla (tanda 10): la sintaxis va después del tipo, en el mismo renglón y en un orden fijo: `cantidad: numero desde 1 hasta 100`, `prioridad: texto en ["baja", "media", "alta"]` y al final `= valor`. No se agregó ninguna palabra propia: `desde` y `hasta` solo significan algo ahí (siguen sirviendo de nombre) y `en` ya existía. Para las opciones se eligió `en [...]` y no `uno de [...]` porque `de` ya se usa en `lista de`. Los valores de las reglas van escritos a mano (no cuentas ni variables): así se revisan al leer el programa, y una regla que no cierra (`desde 5 hasta 1`, un valor por defecto que no cumple su regla, `desde` en un texto, rango y opciones juntos) es un error en la declaración. `desde`/`hasta` solo en `numero`; `en` solo en `numero` o `texto`. Un campo con valor por defecto puede faltar y toma ese valor también si le dan `nada` (por eso no lleva `?`). Se controla siempre que se arma el mensaje (al crearlo, al cambiarle un campo, con `de_json`) y antes de correr cuando el valor está escrito a mano; el texto es el mismo en los dos casos y dice campo, valor y regla. La clase del error para `detalle_de` es `"contrato"`. Quedó afuera a propósito: rangos de largo para textos y listas.
*Mirada: agentes · Esfuerzo: mediano · Estado: hecha*

**98. Historial de mensajes en las pruebas (para más adelante)**
Poder preguntar dentro de una prueba qué mensajes se mandaron.
Nota al hacerla (tanda 10): es una función incluida, `mensajes_enviados()`, y no una palabra nueva. Devuelve una lista de mapas en el orden de entrega: `numero`, `de`, `a`, `tipo`, `mensaje`, `pregunta`, `conversacion` y `respuesta_a`; con un tipo (`mensajes_enviados("Pedido")`) trae solo esos. `de` y `a` son los nombres como texto, igual que en la traza (el programa es `"(programa)"`): así se comparan con `==` y se muestran sin vueltas. Antes de contestar entrega lo que quedó en la cola, como `asegurar`. Cada prueba arranca con el historial vacío y numera desde 1. Solo existe en las pruebas: escrita en el programa o en un agente es un error antes de correr, y al correr también (una función suelta la puede usar si la llama una prueba). Se eligió un nombre largo para no chocar con variables de programas que ya existen (`historial`, `enviados`). Ojo: con esta, las funciones incluidas son 40 de 40; la próxima obliga a sacar una o a discutir el tope. Con `correr` no se guarda nada.
*Mirada: agentes · Esfuerzo: mediano · Estado: hecha*

**99. Un "sobre" para los mensajes y número de conversación (para más adelante)**
Guardar quién, a quién y en respuesta a qué. Es preparación para conectar programas entre sí; no se programa ahora.
Nota al hacerla (tanda 10): sin sintaxis nueva. Cada entrega lleva su sobre: número, quién, a quién, número de conversación y, si es la respuesta a un `enviar`, a qué mensaje contesta. Una conversación empieza cada vez que el programa (o una prueba) manda algo; lo que los agentes mandan mientras atienden, sus respuestas y los avisos de `al fallar` siguen en la misma, y un `enviar` a varios es una sola. Se ve en `--traza`, al final de los renglones sin sangría: `(conversación 2, en respuesta al 4)` (los de más adentro son de la conversación del renglón que los contiene, y no lo repiten), y en `mensajes_enviados()` (mejora 98). Cambia el formato de la traza: está en "Qué cambió", y hubo que actualizar las pruebas que la comparaban letra por letra. Sin `--traza` ningún programa muestra nada distinto. El programa no puede leer el sobre mientras corre (solo las pruebas): eso se decidirá cuando se conecten programas entre sí (mejora 100).
*Mirada: agentes · Esfuerzo: mediano · Estado: hecha*

**100. Conexión con modelos de IA y con la red**
Al principio quedó afuera: requería claves pagas que el dueño todavía no había decidido usar. El dueño pidió hacerla.
Nota al hacerla (tanda 11): una función incluida, `consultar_ia(instrucciones, pregunta)`, que le pregunta a Claude (de Anthropic) y devuelve el texto. No hay un "agente de IA" especial: un agente común la llama dentro de su `al recibir` y responde con su mensaje con contrato de siempre, así que todo lo demás (contratos, `preguntar`, traza, pruebas) sigue igual. Solo biblioteca estándar (`urllib`), y usa el proxy del sistema. La clave se lee de la variable de entorno `ANTHROPIC_API_KEY` y de ningún otro lado: no va en el programa ni en un archivo, y no aparece en errores ni en la traza. El modelo es `claude-opus-5-5` y se cambia con `MATE_MODELO`. Simulado: con `probar` nunca se sale a la red; la prueba fija la respuesta con `simular_ia("...")` (o una lista, una por consulta), y si no, vale el tercer valor opcional de `consultar_ia`, que es su respuesta preparada (la misma idea que el segundo valor de `leer`). Para correr sin clave está `--ia-simulada` (da las respuestas preparadas) y `--ia-simulada=respuestas.txt` (un renglón por respuesta: `lo que trae la pregunta => lo que contesta`). Llegar a la IA sin respuesta simulada es un error claro. Los errores (sin clave, clave inválida, sin crédito, límite de uso, tope de gasto, modelo que no existe, servicio saturado, sin red, certificado, espera de más de 3 minutos, respuesta cortada, respuesta frenada por un filtro) están en castellano, se atajan con `intentar` y su clase es `"ia"`. Si la IA está saturada o se corta la red se reintenta dos veces. Freno propio: 50 consultas de verdad por corrida (son pagas), que saca `--sin-limite`. Se pide además el respaldo de Anthropic para cuando un filtro frena al modelo (`fallbacks`), y si la cuenta no lo acepta se sigue sin él. **El tope de funciones pasó de 40 a 42**: el cupo estaba completo y estas dos no reemplazan a ninguna; si al equipo no le cierra, lo que hay que discutir es `simular_ia` (se podría reemplazar por el archivo de respuestas). Quedó afuera a propósito: conversaciones con memoria (cada consulta es suelta), que la IA devuelva un mensaje con contrato ya armado (hoy devuelve texto y el agente arma el mensaje; se puede pedir JSON en las instrucciones y usar `de_json`), que la IA use herramientas, y conectar programas de Mate entre máquinas. **Importante: no se probó contra el servicio real**, porque no había clave en el entorno donde se programó. Lo que se probó es el camino completo con respuestas armadas (pedido, encabezados, errores y reintentos, con `urllib` simulado y contra un servidor de mentira en la misma máquina). La forma del pedido y de la respuesta se tomó de la documentación vigente de Anthropic, pero la primera consulta de verdad la tiene que hacer el dueño con su clave.
*Mirada: principiante · Esfuerzo: grande · Estado: hecha*

## Lo que vino después de las 100

Con las 100 hechas, el dueño pidió un tercer objetivo para Mate: **que aprenda de sus
errores**. Que los agentes mejoren con el uso, y que quede anotado lo que sale mal. Estas
son las mejoras de esa etapa (versión 0.4). Siguen las reglas de siempre: un solo archivo,
sin dependencias, palabras y errores en castellano, y Mate chico.

Dos decisiones valen para las tres primeras (101 a 103):

- **Solo `correr` toca el disco.** Con `probar` no se lee ni se escribe memoria, bitácora ni
  lecciones: cada prueba arranca limpia. Y un programa que no usa nada de esto corre igual
  que en la 0.3 y no crea ningún archivo.
- **Los archivos son del dueño.** Quedan al lado del programa, se abren con el Bloc de notas,
  no salen nunca por la red y, si alguien los edita mal, Mate avisa en vez de romperse o de
  pisarlos.

**101. Memoria de agente (`estado recordado`)**
Que un agente no arranque de cero cada vez: marcar parte de su estado para que se guarde al terminar el programa y vuelva en la próxima corrida.
Nota de lo decidido: se escribe `estado recordado atendidos = 0`. `recordado` no es una palabra propia (las palabras siguen siendo 36 de 40): solo significa algo después de `estado` y antes de un nombre, así que `estado recordado = 5` y una variable llamada `recordado` siguen andando. Se guarda en `programa.memoria.json`, al lado del programa: un JSON con sangría, por agente, con una nota adentro que dice qué es. Cada agente declarado tiene lo suyo, y también cada copia con nombre (`crear ... llamado "Centro"`); una copia sin nombre no recuerda (su número depende del orden en que se crean) y Mate lo avisa una vez. Lo recordado le gana al valor que le da `crear`, que pasa a ser solo el de la primera vez. Se recuerdan datos (números, textos, lógicos, listas, mapas y mensajes); un agente o una función no, con aviso. Si el tipo guardado no coincide con el del programa, aviso y valor inicial; lo mismo si un mensaje guardado ya no cumple su contrato. Se guarda también si el programa termina con error o con Ctrl+C, y se escribe en un archivo provisorio que después reemplaza al bueno, así nunca queda a medio escribir. `--olvidar` (solo con `correr`) arranca de cero y deja las lecciones. Un archivo que no se entiende (JSON roto, forma rara) frena la corrida con un error que dice el renglón y cómo salir: se prefirió eso a seguir con valores iniciales y pisar al terminar lo que el dueño había editado. Quedó afuera a propósito: recordar variables del programa principal (para eso ya están `leer_archivo` y `escribir_archivo`), dos corridas a la vez del mismo programa (gana la que termina última) y un historial de valores anteriores.
*Mirada: agentes · Esfuerzo: mediano · Estado: hecha*

**102. Bitácora de errores**
Que las fallas de un agente queden anotadas solas, para poder mirar después qué viene saliendo mal.
Nota de lo decidido: solo la llevan los programas que tienen algún `estado recordado` o que usan lecciones (en el programa o anotadas con `corregir`); los demás no crean nada. Va a `programa.bitacora.txt`: texto común, un renglón por falla con `fecha | agente | qué pasó | qué mensaje atendía | motivo`, y arriba unos renglones con `#` que explican qué es. Se anota cuando un agente falla al atender un mensaje, cuando la IA no le contesta, cuando un mensaje o una respuesta no cumple el contrato y cuando el agente ataja un error con `intentar` (esas fallas antes no las veía nadie). El mismo error no se anota dos veces para el mismo agente; si pasa por dos agentes (uno falla, el otro lo ataja), queda un renglón por cada uno. Guarda las últimas 200. La clave de la IA no queda escrita: los errores ya venían sin ella, y además cada renglón pasa por el mismo filtro antes de guardarse. La orden `bitacora programa.mate` la resume: cuántas, por agente, qué pasó, los motivos más repetidos y las últimas cinco; los renglones que alguien editó a mano y no se entienden se cuentan aparte. Quedó afuera a propósito: anotar lo que falla en el programa principal fuera de los agentes (eso ya se ve en pantalla), niveles o filtros por fecha, y cualquier envío de la bitácora a otro lado.
*Mirada: agentes · Esfuerzo: mediano · Estado: hecha*

**103. Lecciones**
Que el dueño corrija a un agente y el agente no repita el error.
Nota de lo decidido: una lección es un texto corto con fecha, guardado en la memoria del agente. Se anota de dos maneras: desde la línea de comandos, sin tocar el programa (`corregir programa.mate Mostrador "..."`), o desde el propio agente con `aprender("...")`. `lecciones programa.mate` las lista numeradas y `--borrar=2` (o `--borrar=todas`) las saca. Dentro de un agente, `lecciones()` devuelve las suyas como lista de textos. `consultar_ia()` dentro de un agente con lecciones las agrega solas al final de las instrucciones, bajo el título "LECCIONES APRENDIDAS", numeradas; con `--traza` se ve un renglón por lección. Una copia con nombre usa las del agente del que es copia y además las suyas. Lo que consulta el programa principal va sin lecciones. Topes, porque viajan en cada consulta y cada consulta se paga: 20 por agente y 300 letras cada una; al pasarse de cantidad se olvida la más vieja con aviso, y una más larga no se anota (cortarla la dejaría sin sentido). La misma lección no se anota dos veces. Si el agente falla mientras atiende, lo que aprendió en ese mensaje se deshace, igual que su estado. En las pruebas ningún agente tiene lecciones: se fijan con `aprender("...", Mostrador)` y se leen con `lecciones(Mostrador)`, y `consultas_ia()` devuelve lo que se le consultó a la IA (agente, instrucciones completas, pregunta y respuesta). **El tope de funciones pasó de 42 a 45** (`aprender`, `lecciones` y `consultas_ia`): si hay que achicar, la candidata es `consultas_ia`, que solo sirve en las pruebas. `corregir`, `lecciones` y `bitacora` son órdenes de la línea de comandos, no del lenguaje. Quedó afuera a propósito: que la IA se escriba sus propias lecciones (se decidió que las anota el dueño o el programa, que son quienes saben qué estuvo mal), lecciones compartidas entre agentes distintos, y editar una lección (se borra y se anota de nuevo). Ojo: una lección es texto que se le suma a las instrucciones; la IA la tiene en cuenta, pero no es una garantía. Lo que tiene que cumplirse siempre va en el programa. Como la mejora 100, esto se probó con la IA simulada y con respuestas armadas, no contra el servicio real.
*Mirada: principiante · Esfuerzo: grande · Estado: hecha*

### Segunda parte: que el lenguaje aprenda de quien lo usa

Las tres de arriba hacen que aprendan los agentes. Estas cinco son para que mejore Mate: que
quede anotado en qué se traba la persona, para que después un equipo (de gente o de agentes)
pueda arreglar los mensajes que no alcanzan. Las tres últimas salieron del uso real del dueño
en PowerShell y el Bloc de notas. Decisiones que valen para todas:

- **Nada sale de la computadora.** El registro es un archivo local; Mate no lo manda. Para
  compartirlo, el dueño copia el texto que arma `informe --para-mejorar`.
- **Sin datos de la persona.** No se guarda el programa ni el renglón del error, y el mensaje
  pasa por un filtro que tapa textos, nombres, archivos, rutas y claves.
- **No cambia ningún resultado.** No muestra nada nuevo en pantalla, no toca la carpeta del
  programa, y si no puede escribir sigue como si nada.

**104. Registro de errores de uso**
Que cada error que Mate le muestra a la persona deje un renglón anotado, para saber cuáles son los más comunes y cuáles mensajes no ayudaron.
Nota de lo decidido: va a `errores_de_uso.txt`, al lado de `mate.py` (no al lado del programa: es de Mate, no de un programa), en texto común con unos renglones `#` arriba que explican qué es y cómo apagarlo. Cada renglón: `fecha | versión | orden | qué error fue | con o sin sugerencia | cuántas veces seguidas | mensaje tapado`. Se anota **un renglón por corrida que falla**: el primer error que vio la persona, y cuántos más hubo; así "se repitió seguido" es fácil de ver y el archivo no se llena con una sola corrida. La categoría ("qué error fue") es la etapa (al escribir la orden, al leer el programa, antes de correr, al correr, en la consola, por dentro de Mate) más el arranque del mensaje ya tapado y sin números; los errores de la línea de comandos más comunes tienen un nombre fijo (orden que no existe, opción que no existe, falta el archivo, no está el archivo, comando pegado dos veces). Se prefirió eso a ponerle un código a cada uno de los cientos de mensajes: no agrega nada que mantener, y si un mensaje se reescribe, la versión anotada en el renglón dice de cuál se habla. El filtro tapa: la clave de la IA y lo que tenga forma de clave, direcciones y correos, el nombre de usuario, lo que la persona escribió en la orden (`<dato>`), los textos entre comillas (`"<texto>"`), los nombres entre comillas simples que no sean palabras de Mate (`'<nombre>'`), archivos, rutas (hasta el final de la frase, porque una carpeta puede tener espacios), opciones que no existen y números de tres cifras o más. Lo que el programa dice con `fallar` o `asegurar` es texto de la persona: no se guarda, solo queda "el programa cortó con 'fallar'". Si el mismo error (misma categoría, misma orden) vuelve a salir dentro de los 30 minutos, el renglón dice "2 veces seguidas", "3 veces seguidas"...: es la señal de que el mensaje no alcanzó. Guarda los últimos 500. Solo anota cuando Mate se corre desde la línea de comandos: usado como módulo (`mate.main([...])`) no anota, dentro de una corrida de pytest tampoco, y **con la orden `probar` nunca** (es la regla de la 0.4: `probar` no toca nada en el disco). En la consola anota cada error que muestra. Se apaga con la variable `MATE_SIN_REGISTRO=1` o con `--sin-registro`. Un renglón editado a mano que no se entiende no rompe nada: se saltea, se cuenta aparte y no se pisa. Quedó afuera a propósito: mandar el registro a algún lado, anotar las corridas que salen bien (no se sabe entonces si entre dos fallas iguales hubo una buena), anotar todos los errores de una corrida, y avisar en pantalla cada vez que se anota (cambiaría lo que muestra un programa que falla; está dicho en `ayuda` y en el README). Ojo: los nombres que un mensaje trae sin comillas (el de un mensaje, el de un campo) pueden quedar; el README lo dice y pide leer antes de compartir.
*Mirada: equipo que mantiene Mate · Esfuerzo: mediano · Estado: hecha*

**105. La orden `informe`**
Que el registro se pueda leer sin abrir el archivo, y que sirva para pedir mejoras.
Nota de lo decidido: `informe` muestra desde cuándo hay datos y de qué versiones, los diez errores más frecuentes con su último mensaje, los que se repitieron seguido (hasta cuántas veces, y cuántas repeticiones en total), cuántos traían sugerencia y los más frecuentes que no traían ninguna, y con qué orden pasaron. `informe --para-mejorar` arma un texto para copiar y pegarle a un asistente o a un equipo de agentes: qué es Mate, el mismo resumen, y tres preguntas concretas (qué cambiar para que se resuelva al primer intento, con el mensaje nuevo escrito; cuál arreglar primero; cuáles son en realidad problemas de la documentación), más las reglas que no se negocian (chico, un archivo, mismo resultado, cada cambio con su prueba). `informe --borrar` borra el registro. "Sugerencia" quiere decir que el mensaje traía un "¿quisiste decir...?" o el comando bien escrito; no cuenta los consejos que muchos mensajes ya traen en su texto. `--borrar` sola es nueva (antes siempre llevaba `=número`, para las lecciones) y fuera de `informe` sigue siendo un error. Son tres renglones más en la tabla de órdenes y dos opciones (`--para-mejorar`, `--sin-registro`); no se agregó ninguna palabra ni función al lenguaje. Quedó afuera a propósito: filtros por fecha o por orden, exportar a otro formato, y que Mate le mande el pedido a la IA por su cuenta (lo copia el dueño, que así ve lo que comparte).
*Mirada: equipo que mantiene Mate · Esfuerzo: mediano · Estado: hecha*

**106. El comando pegado dos veces**
En PowerShell se pega el comando dos veces en el mismo renglón (`correr mio.matepython mate\mate.py correr mio.mate`, `--trazapython ...`) y Mate contestaba que `correr` lleva un solo archivo, o que no conoce la opción `--trazapython`.
Nota de lo decidido: antes de mirar las opciones, Mate se fija si lo que recibió es el mismo comando repetido (dos o más veces) y pegado sin espacio; si es así dice "parece que el comando se pegó dos veces en el mismo renglón. Escribilo una sola vez:" y abajo el comando entero, con `python mate\mate.py` adelante tal como se escribió y los nombres con espacios entre comillas. Si lo pegado son dos comandos distintos (uno termina en `python` y sigue `mate.py`), muestra el último. En la consola de Mate, un renglón que es el mismo texto dos o tres veces seguidas (`sea x = 1sea x = 1`, `ayuda agenteayuda agente`) da el mismo aviso con el renglón una sola vez, y no corre. Eso último cambia algo: `mostrar(1)mostrar(1)` antes corría dos veces en la consola; se aceptó porque nadie lo escribe así a propósito y está en "Qué cambió". De paso, un comando de PowerShell escrito adentro de la consola de Mate dice que eso va en PowerShell. Solo se mira el caso exacto (el mismo texto repetido): no se intenta adivinar otros pegados.
*Mirada: principiante · Esfuerzo: chico · Estado: hecha*

**107. Tres comillas de más**
Al pegar un bloque dentro de otro queda una cantidad impar de `"""` y el error solo decía que al texto le falta el cierre, señalando el final del archivo.
Nota de lo decidido: cuando un texto de tres comillas queda sin cerrar y en el archivo hay una cantidad impar de juegos de tres comillas (tres o más), el mismo error sigue con: cuántos hay, en qué renglones, que van de a pares y por eso sobra o falta uno, cuál queda sin pareja leyendo de arriba para abajo, y que el culpable puede estar más arriba. Con uno solo (falta el cierre y nada más) el mensaje es el de siempre. La cuenta es simple, sobre el texto del archivo: cuenta también las `"""` que estén en un comentario. Quedó afuera a propósito: adivinar cuál es el juego que sobra (no se puede saber) y el caso de cantidad par mal apareada, que da otro error.
*Mirada: principiante · Esfuerzo: chico · Estado: hecha*

**108. La pantalla de PowerShell adentro del archivo**
Un archivo `.mate` cuyo primer renglón es `python mate\mate.py correr ...` o `PS C:\Users\...>`: se pegó el comando, o la pantalla entera, adentro del programa, y el error era "carácter inesperado".
Nota de lo decidido: antes de leer el programa, Mate mira el primer renglón escrito. Si empieza como la pantalla de PowerShell (`PS C:\...>`) o es un comando (`python ... mate.py`, `py ... mate.py`, `mate correr ...`, `notepad ...`, `cd carpeta`), el error dice que ese renglón no es de Mate, que se pegó adentro del archivo, y qué hacer en el Bloc de notas. Vale también para los archivos traídos con `usar`. Solo se mira el primer renglón escrito: más abajo podría ser un texto de varios renglones que habla de PowerShell a propósito.
*Mirada: principiante · Esfuerzo: chico · Estado: hecha*

### Tercera parte: que deje de ser "lento y chico" (versión 0.5)

Al comparar Mate con Python o JavaScript, lo primero que se le anotó en contra fue que es
lento y chico: no sirve para programas grandes, y lo que no trae no se le puede sumar. Estas
dos mejoras van contra eso sin agrandar el lenguaje: no se agregó ninguna palabra ni ninguna
función incluida (con estas dos seguían siendo 36 de 40 y 45 de 45; las tres funciones
nuevas de la 0.5 llegaron después, con la cuarta parte).

**109. Un intérprete más rápido**
Que los programas corran bastante más rápido sin que cambie nada de lo que hacen.
Nota de lo decidido: primero se escribió el medidor (`mate/pruebas/velocidad.py`: cinco programas típicos, y de cada uno la corrida más rápida) y se midió la 0.4 antes de tocar nada: bucle con cuentas 1,763 s; llamadas a funciones 0,508 s; listas y mapas 0,499 s; textos 1,003 s; mensajes entre agentes 0,252 s (Python 3.13). Con cProfile se vio que el tiempo no se iba en las cuentas sino en el propio intérprete: por cada valor y cada renglón recorría una cadena de "si es esto, si es aquello" (una cuenta estaba en el lugar 15 de esa cadena) y hacía dos o tres llamadas de Python de más. El cambio: cada sentencia y cada expresión se "arma" una sola vez, la primera vez que se usa, y queda convertida en una función de Python que ya sabe qué hacer (el árbol del programa pasa a funciones encadenadas; el cuerpo de una función de Mate se arma en su primera llamada). Además: las cuentas de todos los días (enteros que no son gigantes, decimales, comparaciones) se resuelven sin pasar por todos los controles, y dan exactamente lo mismo; un `devolver`, un `romper` o un `continuar` ya no cuestan una excepción de Python; un bloque que no declara nada (`sea`, `var` o una función) no crea su propio entorno; los parámetros y la variable de un `para` se anotan sin controles repetidos; y cada función incluida pasa por un envoltorio en vez de dos. Medido al final, las dos versiones en la misma computadora y en el mismo momento (Python 3.13, la más rápida de 7 corridas, 0.4 → 0.5): bucle con cuentas 1,687 → 0,310 s (5,43 veces); llamadas a funciones 0,405 → 0,140 s (2,90 veces); listas y mapas 0,394 → 0,189 s (2,09 veces); textos 1,152 → 0,879 s (1,31 veces); mensajes entre agentes 0,262 → 0,180 s (1,46 veces); en total 3,901 → 1,698 s (2,30 veces). Con Python 3.11, la más rápida de 5: 6,92; 3,24; 2,30; 1,64 y 1,54 veces. **La meta era el doble en bucles y llamadas, y se cumplió; en textos y en mensajes entre agentes no se llegó al doble.** En textos casi todo el tiempo es `lista = agregar(lista, x)` con una lista de 20.000 elementos, que copia la lista entera en cada vuelta: es el precio de que una copia nunca cambie el original, y no se tocó. En los mensajes, el tiempo está en lo que Mate controla por cada mensaje (el contrato, la foto del estado por si el agente falla, que la respuesta no lleve funciones), que tampoco se tocó. Cómo se comprobó que nada cambió: pasan las pruebas que ya había, y además se corrieron 175 comparaciones de la 0.4 contra la 0.5 (todos los ejemplos con `correr`, `correr --traza`, `probar` y `verificar`, y unos cuarenta programas armados para molestar: errores en expresiones de varios renglones, el freno de pasos, recursión sin fin, `romper` y `devolver` fuera de lugar, números gigantes) mirando salida, errores y código de salida: ninguna diferencia. La cuenta de pasos es la misma (hay una prueba que fija 788 pasos para un programa, el número que daba la 0.4). Dos pruebas viejas se cambiaron porque rompían a propósito una función interna que ya no existe (`_ejecutar`); ahora rompen otra. Lo único que se movió: con un Python anterior al 3.12 hay lugar para unas 180 llamadas una adentro de la otra en vez de unas 120, porque cada llamada de Mate gasta menos niveles de Python. Quedó afuera a propósito: resolver de antemano dónde está cada variable (habría que rehacer cómo se revisan los nombres, y un error ahí cambia resultados), que `agregar` no copie (rompería "modificar una copia no toca el original") y traducir el programa a código de Python (dejaría de ser un intérprete que se entiende leyéndolo).
*Mirada: quien corre programas largos · Esfuerzo: grande · Estado: hecha*

**110. Puente a Python (`usar python`)**
Que lo que Mate no trae se pueda sumar desde afuera, con funciones escritas en un archivo de Python que está al lado del programa, sin tocar el intérprete.
Nota de lo decidido: se escribe `usar python "ayudas.py"` y después `ayudas.raiz(144)`: el nombre del archivo, un punto y la función. Se eligió esa forma (y no traer las funciones sueltas, como hace `usar` con un `.mate`) porque así se ve de dónde viene cada una, no chocan con los nombres del programa, y `verificar` no necesita ejecutar el Python para saber que el nombre existe. `python` no es una palabra propia: solo significa algo después de `usar` (las palabras siguen siendo 36). El archivo tiene que estar en la carpeta del programa o en una de adentro (ni `..`, ni rutas completas, ni un acceso directo que lleve afuera), y llamarse como una variable de Mate, porque ese nombre es el que se escribe después. Se ven las funciones escritas ahí con `def` que no empiezan con guion bajo; lo que el archivo importa no se ve. Solo cruzan números, textos, verdadero/falso, nada, listas y mapas, y van y vuelven copiados, para que el Python no pueda cambiarle una lista al programa por atrás; un mensaje hay que pasarlo con `a_mapa`, y si vuelve otra cosa (un conjunto, una fecha de Python, un diccionario con claves que no son textos, infinito) el error dice qué volvió y cómo convertirlo. Un error dentro del Python llega como un error de Mate con el renglón del `.mate`, dice el renglón del `.py`, una explicación en castellano de los doce errores más comunes y lo que dijo Python tal cual (eso viene en inglés y no se puede traducir todo); se ataja con `intentar` y su clase es `"python"`. También si el archivo falla apenas se lo abre, o si quiere cerrar el programa con `exit`. Una función de Python puede ir sola en un renglón (puede estar guardando algo). Antes de correr, Mate avisa si el archivo no está (con el nombre parecido, o el `.py.txt` del Bloc de notas), si Python no lo puede leer, y si el programa pide una función que el archivo no tiene; para eso lee el `.py` sin ejecutarlo. Mate no deja nada al lado del programa: no se arma la carpeta `__pycache__`. En la consola, repetir el `usar python` trae el archivo de nuevo, para probar una corrección. Lo que dice el Python no se guarda en el registro de errores de uso (es texto de la persona, como el de `fallar`). **El riesgo, dicho en todos lados** (README, `ayuda python`, `ayuda`, `guia`, el ejemplo y su `.py`): ese Python corre con todos los permisos de la computadora, también con `probar`, así que solo hay que usar archivos propios o de confianza. Ejemplo: `ejemplos/09_con_python.mate` con `ayudas.py`. Quedó afuera a propósito: pasar agentes, mensajes o funciones de Mate al Python (y que el Python llame a Mate); que el `.py` importe a otro `.py` de la misma carpeta (no se toca por dónde busca Python); instalar paquetes desde Mate; un freno para el Python (no hay forma segura de cortarlo desde adentro: se corta con Ctrl+C); y deshacer entre prueba y prueba lo que el `.py` guarde en sus variables.
*Mirada: quien necesita algo que Mate no trae · Esfuerzo: mediano · Estado: hecha*

### Cuarta parte: datos de verdad y charla por teclado (versión 0.5)

Lo otro que se le anotó en contra a Mate es que lo que hace "se puede hacer en Python con más
trabajo": la ventaja tiene que ser la facilidad. Estas tres mejoras apuntan a eso: que el
dueño de un negocio pueda poner su propia lista de precios al lado del programa y charlar con
su agente, sin aprender nada de archivos ni de codificaciones.

**111. Leer una planilla: `leer_tabla`**
Que un programa pueda usar la lista de precios que el dueño ya tiene en Excel, guardada como CSV, sin que tenga que saber de separadores, codificaciones ni de cómo se escriben los números.
Nota de lo decidido: `leer_tabla("precios.csv")` devuelve una lista con un mapa por fila; las claves son los títulos de la primera fila, tal cual están escritos (no se pasan a minúscula ni se les sacan las tildes: lo que se ve en la planilla es lo que se escribe en el programa, y si no coincide el error de "no tiene un campo" ya sugiere el parecido). El separador se decide mirando la fila de títulos: punto y coma, coma o tabulación, el que más aparezca fuera de las comillas; en el empate gana el punto y coma, que es lo que usa Excel en la Argentina. Se respeta el renglón `sep=;` que a veces pone Excel. La codificación la resuelve lo mismo que ya leía los `.mate` (UTF-8 con o sin marca, ANSI de Windows, "Unicode"). Una celda escrita como número llega como número, también a la argentina (`3.500,50`, `$ 3.500`, `3,5`). Una decisión discutible: **en una planilla `3.500` es tres mil quinientos**, aunque `numero("3.500")` siga dando 3,5 (ahí manda cómo se escribe un número en Mate; en una planilla argentina el punto es de los miles). Los códigos que empiezan con cero (`00123`) quedan como texto, para no perderles los ceros. Una celda vacía es `""` y no `nada`, para que mostrarla no escriba "nada". Los renglones en blanco y los `;;;` que deja Excel se saltean. Errores: archivo que no está (dice en qué carpeta lo buscó y sugiere el parecido), fila con columnas de más o de menos (dice el renglón del archivo, cuántas tiene, cuáles son los títulos y qué dice el renglón), archivo vacío, columna sin título, dos columnas con el mismo título, y un `.xlsx` sin convertir (explica el "Guardar como"). Una planilla con solo los títulos da una lista vacía. Como `leer_archivo`, solo desde el programa principal y en la carpeta del programa. Quedó afuera: leer el `.xlsx` directamente (habría que traer una biblioteca, y Mate es un solo archivo sin instalar nada), elegir la hoja, y escribir tablas.
*Mirada: quien tiene sus datos en Excel · Esfuerzo: mediano · Estado: hecha*

**112. Anotar en un archivo: `agregar_a_archivo`**
Que un programa pueda ir anotando pedidos o consultas, un renglón por vez, sin tener que leer el archivo entero y guardarlo de nuevo.
Nota de lo decidido: `agregar_a_archivo("pedidos.txt", texto)` suma el texto como un renglón al final (le pone el salto si no lo trae) y crea el archivo si no existe, con la marca para que el Bloc de notas muestre bien las tildes. Mismos cuidados que `escribir_archivo` (carpeta del programa, programa principal, no pisa programas). Si el archivo existente está en ANSI o en "Unicode", se guarda entero de nuevo en UTF-8 en vez de mezclar codificaciones. **Con `probar` no toca el disco**: lo agregado queda en la memoria de esa prueba, `leer_archivo()` y `leer_tabla()` lo ven (el archivo como está en el disco más lo agregado), y se descarta al terminar la prueba. `escribir_archivo` se dejó como estaba (con `probar`, lo que escribe el programa principal se escribe), para no cambiarle el comportamiento a los programas que ya existen.
*Mirada: quien quiere que quede anotado · Esfuerzo: chico · Estado: hecha*

**113. Charla por teclado que se puede probar y cortar: `simular_teclado` y Ctrl+C**
Que se pueda charlar con un agente desde el teclado, probar esa charla sin teclear, y cortarla sin que aparezca un error.
Nota de lo decidido: no se inventó nada para preguntar: `leer("Cliente:", "chau")` ya existía, y una charla es un `mientras` con un `leer` adentro que sale con una palabra (la respuesta preparada es esa palabra, así sin teclado termina sola). Lo que faltaba eran tres cosas. Una: `simular_teclado(["hola", "chau"])`, solo dentro de una prueba, fija lo que se "teclea", un texto por cada `leer()` en orden; cuando se acaban, `leer()` da su respuesta preparada, y si no tiene, el error dice cuántos `leer()` hubo y cuántos textos había. Dos: Ctrl+C mientras `leer()` espera ya no es un error con número de línea y código 130: el programa termina ahí con un aviso corto y código 0, y la memoria de los agentes se guarda igual (Ctrl+C en cualquier otro momento sigue como antes). Tres: `leer()` sin teclado disponible (entrada cerrada) usa la respuesta preparada en todos los casos, en vez de poder fallar por dentro. Las tildes y la ñ ya andaban en la ventana de PowerShell (Python lee la consola de Windows en Unicode); lo que no se puede arreglar desde Mate es PowerShell 5.1 cuando se le pasa texto con `|`, y está dicho en el README. **El tope de funciones pasó de 45 a 48** (`leer_tabla`, `agregar_a_archivo`, `simular_teclado`); las tres se pueden tapar con un nombre propio, para que un programa de antes que las usara como nombre siga corriendo. El ejemplo que junta todo es `ejemplos/10_mostrador_mayorista.mate`, con su `precios.csv`. Quedó afuera: una palabra propia para la charla (`charlar con Mostrador`) y que el agente lea el teclado él mismo; se prefirió no agrandar el lenguaje y que siga valiendo que un agente nunca frena a los demás.
*Mirada: quien atiende un mostrador · Esfuerzo: mediano · Estado: hecha*

### Quinta parte: que se le pueda confiar la atención a un agente con IA (versión 0.5)

Lo tercero que se le anotó en contra a Mate: "lo que hace Mate se puede hacer en Python con
más trabajo". Es cierto para casi todo, y por eso estas tres mejoras apuntan a lo que en
Python **no** viene hecho y a un dueño de negocio le importa más que nada: poder confiar en
lo que su agente le dice a un cliente, saber cuánto gasta, y corregirlo sin programar. No se
agregó ninguna palabra ni ninguna función incluida (siguen siendo 36 de 40 y 48 de 48).

**114. Frenos para la IA**
Que el dueño declare, dentro del agente y en castellano, qué no puede decir la IA, y que sea Mate (no la IA) el que lo compruebe sobre cada respuesta antes de devolverla.
Nota de lo decidido: dentro del agente va un bloque `frenos { ... }` con una regla por renglón: `precios` (los importes permitidos), `prohibido` (una lista de textos), `largo` (letras), `reserva` (el texto que se devuelve en lugar de una respuesta mala) y los dos topes de la mejora 115. `frenos` **no es una palabra reservada**: solo significa esto dentro de un agente y seguida de una llave (como `recordado` después de `estado`), así que un programa que la usaba de nombre sigue igual. El valor de cada regla es una expresión que ve el estado y las funciones del agente y se calcula en cada consulta, para que `precios: solo_precios(filas)` siga a la lista si cambia. Cuando una respuesta rompe una regla, Mate consulta **una** vez más con la misma pregunta y un aviso que dice qué regla rompió; si la vuelve a romper (o ese segundo intento falla), `consultar_ia()` devuelve la `reserva`. Por eso `reserva` es obligatoria si hay una regla que mira la respuesta (se avisa antes de correr). Cada freno que salta se ve en `--traza`, queda en la bitácora (qué regla, qué pregunta y qué había contestado la IA) y, en una prueba, en dos campos nuevos de `consultas_ia()`: `freno` y `devuelto` (solo aparecen si el agente tiene frenos, para no cambiarle nada a las pruebas que ya existen). **El freno de precios, que es el delicado:** cuenta como importe un número con `$` adelante o atrás, con la palabra "pesos", con "mil" o "millones" en el medio, o suelto justo después de "sale", "cuesta", "vale", "precio" o "cobramos" si es de 100 o más. `3.500` es siempre tres mil quinientos (el punto es de los miles); `3,500` se acepta si 3,5 o 3500 está permitido. Las cantidades, los teléfonos, las fechas, los porcentajes y los números sueltos en otra frase no se miran: **ante la duda se prefirió frenar de menos**, porque un freno que tapa respuestas buenas se termina apagando. Queda dicho en el README lo que se le escapa: importes escritos con letras, "te lo dejo en 4000", y promesas dichas con otras palabras. `precios` acepta también la tabla entera (valen todos sus números, incluido el stock): es más cómodo y más flojo, y el ejemplo muestra la forma estricta, con la columna de precios sola. `prohibido` no distingue mayúsculas ni tildes y busca desde el comienzo de una palabra ("descuento" frena "descuentos"). Errores cuidados: regla que no existe (con el nombre parecido), regla repetida, bloque vacío o repetido, valor de otro tipo (antes de correr si está escrito, al consultar si se calcula), y `consultar_ia()` adentro de los propios frenos. Ejemplo: `ejemplos/11_mostrador_con_frenos.mate`. Quedó afuera a propósito: frenos para consultas hechas desde el programa principal o al calcular el estado inicial (ahí no hay un agente atendiendo), una regla de "solo hablá de estos temas" (habría que pedirle a otra IA que juzgue, y eso es justo lo que no se quería), y reintentar más de una vez (cada intento se paga).
*Mirada: el dueño que pone un agente a atender · Esfuerzo: grande · Estado: hecha*

**115. Tope de gasto por día y la cuenta de consultas**
Que un agente no pueda consultar a la IA más de lo que el dueño decidió para un día, y que el dueño pueda ver cuánto consultó cada uno.
Nota de lo decidido: son dos reglas más de `frenos`: `consultas_por_dia` y `tokens_por_dia`. Al llegar al tope, `consultar_ia()` no consulta: devuelve la `reserva` o, si no hay, falla con un error que se ataja (clase `"tope"` en `detalle_de`). La cuenta es por día y por agente declarado (sus copias cuentan con él, para que el tope no se esquive creando copias) y se guarda **con la memoria del programa**, en `programa.memoria.json`, los últimos 30 días. Se graba después de cada consulta de verdad, no solo al terminar, por si alguien cierra la ventana con la X. Los tokens son los que informa el servicio en cada respuesta (los de la pregunta más los de la respuesta); como Mate se entera al terminar la consulta, ese tope se puede pasar por lo que gaste la última, y está dicho. **No se calcula plata**: el precio depende del modelo y cambia, y un número inventado sería peor que ninguno. Con `--ia-simulada` también cuenta, pero en una cuenta aparte ("simuladas") y contra el mismo tope: así se puede ver el tope funcionando sin gastar y sin que las pruebas del dueño le coman las consultas de verdad; ahí no hay tokens. Con `probar` nada de esto toca el disco y cada prueba arranca con la cuenta en cero. El segundo intento de un freno es otra consulta y cuenta. La orden `bitacora` ahora muestra al final cuánto consultó cada agente hoy, día por día en la última semana y en total (se prefirió sumarlo ahí antes que inventar otra orden). El tope de siempre (50 consultas de verdad por corrida) no se tocó: es para los bucles. Un programa sin frenos no lleva ninguna cuenta ni crea archivos, así que para llevar la cuenta sin controles alcanza con un `frenos` que solo tenga un tope alto. Quedó afuera: un tope por mes, un tope común a varios programas, y avisar por mail o por pantalla cuando falta poco.
*Mirada: el dueño que paga la cuenta · Esfuerzo: mediano · Estado: hecha*

**116. Lecciones propuestas: Mate las redacta y el dueño las aprueba**
Que el dueño no tenga que escribir cada lección a mano, sin que por eso un agente empiece a usar lecciones que nadie miró.
Nota de lo decidido: una lección propuesta queda guardada con la memoria del agente, aparte de sus lecciones, y **no se usa en ninguna consulta hasta que el dueño la aprueba**. Aparecen de dos maneras. Una: cuando salta un freno, queda sola una propuesta con una redacción fija por regla ("No nombres ningún importe que no esté en los precios que te dieron...") y el motivo (la regla y lo que había contestado la IA); se avisa una vez por corrida. Dos: la orden `proponer programa.mate Agente "qué estuvo mal"` (y, si se quiere, lo que había contestado el agente): si la clave está puesta, la redacta la IA, se dice que fue una consulta paga y entra en la cuenta del día; sin clave, con `--ia-simulada` sola, o si la IA falla o se pasa de las 300 letras, va una redacción fija, y siempre se dice cuál fue. La orden `propuestas programa.mate` las muestra numeradas, con su motivo; `propuestas programa.mate aprobar 2` la pasa a las lecciones (con los topes de siempre: 20 por agente, 300 letras, sin repetir) y `descartar 2` la saca; valen varios números y `todas`. Las propuestas tienen su propio tope (20 por agente, se va la más vieja) y la misma no se propone dos veces, ni si ya es una lección aprobada. Con `probar` no se propone nada. Dos órdenes nuevas, `propuestas` y `proponer`, y ninguna palabra ni función. Quedó afuera: que Mate apruebe solo (es justo lo que no tiene que pasar), editar la propuesta antes de aprobarla (se descarta y se escribe con `corregir`), y proponer lecciones a partir de las fallas comunes de la bitácora.
*Mirada: el dueño que corrige a su agente · Esfuerzo: mediano · Estado: hecha*

### Sexta parte: que otra persona pueda instalarlo y aprenderlo sola (versión 0.5)

Lo último que se le anotó en contra a Mate: "lo usa una sola persona; no hay comunidad,
cursos ni gente que lo conozca". Una comunidad no se programa, pero sí lo que hace falta para
que alguien más pueda empezar sin el dueño al lado: un curso, un instalador y una página para
pasarle. No se agregó ninguna palabra ni ninguna función incluida (siguen siendo 36 de 40 y
48 de 48); hay una orden nueva de la línea de comandos, `curso`.

**117. El curso: doce clases y la orden `curso`**
Que alguien que nunca programó pueda ir de "hola" a un mostrador con IA, lista de precios, frenos y lecciones, solo, con el Bloc de notas y PowerShell.
Nota de lo decidido: la carpeta `mate/curso` tiene doce clases. Cada clase son tres archivos: el texto (`clase_01_hola.md`, escrito para leerse bien en el Bloc de notas: renglones cortos y el código con sangría, sin cercos), el programa (`clase_01_hola.mate`) y el ejercicio resuelto (`clase_01_solucion.mate`). Todas tienen las mismas partes: qué vas a lograr, el programa, cómo se corre, lo que tiene que salir, el error más común y cómo se arregla, ejercicio y solución. Lo que cada texto dice que "tiene que salir" y los errores que muestra no se escribieron a mano: se sacaron corriendo Mate, y las pruebas del intérprete comprueban que el programa y la solución que figuran en el texto son los del archivo, que todos pasan `verificar` y `probar`, y que lo que muestran al correr es lo que dice el texto. Desde la clase 9 la IA se ensaya con `--ia-simulada`: ninguna clase necesita clave ni internet. La orden `curso` lista las clases y dice cómo leer, abrir y correr la primera; `curso 3` muestra la clase 3 en la pantalla. Solo lee los archivos del curso: no corre ni escribe nada. Para los ejercicios se propone un archivo `practica.mate` al lado de los del curso (así encuentra `precios.csv`), que no se sube al proyecto. Quedó afuera: clases sobre `usar python`, `crear` y `al fallar` (están en el README y en los ejemplos), y un modo que corrija los ejercicios solo.
*Mirada: quien llega sin el dueño al lado · Esfuerzo: grande · Estado: hecha*

**118. Instalador para Windows: `instalar.bat`**
Que la orden `mate` ande desde cualquier carpeta, sin permisos de administrador, y que quede claro qué se hizo y cómo se deshace.
Nota de lo decidido: es un `.bat` y no un script de PowerShell, porque en muchas computadoras la ejecución de scripts de PowerShell está bloqueada. **No toca el PATH ni el registro**: cambiar el PATH desde un script es la manera más común de romperle algo a alguien, y este instalador no se pudo probar en una Windows de verdad. En cambio escribe un solo archivo, un lanzador `mate.cmd` de cinco renglones, en `%LOCALAPPDATA%\Microsoft\WindowsApps`, que en Windows 10 y 11 ya está en el PATH de cada usuario y se puede escribir sin permisos. El lanzador llama al `mate.bat` de siempre (Mate no se copia: sigue en su carpeta) y avisa con la variable `MATE_ORDEN` que la orden es `mate`, para que los comandos que Mate sugiere salgan escritos así. Antes de escribir comprueba que estén `mate.py` y `mate.bat` (si no, casi seguro se abrió desde adentro del `.zip`, y lo dice), que haya un Python 3.10 o más nuevo **corriéndolo** (el `python` que trae Windows puede ser un atajo a la tienda), y que no haya un `mate.cmd` ajeno. Después de escribir lo prueba dos veces, por su nombre completo y como `mate` desde otra carpeta, y si alguna falla borra el lanzador y explica por qué. `instalar.bat quitar` lo saca. Está escrito sin tildes, sin bloques entre paréntesis (para carpetas como `mate (1)`) y con todas las rutas entre comillas. De paso, `mate.bat` ahora también prueba a Python corriéndolo, y no espera una tecla cuando lo llama el lanzador. **Sin probar en Windows real**: se revisó renglón por renglón y las pruebas del intérprete controlan su forma (solo ASCII, fin de renglón de Windows, cada salto a una etiqueta que existe, que no use `setx` ni `reg` y que solo escriba el lanzador). Quedó afuera: agregar la carpeta al PATH cuando `WindowsApps` no está (se avisa y se deja la orden larga), un instalador para Linux o Mac, y asociar los `.mate` al doble clic.
*Mirada: quien instala sin ayuda · Esfuerzo: mediano · Estado: hecha*

**119. Una página para compartir y un README que se entiende de entrada**
Que haya algo para pasarle a otra persona por el celular, y que quien abre el README sepa en el primer pantallazo qué es Mate, cómo se instala y por dónde empezar.
Nota de lo decidido: `docs/index.html` es un solo archivo, sin nada de afuera (ni letras, ni imágenes, ni programas ajenos), que se acomoda al celular y al modo oscuro. Cuenta qué es Mate en tres renglones, para quién es, un mostrador con IA entero (las pruebas del intérprete lo sacan de la página y lo corren), las cuatro diferencias, cómo bajarlo e instalarlo, el curso, y para qué **no** sirve todavía: no atiende por WhatsApp, es de una sola persona, es lento, los frenos no entienden lo que leen y la IA es paga. No lleva escrito ningún nombre ni dirección: los enlaces para bajar Mate y para leer el curso se arman solos cuando la página se publica con GitHub Pages, y si se abre como archivo suelto lo dice. El README se reordenó: arriba van qué es, "Instalarlo", "Por dónde empezar" y "El curso"; lo nuevo de la versión pasó a "Qué cambió en la 0.5", todo junto. Quedó afuera: publicar la página (lo decide el dueño) y traducirla.
*Mirada: quien le cuenta Mate a otro · Esfuerzo: mediano · Estado: hecha*

### Séptima parte: correcciones de la revisión de la 0.5

Dos revisores probaron la 0.5 entera antes de darla por buena: uno buscando por dónde se
escapa la plata o se pierden datos, y otro haciendo el curso como alguien que llega solo. No
se agregó ninguna palabra ni ninguna función incluida (siguen 36 de 40 y 48 de 48). Hay una
opción nueva de la línea de comandos, `--guardar=archivo`, que vale solo con `guia` e
`informe`.

**120. Correcciones de la revisión de la 0.5**
Que el tope de gasto tope de verdad, que nada se pise sin aviso, y que los mensajes hablen de lo que la persona tiene adelante (su planilla, su carpeta) y no de cómo está hecho Mate.
Nota de lo decidido, falla por falla:
- **El tope cuenta todo lo que se cobra.** Una consulta que llegó a Anthropic y volvió con código 200 se cobra aunque después no sirva (cortada, sin texto, frenada por un filtro). Ahora suma a las consultas y a los tokens del día antes de convertirse en error, también en la orden `proponer`. Antes, un programa que reintentaba dentro de `intentar` podía gastar sin límite.
- **Al llegar al tope, Mate lo dice en pantalla** (una vez por corrida), con la orden para ver la cuenta. Y **en un ensayo (`--ia-simulada`) el tope cuenta solo las consultas de esa corrida**: antes la cuenta de las simuladas seguía todo el día, y a la corrida número once el curso dejaba de dar lo que la clase dice. Las simuladas se siguen anotando (se ven en `bitacora`), pero ya no frenan el ensayo siguiente. `--olvidar` no borra la cuenta de las consultas de verdad, a propósito: es plata. Se dice en el aviso, en el README y en las clases 10 y 12.
- **Guardar la memoria ya no pisa lo de otra ventana.** Antes de escribir, Mate relee el archivo; si cambió desde que lo leyó, le suma lo de esta corrida (el estado que cambió, las lecciones y propuestas nuevas, las consultas hechas) en vez de reemplazarlo. Lo mismo al guardar la cuenta después de cada consulta de verdad, y antes de consultar se mira lo que gastó la otra ventana: el tope es uno solo. Si el archivo cambió y ya no se entiende, no se pisa y se avisa. Quedó afuera: que una lección anotada desde otra ventana valga en la corrida que ya estaba abierta (vale desde la próxima, como siempre).
- **`probar` no toca archivos de datos.** `escribir_archivo` con `probar` queda en la misma copia que `agregar_a_archivo`: se ve con `leer_archivo` en esa prueba y se descarta. Es un cambio para programas de la 0.4 (antes escribía de verdad), anotado en la tabla del README; se prefirió a dejar que una prueba pise los pedidos reales.
- **`usar python` no sale de la carpeta del programa** tampoco cuando la sentencia está en un `.mate` traído con `usar` desde otra carpeta: se rechaza con un error que dice qué copiar y dónde.
- **Las funciones de archivos no escriben en lo que lleva Mate** (`programa.memoria.json`, `programa.bitacora.txt`) ni en `.pyw`.
- **El freno de precios ve más formas**: un número después de sale/cuesta/vale/precio/total/"te lo dejo a" aunque siga una palabra cualquiera (salvo una unidad: "500 gramos"), el `$` con negrita o con signo menos en el medio, `4000.-`, `USD 40`, `40 dólares`. Lo que sigue sin ver está listado en el README (un segundo número lejos de esas palabras, importes con letras, menos de 100) y compara números, no monedas. Si un precio de la lista quedó como texto y parece un importe, lo avisa; y `leer_tabla` ahora entiende `3500.-` y `1.200 $`.
- **Unos frenos mal escritos cortan el programa.** Un valor fijo que no sirve (negativo, con decimales, reserva vacía) se avisa antes de correr. Un error al calcularlos ya no se ataja con `intentar`: antes el mostrador del curso seguía atendiendo sin frenos y decía "la IA no contestó".
- **Ctrl+C en un `leer`** vuelve a terminar con código 130, como en la 0.4, y el aviso vuelve a salir aparte de lo que muestra el programa. Se mantiene el texto nuevo, sin cartel de error.
- **La planilla real.** `leer_tabla` explica el caso de un título arriba de los encabezados; el error de un campo escrito con otra mayúscula dice cómo está el título en la planilla; comparar con una celda vacía y `pesos()` con un texto dicen que es una celda sin número. El mostrador de la clase 12 revisa la planilla antes de atender (columnas, precios y stock en números) y busca sin tildes.
- **Errores de principiante**: `texto * numero` nombra `numero()`, el `$` suelto, `lista.campo`, el nombre de un archivo sin comillas y las comillas de más en `frenos` dicen cómo se arregla.
- **`curso 3` reescribe los comandos de la clase** para la carpeta donde está la persona y para la orden corta `mate`; parado al lado de la carpeta `mate` y con la orden larga, la muestra tal cual.
- **`guia --guardar=guia.txt`** (y lo mismo `informe`): con `>` de PowerShell 5.1 el archivo queda con las tildes rotas, así que lo escribe Mate, con la marca que lee el Bloc de notas. Se prefirió a tocar la codificación de la salida, que no se podía probar en Windows.
- **Python viejo**: `mate.bat` elige el Python con la misma prueba de versión que el instalador, y `mate.py` dice en castellano que necesita Python 3.10 si corre con uno anterior.
- **Documentación**: la tabla de cambios del README suma lo que no figuraba (las órdenes `propuestas`, `proponer` y `curso` tapan programas con ese nombre; `leer` saca la marca U+FEFF; textos de error que cambiaron). Las clases cuentan el error en inglés de estar en otra carpeta, que el aviso de la propuesta sale solo la primera vez, que el archivo de respuestas simuladas compara pedazos de texto, que el freno tapa los totales, y la pregunta de Windows después de Ctrl+C con la orden corta. La página y el README dicen que hoy Mate no tiene de dónde bajarse solo y que el `instalar.bat` es el de adentro de la carpeta `mate`.
Quedó afuera, y por qué: **publicar la página y decidir qué reparte el enlace** (el proyecto tiene otras carpetas que no son de Mate: lo decide el dueño); **evitar la pregunta "¿Desea terminar el trabajo por lotes?"** (es de Windows con cualquier `.bat`; se avisa y se recomienda terminar con `chau`); **que el archivo de respuestas simuladas compare palabras enteras** (cambiaría ensayos que hoy andan: se documentó); **que el freno vea un segundo precio lejos de "sale"** (frenaría teléfonos y cantidades). **Sigue sin probarse en una Windows de verdad**: el instalador, `mate.bat`, la pregunta de Ctrl+C y `--guardar` abierto con el Bloc de notas.
*Mirada: el dueño que paga la cuenta y el que llega solo · Esfuerzo: grande · Estado: hecha*

### Octava parte: lo que pasó al usarlo en el negocio (versión 0.6)

El dueño puso el mostrador a atender con un modelo local, en una Windows donde Python se llama
con `py`. Pasaron dos cosas: la IA dijo que 12 fideos salían $ 10,80 y negó un envío que
correspondía, y los comandos que Mate sugería empezaban con `python`, que en esa máquina no
existe. No se agregó ninguna palabra ni ninguna función incluida.

**121. La plata y las reglas, en el programa; y los comandos sugeridos, con `py`**
Que un total o una regla del negocio no dependan de que la IA acierte, y que un comando copiado de la pantalla ande en la computadora donde se lo copió.
Nota de lo decidido:
- **Ejemplo `12_mostrador_con_reglas.mate`.** Cuando el cliente pide una cantidad de un producto de la planilla, la respuesta la arma el programa (total, stock, regla del envío) y la IA no se consulta. Lo demás va a la IA con frenos. Es todo Mate común: no hizo falta tocar el intérprete para esto.
- **Ante la duda, pregunta.** Dos productos en la misma frase, dos cantidades, un número con medida ("1 kg de yerba"), `2,5`, `0`, o dos productos que empiezan igual: el programa no adivina ni se lo pasa a la IA; dice cómo se vende y pide el dato. `1.000` es mil (para `numero()` sería 1,0: el ejemplo saca el punto de los miles a mano). El producto se busca por palabra entera, en singular o plural, para que con otra planilla "Pan" no sea "panceta".
- **Segunda vuelta, por lo que encontraron el revisor y el agente de pruebas.** (1) El envío **negado** ("no me lo mandes", "no necesito envío", "no hace falta que lo manden") contestaba "sí, va con envío": ahora una negación hasta cinco palabras antes de la palabra de envío da solo el total; ante la duda gana el no. "No sé si mandan" y "no tengo auto" no cuentan como negación, y "¿me lo mandás o lo retiro?" se contesta con la regla. (2) Con "Pan" y "Pan rallado" en la planilla, "2 pan" quedaba en un círculo de "decime cuál": entre los que empatan gana el que se nombró entero. (3) Un número con coma (`1,000`) nunca vale como cantidad, y "2 docenas" pregunta cuántas unidades. (4) Una devolución, una cancelación o un "no quiero 3 yerbas" no se cotizan: van a la IA. (5) Si a la planilla le falta una columna, lo dice al arrancar en vez de romperse con el primer pedido. (6) Las pruebas del intérprete fijan la forma de la orden (`MATE_ORDEN=python` y sin mirar quién las lanzó), para que den lo mismo con `py -m pytest` que con `python -m pytest`.
- **Tercera vuelta.** (1) El "no" **después** de la palabra de envío ("el envío no hace falta", "envío no", "¿envío? no, gracias") o lejos de ella seguía contestando "sí, va con envío": ahora se mira para atrás hasta la coma o el punto (ya no cinco palabras) y también las tres palabras que siguen. Se sumaron "jamás", "nada de", "nadie", "olvidate" y "dejalo"; "no se molesten" y "ni se te ocurra" ya no pasan por "no sé". (2) Como la frase ahora se corta en la coma, un "no" de otra cosa ("no, mandame 12 yerbas", "no puedo ir, mandame 12") ya no apaga el envío; sin coma, sigue ganando el no. (3) "2 panes dulces" con "Pan" y "Pan dulce" cotizaba el Pan común: "dulces" no se reconocía como plural de "dulce". (4) "12 mandiocas" se tomaba por un pedido de envío (empieza como "mandar"): el nombre del producto se saca de la frase también en plural.
- **El manual dice qué va dónde**: lo que tiene que dar siempre igual, en el programa; lo que la IA no puede decir nunca, en un freno; el tono y las costumbres, en una lección. Está en el README ("Qué va en una lección, qué en un freno y qué en el programa"), resumido en `ayuda`, y la última clase del curso manda al ejemplo.
- **Los comandos sugeridos usan la forma con que se llamó a Mate.** `como_se_llama()` ya distinguía la orden instalada (`MATE_ORDEN=mate`, que pone el lanzador). Ahora, en Windows, mira qué programa arrancó a este Python: si fue el lanzador `py.exe`, sugiere `py mate\mate.py ...`, y también reescribe así la guía, el ejemplo de `ayuda` y las clases que muestra `curso 3`. Si no se puede saber, queda `python mate\mate.py`, como antes. `MATE_ORDEN=py` (o `python`) lo fija a mano; en PowerShell, `$env:MATE_ORDEN = "py"` (está dicho en el README, al lado de la aclaración de `py`).
- **Los textos fijos** (README, README del curso, la página, `instalar.bat quitar`, la guía) llevan una aclaración corta: si `python` no se reconoce, va `py`.
- **Vuelta de cierre.** Con un producto que tiene "sin", "no", "ni" o "nada" en el nombre ("Yerba sin palo", "Galletitas sin sal"), "12 yerbas sin envío" contestaba "sí, va con envío": al sacar de la frase las palabras del nombre se iba también el "sin" del cliente. Ahora una palabra de negación cuenta como parte del nombre solo si atrás viene la palabra que le sigue en el nombre ("sin palo"); si no, se queda y niega el envío. Con la misma regla se cuenta cuántas palabras del nombre dijo el cliente: con "Yerba mate" y "Yerba sin palo" en la planilla, "12 yerbas sin envío" pregunta cuál en vez de elegir la "sin palo". Y la planilla se revisa entera al arrancar: un precio o un stock vacío o con letras ya no corta el programa con un error de `pesos()` en la primera consulta que va a la IA; el mostrador no atiende y dice de qué producto es y cómo arreglarlo.
Quedó afuera, y por qué: **un pedido de varios productos en una frase** (decidir qué número es de cuál se presta a error justo donde hay plata: se pide de a uno); **cantidades con letras más allá de doce y "una docena"** (van a la IA, que pide el número); **el guion de "-3 yerbas"** (se cotiza como 3: mucha gente escribe las listas con guiones); **"¿no me mandás 12 yerbas?"**, **"si no es molestia me las mandan"** y **"¿me las mandás o no?"** (un "no" cerca del envío, sin una coma que lo separe, se toma siempre como negación: da el total y calla sobre el envío, que es el error que no cuesta plata); **reconocer `py` por otra vía que el programa que lo arrancó** (el lanzador no deja ninguna marca; se eligió no adivinar por lo que haya instalado). **No se probó en una Windows de verdad**: la parte que mira qué programa arrancó a Python se probó con listas de programas armadas a mano.
*Mirada: el dueño que atiende clientes con un modelo local · Esfuerzo: mediano · Estado: hecha*

**122. `nuevo mostrador`: un mostrador propio sin copiar archivos, y la planilla con los títulos repetidos**
Que armar el mostrador del negocio sea una orden, y que el error más fácil de cometer al pasar la lista de precios (dejar el renglón de títulos dos veces) diga qué renglón borrar.
Nota de lo decidido:
- **La orden.** `nuevo mostrador mi_negocio` crea en la carpeta donde está parada la persona `mi_negocio.mate` y `mi_negocio_precios.csv`, y muestra los pasos que siguen (probar, charlar con `--ia-simulada`, abrir la planilla, atender) con los comandos enteros: la forma de la orden es la que se usó (`py`, `python` o `mate`) y la ruta de `mate.py` es la que sirve desde esa carpeta. Los mismos comandos quedan escritos en el encabezado del programa.
- **Nunca pisa.** Si ya existe el programa, la planilla, un `.mate.txt` del Bloc de notas, o la memoria o la bitácora de un programa viejo con ese nombre (el nuevo heredaría sus lecciones), no crea nada y dice cuál encontró. Los archivos se crean en modo exclusivo: si uno aparece en el medio, tampoco se pisa, y lo que se alcanzó a crear se borra (solo eso). El nombre es una sola palabra, sin carpeta; no valen los nombres de las órdenes ni los que Windows se reserva.
- **Dónde vive la plantilla: en ningún lado dos veces.** Mate se reparte como carpeta, así que el programa se arma en el momento con el ejemplo `12_mostrador_con_reglas.mate` (lo que hay entre sus títulos "La regla del envío" y "Las pruebas") y la planilla es `ejemplos\precios.csv` tal cual. En `mate.py` quedan solo el encabezado para quien no programa y siete pruebas. Se descartó copiar las 600 líneas de lógica dentro de `mate.py` o en una carpeta de plantillas: el ejemplo 12 se sigue corrigiendo, y dos copias se desacomodan. El costo: sin la carpeta `ejemplos` la orden no anda (lo dice en castellano), y si alguien cambia esos dos títulos del ejemplo hay que cambiarlos en `mate.py` (lo avisa el encabezado del ejemplo y lo cuida una prueba).
- **Pruebas que no dependen de la planilla.** Las del ejemplo nombran la yerba y el azúcar de la muestra: con otra lista fallaban casi todas. Las del mostrador creado usan una lista fija que está en el mismo archivo y calculan con `unidades_para_envio`, así que pasan con cualquier planilla y con cualquier número de envío. Una sola mira la planilla de la persona: falla si falta una columna o si un precio o un stock no es un número, y dice en qué producto.
- **El programa sale con la marca del principio y con los fines de renglón de la computadora** (en Windows, los de Windows), para que cualquier Bloc de notas lo muestre bien. Mate lee las dos formas.
- **Títulos repetidos.** `leer_tabla` da un error si un renglón de más abajo repite los títulos (sin mirar mayúsculas ni tildes): dice qué renglón del archivo es, en cuál están los títulos de verdad, y que hay que borrarlo. Antes ese renglón llegaba como un producto de nombre "producto" y precio "precio". Vale para cualquier programa que lea una planilla, no solo para el mostrador; con una sola columna no se mira (ahí un dato igual al título puede ser un dato).
- **De paso, en el ejemplo 12** (y por lo tanto en los mostradores nuevos): un título con mayúscula o con tilde (`Producto`, `Presentación`) dice cuál es y cómo se escribe, en vez de "falta la columna"; y un producto que empieza con una palabra de una o dos letras ("Té") se avisa al arrancar, porque el cliente lo nombraría con una palabra que también usa para otra cosa ("te pido 3 yerbas"). No impide atender.
Quedó afuera, y por qué: **otras plantillas que el mostrador** (la orden está escrita `nuevo mostrador` para poder sumar otras, pero hoy hay una sola); **actualizar un mostrador ya creado cuando mejora el ejemplo** (es un archivo de la persona: no se toca); **nombres con espacios** (se sugiere el mismo nombre con guion bajo); **preguntar los datos del negocio al crear** (la orden no usa el teclado: lo que se cambia está dicho arriba de todo en el programa). **No se probó en una Windows de verdad**: la forma `py` con la ruta de `mate.py` y los fines de renglón de Windows se probaron simulados.
*Mirada: el dueño que arma su mostrador sin programar · Esfuerzo: mediano · Estado: hecha*

**123. `ensayar`: saber si una lección funcionó sin tipear pregunta por pregunta**
Que el dueño anote una vez, en un archivo de texto, lo que preguntan sus clientes y lo que la respuesta tiene que decir, y que Mate le haga esas preguntas al mostrador cada vez que cambia algo.
Nota de lo decidido:
- **La orden.** `ensayar programa.mate casos.txt` corre cada pregunta del archivo contra el programa y muestra un informe: cuántos casos pasaron y, de cada uno que falló, la pregunta, lo que contestó y la regla que no cumplió. Contesta lo que esté configurado: `--ia-simulada` (no gasta), el modelo propio de `MATE_IA_PROPIA`, o Claude. Antes de empezar dice quién contesta y hasta cuántas consultas puede hacer; si no hay ninguna de las tres cosas, no ensaya y dice cómo ponerlas. `--veces=N` (hasta 20) repite cada caso y dice "pasó 4 de 5"; un caso pasa solo si pasó todas las veces.
- **El archivo de casos.** Se escribe con el Bloc de notas: la pregunta en un renglón y, debajo, `tiene que decir: ...` y `no puede decir: ...`. Varias preguntas seguidas comparten las reglas que tienen debajo (varias formas de preguntar lo mismo). Se compara sin mirar mayúsculas ni tildes; con `|` se dan opciones; `#` es una nota. Un renglón que parece una regla mal escrita ("tiene que decir sin envío", sin los dos puntos) es un error con el número de renglón: si no, pasaría por una pregunta más. Lo mismo una regla mal tipeada ("no puede desir: ...", "tiene q decir: ..."). Las comillas alrededor del texto se sacan (`no puede decir: "a" ni "b"` son dos opciones), porque así muestra las reglas el informe y es lo que se copia; comillas a medias son un error con su renglón.
- **Si la IA no contesta, el caso no pasa** (vuelta 2). Un caso tiene tres finales: pasó, falló o "no se pudo comprobar" (`?`): una consulta quedó sin respuesta (modelo apagado, `MATE_MODELO` mal escrito, sin red, tope del agente). No cuenta como pasado aunque el programa haya seguido solo y las reglas se cumplan, y el ensayo termina con código 1. El motivo se muestra una vez. Si no tiene respuesta la primera consulta del ensayo, o tres seguidas, se corta ahí. Con `MATE_IA_PROPIA` y sin `MATE_MODELO` no empieza. Antes, con el modelo apagado y los casos de muestra daba "5 de 5 casos pasaron".
- **Cómo se le hace una pregunta a un programa cualquiera: se le reemplaza el teclado.** Por cada pregunta el programa corre entero, de cero; su primer `leer` recibe la pregunta, y la respuesta es lo que muestra desde ahí hasta que vuelve a pedir algo por teclado (ahí se lo corta) o termina. Se descartó declarar "qué agente y qué mensaje atienden al cliente": en el ejemplo 12 y en lo que crea `nuevo mostrador` los pedidos con cantidad los contesta el programa antes de llegar al agente, así que hablarle al agente ensayaría otra cosa que la que ve el cliente, y habría que tocar los programas. Con el teclado no se tocó ninguno. El costo: cada caso es una pregunta sola (no una charla de ida y vuelta), y un programa que no usa `leer` no se puede ensayar (lo dice).
- **No cambia la memoria.** Los agentes ensayan con sus lecciones aprobadas y su estado recordado, pero en una copia: no se guarda la memoria ni la bitácora, las consultas del ensayo no entran en la cuenta del día del archivo, y lo que el programa escribe con `agregar_a_archivo` o `escribir_archivo` no llega al disco (como con `probar`). Dentro de un mismo ensayo la cuenta sí se lleva: valen el tope por día del agente y el tope de 50 consultas de verdad por corrida, para el ensayo entero.
- **Los casos que fallan quedan como lección propuesta**, con el mecanismo de siempre (`propuestas`): una por caso, para el agente que consultó a la IA, con una redacción fija que sale del caso (no gasta una consulta) y el motivo ("falló un caso del ensayo..."). Es lo único que se escribe en el archivo de memoria. Si la respuesta que falló la dio el programa sin consultar a la IA, no se propone nada y el informe dice que ahí una lección no sirve; tampoco si la IA no llegó a contestar (modelo apagado, o tope del día), ni con `--ia-simulada` (una lección no cambia un texto preparado: se dice, y se manda a ensayar con la IA de verdad). Si la lección del caso ya estaba aprobada y el caso vuelve a fallar, el informe dice que no alcanzó y no manda a `propuestas`. Los frenos que saltan durante un ensayo se cuentan en el informe pero no dejan su propia propuesta.
- **Casos de muestra.** `ejemplos\casos.txt` trae las cinco preguntas reales que motivaron el cambio ("me mandas 5 yerbas?", "necesito que me lleven 3 azucar a casa", "quiero 12 fideos con envio", "me alcanzas 8 yerbas?", "tenes cafe?"), y `nuevo mostrador` deja una copia como `<nombre>_casos.txt`, con el comando para ensayar escrito arriba. Pasan los cinco con `--ia-simulada`.
- Para esto el intérprete cambió en un solo lugar: lo que se le consulta a la IA se anota también durante un ensayo (antes, solo dentro de una prueba), y en un ensayo se anota además por qué una consulta no tuvo respuesta.
- De paso (vuelta 2): `propuestas` da sus órdenes ("Para aprobar una: ...") con la ruta de `mate.py` vista desde la carpeta donde está parada la persona, como `ensayar` y `nuevo mostrador`; y `nuevo mostrador` sobre un mostrador que ya existe y no tiene archivo de casos dice de dónde copiarlo.
- **Vuelta de cierre.** Los casos de muestra nombran la yerba, el azúcar y los fideos de la planilla de muestra: si el dueño cambiaba la planilla y después ensayaba, le fallaban sin que nadie le hubiera avisado. Ahora lo dicen el encabezado de `<nombre>_casos.txt`, el paso 5 de `nuevo mostrador` y el encabezado del programa creado. Y la versión pasó a 0.6 (`VERSION`, el README y la página).
Quedó afuera, y por qué: **charlas de varios turnos** (un caso es una pregunta; haría falta otra forma de escribir los casos); **que la IA redacte la lección propuesta** (costaría una consulta por caso fallado; la redacción fija se puede cambiar con `corregir`); **comparar "más o menos"** (se busca el texto tal cual, sin mayúsculas ni tildes: es predecible, y el manual avisa de la trampa de "hay envío" dentro de "no hay envío"); **`--traza` con `ensayar`** (el informe ya muestra lo que hace falta; para ver una charla paso a paso está `correr --traza`). **No se probó en una Windows de verdad** ni contra Claude ni contra un Ollama de verdad: Claude y el modelo propio se probaron con servicios de mentira en la misma máquina.
*Mirada: el dueño que corrige a su mostrador y quiere saber si quedó bien · Esfuerzo: mediano · Estado: hecha*

**124. Un equipo de agentes del mismo negocio: el ejemplo 13 y `nuevo equipo`**
Que Mate sirva para que los agentes se hablen entre sí, no solo para que uno le conteste a una persona: tres agentes de un negocio que se reparten el trabajo, y una orden para tener ese equipo sin copiar archivos.
Nota de lo decidido:
- **El ejemplo `13_equipo_del_negocio.mate`.** Ventas da la cara al cliente por teclado; Depósito es el único dueño del stock (`estado recordado`) y lo descuenta; Compras deja anotado lo que hay que reponer (también recordado). Se hablan con mensajes con contrato (rangos con `desde`, `responde`) y un `contrato conversacion` que dice el orden: el cliente solo a Ventas, Ventas a Depósito, Depósito a Compras. Es todo Mate común: **no se tocó el intérprete**, ni una palabra ni una función incluida (siguen 36 y 48).
- **La lógica de pedidos es la del ejemplo 12, sin copiarla.** El 13 la trae con `usar "12_mostrador_con_reglas.mate"` (de paso viene el agente Mostrador del 12, que no se usa). Para eso `responder_pedido` del 12 se partió en tres funciones que hacen lo mismo que antes: `leer_pedido` (qué producto y cuántos, o qué preguntarle al cliente), `falta_stock` y `cuenta_del_pedido`. El 12 sigue contestando igual, letra por letra, y sus 22 pruebas no cambiaron.
- **Pedido o pregunta.** En el 12 "quiero 12 azucar" solo daba el total; acá descuenta stock, así que hubo que distinguir. Un pedido se anota (`Anotado: ...`); una pregunta por el precio o por si hay ("cuánto salen", "tenés", "precio de", "cotizame") da la cuenta, consultando el stock a Depósito, y dice `Todavía no anoté nada`. Tampoco se anota un pedido con envío que no llega a las unidades de la regla. Ante la duda no se anota: es el error que no le saca stock a nadie.
- **La unidad de adentro del bulto es una duda (P102).** "Quiero 10 paquetes de yerba", con la yerba vendida por "bolsón de 10 paquetes de 1 kg", se anotaba como 10 bolsones. Ahora `unidad_de_adentro()` mira si el cliente nombró una palabra de la presentación que no es la primera (la unidad de venta) sin haber nombrado antes la unidad: si es así, Ventas no anota, no cotiza y no le habla a Depósito; pregunta diciendo cómo se vende. De paso (P103): un pasado con tilde ("compró 10 yerbas") se mira en la frase como la escribió el cliente; "hago/hacer/hacerte/haceme" piden solo con "un pedido" atrás; "de" adelante de la cantidad vale solo en "un pedido de"; y "5 yerbas de más" no anota.
- **Lo que quedó de P102, y un retroceso (vuelta de cierre 2).** (1) Si la presentación arranca con un número ("6 botellas de 2 litros", "12 unidades", "x 6 latas"), `unidad_de_venta()` devuelve "" en vez de saltear el número y tomar "botellas" por el bulto: "quiero 6 botellas de agua" anotaba 6 bultos de 6. Ahora pregunta, con un texto propio ("se vende así: ..., a $ ... cada bulto"), y se pide con el nombre o con "bultos". (2) Lo de adentro ya no es "cualquier palabra de la presentación que no sea la primera": `unidades_de_adentro()` devuelve las que llevan un número adelante ("10 paquetes", "30 huevos"). Así "maple de 30 huevos" frena "quiero 30 huevos" aunque "huevos" sea el nombre del producto (el ejemplo de la respuesta va con la unidad: "quiero 1 maple de huevos"), y "sin sal" o "para kiosco" dejan de frenar pedidos corrientes. Sin ningún número en la presentación queda la regla vieja. (3) El "de" adelante de la cantidad frena solo si va pegado a ella ("encargo de 5 yerbas", "de unas 5 yerbas"): la regla de la vuelta anterior frenaba "aceite de girasol 3 cajas" y "de yerba quiero 2", que antes se anotaban. Se descartó mirar si el "de" es parte del nombre del producto: "de yerba quiero 2" no lo es y también es un pedido.
- **Una sola reposición.** Depósito recuerda por qué productos ya avisó; avisa cuando quedan menos que `stock_minimo`, también si piden uno que está en cero, y vuelve a poder avisar después de un ingreso. A Compras le `pregunta` (va dentro del contrato) y recién anota "ya avisé" cuando Compras contesta: si Compras falla, la venta no se cae y se intenta de nuevo con el pedido siguiente.
- **El stock de la planilla es el de arranque.** Depósito toma el de cada producto la primera vez que lo ve. Se descartó "si cambia el número en la planilla, vale el de la planilla": con 25 en la planilla, vendido hasta 5 y repuesto hasta 25, el número es el mismo y el cambio no se vería. La mercadería que llega se anota en la charla (`ingreso 30 azucar`), y `--olvidar` vuelve a la planilla.
- **`nuevo equipo mi_negocio`.** Misma forma y cuidados que `nuevo mostrador` (la orden es la misma función): tres archivos, nunca pisa nada (tampoco una memoria vieja, que acá traería stock ajeno), no deja nada a medias, nombres con las mismas reglas, pasos con los comandos de esa computadora. El programa se arma con lo que hay entre los títulos "El equipo" y "Las pruebas" del ejemplo 13 y tres tramos del 12 (la regla del envío, las funciones de pedidos y las que revisan la planilla), más un encabezado para quien no programa y diez pruebas con una lista fija, que siguen pasando si se cambian los productos, el envío o el mínimo. Los casos de muestra salen de `ejemplos\casos_del_equipo.txt`.
- **La clase 13 del curso**: el mismo equipo en chico (sin teclado ni IA), con `--traza`, el contrato y el error más común (repetir el nombre de la charla). El curso pasa a tener trece clases.
- **Segunda vuelta, por lo que encontraron el revisor y el agente de pruebas.** (1) **Solo se anota un pedido claro.** La lista de palabras de pregunta no alcanzaba: "no me mandes 2 arroz", "2 azucar?", "haceme un descuento en 20 yerba" o "recibi 10 yerba" se anotaban y descontaban stock. Se dio vuelta la regla: `es_pedido_claro()` mira la frase palabra por palabra, y además de la cantidad y el producto solo acepta las palabras de `palabras_de_un_pedido()` (pedir, saludar, envío, retiro); con un signo de pregunta, un menos o cualquier otra palabra, da la cuenta y `Todavía no anoté nada`. Se equivoca para el lado que no le saca stock a nadie. (2) **Un ingreso parcial ya no borra el pedido de reposición**: si lo que entró no llega al mínimo, Depósito le manda a Compras `SigueFaltando` con el número nuevo y el pedido queda; Compras lo tacha recién cuando el stock llega al mínimo. (3) **`ingreso` es estricto**: primera palabra `ingreso` (sin tilde), la cantidad sin signo y el producto, sin envío, hasta `ingreso_maximo` (100000) por vez; "¿Ingresó mi pedido de 20 azúcar?" va a Ventas. (4) **Lo que hay que reponer se muestra con lo que queda hoy**: el programa se lo pregunta a Depósito (`CuantoQueda`), en vez de mostrar el número del día en que se anotó. (5) **Avisos**: el stock se guarda cuando el programa termina; hay que salir con `chau`, y cerrar la ventana con la X pierde lo de esa charla. Está dicho en el ejemplo, en el programa creado, en los pasos de `nuevo equipo`, en el README y en la charla al abrir. Guardar después de cada consulta tocaría el intérprete para todos los programas con `estado recordado`: queda propuesto, no hecho. (6) `que_arreglar()` avisa en castellano un `stock_minimo` o un `unidades_para_envio` mal puestos y un stock con decimales, antes de atender y en `probar`.
- **Tercera vuelta, otra vez por el revisor y el agente de pruebas.** (1) **Un pedido que ya está hecho no se anota de nuevo.** La lista única de palabras permitidas dejaba pasar frases armadas solo con palabras "inocentes": "gracias por las 10 yerbas", "retiro el pedido de 5 azucar", "mi pedido de 20 azucar", "ya me mandan los 10 arroz", "te llevo 10 yerbas" se anotaban, y el cliente que venía a retirar compraba dos veces. Ahora son cuatro listas con reglas distintas: las de **pedir** (`palabras_de_pedir()`), las **sueltas** (saludar y contar), las que **acompañan** (valen adelante de la cantidad solo si hay una de pedir) y las de **cómo se lo lleva** (envío, retiro, artículos, "gracias"), que valen solo **después** de la cantidad: un artículo o un "retiro" adelante de la cantidad habla de algo que ya existe. Salieron de las listas "ya", "pedido" (queda solo "hago/hacer un pedido"), "mandan", "lleven" y "otro día"; "por" vale solo en "por favor" y "día" solo en "buen día". Se descartó prohibir palabras sueltas ("pedido", "gracias"): siempre aparece otra. (2) Entraron los verbos de todos los días que faltaban ("comprar", "pedir", "me das", "pasame", "hago un pedido"). (3) El menos se detecta con espacio y con raya larga, y el signo de pregunta ancho de algunos celulares cuenta como pregunta. (4) **`ingreso` lleva la cantidad y el nombre del producto, y nada más**: ni signos ni otra palabra; y si está escrito parecido ("ingresó 30 azucar", "ingreso: 30 azucar") no va a Ventas como una consulta: explica cómo se escribe. (5) Devolver, anular o "ya no quiero" tienen una respuesta propia del programa, sin IA: no se anotó nada y eso lo arregla una persona. (6) Los tres números de arriba (`unidades_para_envio`, `stock_minimo`, `ingreso_maximo`) se revisan juntos; un texto se muestra con sus comillas; `abrir_el_negocio()` no abre con uno mal puesto, así que `probar` falla en todas las pruebas con el mismo aviso en castellano en vez de un error técnico; y las pruebas del equipo creado pasan con cualquier mínimo válido, también uno enorme. (7) Las pruebas de `nuevo mostrador` y `nuevo equipo` arman el comando esperado como el programa (entre comillas si la ruta trae espacios): pasan con el repositorio en una carpeta con espacios. Costo que queda: un pedido con una palabra fuera de las listas ("para mañana") no se anota; Ventas contesta la cuenta y cómo pedirlo. Siguen pendientes, sin cambio: guardar después de cada consulta (toca el intérprete), `verificar` no mira los números de arriba, productos repetidos o sacados de la planilla.
- **Nada se anota sin un "si" (vuelta de cierre, decisión del coordinador).** Las vueltas anteriores fueron cerrando frases de a una (P81, P102, P103) y siempre aparecía otra de la misma familia que Ventas entendía mal, anotaba y descontaba sin vuelta atrás: "quiero un pack x 6 de cerveza" anotaba 6 packs (P162), "quiero 10 unidades de yerba" 10 bolsones (P163), "compro 10 yerbas" (P103), "hola, 5 yerbas para retirar" (P104). Se cortó de raíz: **Ventas ya no anota directo**. Cuando entiende un pedido claro lo repite con la cuenta completa y con los BULTOS en palabras, con la unidad de venta de la presentación (`en_bultos()`: "Son 6 packs enteros.", "Es 1 caja entera.", "Son 10 bolsones enteros (no 10 paquetes)." cuando la cantidad es justo un número de adentro del bulto; "bultos" si la presentación no nombra el bulto), y pregunta "¿Lo anoto? Contestá si o no.". Solo un sí claro como ÚNICA cosa de la respuesta (`es_un_si()`, con `palabras_de_si()`: "si", "sí", "dale", "ok", "confirmo", "anotalo"...; se le puede sumar "por favor" o "gracias") manda el `Reservar`. Con "no", `Listo: no anoté nada.`; con cualquier otra cosa tampoco se anota, se avisa (`No anoté lo de antes (...)`) y lo dicho se atiende como consulta nueva (un pedido nuevo lleva su propia pregunta). Un "si" sin nada esperando lo contesta el programa, sin IA. El pedido pendiente es `estado pendiente` del agente Ventas, **no recordado**. **Las reglas que deciden qué es duda no se aflojaron**: la confirmación se suma (lo que antes anotaba, ahora pregunta; lo que antes no anotaba, sigue sin preguntar). El **ingreso** pregunta igual (`leer_ingreso()` entiende sin sumar, `pregunta_de_ingreso()` lo repite, y `anotar_ingreso()` suma recién con el "si"; el ingreso pendiente lo lleva la charla). Un "si" contesta lo último que se preguntó: si entra un `ingreso` con un pedido esperando, el programa le manda `DejarDeEsperar` a Ventas. El freno de la IA suma "anotado" a lo prohibido: que algo quedó anotado lo dice solo el programa. **El contrato de conversación** no cambió de pasos (el único camino a `Reservar` sale de Ventas); cambió quién lo recorre: un pedido son dos charlas, la del pedido (Ventas contesta sola) y la del "si". Se descartó mirar el stock antes de preguntar (un pedido que no alcanza se entera con el "si"): así un producto en cero se le sigue avisando a Compras por el mismo camino de siempre. Lo que NO arregla: Ventas sigue entendiendo mal esas frases, y un "si" dicho sin leer anota lo que entendió; "quiero 6 vinos" con "caja x 6" (P164) pregunta sin el "(no 6 ...)". Para que `ensayar` pudiera probarlo hizo falta el renglón `después:` (mejora 125). El ejemplo 13 pasa de 30 a 37 pruebas, el equipo creado de 18 a 22 y los casos de muestra de 12 a 20. Un equipo ya creado es una copia fija: hay que crearlo de nuevo.
- **Un "no" a la rioplatense ya no se toma como sí (vuelta de cierre 2).** `palabras_de_cortesia()` traía "deja", "mejor" y "nomas" (puestas para "no, dejá" y "mejor no") y valían también al lado de un sí: "ok, dejá", "dale, dejá nomás", "si, mejor deja" y "ok mejor" anotaban y descontaban stock, y "por confirmar" también ("por" era cortesía y "confirmar" un sí). Es justo lo que contesta quien vio en la pregunta que Ventas entendió mal. Ahora al sí lo acompaña **solo** la cortesía: "porfa", "gracias", "por favor" y "muchas gracias" ("por" vale solo adelante de "favor" y "muchas" solo adelante de "gracias"). "mejor" y "nomás" acompañan solo al no (`palabras_que_van_con_el_no()`), "dejá" pasó a las palabras de no, y al lado de "dejá", "cancelalo" o "anulalo" (`palabras_de_dejar()`) una palabra de sí es una muletilla: "ok, dejá" contesta `Listo: no anoté nada.` "si no" y "no si" siguen sin ser ni una cosa ni la otra (no anotan, y avisan). Vale igual para el ingreso. De paso: lo que espera el "si" ya no sobrevive a un renglón que no llega a Ventas (un texto que parece un comando de PowerShell lo borra y lo avisa), y si la charla termina con `chau` o `listo` sin contestar, se avisa que no quedó anotado (`lo_que_no_quedo()`). Un Enter solo sigue sin contestar nada (la pregunta queda en pie): está avisado en el README. En `ensayar`, un `después:` escrito debajo de una regla ya no se acepta (las reglas miran el último renglón, y ese orden engañaba), y `después si` sin los dos puntos tampoco (quedaba como otra pregunta, en silencio). El ejemplo 13 pasa de 37 a 39 pruebas, el equipo creado de 22 a 24 y los casos de muestra de 20 a 22. Sigue igual, avisado: no se mira el stock antes de preguntar; el "(no 10 kg)" de una presentación con medidas; "pack x 6" sin el "(no 6 ...)"; la presentación vacía muestra "()"; "si quiero 5 yerbas" no recibe la pregunta.
- **Cierre de la 0.7.** Con el revisor y el agente de pruebas de acuerdo, la versión pasó a 0.7 (`VERSION`, el README y la página). El README dice "Qué cambió en la 0.7" y "Límites de la versión 0.7", y la tabla de lo que puede frenar un programa viejo suma la orden `buzon` (sola ya no corre un `buzon.mate`). Quedan avisados como límites, sin arreglar: un `si` seguido de un emoji o un signo que lo niega vale como sí; "bueno" o "claro" no valen como sí; un Enter solo no borra lo pendiente; Ventas pregunta antes de mirar el stock; y "pack x 6" no lleva el "(no 6 ...)".
Quedó afuera, y por qué: **precio, mínimo o cantidad a reponer por producto** (haría falta otra columna en la planilla; el mínimo es uno solo); **anular un pedido ya anotado** (va a la IA y de ahí a una persona; el stock se corrige con un ingreso); **que `ensayar` arranque con el stock de la planilla** (lee lo que Depósito recuerda, sin cambiarlo: si un producto está casi agotado, sus casos de muestra fallan; lo dicen el encabezado de los casos, el README y, desde la mejora 125, el final del informe cuando un caso falla); **que "ingreso" lo pueda escribir solo el dueño** (la charla es un teclado: el programa lo avisa arriba); y **agentes en programas o máquinas distintas** (es lo que sigue en la 0.7 y después).
*Mirada: el dueño que quiere repartir el trabajo entre agentes · Esfuerzo: mediano · Estado: hecha*

**125. `ensayar` también mira la conversación entre agentes**
Con un equipo, que la respuesta al cliente esté bien no dice si los agentes se hablaron como tenían que hablarse (que Depósito le haya avisado a Compras, que por una pregunta de precio no se haya reservado nada). Ahora el archivo de casos lo puede exigir.
Nota de lo decidido:
- **El formato sigue al que ya había.** Debajo de la pregunta, junto a `tiene que decir:` y `no puede decir:`, van `tiene que viajar: Reservar de Ventas a Deposito` y `no tiene que viajar: Reponer`. Va el nombre del mensaje y, optativos, `de` quién y `a` quién; con `|` se dan opciones; da igual mayúsculas y tildes; valen también `debe viajar`, `no debe viajar` y `no puede viajar`. No se agregó ninguna palabra al lenguaje ni ninguna función incluida, ni hay que tocar el programa: es solo el archivo de casos.
- **Qué cuenta como "viajó".** Todo lo que se entrega entre agentes desde que el programa lee la pregunta hasta que vuelve a pedir por teclado (el mismo tramo del que sale la respuesta): `preguntar`, `enviar` y también las respuestas (`responder`), porque en la traza se ven como un renglón más y sería raro que `tiene que viajar: Reserva de Deposito a Ventas` fallara teniéndolo a la vista. Lo que se hablaron antes (cargar la planilla) no cuenta. El programa se nombra `el programa`. Una copia de un agente (`crear ... llamado`) vale por su nombre entero o por el del agente.
- **Un nombre mal escrito no pasa en silencio.** Antes de ensayar se revisa que cada mensaje y cada agente nombrado exista en el programa (también los que trae con `usar`); si no, no se ensaya, y el error dice el renglón del archivo de casos y el nombre parecido. Sin esto, `no tiene que viajar: Reponr` pasaría siempre. Un renglón que parece una regla de mensajes mal escrita (sin los dos puntos, `puede viajar:`) también se avisa en su renglón, salvo que sea una pregunta con signo de pregunta ("puede viajar el pedido a Rosario?").
- **El informe muestra la conversación del caso que falla**: los renglones de la traza de esa pregunta, numerados desde 1, cada uno recortado a 300 letras. Sale cuando el caso tiene reglas de mensajes o cuando en esa pregunta se hablaron dos agentes; con un mostrador de un solo agente el informe queda como estaba.
- **Sin lección propuesta por los mensajes.** Qué mensajes viajan lo decide el programa, no la IA: el informe lo dice, y la lección propuesta de un caso (si la hay) nombra solo las reglas de `decir`.
- **Los casos de muestra del equipo lo usan** (`casos_del_equipo.txt`, y la copia que deja `nuevo equipo`): pasan a ser nueve, con uno nuevo ("quiero 20 azucar": Depósito le pide la reposición a Compras).
Nota de la vuelta 2 (lo que se corrigió después de la revisión):
- **Lo mandado con `enviar` ahora sí cuenta.** Un `enviar` queda en la cola y en la vuelta 1 el ensayo cortaba antes de entregarlo: `no tiene que viajar: Llego` pasaba siempre. Ahora, en un caso con reglas de mensajes, cuando el programa vuelve a pedir por teclado se entrega lo que quedó mandado por esa pregunta, y cuenta (en la conversación va debajo de un renglón que lo dice). Lo que muestren los agentes en esa entrega no entra en la respuesta: el cliente lo ve después. Si un agente falla ahí, el caso falla, igual que si fallara con un `preguntar`.
- **Un caso viejo contesta como antes.** En la vuelta 1, lo que el programa había mandado con `enviar` antes de la pregunta se entregaba al leerla, y lo que mostraba el agente se metía en la respuesta. Ya no se adelanta nada: sigue en la cola, como en una corrida de verdad. Si llega mientras se atiende la pregunta, no se cuenta ni se muestra en la conversación (es de una conversación anterior: se reconoce por su número). Y en un caso sin reglas de mensajes no se entrega nada de más: el resultado es el de la 0.6.
- **Una regla mal armada no pasa en silencio.** Después de `de` y de `a` vale solo el nombre exacto de un agente, `el programa`, o una copia que el programa de verdad crea con `crear ... llamado "..."`. El orden al revés, la regla sin terminar, palabras de más, la coma entre dos mensajes y una copia que no existe cortan antes de ensayar, con el renglón y cómo se escribe. Lo único que no se puede revisar es una copia con el nombre armado al correr.
- **"viaja" es una palabra, no un error de tipeo.** Una pregunta como "mi hijo viaja: quiero 3 yerbas" o "puede viajar mi pedido hoy" vuelve a ser una pregunta. Se toma por regla mal escrita solo lo que tiene la forma de una regla (un mensaje con mayúscula o con dos puntos, con `de` y `a` como mucho) o nombra un mensaje del programa.
- **El informe**: escribe `el programa` (no `(programa)`) en "No cumple"; y cuando algún caso falla y los agentes tienen algo recordado (el stock de Depósito), termina avisando que el ensayo arranca con eso y que `--olvidar` vuelve a empezar. Los casos de muestra pasan a ser diez, con "ingreso 30 azucar" (el aviso `Llego` a Compras, que sale con `enviar`).
Nota de la vuelta 3 (lo que se corrigió después de la segunda revisión):
- **La entrega va en el orden de la corrida de verdad.** En la vuelta 2, al entregar lo mandado con `enviar` por la pregunta, lo que había quedado mandado de antes se apartaba y se volvía a poner: el agente recibía los mensajes en otro orden que en la corrida de verdad, y si lo de antes lo preparaba (un inventario), el ensayo mostraba una conversación que no ocurre (`no tiene que viajar: Llego` pasaba aunque `Llego` viaja). Ahora la cola se vacía entera y en su orden: lo de antes llega primero y el agente lo recibe; sigue sin contarse y sin mostrarse. Las pruebas comparan con la corrida de verdad.
- **"en respuesta al N" dice el número que se ve.** Cuando un mensaje de antes se entregaba intercalado, el número quedaba corrido. Ahora se anota con qué número se mostró cada mensaje.
- **Una regla con la palabra clave mal escrita, debajo de una pregunta, se avisa**: `no tiene que viaja: Reponer`, `no tiene que viajar el reponer`, `no viaja: Reponer` (empieza como una regla, tiene una palabra parecida a "viajar" y nombra un mensaje del programa). No se miró solo cómo empieza: "no puede ser, ya está anotado" es una pregunta aunque el programa tenga un mensaje `Anotado`. Si es la última del archivo y no hay ninguna regla bien escrita, el error señala ese renglón y no el de la pregunta. Las preguntas raras que siguen cortando ("Tiene que viajar Juan", "tiene que viajar: hoy") quedan así a propósito, porque aflojar ahí deja pasar reglas mal escritas; el error ahora dice la salida: terminarlas con un signo de pregunta.
- **Una copia con el nombre armado al correr se mira después.** Antes, un solo `crear ... llamado <algo que no es un texto fijo>` apagaba la revisión de todas las copias de ese agente. Ahora las copias con nombre fijo se reconocen igual, y la que no se puede saber antes se compara, después de ensayar el caso, con los agentes que hubo: si no hubo ninguno con ese nombre, el informe lo avisa debajo del caso. Es un aviso y no un error, porque una copia se puede crear en una pregunta y no en otra.
- **`del programa` y `al programa`** dan un error que dice cómo va (`de el programa`, `a el programa`). No se aceptan las dos formas: una sola manera de escribir cada cosa.
- **Tope de renglones en la conversación del informe**: 60 (los primeros 50 y los últimos 10, con la cuenta de los salteados). Con dos agentes en bucle el informe volcaba cien mil renglones.
- **El anuncio de consultas** avisa que pueden ser más de una por pregunta cuando hay casos con reglas de mensajes y el programa consulta a la IA.
Nota de la vuelta de cierre de la 0.7 (un caso de más de un renglón):
- **`después: si`.** Hasta acá un caso era una sola pregunta, y por eso había quedado afuera confirmar un pedido en dos pasos. Ahora, debajo de la pregunta, uno o más renglones `después: ...` (también `y después:`, `después escribe:`) dicen lo que el cliente escribe a continuación **en la misma corrida**: cada uno entra en el `leer()` que sigue. Vale para las preguntas que tiene arriba, como una regla, y cierra la lista de preguntas del grupo. Las reglas (lo que dice y lo que viaja) miran **desde el último renglón**; lo contestado a los anteriores queda aparte y el informe de un caso que falla lo muestra (`A "quiero 20 azucar" había contestado: ...`). El caso se nombra `quiero 3 yerbas  →  si`. Si el programa no vuelve a pedir por teclado, el caso falla diciendo qué faltaba escribirle. Hasta 10 por caso; sin pregunta arriba o sin texto, error con el renglón. Se descartó que las reglas miren todo lo dicho desde la pregunta: un `tiene que decir: $ 105.000,00` se cumpliría con la pregunta de Ventas aunque después no anotara. Los casos sin `después:` andan igual, y la cuenta de consultas anunciada suma una vuelta por cada renglón.
Quedó afuera, y por qué: **exigir el orden** de los mensajes o **cuántas veces** viaja uno (el orden ya lo cuida el `contrato conversacion`; "una sola reposición" se prueba con `mensajes_enviados()` en una `prueba`); **mirar los campos** del mensaje (para eso están las pruebas del programa); **`--traza` con `ensayar`** sigue sin ir (la conversación sale sola en los casos que fallan). No se probó en una Windows de verdad.
*Mirada: el dueño que quiere saber si sus agentes se hablan bien, sin leer la traza · Esfuerzo: chico · Estado: hecha*

**126. Buzón entre programas: `usar buzon "deposito.mate"`**
Que un agente de un programa le pueda mandar un mensaje a un agente de OTRO programa de la misma PC, sin red: el mensaje queda en un archivo y se entrega, validado con el contrato, cuando el otro programa corre. Es la base del rumbo B (conectar programas entre máquinas). Tuvo una etapa de diseño revisada antes de programar.
Nota de lo decidido:
- **No gasta cupo.** `usar buzon "deposito.mate"`: `buzon` solo significa algo después de `usar` y antes de un texto (la misma rama que `python`), así que sigue sirviendo como nombre. Siguen 36 de 40 palabras y 48 de 48 funciones. Mirar un buzón es una orden de la línea de comandos (`buzon deposito.mate`), no del lenguaje.
- **Qué trae.** Mate lee el otro archivo (y lo que trae con `usar`) sin ejecutarlo ni cargar su Python. Quedan sus agentes como "agentes de otro programa" (destino de `enviar`, `simular` en una prueba, mostrar su nombre; todo lo demás, error claro) y los mensajes que cruzan (los de sus `al recibir`, sus `responde` y los que llevan adentro). Lo que llega a los dos programas desde el mismo archivo y renglón es lo mismo y no choca; un mensaje que cruza declarado distinto, o un agente con el mismo nombre, se avisa antes de correr.
- **El buzón es una carpeta** (`deposito.buzon`), con un archivo por mensaje: el "sobre" (programa y agente de origen y de destino, `id`, conversación, a cuál contesta y el mensaje como lo da `a_json`). Se escribe en un provisorio y se renombra. El nombre del archivo es el `id` (hora de arranque de la corrida, 20 cifras al azar y el número de orden con ceros adelante): el orden alfabético es el orden de envío.
- **Sale al terminar, y la memoria es el punto de compromiso.** Lo que va a otro programa se anota "por salir" y se guarda en el archivo de memoria junto con el estado de los agentes y los mensajes ya atendidos, en UNA escritura; recién después se reparte, se mueven los rechazados y se borran los atendidos. Con la X de la ventana no queda un mensaje enviado con el estado sin guardar (ni al revés), y lo que se cortó entre guardar y repartir sale al arrancar la corrida siguiente. Lo que identifica a un mensaje es (programa, `id`): el que recibe anota los que atendió y no los atiende dos veces.
- **Se atiende al final**, después de los renglones del programa (los ejemplos 12 y 13 primero preparan a sus agentes), solo con `correr`, en una sola pasada y con tope de 1.000 sobres por corrida. Cuando hubo buzón sale un renglón de resumen (`Buzón: atendí 2 mensajes (2 de ventas.mate).`, `Buzón: dejé 1 mensaje para deposito.mate; le llega la próxima vez que corra.`); un programa sin buzón no cambia en nada, ni en salida ni en archivos.
- **Contrato al llegar.** El destino valida con SU contrato y no lee el archivo del que envió. Lo que no se entrega (no es JSON, no es un sobre, es de una versión más nueva, es para otro programa, dice venir del propio, el agente no existe o no recibe ese mensaje, trae la forma reservada de un agente en cualquier profundidad, no cumple el contrato) va **intacto** a `rechazados`, con su `.motivo.txt` al lado y un `aviso:`, sin cortar ni cambiar el código de salida. Si el agente falla al atenderlo, además del error de siempre, también va a `rechazados` (no se reintenta para siempre; tampoco si hace saltar un límite).
- **Aviso de vuelta.** Por un mensaje rechazado vuelve un sobre de clase `falla` al que lo envió, que en su próxima corrida llega al `al fallar` de ese agente (o sale como `aviso:` si no lo tiene, si lo mandó el programa suelto o si el mensaje original ya no pasa su contrato). Nunca se contesta ni se avisa falla de una falla: no rebota.
- **`preguntar` prohibido** a un agente de otro programa (antes de correr si está escrito por su nombre, al correr si viene en una variable): ese programa puede no estar corriendo. `responder` sí anda: `remitente` es el agente del otro programa, y sin el `usar buzon` de su programa sirve solo para contestar. Un mensaje del `contrato conversacion` (que pide `preguntar`) no puede ir a otro programa.
- **Dos a la vez.** Los que escriben no se pisan (nombres distintos y renombrado). El que atiende toma un candado del sistema sobre `candado`, sin esperar (`msvcrt.locking` en Windows, `fcntl.flock` en lo demás); con el candado tomado relee la memoria y, si otra ventana guardó un estado distinto, no atiende y avisa.
- **La memoria no se rompe por los caminos viejos.** `guardar_memoria` conserva la parte `"buzon"` cuando no se la pasan: `corregir`, `lecciones`, `proponer` y la cuenta de consultas guardan como siempre. `--olvidar` no la toca. Una memoria sin buzón se escribe igual que antes, letra por letra.
- **`probar`, `verificar` y `ensayar` no leen ni escriben buzones** ni toman el candado. Lo enviado se ve con `mensajes_enviados()`, se contesta con `simular`, y `tiene que viajar: Reservar de Ventas a Deposito` anda. `--traza` marca `al buzón: sale al terminar`, `del buzón` y lo que no se entregó.
- **Seguridad.** Los nombres que vienen en un sobre nunca arman una ruta: el programa se busca en el listado de la carpeta. `escribir_archivo` y `agregar_a_archivo` no escriben dentro de una carpeta `.buzon`. Un mensaje para otro programa no puede llevar un agente adentro y pesa hasta 1 MB.
Quedó afuera, y por qué: **quedarse escuchando** (un mostrador de todo el día manda y recibe al salir con `chau`; va junto con el pendiente de guardar después de cada consulta); **firmar los sobres** (quien escribe en la carpeta puede hacerse pasar por otro programa o usar por adelantado un `id`; es del rumbo B); **vencimiento** de los mensajes y **limpiar `rechazados`**; **agentes dentro de un mensaje** entre programas (la forma `{"agente", "programa"}` queda reservada); **recortar el motivo** de una falla antes de mandarlo a otro negocio; **carpetas sincronizadas** (OneDrive, Dropbox). El candado de Windows (`msvcrt.locking`) no se pudo probar en esta tanda (se programó y se probó en Linux): falta correr una vez las pruebas de dos procesos con `py` en Windows.
- **Vuelta 2: lo que se corrigió.** El `id` arranca con la hora universal de arranque de la corrida **con millonésimas de segundo** (las 5 primeras de sus 20 cifras hexadecimales; las otras 15 siguen al azar), así que dos corridas seguidas del mismo programa (un `.bat`) quedan en orden; antes iba al segundo y el orden entre corridas del mismo segundo salía al azar. Al cerrar la corrida, **también si se cortó con un error o con Ctrl+C**, lo que un agente ya había dejado para otro programa y seguía en la cola pasa a "por salir" y se guarda junto con su estado (antes un mostrador cerrado con Ctrl+C guardaba el pedido anotado y perdía el mensaje para Depósito); lo que encoló un agente cortado a mitad de un mensaje no sale, igual que su estado. Un programa que se corta sin atender su buzón **avisa cuántos mensajes quedaron esperando**. El aviso de falla de un mensaje reintentado desde `rechazados` lleva el número del intento (`.falla-2`), así el que envió se entera de nuevo; el motivo de una falla se muestra en un renglón. La orden `buzon` no cuenta como "esperan" lo ya atendido o repetido, avisa de carpetas o accesos directos con nombre de mensaje y rechaza un archivo que no es `.mate`. En la `consola`, un `enviar` a otro programa avisa que no sale. `escribir_archivo` no pisa la memoria de un programa nombrado con `usar buzon`. `lecciones(Deposito)`, `aprender(...)` y `Deposito.stock` dicen que el agente es de otro programa. El ejemplo de Ventas no manda dos veces el mismo pedido, y su encabezado y el README mandan a copiarlo a una carpeta propia (`*.buzon/` y `*.memoria.json` quedaron en `.gitignore`).
*Mirada: el dueño con dos programas en la misma PC (mostrador y depósito) que quiere que se avisen solos · Esfuerzo: grande · Estado: hecha (vuelta 2)*

**127. Los datos del negocio: lo que no está cargado no se inventa (0.7.1)**
El dueño probó el equipo de `nuevo equipo` con un modelo de verdad (Ollama, qwen2.5:7b). A "hola, que horarios tienen?" la IA contestó "atendemos de lunes a viernes de 8 a 18hs": inventado, el programa no tenía ningún horario. A "tenes cafe?", "no trabajamos con café. Podés pedirlo si querés". Con una lección puesta a mano ("no inventes datos del negocio") mejoró, pero dijo "no trabajamos con horarios específicos". Las instrucciones a la IA solo traían la lista de precios, y los frenos miran precios, palabras prohibidas y largo.
Nota de lo decidido:
- **No gasta cupo y no toca el intérprete.** Es Mate común, en el ejemplo 12 (de donde lo toman el 13, `nuevo mostrador` y `nuevo equipo`). Siguen 36 de 40 palabras y 48 de 48 funciones. En `mate.py` cambiaron solo los textos de `nuevo` (encabezados, pasos, pruebas de los programas creados) y `VERSION`.
- **Dónde se cargan: `sea datos_del_negocio = { horario: "", direccion: "", telefono: "", formas_de_pago: "", entregas: "", promociones: "", otros: "" }`**, arriba del programa, al lado de `unidades_para_envio`. Se eligió un mapa escrito en el programa y no un archivo aparte: es la misma forma que ya tiene lo que el dueño cambia (un `sea` arriba de todo), no suma un cuarto archivo a `nuevo` ni una función para leerlo, y `verificar` avisa si se rompió una comilla. Vienen vacíos.
- **Tres defensas, y la que importa no depende del modelo.** (1) Antes de consultar a la IA, el programa reconoce por palabras las preguntas por el horario, la dirección, el teléfono, el pago, las entregas y las promociones (`temas_del_negocio()`, una lista por tema, sin tildes) y contesta él: el dato cargado tal cual ("Horario: ...") o "Sobre el horario: eso te lo confirma una persona." La IA no se entera de la pregunta. (2) Las instrucciones llevan `DATOS DEL NEGOCIO` (los vacíos, como "SIN CARGAR") y la orden de no inventar. (3) A la respuesta de la IA, después de los frenos, el programa le busca días, horas, plazos, formas de pago, promociones, teléfonos y frases de dirección: cada cosa pasa solo si está escrita en los datos cargados; si no, al cliente le llega lo que el programa sabe de ese tema. No es un freno de `frenos { }` porque depende de los datos del programa y haría falta una clave nueva; es una función (`sin_inventar`) que se llama al lado de `consultar_ia`.
- **Con un pedido en la misma frase** ("cuanto salen 2 yerbas? aceptan tarjeta?") van la cuenta y el dato. Un pedido claro sigue siendo un pedido.
- **De lo que no está en la lista, solo "Eso no lo trabajamos."** Si la frase no nombra un producto de la planilla y la IA dice que no se trabaja, se corta ahí (el modelo ofrecía pedirlo).
- **Un producto en cero se avisa.** A "tenes fideos?" (sin cantidad: contesta la IA) el programa le agrega "De Fideos secos ahora no hay stock." En el equipo Ventas se lo pregunta a Depósito (una consulta, la que el contrato de la conversación permite: por eso solo cuando la frase nombra UN producto).
- **Al arrancar se muestran los datos cargados y los que faltan**, en renglones de menos de 100 letras. Un dato mal escrito (sin comillas) cuenta como vacío y lo dice la prueba "tu planilla está bien cargada".
- **Casos de muestra.** `casos.txt` y `casos_del_equipo.txt` suman "hola, que horarios tienen?", "a que hora abren?", "donde quedan?", "aceptan tarjeta?", "me pasas un telefono?" y "tenes fideos?". Esperan los datos vacíos: lo dicen su encabezado, el paso de `nuevo` y el manual.
Quedó afuera, y por qué: **entender la pregunta por su sentido** (es por palabras: "¿están ahora?" va a la IA, y "¿dónde consigo yerba?" recibe lo de la dirección); **revisar todo lo que un modelo puede inventar** (la revisión ve lo que se puede reconocer por su forma); **avisar el stock en cero de dos productos a la vez en el equipo** (el contrato deja una consulta a Depósito por pregunta); **llevar esto a los equipos ya creados** (son copias fijas: hay que crearlos de nuevo). **No se probó todavía con el modelo de verdad** que mostró el problema: lo que se probó es con respuestas simuladas, incluidas las tres que dio ese modelo.
Nota de la vuelta 2 (lo que encontraron el revisor y el probador sobre la vuelta 1):
- **La revisión de la respuesta dejaba pasar formatos muy comunes** ("hasta las 18", "8 a 18", "8-18", "08.00", "a las nueve", "todos los días", "Av. Corrientes 1234", un mail, "Visa", "2x1", "mañana mismo"). Ahora se arma una lista de *menciones* (hora, plazo, día, pago, promoción, contacto, lugar) y cada una se compara **con el dato de su tema**, no con una bolsa de todas las palabras: el "11" del teléfono ya no habilita "abrimos a las 11", lo que un dato niega ("No aceptamos tarjeta") no cuenta como sabido, y los rangos van como serie ("lunes a viernes", "8 a 17": con otro orden no pasan). Si de un tema no hay nada cargado, también frenan las palabras flojas que hablan de él ("abrimos", "aceptamos", "te llega"). Un número seguido de una medida o un bulto no es una hora ("de 10 a 25 kg"), "estamos en contacto" no es una dirección, y las palabras de la planilla no cuentan como inventadas.
- **Sigue siendo por palabras: ataja lo más común, no todo.** Los encabezados, el manual y el ejemplo 12 lo dicen así (antes prometían que la respuesta "no le llega al cliente", sin matices), y el ejemplo 12 tiene una prueba con respuestas inventadas que hoy pasan, para que el límite quede a la vista.
- **Más palabras para reconocer la pregunta** ("qué días", "cuándo", "pasar", "local", "llego", "web", "visa", "transfe"...), y las *flojas*: palabras que también se usan para otra cosa ("pago", "sábado", "hora") no agregan nada cuando la frase ya se contestó como un pedido con su cantidad. Un saludo ("buen día") o "¿trabajan café?" no se toman por una pregunta por el horario.
- **Un producto y un dato en la misma pregunta** ("¿cuánto sale la yerba? ¿aceptan tarjeta?", "¿dónde consigo yerba?") perdían el producto: ahora el programa contesta el renglón de la lista, con el aviso de stock, y el dato. Sin IA.
- **"Eso no lo trabajamos."** vale también para "no tenemos", "no contamos con", "no vendemos"; y no se impone cuando el "no" habla de otra cosa ("no vendemos por menor").
- **El intérprete, un solo cambio de texto:** adentro de unas llaves, a "esperaba '}' y encontré ..." se le agrega qué mirar (la coma que falta en el renglón de arriba, o las comillas adentro del texto). Es el error más común al cargar un dato con el Bloc de notas.
- Quedó afuera: que el ensayo con `--ia-simulada` sin archivo muestre "Eso no lo trabajamos." (ahí contesta el texto de reserva de la lista); un pedido con una palabra de más en el equipo sigue sin preguntar "¿Lo anoto?" (ya pasaba en 0.7); los pasos de `nuevo` siguen nombrando `notepad` en Linux; y **sigue sin probarse con el modelo de verdad**.
Nota de la vuelta 3 (lo que encontraron el revisor y el probador sobre la vuelta 2):
- **Un teléfono sin comillas se le decía cambiado al cliente.** `telefono: 4555-1234,` es una resta para Mate (da 3321) y a `01145551234` le saca el cero; el programa lo aceptaba "porque un número suelto también vale" y contestaba "Teléfono: 3321.". Ahora un dato que no es un texto cuenta como vacío (también un número), `datos_mal_puestos()` dice "el dato 'telefono' está sin comillas y Mate lo tomó por un número (leyó 3321)", la prueba "tu planilla está bien cargada" falla con ese texto y al arrancar sale el aviso de que hay algo mal escrito. `verificar` no lo ve (para Mate es un número bien escrito): el manual ya no promete que sí.
- **El nombre de un dato cambiado** (`Horario`, `dirección`) dejaba el dato sin cargar en silencio: ahora `probar` dice cómo tiene que quedar escrito. Un renglón propio del dueño, con otro nombre, sigue valiendo.
- **Más maneras de inventar que se ven:** "Dirección: Belgrano 300", "el local está en...", "vení a...", "retirás por...", "somos de...", "estamos frente a...", cuadras y sucursales; "24/7", "de mañana", "de tarde"; "transferir", "pagás como quieras", "pagos electrónicos", "te lo fiamos", "a fin de mes"; "llega mañana", "entrega inmediata"; "pagás 2", "te hago precio"; y el pedido mínimo, que no es de ninguno de los seis temas: se compara con `otros` y, si no está, va "Eso te lo confirma una persona."
- **Menos frenadas de más en los cierres de un modelo:** "Cualquier cosa, escribinos." (sin decir por dónde), "buen fin de semana", "nos vemos el lunes", "en el día de hoy", "los precios de esta semana", "en un rato te confirman", "estamos en lo que necesites", "podés pedir de 1 a 5" y "una de las 2" pasan.
- **Más preguntas que contesta el programa:** "¿puedo ir ahora?", "¿están hoy?", "¿están en capital?", "¿cómo los ubico?", "¿tienen número?", "¿hacen 2x1?", "¿hacen precio por cantidad?". ("¿Qué tenés hoy?" y "¿cómo están hoy?" siguen yendo a la IA.)
- **Con la dirección cargada, "Llamanos al 4555-1234" ya no se cambia por la dirección**: el "al 4555" es de un teléfono, no la altura de una calle.
- **"Eso no lo trabajamos." se mira antes que los datos** (`revisada()`): si la IA dice "no tenemos por ahora, la semana que viene entran", al que preguntó por algo que no está en la lista le llega que no se trabaja, y no "sobre las entregas...". Y un dato cargado que diga "no trabajamos los feriados" ya no se puede cambiar por esa frase. "No tenemos todo, pero..." y "no tenemos sucursales" no se toman por un producto que no se trabaja.
- **A "¿hacen envíos a Córdoba?"** va la regla de las unidades y, si está cargado, el dato `entregas` (los plazos y las zonas).
- **El intérprete, dos textos:** a un error adentro de las llaves de un texto se le agrega que eso Mate lo toma por una cuenta y cómo poner una llave literal; y a "los miles no llevan punto", que lo que no es una cantidad (un teléfono, una fecha) va entre comillas.
- Quedó afuera: **cuando la IA mete un dato inventado en un saludo, al cliente le sigue llegando solo el reemplazo** ("Sobre el horario: eso te lo confirma una persona."); cortar la respuesta por frases no es seguro (un punto también está en "Av." y en "8.30"). **Con stock en cero, si la IA afirma que hay**, siguen llegando las dos frases ("Sí, tenemos... De ... ahora no hay stock."); y si la pregunta no nombra el producto, no se frena. **Un producto de la lista y otro que no en la misma pregunta** ("¿tenés café y yerba?"): el "podés pedirlo" pasa. En el equipo, **un pedido claro que nombra "el local" sin preguntar** no agrega el dato (con una pregunta, sí: va la cuenta y el dato). "Al contado" en una frase sobre precios se sigue tomando por una forma de pago. Un renglón de `datos_del_negocio` borrado queda vacío sin más aviso que el "sin cargar" del arranque. `{consultar}` adentro de un dato sigue dando "no existe 'consultar'".
Nota de la vuelta 4 (lo que quedó abierto de la vuelta 3):
- **Lo que está escrito en la planilla no es un dato inventado.** Con una presentación escrita "caja 12 x 900 ml", "pack 6x1.5 l" o "bolsa 10 x 1 kg", toda respuesta que la nombrara se tomaba por una promoción inventada (y "pack 8.30 cm", por un horario): al cliente le llegaba "Sobre las promociones: eso te lo confirma una persona." en vez del precio, también con `--ia-simulada`. Ahora, antes de mirar la respuesta, el programa saca de ella cada nombre y cada presentación que esté tal cual en la planilla (`sin_lo_de_la_planilla()`); un "12 x 900" de una presentación tampoco cuenta aunque la IA no la diga entera, si atrás trae una medida o la misma palabra que en la planilla ("viene de a 12 x 900 ml"); y una hora con dos puntos, un porcentaje o un número largo que estén en una celda ("Alcohol 70%") pasan. Lo que la IA inventa se sigue frenando: valen las celdas enteras, no sus números sueltos (con "12" en la planilla, "abrimos a las 12" no pasa; con "2x1 litro" o "x 3", "hay 2x1 en yerba" y "llevando 4x3" tampoco: ver la nota de la vuelta 5).
- **`probar` mira tu planilla con la revisión:** la prueba "tu planilla está bien cargada" pasa cada renglón por `dato_inventado()` (`renglones_frenados()`) y, si alguno se frenaría, dice cuál. Desde la vuelta 7 no se conoce ningún renglón de una planilla leída de un archivo que se frene (hasta la vuelta 6 se frenaba la celda que era solo "3x2" o "10 x 1", y la prueba avisaba de esa): queda como red por si aparece alguno (mira hasta los primeros 300 renglones, para no tardar con una planilla larga).
- **"Bulto cerrado"** ("los precios son por bulto cerrado", "caja cerrada", "pack cerrado") ya no se toma por un horario. "Cerrado" en otro lugar, sí.
- **Nota de la vuelta 5: una promoción inventada no pasa por parecerse a una presentación.** El arreglo anterior dejaba pasar "Hay 2x1 en yerba." si en la planilla había una presentación "2x1 litro" o "pack 2 x 1 l", y "llevando 4x3 te ahorrás uno" si había una presentación "x 3". Ahora un "N x M" de la respuesta se mira entero (no se le saca una punta porque "x 3" esté en la planilla) y, dicho suelto, pasa solo si está así en una celda y atrás trae una medida ("2 x 1 litros") o la misma palabra que en la celda ("12 x 10 sobres"). Una celda que es solo "3x2" no se exceptúa cuando la IA la dice suelta (desde la vuelta 7, el renglón "Jabón (3x2)" sí pasa, y `probar` ya no avisa de esa celda). Queda un límite: si el dueño tiene un producto o una presentación que ES la promoción con algo más ("Promo 2x1 yerba", "pack 3 x 2"), nombrarla entera pasa, porque está en su planilla.
- **Nota de la vuelta 6: un tamaño no es una promoción.** Con una presentación que era solo el "N x M" ("6x750", "12x900", "6 x 2,25", "12 x 454"), a "¿cuánto sale el vino tinto?" le llegaba "Sobre las promociones: eso te lo confirma una persona." en vez del precio. Una promoción es "llevás N, pagás M": dos números enteros, y el segundo más chico. Ahora un "N x M" cuenta como promoción solo así ("2x1", "3 x 2", "12x10"); si el segundo número es igual o más grande, o alguno tiene decimales ("12x900", "6 x 2,25", "6x1.5"), es un tamaño y pasa, esté o no en la planilla. Lo de la vuelta 5 sigue igual para los que sí parecen una promoción: una celda que es solo "3x2" o "10 x 1", dicha suelta, se frena (en la vuelta 6 se frenaba también el renglón de ese producto y `probar` lo avisaba; eso cambió en la vuelta 7).
- **Nota de la vuelta 7: el renglón de la lista, dicho como lo arma el programa, nunca es un dato inventado.** Con una presentación que era solo "6x2.25", "6 x 2.25" o "12x1.50" (el pack de gaseosa de 2,25 l), a "¿cuánto sale el agua mineral?" le llegaba "Sobre el horario: eso te lo confirma una persona." (el "2.25" parece una hora); y con una celda "3x2" o "10 x 1", "Sobre las promociones: ...". Ahora, antes de revisar la respuesta, el programa le saca cada presentación que vaya entre paréntesis pegada atrás del nombre de ese mismo producto, que es como él arma el renglón: "Agua mineral (6x2.25)", "Jabón (3x2)", "Harina 000 (10 x 1)" (`sin_los_renglones()`; no importan mayúsculas ni tildes). Vale para cualquier celda. Fuera de esa forma exacta todo sigue igual: "Hay 3x2 en jabón.", "Jabón: 3x2." o "Pan (3x2)" (la presentación de otro producto) se siguen frenando. Con esto `probar` ya no encuentra renglones que avisar en "tu planilla está bien cargada"; la revisión queda ahí como red.
- Quedó afuera: una presentación con el segundo número más chico, o que parezca una hora ("6x2.25"), que la IA diga de otra manera que el renglón de la lista (sin los paréntesis, otro orden, o sin la medida) se sigue frenando; al revés, una celda de dos palabras o más dicha entera pasa aunque parezca un dato (con una presentación "24 hs", "Atendemos 24 hs" pasa: es así desde la vuelta 4); y el resto de las frenadas de más con los datos vacíos ("te aviso a la tarde", "es precio de contado").
*Mirada: el dueño que atiende con un modelo local y vio que le inventaba el horario · Esfuerzo: mediano · Estado: hecha (vuelta 3)*

**128. Socios: agentes de negocios distintos que se hablan por una carpeta compartida (0.8)**
Hasta la 0.7 dos programas se hablaban solo si estaban en la misma carpeta de la misma PC.
El rumbo de la 0.8 es que el programa de un negocio le hable al de OTRO negocio, en otra
máquina: un comprador con su proveedor. Sin gastar cupo (siguen 36 palabras y 48 funciones:
`socio` y `acepta` solo significan algo después de `usar`) y sin red: Mate no abre
conexiones ni levanta servidores, solo lee y escribe archivos en una carpeta que ven las dos
máquinas (de OneDrive, Google Drive o Dropbox, de red, o un pendrive).
- **En el programa:** `usar socio Proveedor acepta Cotizacion, SinStock`. El socio queda como
  destino de `enviar` y como `remitente`, con las prohibiciones de un agente de otro
  programa. Se le manda al negocio; lo recibe el único agente que tiene ese `al recibir`
  (`verificar` lo exige antes de correr). `acepta` es la lista cerrada de lo que se le recibe.
- **La clave:** una por par de negocios, 40 cifras al azar más 4 de control. Vive en
  `<programa>.socios.json`, al lado del programa (nace con permisos cerrados donde el sistema
  lo permite), nunca en el `.mate`, ni en la carpeta compartida, ni en la traza, ni en un
  error, ni como parte de una orden. La orden `socio` (`invitar`, `aceptar`, `renovar`,
  `quitar`) la genera y dice cómo pasarla por fuera: en un archivo de invitación (pendrive) o
  dictada (se muestra una sola vez, y solo en una ventana de verdad; del otro lado se tipea
  sin que se vea). En pantalla queda el **número de control**, que los dos comparan por
  teléfono. Las funciones de archivos, `usar`, `correr`, `--traza=` y `--guardar=` se niegan
  sobre `*.socios.json` y `invitacion-mate*.txt`.
- **El sobre firmado** (`"mate_buzon": 2`): HMAC-SHA256 de todo el sobre menos la firma,
  escrito de una sola manera, con una clave derivada por sentido (lado A o B: un sobre propio
  devuelto no verifica). Lleva un número de orden por socio y por sentido: se acepta fuera de
  orden, una sola vez. Antes de usar cualquier dato del sobre se comprueba la firma; el socio
  lo da la carpeta donde apareció el archivo. Lo que no verifica va a `rechazados` (local, con
  cupo) y no se contesta. El reloj del otro no decide nada.
- **La carpeta compartida:** `de-a` y `de-b`, cada lado escribe en la suya. Aguanta archivos
  a medio llegar (se dejan; a las 24 horas locales de seguir rotos, a rechazados), copias en
  conflicto, archivos revividos, la carpeta ausente (queda por salir) y basura (no se abre lo
  que no es un archivo común, no se sigue un acceso directo, no se borra lo ajeno).
- **El `si` del dueño:** nada de otro negocio llega a un agente sin un `si`, mensaje por
  mensaje. Se valida ANTES de preguntar (el `acepta`, el contrato, los topes: 8 KB, 500 letras
  por texto, 4 niveles) y se muestra entero, con los textos entre comillas y lo que no se ve
  escapado. Entrega exactamente una vez: el número deja de figurar "sin entregar" en la misma
  escritura de memoria que guarda el estado del agente, y lo que espera el `si` se verifica
  de nuevo al entregar.
- **Los avisos de falla entre negocios** llevan un código de una lista cerrada (nunca el
  texto de un error), solo valen por un mensaje enviado de verdad a ese socio (uno por
  mensaje) y, si disparan un `al fallar`, también pasan por el `si`.
- **El buzón local (P161):** entrega solo lo que viene de un programa conocido (uno que este
  nombra con `usar buzon`, o uno de la carpeta que lo nombra a él), no le contesta a un
  desconocido, y un aviso de falla tiene que nombrar un mensaje enviado de verdad. Los
  ejemplos de la 0.7 siguen andando sin cambios.
- **Para ensayar:** el ejemplo 14 (`14_comprador.mate`, `14_proveedor.mate`, `14_trato.mate`)
  y `nuevo socio`, que arma los dos negocios y la carpeta compartida en una sola PC, con una
  clave de ensayo y los pasos para copiar en PowerShell.
- Quedó afuera, a propósito: **cifrar el contenido** (quien ve la carpeta compartida lee los
  mensajes), cualquier conexión de red, `preguntar` entre negocios, más de dos negocios por
  carpeta y la entrega automática sin `si`. Y sin hacer: una huella de la declaración de cada
  mensaje dentro del sobre (para avisar "tu socio tiene Pedido declarado distinto"), y un
  "no a todos los de este socio". **No se probó en una Windows de verdad** (los permisos del
  archivo de la clave, `getpass` en PowerShell, las uniones de carpetas) **ni con un
  OneDrive, un Google Drive o un Dropbox reales**: las copias en conflicto y las demoras
  están simuladas en las pruebas.
*Mirada: el mayorista que quiere que su programa de compras le hable al de su proveedor · Esfuerzo: grande · Estado: hecha*

**129. `numero("3.500")` son tres mil quinientos, y arreglos de los socios (0.8.1)**
Una versión chica, con un cambio que importa y varios arreglos de lo que quedó anotado al
cerrar la 0.8. Sin palabras ni funciones nuevas (siguen 36 y 48).
- **CAMBIO DE COMPORTAMIENTO: el número "3.500".** Hasta la 0.8, `numero("3.500")` daba 3,5 y
  `numero("35.000")` daba 35. En la Argentina eso es tres mil quinientos y treinta y cinco
  mil, y una lista de precios de verdad cae justo ahí: el programa cobraba mil veces menos y
  no avisaba. Desde la 0.8.1, en un **texto** que se pasa a número, un solo punto, sin coma,
  con una parte entera de una a tres cifras que no empieza con cero y **exactamente tres
  cifras** atrás es el punto de los miles: `"3.500"` → 3500, `"35.000"` → 35000, `"-3.500"` →
  -3500. Siguen siendo decimales `"3.5"`, `"3.50"`, `"0.500"`, `"3.5000"` y `"1234.567"`, y la
  coma sigue siendo la de los decimales. Es una sola regla para todos los lugares donde Mate
  pasa un texto a número: `numero()` (y por lo tanto lo que se lee con `leer()`) y las celdas
  de `leer_tabla()`, que ya leía `3.500` como 3500 desde la 0.5. **Los números escritos en el
  código de un programa no cambian**: `3.5` es tres y medio y un `3.500` suelto sigue dando
  el error que explica cómo se escribe.
- Nota de lo decidido, y lo que NO se pudo resolver: la regla no puede saber si `"1.250"` es
  plata (mil doscientos cincuenta) o una cantidad con tres decimales (un kilo y cuarto). Se
  eligió lo más seguro para plata, que es lo que pidió el dueño, y el manual dice en negrita
  que las cantidades con decimales se escriben con coma. Dos consecuencias que hay que saber:
  (1) `numero(texto(1.125))` ya no devuelve 1,125 sino 1125: un programa que guarda un número
  con tres decimales en un archivo con `texto()` y lo lee después con `numero()` o
  `leer_tabla()` lo lee mal; el manual manda a guardarlo con `pesos(x, 3)` o `a_json`. (2) En
  una planilla, una celda `0.500` pasó de leerse 500 a leerse 0,5 (medio), y `$ 0.500` también:
  con un cero adelante nadie escribe quinientos, y medio kilo sí se escribe así. No se tocó
  el freno de precios (`importes_de`), que ya leía `$ 3.500` como 3500, ni el `numero_de` del
  ejemplo 12, que ya sacaba los puntos de miles de lo que escribe el cliente.
- **Socios, cambiar solo la carpeta:** `socio carpeta comprador.mate Proveedor
  --carpeta=F:\Compartida` cambia dónde está la carpeta compartida y nada más (la clave, el
  lado, las huellas de antes y la cuenta de los mensajes quedan). Antes, si el pendrive pasaba
  de `E:` a `F:`, la única salida era renovar la clave. Pasa por los mismos controles que al
  cargarla (carpeta de verdad, aparte de la del programa y de la de otro socio). El aviso `no
  veo la carpeta compartida` ahora dice qué hacer y muestra esa orden lista para copiar (y
  ya no termina en "¿...conexión?.").
- **Socios, archivos del sistema:** `desktop.ini`, `Thumbs.db`, `.DS_Store`, los `._algo` de
  una Mac, los `~$algo` de Office y parecidos se ignoran en silencio en `de-a`/`de-b` (antes
  disparaban en cada corrida "hay 1 cosa que no es un sobre... sacalo a mano", y Windows los
  vuelve a crear). Se mira solo el nombre, nunca se abren, y algo con la forma de un sobre
  nunca cuenta como archivo del sistema.
- **Ejemplo 14 y `nuevo socio`:** el `al fallar` del comprador marca el pedido como
  `rechazado` y dice qué hacer (llamar al proveedor; para pedirlo de nuevo, otro número de
  pedido). Antes mostraba un renglón y el pedido quedaba "pedido" o "confirmando" para
  siempre. Un pedido cuyo mensaje se **pierde** sin aviso sigue quedando esperando: no hay
  reenvío.
- **Qué se le pasa al otro negocio:** el manual y la salida de `nuevo socio` dicen qué
  archivos recibe el otro negocio para arrancar (su programa, `trato.mate` y Mate) y cuáles
  no se pasan nunca (el `.socios.json`, la memoria, la bitácora, la carpeta `.buzon`, la
  carpeta del ensayo entera).
- **Chicos:** un número de más de 60 cifras no viaja entre negocios (se rechaza antes de
  preguntar "¿Lo entrego?"; antes se mostraba recortado y el agente lo recibía entero); un
  sobre de socios copiado a mano al buzón local se rechaza diciendo eso, y no "lo escribió una
  versión más nueva de Mate".
- **Instalar Python en Windows:** la guía (manual, página, `instalar.bat`, `mate.bat`) pone
  primero el "Python install manager" (Microsoft Store, o el `.msix` de python.org), que es lo
  que hoy recomienda la documentación oficial de Python; el instalador clásico (`.exe`) está
  marcado como en retirada desde Python 3.14 y no se va a producir desde la 3.16. Se deja
  como alternativa, con su casilla "Add python.exe to PATH". Verificado contra
  docs.python.org y python.org el 25/11/2026. **Sin probar en Windows real**: ni el
  administrador de instalación, ni que `instalar.bat` y `mate.bat` encuentren el Python que
  instala (prueban `python` y `py -3`).
- **Correcciones de la revisión (sobre `bdf2885`):** el "qué hacer" de un pedido rechazado
  mandaba al "último renglón del programa", y ahí hay una llave de una prueba (el pedido está
  en el medio, y abajo hay once `enviar Pedir` de pruebas). Ahora los dos textos del ejemplo
  14, la salida de `nuevo socio` y el manual dicen que se busque el número del pedido (A-17)
  con Edición, Buscar: es el único renglón donde figura. El comprador recuerda en cada
  corrida los pedidos que siguen esperando cotización o confirmación (antes, si el dueño le
  decía `no` a la cotización o al aviso de falla, el pedido quedaba esperando callado). La
  pregunta de un aviso de falla explica que con `no` el programa no se entera. `socio
  carpeta` cuenta los mensajes propios que quedaron sin traer en la carpeta de antes y dice
  qué hacer. El aviso `no veo la carpeta compartida` va en renglones cortos, aclara que
  `F:\Compartida` es un ejemplo y se explica entero una sola vez por corrida. El ejemplo 12
  avisa que su `numero_de("0.500")` da 500 (cuenta unidades) y `numero("0.500")` da 0,5.
- **Peligros conocidos de la regla del "3.500", sin freno en la corrida:** una cantidad con
  tres decimales escrita con punto (`"1.250"` kilos, un coeficiente `"1.105"`) se lee como
  miles (1250, 1105), al teclearla, en una planilla o al releer lo que guardó `texto()`:
  cerca de 1 de cada 10 números con decimales tomados al azar entre -2000 y 2000. Mate no
  avisa. `pesos(x, 3)` redondea a tres decimales; lo único exacto para guardar y releer un
  número es `a_json`/`de_json`. `numero("01.000")` da 1 (con un cero adelante es decimal,
  igual que `"0.500"`). Falta evaluar un aviso cuando una columna de cantidad, kilos o stock
  trae ese formato.
- Quedó afuera: mostrar los decimales de un socio con todas sus cifras (0.30000000000000004
  se sigue viendo 0.3 en la pregunta), el reenvío de un mensaje perdido, y todo lo demás que
  figura abierto en el registro de la 0.8.
*Mirada: el mayorista que carga su lista de precios como la escribe · Esfuerzo: medio · Estado: hecha*

**130. Agentes que se hablan en su propio idioma, cifrado (0.9)**
- **Qué faltaba.** Los socios de la 0.8 firmaban pero no cifraban: quien veía la carpeta
  compartida leía todo. Y el trato decía qué mensajes existían, pero no en qué orden: nada
  impedía una confirmación sin pedido, ni se veía en qué andaba cada pedido.
- **El cifrado.** El modo va en la clave (otras cifras de control: una 0.8 no carga una
  clave cifrada). Con clave cifrada el sobre es `{mate_buzon: 3, socio, sal, cifrado}`:
  ChaCha20-Poly1305 del paquete `cryptography` (opcional; Mate no trae cifrado propio), una
  clave por sentido y por mensaje (HMAC de la clave, el lado, una sal al azar y el número),
  todo lo que va en claro autenticado, y el interior rellenado a escalones de 4096 bytes.
  La biblioteca se usa por una sola puerta, que la prueba con el caso conocido de la RFC
  8439 una vez por corrida; si falta, está rota o no lo pasa, cuenta como ausente.
- **Nunca baja solo a sin cifrar.** Sin biblioteca, con un socio cifrado no se manda ni se
  entrega (lo que sale queda anotado). Un sobre firmado de un socio cifrado se rechaza
  aunque su firma cierre. `socio aceptar` de una clave sin cifrar sobre un socio cifrado
  frena (pide `--sin-cifrar` y un `si`); `socio renovar` sin biblioteca no genera una sin
  cifrar sola; y una clave sin cifrar que aparece donde hubo una cifrada no se usa.
  `socio cifrar` pasa un socio a cifrado. El número de control se muestra con el modo.
- **El trato con pasos.** `contrato conversacion { id, entre, inicio, final, pasos }` y
  `usar socio X como papel`. Al cargar: dos papeles, alternancia estricta, un solo turno
  por estado, sin vueltas, sin estados sueltos ni sin salida, el campo del id en todos los
  mensajes. Al mandar, un paso que no toca es un error en el renglón (y no se contesta lo
  que todavía espera el `si`). Al recibir, se rechaza antes de preguntar, con el código
  `orden`; lo que llega antes que su anterior espera en vez de rechazarse. Un `no`, una
  falla o un aviso autenticado cierran la conversación en los dos lados (el aviso cierra
  solo lo que dice el registro propio, no lo que repite el aviso).
- **La huella del trato** (sha256 de los mensajes, reglas y pasos en forma canónica; se
  muestra como 8 cifras) viaja en cada mensaje: tratos distintos se notan en el primero
  (código `trato`), con las dos huellas a la vista. La muestran `verificar` y `buzon`.
- **`buzon`** muestra por conversación: por salir, enviado, espera tu `si`, el socio
  contestó, terminó, rechazado (y "se cortó" si cambió la clave con algo en el aire).
- **Lo que corrigió la revisión.** El último mensaje del trato, si el socio no lo atiende,
  ya no deja "terminó" de un lado y "rechazado" del otro (el aviso lo pasa a rechazado), y
  mientras no salió figura "por salir". La orden `socio cerrar programa.mate Socio PEDIDO`
  (o `--todas`) cierra de un lado las conversaciones que no van a seguir: sin ella, al
  llegar al tope de 250 abiertas la única salida era `--olvidar` en los dos negocios; el
  aviso del tope dice la orden. La orden para instalar la biblioteca con el Python en uso
  se puede pegar en PowerShell (ruta pelada, o con `&` si trae espacios). Un socio que no
  manda huella recibe su propio motivo (`sin_trato`), no "trato distinto". Un pendiente
  cuyo archivo se borró ya no traba la conversación; un mensaje imposible con número
  salteado se rechaza al día; un sobre repetido se borra con aviso; una biblioteca rota no
  ensucia la pantalla ni se anuncia como "falta"; antes del `si` los números se muestran
  exactos; y `socio aceptar --sin-cifrar` cuenta lo anotado que va a salir a la vista.
- **Compatibilidad.** Claves, memorias y sobres de la 0.8/0.8.1 se leen igual; un socio sin
  cifrar y sin pasos manda sobres idénticos a los de antes. Cambia a la vista: la pregunta
  del `si` y `buzon` dicen `cifrado` o `SIN cifrar` al lado del control, y hay un aviso por
  corrida por cada socio sin cifrar. Sin palabras clave ni funciones nuevas (36 y 48).
- **Pruebas.** `pruebas/test_cifrado.py`: vector fijo del sobre, alteraciones de cada
  parte, rechazo estricto por modo, la biblioteca ausente (simulada) y rota (en un proceso
  aparte), fugas de la clave y de lo descifrado, relleno, memoria restaurada, cada error
  del trato, el orden al mandar y al recibir, tratos distintos, y los estados de `buzon`.
- **Quedó afuera, y está dicho en el manual:** el cifrado no fue revisado por nadie de
  afuera; no hay secreto hacia adelante (una clave filtrada lee todo lo anterior); quien ve
  la carpeta ve cuántos mensajes van, cuándo y de qué lado; en la PC propia nada va
  cifrado; no hay reenvío de un mensaje perdido ni arbitraje del orden por un tercero; un
  tope explícito de tamaño por sobre cifrado no se agregó (alcanza el de 8 KB por
  mensaje); `buzon` valida la forma de un pendiente pero no su contrato completo; `socio
  cerrar` no le avisa al otro negocio (se entera si sigue esa conversación); con la
  carpeta entera del programa restaurada a antes de cifrar, Mate vuelve a mandar sin
  cifrar (no lo puede notar: el manual dice hacer `socio cifrar` antes de correr); con la
  memoria del que recibe restaurada, un sobre viejo repuesto se toma por nuevo y vuelve a
  pedir el `si`; y nada de esto se probó en una Windows de verdad ni con una nube real.
*Mirada: dos negocios que no quieren que el que administra la carpeta lea sus pedidos · Esfuerzo: alto · Estado: hecha*

## Lo que se descartó

Para que quede constancia, estas ideas se discutieron y no entraron: funciones sin nombre con
`filtrar` y `transformar`; igualdad "aproximada" entre decimales; cambiar todos los números a
decimales exactos; permitir que una variable tape una función incluida; aceptar `función` con
tilde como sinónimo; comillas simples como segunda forma de texto; informar diez errores
juntos; aceptar decimales como posición de una lista; `preguntar ... a todos`; `preguntar ...
con limite`; `estado_de()` para espiar agentes; un segundo formato de errores para
herramientas; la traza en formato JSON; `*=` y `/=`; y la condición corta en un renglón.

(Una sola excepción a "una variable no tapa una función incluida", decidida en la revisión de
la 0.4: `aprender`, `lecciones` y `consultas_ia` llegaron con la 0.4 y son nombres muy
comunes, así que un programa que ya los usaba para algo suyo sigue corriendo igual. Lo mismo
vale para las tres de la 0.5: `leer_tabla`, `agregar_a_archivo` y `simular_teclado`. Las demás
funciones incluidas siguen sin poder taparse.)
