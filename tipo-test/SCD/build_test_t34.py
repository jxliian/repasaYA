"""Genera los tests de los Temas 3 y 4 de SCD para la evaluación ordinaria.

Dos materiales:
  test-t34-generadosia.json  preguntas nuevas («generadosIA»), nivel examen
  test-t34-otros-anios.json  preguntas de otros años (InfoAdeHub, autoevaluaciones
                             de losdeldgiim y elblogdeismael), revisadas

Cada pregunta se escribe con la correcta primero; el script baraja con semilla
fija. Para que no se acierte por la forma, en las «generadosIA» se exige que la
opción correcta no sea la más larga (se comprueba al generar).

    python3 build_test_t34.py <dir_salida>
"""
import json
import random
import sys
from collections import Counter

G = []   # generadosIA
O = []   # otros años revisadas


def g(tema, texto, correcta, incorrectas, just):
    assert len(incorrectas) == 4, texto
    larga = max(len(x) for x in incorrectas)
    # en las numéricas (opciones cortas y de la misma forma) basta con no ser estrictamente la más larga
    if larga > 30:
        assert len(correcta) < larga, f"la correcta es la más larga: {texto}"
    else:
        assert len(correcta) <= larga, f"la correcta es la más larga: {texto}"
    G.append((tema, texto, correcta, incorrectas, just))


def o(texto, correcta, incorrectas, just, tema="T3/T4 · Otros años (revisadas)"):
    assert len(incorrectas) == 4, texto
    O.append((tema, texto, correcta, incorrectas, just))


A = "generadosIA · T3 · Arquitecturas y SPMD"
B = "generadosIA · T3 · Semántica de send/receive"
C = "generadosIA · T3 · MPI"
D = "generadosIA · T3 · Servidores, guardas y select"
E = "generadosIA · T3 · Diseño con paso de mensajes (relación)"
F = "generadosIA · T4 · STR, relojes y temporizadores"
H = "generadosIA · T4 · Modelo de tareas"
I = "generadosIA · T4 · Ejecutivo cíclico"
J = "generadosIA · T4 · RMS, DMS, EDF y LLF"
K = "generadosIA · T4 · Recursos e inversión de prioridad"
L = "generadosIA · T4 · Servidores de aperiódicas"

# ============================================================================ T3
g(A, "Según las diapositivas, el inconveniente principal de un multiprocesador con memoria común es…",
  "la falta de escalabilidad",
  ["que obliga a usar paso de mensajes entre procesadores",
   "que es más difícil de programar que un multicomputador",
   "que no admite hebras de usuario en varios procesadores",
   "la imposibilidad de usar semáforos o monitores"],
  "Diapositiva 3.6: en un multiprocesador el inconveniente principal es la falta de escalabilidad, y el hardware de interconexión procesadores-memorias es caro. «Más difícil de programar» es el inconveniente del multicomputador, y allí son los semáforos y monitores los que no se pueden usar.")

g(A, "¿Cuál de estas afirmaciones sobre los multicomputadores es correcta?",
  "No suelen presentar problemas de escalabilidad",
  ["Comparten una memoria de acceso común a todos los nodos",
   "Se programan con las mismas primitivas que un multiprocesador",
   "Su principal ventaja es que son más fáciles de programar",
   "Necesitan una red de interconexión procesadores-memorias cara"],
  "Diapositiva 3.7: no hay memoria común, son más difíciles de programar, no suelen tener el problema de la escalabilidad y las primitivas clásicas de memoria compartida no se pueden utilizar. La interconexión cara es propia del multiprocesador.")

g(A, "El estilo SPMD se describe en las diapositivas como…",
  "una variante del modelo MIMD que no exige una arquitectura especial",
  ["una variante del modelo SIMD que necesita procesadores vectoriales",
   "un modelo en el que cada proceso ejecuta un programa diferente",
   "un modelo en que todos los procesos ejecutan la misma instrucción a la vez",
   "un caso particular de MISD con un único flujo de datos"],
  "SPMD (3.9–3.10): mismo programa sobre datos distintos, solución intermedia entre SIMD y MIMD. Es una variante de MIMD y no necesita arquitectura especial (a diferencia de SIMD). Los procesos ejecutan el mismo código de forma independiente, no en sincronía de instrucción.")

g(A, "En SPMD, ¿qué permite que procesos con el mismo código hagan cosas distintas?",
  "el identificador distinto que recibe cada proceso",
  ["que cada uno se compila con opciones diferentes",
   "que cada proceso usa un comunicador distinto",
   "que el sistema operativo asigna funciones diferentes a cada nodo",
   "que el programa se divide en módulos antes de compilarlo"],
  "Diapositiva 3.10: tras la compilación, a cada proceso paralelo se le asigna un identificador distinto, y con él cada uno ejecuta una parte distinta del programa común (en MPI, MPI_Comm_rank).")

g(A, "En el ejemplo SPMD del cliente y los trabajadores, tras «c{2} = 5» y «spmd f = c * b; end» (con b = 4 en el cliente), el trabajador 2 tiene f igual a…",
  "20",
  ["8", "5", "4", "no definido, porque los trabajadores no pueden leer b"],
  "El cliente puede cambiar variables de los trabajadores: c{2} = 5 pone c = 5 en el trabajador 2. Los trabajadores pueden leer (no cambiar) las del cliente, así que f = 5 · 4 = 20. En el trabajador 1, c = 1 y f = 4.")

g(A, "Sobre las variables en el modelo SPMD de las diapositivas, ¿qué es correcto?",
  "el cliente puede leer y cambiar las de los trabajadores",
  ["los trabajadores pueden leer y cambiar las del cliente",
   "ni el cliente ni los trabajadores ven variables ajenas",
   "solo pueden compartirse variables declaradas como globales",
   "los trabajadores pueden cambiar las del cliente, pero no leerlas"],
  "Diapositiva 3.11: las variables del cliente pueden ser leídas por los trabajadores, pero no cambiadas; las de los trabajadores pueden ser leídas o cambiadas por el cliente.")

g(A, "¿Cuál NO aparece en las diapositivas como inconveniente de la programación distribuida y paralela?",
  "la necesidad de variables globales compartidas",
  ["aprender un paradigma con varias líneas de ejecución a la vez",
   "que la depuración se vuelve una tarea muy difícil",
   "que depurar bien exige acceso a la red de interconexión",
   "que depurar bien exige acceso a la memoria y a las cachés"],
  "Diapositiva 3.8: el paradigma es justo el contrario, sin variables globales compartidas. Los otros cuatro sí aparecen como inconvenientes.")

g(B, "En el contexto de send/receive, la «propiedad de seguridad» de una operación significa que…",
  "el valor recibido coincide con el que se envió",
  ["nunca dos procesos están a la vez en la sección crítica",
   "el mensaje no puede ser leído por un proceso no autorizado",
   "la operación nunca provoca un interbloqueo",
   "el emisor no se bloquea aunque el receptor no esté listo"],
  "Diapositiva 3.12: no se cumple si se permite alterar el dato después de que send vuelva pero antes de que termine la transmisión; se cumple si el valor enviado coincide con el recibido. No tiene que ver con la seguridad del tema 1 ni con la confidencialidad.")

g(B, "Según la tabla de operaciones bloqueantes, el paso de mensajes bloqueante con búfer y con hardware especializado tiene…",
  "sincronización relajada y es seguro",
  ["sincronización por citas y no es seguro",
   "sincronización completa y no es seguro",
   "sincronización relajada y no es seguro",
   "ninguna sincronización y seguridad a cargo del programador"],
  "Diapositiva 3.13: sin búfer → citas, seguro; con búfer y hardware → sincronización relajada, seguro; con búfer sin hardware → sincronización, seguro. Todas las bloqueantes son seguras; la seguridad a cargo del programador es de las no bloqueantes.")

g(B, "En el mecanismo de citas…",
  "la cita tiene lugar antes de que empiece la transmisión de los datos",
  ["la transmisión empieza primero y la cita se produce al terminar de copiar los datos",
   "el emisor deja el mensaje en un búfer y continúa enseguida",
   "solo puede esperar el receptor; el emisor nunca se bloquea",
   "el receptor vuelve antes de recibir los datos si hay hardware"],
  "Diapositiva 3.14: es la operación bloqueante sin búfer. La cita ocurre antes de transmitir; el estado del emisor se mantiene hasta que vuelve la recepción, y emisor o receptor pueden sufrir espera ociosa hasta la cita.")

g(B, "En el paso de mensajes bloqueante con búfer, el emisor…",
  "vuelve enseguida salvo que el búfer esté lleno",
  ["no vuelve hasta que el receptor ha ejecutado receive",
   "vuelve antes de copiar el mensaje y debe comprobarlo con wait",
   "siempre espera a que el receptor termine de procesar los datos",
   "vuelve enseguida incluso con el búfer lleno, perdiendo mensajes"],
  "Diapositiva 3.15: el emisor vuelve inmediatamente salvo que se llene el búfer; receive no vuelve hasta tener todos los datos (sin hardware especializado). Volver antes de copiar es lo propio de las no bloqueantes.")

g(B, "Sin hardware especializado, ¿cuál es la causa de ineficiencia del paso de mensajes mediante búfer?",
  "la sobrecarga de gestionar el búfer",
  ["la espera ociosa del emisor hasta la cita",
   "la pérdida de mensajes cuando el búfer se llena",
   "que el receptor tiene que sondear el búfer con espera ocupada",
   "que los datos se pueden corromper durante la transmisión"],
  "Diapositiva 3.16: síncrono (citas) → espera ociosa de un proceso; mediante búfer → sobrecarga por gestión del búfer. La solución propuesta es usar operaciones que no se bloqueen.")

g(B, "Con operaciones de paso de mensajes no bloqueantes, ¿quién garantiza la propiedad de seguridad?",
  "el programador, en exclusiva",
  ["el sistema de paso de mensajes, copiando el dato al búfer",
   "el hardware de comunicaciones, si existe",
   "el receptor, que devuelve un acuse de recibo",
   "nadie: las no bloqueantes nunca son seguras"],
  "Diapositiva 3.17: el cumplimiento de la seguridad pasa a ser responsabilidad exclusiva del programador, que no debe modificar los datos hasta comprobar (Test/Wait) que la operación ha terminado. Pueden ser seguras si se usan bien.")

g(B, "En una operación receive no bloqueante, ¿de qué depende que vuelva antes de terminar la transmisión?",
  "de que exista hardware especializado",
  ["de que el emisor haya usado un envío síncrono",
   "del tamaño del búfer del sistema operativo",
   "de que el mensaje tenga una etiqueta concreta",
   "de que se haya llamado antes a MPI_Probe"],
  "Diapositiva 3.17: receive vuelve, o no, antes de terminarse la transmisión dependiendo de si existe o no hardware especializado.")

g(B, "¿Qué ventaja tiene el paso de mensajes no bloqueante con búfer frente al no bloqueante sin búfer?",
  "reduce el tiempo de espera del receptor",
  ["garantiza la seguridad sin intervención del programador",
   "elimina la necesidad de operaciones de comprobación",
   "obliga al emisor a esperar la cita y evita copias",
   "permite reutilizar el búfer de envío inmediatamente sin riesgo"],
  "Diapositiva 3.18: con búfer se reduce el tiempo de espera, porque receive provoca la transferencia inmediata de los datos del búfer a la memoria del receptor. La seguridad sigue siendo cosa del programador.")

g(C, "¿Qué campos forman el envoltorio de un mensaje MPI?",
  "origen o destino, etiqueta y comunicador",
  ["búfer, contador y tipo de datos",
   "origen, destino, tipo de datos y tamaño",
   "etiqueta, contador, tipo de datos y comunicador",
   "comunicador, búfer y estado"],
  "Diapositiva 3.21: el envoltorio tiene destino/origen, etiqueta y comunicador; el cuerpo tiene búfer, contador y tipo de datos.")

g(C, "¿En qué campo de MPI_Recv no se puede usar comodín?",
  "en el comunicador",
  ["en el origen", "en la etiqueta", "en el origen ni en la etiqueta", "en ninguno: los tres admiten comodín"],
  "Diapositiva 3.24: se puede usar MPI_ANY_SOURCE en el origen y MPI_ANY_TAG en la etiqueta, pero el campo comunicador carece de comodín.")

g(C, "¿Cuándo se completa MPI_Ssend?",
  "cuando se produce la cita con el MPI_Recv concordante",
  ["cuando termina de copiar el mensaje en el búfer del sistema",
   "inmediatamente, y se comprueba después con MPI_Wait",
   "cuando el receptor termina de procesar el mensaje",
   "cuando MPI_Probe detecta el mensaje en el receptor"],
  "Diapositiva 3.23: MPI_Send se completa al copiar al búfer; MPI_Ssend, cuando hay cita con el proceso que llama a MPI_Recv y concuerdan los envoltorios; MPI_Recv, cuando hay un mensaje pendiente conforme.")

g(C, "Si el mensaje que llega es mayor que el tamaño que declara MPI_Recv…",
  "el programa aborta",
  ["se truncan los datos sobrantes y sigue",
   "el resultado es indefinido pero sigue ejecutando",
   "MPI_Recv espera a que llegue otro mensaje más pequeño",
   "se devuelve el tamaño real en el contador y se reintenta"],
  "Diapositiva 3.24: mensaje recibido mayor que el esperado → el programa aborta. Tipos incompatibles → resultado indefinido. Son dos errores distintos.")

g(C, "¿Cómo obtiene el receptor el número de elementos de un mensaje ya recibido?",
  "con MPI_Get_count sobre el MPI_Status",
  ["leyendo el campo MPI_TAG del estado",
   "con MPI_Comm_size sobre el comunicador",
   "con MPI_Iprobe sobre el mismo mensaje",
   "con el valor devuelto por MPI_Recv"],
  "Diapositiva 3.24: tamaño con MPI_Get_Count(status, t_datos, cont); el estado (último parámetro de MPI_Recv) da además origen y etiqueta. MPI_Recv devuelve un código de error (MPI_SUCCESS).")

g(C, "¿Qué diferencia hay entre MPI_Probe y MPI_Iprobe?",
  "MPI_Probe bloquea hasta que hay mensaje; MPI_Iprobe vuelve enseguida",
  ["MPI_Probe recibe el mensaje y lo guarda; MPI_Iprobe solo consulta si ha llegado",
   "MPI_Iprobe bloquea hasta que hay mensaje y MPI_Probe no",
   "las dos reciben el mensaje, pero solo MPI_Iprobe sin bloquear",
   "MPI_Probe necesita el tamaño del mensaje y MPI_Iprobe no"],
  "Diapositivas 3.26–3.27: las dos solo comprueban si hay un mensaje y rellenan el estado; ninguna lo recibe (después hay que llamar a MPI_Recv). Probe es bloqueante; Iprobe vuelve inmediatamente con flag.")

g(C, "Un proceso llama a MPI_Isend y, justo después, modifica el búfer que estaba enviando. ¿Qué puede pasar?",
  "que el receptor reciba datos alterados",
  ["nada: MPI_Isend ya ha copiado el mensaje al volver",
   "que MPI_Isend se bloquee hasta que termine la copia",
   "que el programa aborte por tamaño incorrecto",
   "que el mensaje se reenvíe automáticamente con los datos nuevos"],
  "Diapositiva 3.25: MPI_Isend vuelve antes de comenzar a copiar el mensaje. Hasta que MPI_Wait o MPI_Test confirmen que ha terminado, tocar el búfer rompe la propiedad de seguridad.")

g(C, "¿Qué operación bloquea al proceso hasta que una operación no bloqueante termina de forma segura?",
  "MPI_Wait",
  ["MPI_Test", "MPI_Iprobe", "MPI_Request_free", "MPI_Irecv"],
  "Diapositiva 3.28: MPI_Wait bloquea hasta que la operación identificada por la solicitud termina de forma segura. MPI_Test solo lo comprueba (flag); MPI_Request_free libera la solicitud.")

g(C, "En la criba de Eratóstenes en pipeline de las diapositivas, cada proceso filtro…",
  "se queda con el primer número que recibe y descarta sus múltiplos",
  ["reenvía todos los números y el impresor elimina los compuestos",
   "comprueba cada número que le llega con todos los primos encontrados hasta entonces",
   "recibe números de cualquier proceso con MPI_ANY_SOURCE",
   "envía al siguiente solo los múltiplos de su número"],
  "Diapositivas 3.29–3.30: el filtro recibe su primer valor (primo), lo envía al impresor y después pasa al siguiente solo los x con x % valor != 0.")

g(C, "En MPI, ¿qué indica MPI_COMM_WORLD?",
  "el comunicador que incluye a todos los procesos del programa",
  ["el número total de procesos lanzados con mpirun",
   "el identificador del proceso que llama",
   "el comunicador que se usa por defecto solo en las operaciones colectivas",
   "el comunicador del proceso maestro"],
  "Diapositiva 3.20: MPI_COMM_WORLD es el comunicador universal, que incluye a todos los procesos. El número de procesos se obtiene con MPI_Comm_size y el identificador con MPI_Comm_rank.")

g(D, "¿Por qué es incorrecta la solución del museo en la que el controlador hace receive(P1) y luego receive(P2) alternativamente?",
  "porque si solo entra gente por una puerta, esa puerta se bloquea",
  ["porque los receive no bloqueantes pierden mensajes",
   "porque dos puertas no pueden enviar al mismo proceso",
   "porque el contador se incrementa dos veces por cada persona que entra al museo",
   "porque el controlador termina antes que las puertas"],
  "Diapositiva 3.32: con operaciones bloqueantes, si llegan varias personas seguidas por P1, P1 queda bloqueada en su send mientras el controlador espera en receive(P2). Las órdenes deterministas obligan a fijar de antemano a quién escuchar.")

g(D, "En el paradigma cliente/servidor de las diapositivas, el servidor se caracteriza por…",
  "tener carácter pasivo y elegir de forma no determinista entre peticiones",
  ["tener carácter activo y enviar las peticiones de servicio",
   "comunicarse uno a uno con un único cliente cada vez que arranca",
   "atender las peticiones de los clientes estrictamente en el orden de sus índices",
   "usar únicamente paso de mensajes asíncrono no bloqueante"],
  "Diapositiva 3.33: comunicación muchos a uno; el cliente es activo (envía peticiones) y el servidor pasivo (recibe y responde), con selección no determinista entre las comunicaciones posibles.")

g(D, "Una guarda de un select es «potencialmente ejecutable» cuando…",
  "su condición es cierta y el emisor nombrado aún no ha iniciado el send",
  ["su condición es falsa pero el emisor ya ha iniciado el send",
   "no tiene sentencia de entrada y su condición es cierta",
   "su condición es cierta y el emisor nombrado ya ha iniciado un send concordante",
   "se ha ejecutado en la vuelta anterior del bucle"],
  "Diapositiva 3.40: ejecutable = condición cierta y, si tiene receive, el emisor ya inició un send concordante; potencialmente ejecutable = condición cierta pero el emisor aún no ha iniciado el send; no ejecutable = condición falsa.")

g(D, "Al llegar a un select hay dos guardas ejecutables con receive: la de P3 (cuyo send empezó primero) y la de P1. Según las diapositivas…",
  "se selecciona la de P3",
  ["se selecciona la de P1, por tener menor índice",
   "se selecciona cualquiera de las dos de forma no determinista",
   "se ejecutan las dos, una detrás de otra",
   "se espera a que una de ellas deje de ser ejecutable"],
  "Diapositiva 3.41, regla 1: si hay guardas ejecutables con sentencia de entrada, se selecciona aquella cuyo send se inició antes (esto garantiza a veces la equidad). El no determinismo puro es para ejecutables sin receive.")

g(D, "Un select tiene una guarda con condición falsa y otra con condición cierta cuyo emisor todavía no ha enviado nada. ¿Qué ocurre?",
  "el proceso se suspende hasta que ese emisor inicie el send",
  ["se produce un error o se levanta una excepción",
   "se ejecuta la guarda de condición falsa",
   "el select termina enseguida sin ejecutar ninguna alternativa y el bucle sigue",
   "se elige una de las dos de forma no determinista"],
  "Regla 3 (3.41): si no hay ejecutables pero sí potencialmente ejecutables, la instrucción espera hasta que alguno de los nombrados inicie un send. Solo hay error si no hay ni ejecutables ni potencialmente ejecutables.")

g(D, "¿En qué caso un select produce normalmente un error o una excepción?",
  "cuando todas las condiciones de sus guardas son falsas",
  ["cuando ninguna guarda es ejecutable en ese instante",
   "cuando hay varias guardas ejecutables a la vez",
   "cuando una de las guardas no tiene ninguna sentencia de entrada asociada",
   "cuando dos emisores envían al mismo tiempo"],
  "Regla 4 (3.41): sin guardas ejecutables ni potencialmente ejecutables, es decir, con todas las condiciones falsas. «Ninguna ejecutable» no basta: si hay potencialmente ejecutables, el select espera.")

g(D, "¿Cuándo selecciona un select de forma no determinista según las diapositivas?",
  "cuando hay guardas ejecutables pero ninguna tiene receive",
  ["cuando hay varias guardas ejecutables con receive",
   "cuando solo hay guardas potencialmente ejecutables",
   "cuando todas las condiciones son falsas",
   "siempre, porque el select es no determinista por definición"],
  "Regla 2 (3.41). Con receive se elige el send iniciado antes (regla 1); con solo potenciales se espera (regla 3); con todas falsas hay error (regla 4).")

g(D, "En un select con prioridad…",
  "el orden en que aparecen las alternativas fija su prioridad",
  ["se elige siempre la alternativa cuyo emisor tiene más prioridad",
   "se ejecutan primero las guardas sin sentencia de entrada",
   "solo se puede escribir una alternativa con receive",
   "la selección sigue siendo no determinista entre las ejecutables"],
  "Diapositiva 3.42: en el select con prioridad la selección deja de ser no determinista, porque el orden de aparición de las alternativas establece su prioridad.")

g(D, "En el productor-consumidor con select de las diapositivas, ¿qué garantiza la seguridad del acceso al búfer?",
  "las guardas cont < tam y 0 < cont",
  ["que el productor use s_send en lugar de send",
   "que el consumidor pida antes de recibir",
   "que el proceso intermedio use un semáforo interno",
   "el orden FIFO de los índices esc y lec"],
  "Diapositiva 3.43: no se conoce de antemano el orden de las peticiones; las guardas garantizan la propiedad de seguridad (no insertar con el búfer lleno ni extraer con el búfer vacío).")

g(D, "En el productor-consumidor con select, el consumidor ejecuta s_send(s,B) y después receive(v,B). ¿Por qué no hace solo receive(v,B)?",
  "porque el búfer solo puede seleccionar comunicaciones que recibe",
  ["porque receive no se puede usar dentro de un bucle",
   "porque así evita que el productor llene el búfer antes de que el consumidor lea",
   "porque el búfer no conoce la identidad del consumidor",
   "porque s_send es más eficiente que receive"],
  "Las guardas del select solo incluyen sentencias de entrada (receive). Para que el búfer pueda poner la extracción bajo la guarda 0 < cont, el consumidor tiene que mandar primero una petición que el búfer recibe; después el búfer le envía el dato.")

g(D, "En el ejemplo de las guardas indexadas «for i := 0 to n-1 when suma[i] < 100 receive(numero, fuente[i])», ¿cuál es el resultado de una ejecución del select?",
  "se recibe un número de una fuente con suma menor que 100",
  ["se recibe un número de cada fuente con suma menor que 100",
   "se recibe de todas las fuentes hasta que todas llegan a 100",
   "se recibe de la fuente de menor índice con suma menor que 100",
   "se recibe de las fuentes en orden, de la 0 a la n−1"],
  "Diapositiva 3.45: la construcción indexada equivale a n alternativas, pero el select ejecuta solo una: se recibe un número de un fuente[i] cuya suma era menor que 100 antes de recibir.")

g(D, "En el servidor que suma números con un select y rama else, ¿cuándo termina el bucle?",
  "cuando todas las sumas han llegado a 100",
  ["cuando un emisor deja de enviar números",
   "cuando la primera suma llega a 100",
   "cuando no hay mensajes pendientes en ese instante",
   "nunca: la rama else solo se ejecuta si hay un error"],
  "Diapositiva 3.46: los emisores envían continuamente, así que las guardas son ejecutables hasta que suma[i] ≥ 100 para todo i. Entonces todas las condiciones son falsas, se ejecuta else y continuar pasa a false. Que no haya mensajes en un instante no basta: con guardas potencialmente ejecutables, el select espera.")

g(D, "¿Qué sentencia permite a un servidor reaccionar a varios estímulos sin depender del orden temporal de envío?",
  "la espera selectiva (select)",
  ["una cadena de if-else sobre los emisores",
   "un switch sobre el identificador del emisor",
   "un bucle de receive con origen fijo",
   "una barrera entre todos los emisores"],
  "Diapositivas 3.32 y 3.37: las órdenes condicionales deterministas no sirven para servidores; el select resuelve recibir una entre varias señales pendientes sin depender del orden de envío.")

g(E, "En el anillo de N procesos que suman valores (problema 68), ¿por qué basta con N−1 rondas?",
  "porque en la ronda N cada proceso recibiría su propio valor",
  ["porque el último mensaje se pierde al cerrar el anillo",
   "porque el proceso 0 no participa en la última ronda",
   "porque en cada ronda cada proceso transmite dos valores a la vez a su sucesor",
   "porque N rondas provocan siempre un interbloqueo"],
  "En la ronda r, P[i] recibe el valor nacido en P[i−r]. Con r = 1..N−1 recibe una vez cada valor ajeno; la ronda N le devolvería el suyo, que ya estaba sumado.")

g(E, "En el anillo con s_send, ¿qué cambio evita el interbloqueo para cualquier N?",
  "que un solo proceso empiece cada ronda recibiendo",
  ["que todos los procesos empiecen con receive",
   "usar MPI_ANY_SOURCE en todas las recepciones",
   "que los procesos impares envíen dos veces por ronda",
   "añadir una ronda inicial de sincronización"],
  "Si todos empiezan con s_send hay espera circular. Basta con que uno (P[0]) haga receive y luego s_send: la cadena se deshace. Si todos empezaran con receive, también se bloquearían.")

g(E, "En el búfer de difusión para tres consumidores (problema 66), con np elementos producidos y sig[c] leídos por el consumidor c, la condición correcta para admitir una escritura es…",
  "np − min(sig) < B",
  ["np − max(sig) < B", "np < B", "sig[c] < np para algún c", "np − min(sig) ≤ B"],
  "La nueva escritura pisa la casilla del elemento np−B; solo se puede si el consumidor más lento ya lo ha leído, es decir, min(sig) > np − B. Con ≤ se podría sobrescribir un elemento no leído por todos.")

g(E, "En el controlador que prohíbe exactamente 13 usuarios (problema 70), partiendo de 0 y con incrementos unitarios, la ocupación máxima alcanzable es…",
  "12",
  ["13", "14", "n, el número de clientes", "ilimitada, porque 14 no está prohibido"],
  "Para llegar a 14 hay que pasar por 13, y la entrada de 12 a 13 está prohibida. El estado 13 actúa de barrera: la ocupación queda en [0, 12].")

g(E, "En el impresor del problema 71 (n0 + n1 ≤ 2·n2 y 0/1 alternando), ¿qué dígito puede aceptarse al principio?",
  "solo el 2",
  ["el 0 o el 1, pero no el 2", "cualquiera de los tres", "solo el 0", "ninguno hasta que lleguen los tres"],
  "Con n0 = n1 = n2 = 0, aceptar un 0 o un 1 daría 1 ≤ 0, falso. La guarda del 2 es siempre cierta. Cada 2 da margen para dos dígitos 0/1.")

g(E, "En el problema 71, la guarda del productor 2 es siempre cierta. ¿Qué hace falta para que P0 y P1 no sean pospuestos indefinidamente?",
  "suponer una política de selección justa",
  ["usar send asíncrono en lugar de s_send",
   "añadir una rama else al select",
   "dar prioridad al productor 2 en el select",
   "reducir la capacidad del búfer a uno"],
  "Si el select eligiera siempre a P2, P0 y P1 esperarían para siempre con su guarda cierta. La relación dice que el select no presupone justicia, así que hay que añadirla como hipótesis (por ejemplo, el send iniciado antes primero).")

g(E, "¿Puede un receptor anunciar con certeza qué emisor INICIÓ primero su s_send (problema 73) usando receive con ANY?",
  "No: obtiene la primera comunicación completada, no la primera iniciada",
  ["Sí, porque ANY respeta el orden global de inicio de los envíos",
   "Sí, si todos los emisores usan el mismo comunicador",
   "No, porque receive con ANY no admite envíos síncronos",
   "Sí, porque el s_send que se inició antes siempre es el primero en completarse"],
  "Sin reloj ni orden global, el receptor solo ve qué cita se completa antes, que depende de la red y la planificación. La versión implementable es anunciar la primera comunicación aceptada.")

g(E, "En el intercambio completo entre N procesos con s_send (problema 74), ¿qué pasa si todos hacen sus s_send antes de cualquier recepción?",
  "se interbloquean con seguridad",
  ["funciona si N es par", "funciona si N es impar", "se pierden mensajes, pero no hay bloqueo", "funciona si el sistema tiene búfer suficiente"],
  "Cada s_send espera a que el destinatario haga receive, pero todos están enviando: espera circular. Con s_send no hay búfer que valga; eso sería con send asíncrono (apartado b).")

g(E, "¿Cuántos mensajes de datos se transmiten en total en el intercambio completo entre N procesos?",
  "N(N−1)",
  ["N−1", "N", "N(N−1)/2", "2N"],
  "Cada uno de los N procesos envía un carácter a cada uno de los otros N−1.")

g(E, "En la solución del problema 76 con i_send, i_receive y waitall, ¿por qué se publican primero todas las recepciones?",
  "para que cada envío encuentre ya su búfer de destino",
  ["porque i_send no puede llamarse antes que i_receive",
   "para que waitall pueda esperar solo a las recepciones",
   "porque así el sistema de mensajes no necesita memoria",
   "para poder reutilizar los búferes de envío enseguida"],
  "Con las recepciones publicadas, los bloques pueden transferirse directamente sin acumularse en el sistema de mensajes. Aun así, no bloqueante no significa memoria ilimitada ni ausencia automática de interbloqueo.")

g(E, "En el receptor con select y rama else que duerme 10 s (problema 72), si un mensaje llega justo después de evaluar las guardas…",
  "puede esperar hasta unos 10 s antes de ser atendido",
  ["se pierde, porque nadie lo estaba esperando",
   "despierta inmediatamente al receptor",
   "hace que se ejecute la rama else otra vez",
   "provoca un error en la evaluación del select de la vuelta siguiente"],
  "El else solo dice que no había mensajes en ese instante, no en los siguientes 10 s. El mensaje (enviado con send seguro) queda pendiente y se atiende al despertar: añade una latencia de hasta 10 s.")

# ============================================================================ T4
g(F, "Según las diapositivas, ¿qué define un sistema de tiempo real?",
  "que la corrección depende también de cuándo esté el resultado",
  ["que responde en menos tiempo que un sistema convencional",
   "que interactúa continuamente con el usuario",
   "que procesa los datos en línea, conforme van llegando, sin almacenarlos",
   "que usa un sistema operativo con prioridades"],
  "Diapositiva 4.2: los STR se confunden con sistemas en línea, interactivos y rápidos. Un STR es aquel en el que la respuesta correcta no solo depende de que haga lo que tiene que hacer, sino también de cuándo esté disponible el resultado.")

g(F, "¿Cuál NO es una de las propiedades definitorias de un STR en las diapositivas?",
  "la eficiencia",
  ["la reactividad", "el determinismo", "la responsividad", "la confiabilidad"],
  "Diapositiva 4.2: reactividad, determinismo, responsividad y confiabilidad.")

g(F, "En la clasificación por criticidad de las diapositivas, «reservas de vuelos» es un ejemplo de…",
  "sistema estricto (firm)",
  ["sistema de misión crítica (hard)", "sistema permisivo (soft)", "sistema interactivo, no de tiempo real", "sistema en línea sin plazos"],
  "Diapositiva 4.4: misión crítica = control de aterrizaje; estrictos = reservas de vuelos; permisivos = adquisición de datos meteorológicos.")

g(F, "¿Qué complemento asocian las diapositivas a los sistemas de misión crítica?",
  "tolerancia a fallos",
  ["calidad de respuesta", "medidas de fiabilidad", "alta productividad", "interactividad"],
  "Diapositiva 4.4: misión crítica → tolerancia a fallos; estrictos → calidad de respuesta; permisivos → medidas de fiabilidad.")

g(F, "¿Qué diferencia a GPST de UTC?",
  "GPST no introduce segundos intercalares",
  ["UTC es una escala continua y GPST no",
   "GPST se basa en relojes astronómicos y UTC en atómicos",
   "UTC empezó el 6 de enero de 1980",
   "GPST se obtiene del IAT añadiendo segundos intercalares"],
  "Diapositiva 4.5: GPST es continua, sin segundos intercalares, basada en los relojes atómicos del GPS, con origen el 6/1/1980 a las 0 h UTC. UTC se obtiene del IAT introduciendo segundos intercalares cuando corresponde.")

g(F, "Con un contador de 32 bits y resolución de 1 µs, el periodo de desbordamiento es de unos…",
  "71,58 minutos",
  ["429,5 segundos", "49,71 días", "119,3 horas", "4,29 segundos"],
  "T = 2^32 · 1 µs = 4.294,97 s ≈ 71,58 min. 429,5 s es con 100 ns, 119,3 h con 100 µs y 49,71 días con 1 ms.")

g(F, "¿Cuántos bits necesita como mínimo un contador para medir 24 horas con resolución de 1 µs?",
  "37",
  ["32", "36", "40", "24"],
  "24 · 3600 · 10^6 = 8,64·10^10 ticks; 2^36 ≈ 6,87·10^10 se queda corto y 2^37 ≈ 1,37·10^11 llega. ⌈log2 8,64·10^10⌉ = 37.")

g(F, "Según las diapositivas, un reloj de tiempo real está formado por…",
  "un oscilador, un contador y software",
  ["un temporizador, una interrupción y un manejador",
   "un oscilador, un registro de comparación y el planificador",
   "un contador monótono y una escala UTC",
   "hardware de comunicaciones y un servidor de tiempo"],
  "Diapositiva 4.6: concepto de reloj de tiempo real = {oscilador, contador, software}.")

g(F, "Los temporizadores, según las diapositivas…",
  "se activan con una llamada al sistema operativo",
  ["son instrucciones del lenguaje de programación",
   "nunca presentan deriva",
   "solo pueden ser periódicos",
   "se programan con un único parámetro, que es su periodo de disparo"],
  "Diapositivas 4.7–4.8: se activan con una operación del sistema operativo (no son instrucciones del lenguaje), son relojes especializados, pueden ser de un disparo o periódicos y pueden presentar deriva. Se programan con un tiempo de arranque y uno de parada.")

g(F, "Una tarea periódica se programa como «do { Accion(); sleep_for(T); }». ¿Qué problema tiene?",
  "deriva acumulativa: el error crece en cada activación",
  ["deriva local que se corrige sola en la vuelta siguiente",
   "ninguno, si T es mayor que el tiempo de Accion()",
   "que se activa antes de lo debido en cada vuelta",
   "que pierde activaciones solo si hay expulsiones"],
  "Diapositiva 4.10: cada vuelta dura T más lo que tarda la acción, y ese error se acumula; es imposible activarla cada periodo exacto. Con sleep_until(siguiente += T) se elimina.")

g(F, "Una tarea con periodo 50 ms usa sleep_for(50) tras ejecutarse, y sus ejecuciones duran 12, 8 y 15 ms. ¿En qué instante es la cuarta activación?",
  "185 ms",
  ["150 ms", "170 ms", "135 ms", "200 ms"],
  "0 → 0+12+50 = 62 → 62+8+50 = 120 → 120+15+50 = 185. Con sleep_until sería 150; la diferencia (35 ms) es la deriva acumulada.")

g(F, "¿Qué elimina realmente la versión con sleep_until(siguiente_instante += T)?",
  "la deriva acumulativa, pero no la latencia de despertar",
  ["la deriva local y la acumulativa, porque despierta sin retraso",
   "la latencia de despertar, pero no la deriva acumulativa",
   "la necesidad de un reloj monótono",
   "las expulsiones de la tarea por otras más prioritarias"],
  "El instante objetivo se calcula desde el anterior teórico, así que el retraso de una vuelta no se arrastra. Pero en cada despertar sigue habiendo una pequeña latencia (deriva local), que no se acumula.")

g(H, "Una tarea se activa en 3, empieza a ejecutar en 5, es expulsada en [8,10) y termina en 14. ¿Cuánto valen J, e y R?",
  "J = 2, e = 9, R = 11",
  ["J = 2, e = 7, R = 9", "J = 5, e = 9, R = 14", "J = 2, e = 11, R = 11", "J = 3, e = 9, R = 11"],
  "J = ts − ta = 5 − 3 = 2; e = tf − ts = 14 − 5 = 9 (incluye la expulsión); R = tf − ta = 11 = J + e. El tiempo efectivo c sería 7.")

g(H, "En el modelo de tareas, la holgura H de una activación se define como…",
  "D − C",
  ["T − C", "D − R", "d − tf", "T − D"],
  "Diapositiva 4.33: H(k) = d(k) − ta(k) − C = D − C, el margen al activarse considerando el WCET.")

g(H, "La fluctuación relativa (RJ) de una tarea es…",
  "la máxima variación de la latencia de inicio entre activaciones seguidas",
  ["la diferencia entre el tiempo de respuesta y el plazo",
   "la máxima variación del periodo entre dos activaciones consecutivas de la tarea",
   "el tiempo que la tarea pasa expulsada",
   "la diferencia entre el WCET y el tiempo de cómputo real"],
  "Diapositiva 4.33: RJ = max_k |J(k+1) − J(k)|.")

g(H, "Una tarea repetitiva cuyo T es el intervalo MÍNIMO entre activaciones es…",
  "esporádica",
  ["periódica", "aperiódica", "crítica", "de fase cero"],
  "Diapositiva 4.15: periódica = T exacto; esporádica = T mínimo; aperiódica = instantes arbitrarios.")

g(H, "¿Cuál de estas hipótesis NO forma parte del modelo simple de tareas?",
  "las tareas pueden bloquearse al compartir recursos",
  ["las tareas son periódicas con periodos conocidos",
   "el plazo de cada tarea coincide con su periodo",
   "se ignoran los retrasos del sistema",
   "el tiempo máximo de cómputo de cada tarea es conocido y fijo"],
  "Diapositiva 4.26: en el modelo simple las tareas son independientes. Que puedan bloquearse por recursos compartidos es del modelo general (4.45).")

g(H, "¿Qué son recursos pasivos de un STR?",
  "datos, memoria y discos",
  ["el procesador y la red", "las tareas aperiódicas", "los temporizadores del sistema", "las interrupciones hardware"],
  "Diapositiva 4.12: activos = procesador, red de comunicaciones; pasivos = datos, memoria, discos.")

g(I, "Para tareas con periodos 25, 50 y 100, el hiperperiodo del ejecutivo cíclico es…",
  "100",
  ["25", "175", "50", "2500"],
  "TM = mcm(25, 50, 100) = 100. Es el ciclo principal que se repite siempre.")

g(I, "En el diseño del ejecutivo cíclico, el ciclo secundario TS debe cumplir…",
  "que divide a TM y que max C ≤ TS ≤ min D",
  ["que es múltiplo de TM y que TS ≥ max D",
   "que es igual al menor periodo de las tareas",
   "que divide a TM y que TS ≥ max T",
   "que min C ≤ TS ≤ max D"],
  "Diapositiva 4.22: divisibilidad (TM = k·TS), tiempo de cómputo (max Ci ≤ TS) y plazo recomendado (TS ≤ min Di).")

g(I, "Tareas (C,T=D): (2,6), (2,8) y (3,12). ¿Qué candidatos a TS cumplen divisibilidad y cotas?",
  "3, 4 y 6",
  ["2, 3, 4 y 6", "solo 6", "3, 4, 6 y 8", "4, 6 y 12"],
  "TM = 24. max C = 3 ≤ TS ≤ min D = 6 y TS divide a 24: 3, 4 y 6. Después hay que comprobar el plan: TS = 4 funciona con marcos que empiezan ya activada la tarea; TS = 6 solo si la activación puede caer dentro del marco; TS = 3 no funciona (problema 82).")

g(I, "Con TS = 40, se exige que cada trabajo vaya en un marco que empiece con la tarea ya activada y acabe antes de su plazo. ¿Por qué no se puede colocar así uno que se activa en 50 y vence en 100?",
  "ningún marco de 40 cabe entero entre 50 y 100",
  ["su tiempo de cómputo es mayor que 40",
   "40 no es divisor del hiperperiodo",
   "el marco [40,80) empieza antes de su activación y no puede contenerlo",
   "40 supera el menor plazo del conjunto"],
  "Los marcos son [0,40), [40,80), [80,120)… El primero que empieza en 50 o después es [80,120), que acaba en 120 > 100 (problema 81, τ2). Si solo se pidiera empezar después de activarse, cabría en [40,80) ejecutando desde 50.")

g(I, "¿Cuál es una ventaja del ejecutivo cíclico según las diapositivas?",
  "no hacen falta semáforos ni monitores para los datos compartidos",
  ["incorpora fácilmente tareas esporádicas",
   "se adapta sin cambios si se modifica un periodo",
   "admite sin problemas tareas cuyos periodos tienen órdenes de magnitud muy distintos",
   "necesita un sistema operativo de tiempo real sencillo"],
  "Diapositiva 4.23: los procedimientos se ejecutan en secuencia, así que no hace falta exclusión mutua; tampoco núcleo multitarea ni RTOS, y es correcto por construcción. Lo demás son sus problemas (4.24).")

g(I, "¿Por qué se dice que el ejecutivo cíclico es «correcto por construcción»?",
  "porque el plan comprueba los plazos al construirse, sin test posterior",
  ["porque usa prioridades RMS dentro de cada marco",
   "porque el compilador verifica la exclusión mutua",
   "porque las tareas nunca superan su WCET",
   "porque cualquier conjunto de tareas con U ≤ 1 admite siempre un plan sin fragmentar las tareas"],
  "Diapositiva 4.23: no hace falta un análisis de planificabilidad; si se ha podido construir el plan respetando activaciones y plazos, el sistema cumple por construcción. Que U ≤ 1 no garantiza que exista plan sin fragmentar.")

g(J, "En RMS, la prioridad de una tarea es mayor cuanto…",
  "menor es su periodo",
  ["menor es su plazo relativo", "mayor es su criticidad", "menor es su tiempo de cómputo", "más próximo está su plazo absoluto"],
  "Diapositiva 4.35: Ti < Tj ⇒ Pi < Pj. Atiende a la urgencia (1/Ti), no a la criticidad. Menor plazo relativo es DMS; plazo absoluto más próximo es EDF.")

g(J, "RMS es óptimo entre los algoritmos de prioridades estáticas cuando…",
  "las tareas son periódicas y D = T",
  ["las tareas tienen D < T", "hay tareas aperiódicas", "U ≤ 1", "las tareas comparten recursos con PIP"],
  "Diapositiva 4.35. Con D < T el óptimo estático es DM.")

g(J, "Un conjunto de 3 tareas tiene U = 0,80 bajo RMS. Con el test de Liu y Layland, se concluye que…",
  "el test no permite decidir",
  ["no es planificable", "es planificable", "es planificable solo con EDF", "es planificable, pero con respuestas tardías"],
  "U0(3) = 0,7798 < 0,80: el test es suficiente pero no necesario, así que no concluye. Hay que aplicar el instante crítico o el cronograma. Solo U > 1 demuestra que no es planificable.")

g(J, "La cota de Liu y Layland U0(N) cuando N tiende a infinito vale…",
  "ln 2 ≈ 0,693",
  ["1, porque con muchas tareas se aprovecha todo", "0,5", "0,757", "0,828"],
  "Diapositiva 4.37: 100 % para N = 1, 82,8 % para 2, 78 % para 3, 75,7 % para 4… y tiende a 69,3 % = ln 2.")

g(J, "Tareas (C,T): (4,16), (5,40), (32,80). Con RMS…",
  "pasa el test de Liu y Layland y es planificable",
  ["no pasa el test y no es planificable",
   "no pasa el test, pero el cronograma muestra que es planificable",
   "solo es planificable con EDF",
   "pasa el test, pero el cronograma muestra un incumplimiento"],
  "Ejemplo de la diapositiva 4.39: U = 0,25 + 0,125 + 0,4 = 0,775 ≤ 0,779 = U0(3). No hace falta cronograma; y si el test se cumple, nunca puede salir un incumplimiento.")

g(J, "Según el teorema del instante crítico, el peor tiempo de respuesta de una tarea con RMS se produce cuando…",
  "se activa a la vez que todas las de mayor prioridad",
  ["se activa justo cuando termina la de mayor prioridad",
   "las de mayor prioridad están bloqueadas por un recurso",
   "se activa al final del hiperperiodo",
   "coincide con la activación de las de menor prioridad"],
  "Diapositiva 4.42. Por eso basta comprobar Ri ≤ Di en esa situación, y el test es necesario y suficiente bajo las hipótesis del modelo.")

g(J, "Tareas RMS (C,T): (10,40), (20,60), (20,80). ¿Cuál es el peor tiempo de respuesta de la tercera?",
  "60",
  ["50", "80", "40", "70"],
  "w0 = 20+10+20 = 50; w1 = 20 + ⌈50/40⌉·10 + ⌈50/60⌉·20 = 60; w2 = 20 + ⌈60/40⌉·10 + ⌈60/60⌉·20 = 60. R3 = 60 ≤ 80 (problema 85, aunque U = 0,833 > U0).")

g(J, "Tareas (C,T): (2,5) y (4,7). ¿Qué ocurre con RMS y con EDF?",
  "EDF las planifica y RMS no",
  ["las dos las planifican", "RMS las planifica y EDF no", "ninguna, porque U > 1", "RMS solo falla si las activaciones no son simultáneas"],
  "Ejemplo 4.44: U = 0,4 + 0,571 = 0,971 ≤ 1, luego EDF sí. Con RMS, la primera activación de τ2 termina en 8 y su plazo es 7.")

g(J, "Para EDF con D = T en un monoprocesador, la condición U ≤ 1 es…",
  "necesaria y suficiente",
  ["suficiente pero no necesaria", "necesaria pero no suficiente", "ni necesaria ni suficiente", "suficiente solo si los periodos son armónicos"],
  "Con D = T, EDF planifica cualquier conjunto con U ≤ 1, y si U > 1 nada puede planificarlo.")

g(J, "Con tareas cuyo plazo es menor que el periodo, ¿basta U ≤ 1 para asegurar que EDF las planifica?",
  "No: el trabajo debe caber en D y hay que comprobarlo",
  ["Sí: EDF es óptimo y U ≤ 1 es suficiente siempre",
   "Sí, siempre que además la densidad del conjunto sea menor que su utilización",
   "No, porque con D < T EDF nunca es óptimo",
   "Sí, si se usa prioridad por plazo relativo"],
  "Con D < T, U ≤ 1 es necesaria pero no suficiente; la demanda en intervalos cortos puede superar el tiempo disponible. En el problema 91 U = 0,917 y la densidad es 1,4; el cronograma muestra que sí cumple, pero hubo que comprobarlo.")

g(J, "¿Qué algoritmo asigna la prioridad a la tarea con menor plazo de respuesta relativo?",
  "DMS",
  ["RMS", "EDF", "LLF", "FIFO"],
  "Diapositiva 4.32: DMS (Deadline Monotonic) da prioridad a la más urgente, la de menor Di. Es estático: Di no cambia.")

g(J, "Durante una sobrecarga transitoria, ¿por qué se prefieren las prioridades estáticas a EDF?",
  "porque se sabe de antemano qué tareas fallarán",
  ["porque con prioridades estáticas ninguna tarea falla",
   "porque aprovechan mejor el procesador que EDF",
   "porque EDF no puede ejecutarse con U > 1",
   "porque RMS reasigna las prioridades según la carga"],
  "Diapositiva 4.43: un esquema estático suele ser predecible en sobrecarga (fallan las menos prioritarias); con EDF puede fallar cualquier trabajo, incluso en cadena.")

g(J, "Un trabajo tiene plazo absoluto 8 y le quedan 3 unidades en t = 6. Su holgura en LLF es…",
  "−1, y ya no puede cumplir su plazo",
  ["2, y puede esperar dos unidades", "−1, pero puede cumplir si se ejecuta ya", "5, la distancia al plazo", "0, y debe ejecutarse sin interrupción"],
  "Holgura = d − t − Crest = 8 − 6 − 3 = −1. Negativa significa que, aunque tuviera el procesador para él solo, terminaría tarde.")

g(J, "Conjunto (C,T): (1,5), (1,10), (2,10), (11,20), (5,100). ¿Qué se puede afirmar sin hacer cronogramas?",
  "que no es planificable con ningún algoritmo",
  ["que es planificable con EDF pero no con RMS",
   "que es planificable con un ejecutivo cíclico",
   "que hace falta el cronograma para decidirlo",
   "que es planificable con RMS por el instante crítico"],
  "U = 0,2 + 0,1 + 0,2 + 0,55 + 0,05 = 1,10 > 1: en un monoprocesador falta tiempo. U ≤ 1 es condición necesaria (problema 88).")

g(J, "En EDF, ¿a quién pertenece la prioridad?",
  "a cada trabajo, según su plazo absoluto",
  ["a cada tarea, según su periodo", "a cada tarea, según su plazo relativo", "a la tarea con menos holgura en cada instante", "al planificador, que la fija en la compilación"],
  "En EDF la prioridad cambia en cada activación: un trabajo nuevo de una tarea frecuente puede quedar por detrás de un trabajo de otra que antes era menos urgente.")

g(K, "¿En qué consiste la inversión de prioridad?",
  "la tarea más prioritaria espera mientras se ejecutan otras menos prioritarias",
  ["el planificador asigna mal las prioridades RMS",
   "una tarea menos prioritaria expulsa a otra más prioritaria",
   "dos tareas intercambian sus prioridades nominales cada vez que comparten un recurso",
   "las tareas aperiódicas reciben más prioridad que las periódicas"],
  "Diapositiva 4.46: la tarea más prioritaria espera un tiempo arbitrariamente largo porque se ejecutan continuamente tareas menos prioritarias mientras ella está bloqueada. Invalida cualquier previsión, incluso con el test RMS superado.")

g(K, "Según las diapositivas, la inversión de prioridad…",
  "no puede eliminarse del todo, pero sus efectos se pueden minimizar",
  ["se elimina completamente con herencia de prioridad",
   "solo ocurre con planificación dinámica EDF, nunca con prioridades fijas como RMS",
   "no afecta a los conjuntos que pasan el test de Liu y Layland",
   "se evita con un ejecutivo cíclico de prioridades"],
  "Diapositiva 4.46: se produce por el esquema estático de prioridades; no puede eliminarse completamente, pero sus efectos adversos pueden minimizarse.")

g(K, "Con el protocolo de sección crítica no expulsable…",
  "puede retrasarse incluso a tareas que no usan recursos compartidos",
  ["una tarea puede sufrir tantos bloqueos como semáforos haya",
   "la prioridad sube al techo del recurso al adquirirlo",
   "la prioridad sube solo cuando se bloquea a una más prioritaria",
   "se evitan los bloqueos largos de las tareas más prioritarias del conjunto de tareas"],
  "Diapositiva 4.48: las secciones críticas se ejecutan con la prioridad máxima del sistema; es el más simple, puede inducir bloqueos excesivamente largos y puede impedir la ejecución de todas las tareas, incluso las que no usan recursos.")

g(K, "Con sección crítica no expulsable, el factor de bloqueo Bi de una tarea es…",
  "la sección crítica más larga de las tareas menos prioritarias",
  ["la suma de las secciones críticas de las tareas menos prioritarias",
   "la sección más larga de las tareas que usan sus mismos recursos",
   "la suma de una sección por semáforo",
   "cero, porque nadie puede expulsarla"],
  "Diapositiva 4.50: Bi = max_{j>i} (max_k Dur(s_jk)). Como mucho la bloquea una sección crítica, sea cual sea su recurso, aunque las dos tareas no lo compartan.")

g(K, "En el protocolo de herencia de prioridad, la prioridad efectiva de una tarea es…",
  "el mínimo entre la suya y la de las tareas que tiene bloqueadas",
  ["el techo del recurso que tiene ocupado",
   "la prioridad máxima del sistema mientras está en una sección crítica",
   "la media de las prioridades de las tareas que comparten el recurso",
   "su prioridad nominal más el número de tareas que bloquea"],
  "Diapositiva 4.51: mínimo (más prioritaria) entre su prioridad por defecto y las de las tareas con las que comparte recursos y que tiene bloqueadas en ese momento.")

g(K, "Un bloqueo indirecto, con herencia de prioridad, ocurre cuando…",
  "una tarea menos prioritaria retrasa a otra al ejecutar con prioridad heredada",
  ["una tarea espera un recurso que tiene otra menos prioritaria",
   "dos tareas esperan cada una un recurso de la otra",
   "una tarea espera a que termine otra de su misma prioridad nominal que va por delante",
   "una tarea aperiódica bloquea al servidor"],
  "Diapositiva 4.53: directo = espera por un recurso ocupado por otra de menor prioridad; indirecto = una de menor prioridad retrasa a otra al ejecutar con prioridad heredada (aunque la retrasada no use ese recurso).")

g(K, "Con herencia de prioridad, si M es el número de semáforos que pueden bloquear a una tarea y N el de tareas menos prioritarias que pueden bloquearla, el número máximo de bloqueos es…",
  "min(M, N)",
  ["1", "M + N", "max(M, N)", "M · N"],
  "Diapositiva 4.53: nbloq ≤ min(M, N), bajo las hipótesis del modelo clásico. Con los protocolos de techo es como mucho 1.")

g(K, "El techo de prioridad de un recurso es…",
  "la prioridad de la tarea más prioritaria que lo usa",
  ["la prioridad de la tarea menos prioritaria que lo usa",
   "la prioridad máxima del sistema",
   "la prioridad de la tarea que lo tiene en ese momento",
   "la suma de las prioridades de quienes lo usan"],
  "Diapositiva 4.55: Techo(Sk) = min{Pj : τj usa Sk}, con P = 1 la máxima.")

g(K, "Con el protocolo de techo de prioridad inmediato (PPP), la prioridad de una tarea sube…",
  "en cuanto adquiere el recurso, aunque nadie lo espere",
  ["cuando otra tarea más prioritaria pide el recurso",
   "al máximo del sistema al entrar en cualquier sección crítica",
   "cuando el recurso alcanza su techo de uso",
   "solo si el recurso está anidado dentro de otro"],
  "Diapositiva 4.56, paso 3: al adquirir un semáforo la prioridad se eleva inmediatamente al techo del recurso, si es más prioritario. Subir cuando alguien espera es PIP.")

g(K, "¿Qué afirmación sobre PIP y los protocolos de techo es correcta?",
  "los protocolos de techo previenen interbloqueos; PIP no",
  ["los dos previenen los interbloqueos",
   "PIP previene interbloqueos y los de techo no",
   "ninguno previene interbloqueos",
   "PIP los previene, pero solo si hay más de dos tareas en el conjunto"],
  "Diapositiva 4.55: los protocolos de techo previenen los interbloqueos. Con PIP, dos tareas que cogen dos semáforos en orden inverso pueden interbloquearse (problema 97).")

g(K, "Bajo PPP, ¿puede una tarea retrasarse por otra menos prioritaria con la que no comparte ningún recurso?",
  "sí, si la otra tiene un recurso de techo igual o mayor que su prioridad",
  ["no, PPP solo bloquea por recursos compartidos directamente",
   "no, porque PPP acota a cero los bloqueos indirectos entre tareas que no comparten nada",
   "sí, pero solo si hay secciones críticas anidadas",
   "sí, pero solo con planificación EDF"],
  "Diapositiva 4.58: puede producirse un bloqueo aunque las dos tareas no accedan a recursos comunes. Ejemplo: τ3 coge x (techo 1) y retrasa a τ2, que no usa x.")

g(K, "Con PPP, el factor de bloqueo de una tarea τi se acota por…",
  "la sección potencialmente bloqueante más larga de las menos prioritarias",
  ["la suma de las secciones potencialmente bloqueantes",
   "la suma de una sección por cada tarea menos prioritaria",
   "el mínimo entre la suma de secciones por tareas y la suma de secciones por semáforos",
   "la sección crítica más larga de todo el sistema"],
  "Diapositiva 4.58: Bi = max{Dur_jk : Pj > Pi, Techo(Sk) ≤ Pi}. El mínimo de dos sumas (Bil, Bis) es la cota de PIP.")

g(K, "Tareas τ1..τ4 (P = 1..4). Recurso x lo usan τ1, τ3 y τ4; z lo usan τ3 y τ4. ¿Qué techos tienen?",
  "Techo(x) = 1 y Techo(z) = 3",
  ["Techo(x) = 4 y Techo(z) = 4", "Techo(x) = 1 y Techo(z) = 4", "Techo(x) = 3 y Techo(z) = 3", "Techo(x) = 1 y Techo(z) = 1"],
  "El techo es la prioridad de la tarea más prioritaria que usa el recurso: x → τ1 (1); z → τ3 (3). Es el problema 95.")

g(K, "Con herencia de prioridad, la cota Bis de la tarea τi suma…",
  "una sección crítica por cada semáforo potencialmente bloqueante",
  ["una sección crítica por cada tarea menos prioritaria",
   "todas las secciones críticas de todas las tareas menos prioritarias que la tarea τi",
   "solo la sección crítica más larga",
   "una sección por cada tarea más prioritaria"],
  "Diapositiva 4.54: Bil suma, por cada tarea menos prioritaria, su sección potencialmente bloqueante más larga; Bis suma, por cada semáforo, la más larga de las menos prioritarias. Bi = min(Bil, Bis).")

g(L, "¿Qué ocurre con el servidor sondeante si, al despacharse, no hay peticiones aperiódicas?",
  "pierde su capacidad hasta el siguiente periodo",
  ["la conserva hasta que llegue una petición",
   "la repone una unidad cada Ts después de gastarla",
   "cede su capacidad a la tarea periódica siguiente",
   "se ejecuta en segundo plano hasta que llega una petición"],
  "Diapositivas 4.61–4.62 y convenio de la relación: el sondeante pierde el presupuesto restante si no tiene peticiones al ser despachado. El que la conserva es el diferido; el que repone tras gastar, el esporádico.")

g(L, "Para un servidor sondeante con N tareas periódicas, el test de planificabilidad de las diapositivas es…",
  "el de RMS incluyendo al servidor como una tarea más",
  ["el de RMS sin contar al servidor, porque es aperiódico",
   "U ≤ 1 para el conjunto periódico solamente",
   "la cota ln((Us+2)/(2Us+1))",
   "el de EDF con el servidor como tarea de plazo mínimo"],
  "Diapositiva 4.61: Σ Ci/Ti + Cs/Ts ≤ (N+1)(2^(1/(N+1)) − 1).")

g(L, "¿Qué diferencia al servidor diferido del sondeante?",
  "el diferido conserva el presupuesto aunque no haya peticiones",
  ["el diferido repone cada unidad de presupuesto Ts unidades después de haberla gastado",
   "el diferido tiene siempre la prioridad más baja",
   "el diferido no necesita análisis de planificabilidad",
   "el diferido solo atiende peticiones periódicas"],
  "Diapositiva 4.63: preserva el tiempo aperiódico incluso en ausencia de peticiones, y se rellena hasta el máximo en cada periodo Ts. Reponer tras gastar es del esporádico.")

g(L, "¿Por qué el servidor diferido no se puede analizar como una tarea periódica (Cs, Ts) más?",
  "porque puede consumir dos presupuestos seguidos en torno a una recarga",
  ["porque su prioridad cambia en cada periodo según las peticiones que tenga pendientes",
   "porque su tiempo de cómputo no está acotado",
   "porque siempre tiene la prioridad mínima",
   "porque atiende las peticiones en orden LIFO"],
  "Diapositivas 4.66–4.68: puede gastar el final de un periodo y el principio del siguiente seguidos (2Cs de golpe), más interferencia que una periódica. Por eso tiene su propia cota.")

g(L, "Para el servidor diferido de máxima prioridad, la cota asintótica ln((Us+2)/(2Us+1)) frente a la finita para N tareas es…",
  "más conservadora y no depende de N",
  ["menos conservadora y válida solo para N = 2",
   "exactamente igual para cualquier N",
   "más conservadora, pero solo válida si Ts > T1",
   "menos conservadora, porque crece con N"],
  "N(K^(1/N) − 1) decrece con N y tiende a ln K: para N finito es mayor que ln K. La asintótica certifica menos, pero vale para cualquier número de tareas (4.69).")

g(L, "Tareas (1,5) y (2,8). ¿Qué utilización máxima del servidor sondeante certifica Liu y Layland?",
  "unos 0,33",
  ["unos 0,55", "unos 0,78", "unos 0,25", "unos 0,45"],
  "Up = 0,2 + 0,25 = 0,45; U0(3) = 0,7798; Us ≤ 0,7798 − 0,45 = 0,3298. Con Ts = 6, Cs = 1 (problema 99).")

g(L, "En el servidor esporádico, ¿cuándo se repone el presupuesto?",
  "Ts después de cada instante en que se consumió",
  ["al comienzo de cada periodo Ts, hasta Cs",
   "cuando no quedan peticiones pendientes",
   "cuando se agota del todo",
   "al final del hiperperiodo de las tareas periódicas"],
  "Diapositivas 4.70–4.71: no se repone automáticamente al comienzo de cada periodo, sino en función de cuándo se ha consumido: al gastar una unidad en t se inserta (t + Ts, 1) en la cola de reposiciones.")

g(L, "A efectos del análisis por prioridades fijas, el servidor esporádico clásico…",
  "equivale a una tarea periódica de parámetros (Cs, Ts)",
  ["necesita la misma cota de utilización que el servidor diferido de máxima prioridad",
   "no interfiere con las tareas periódicas",
   "se analiza con el test de EDF",
   "equivale a una tarea aperiódica de plazo Ts"],
  "Diapositiva 4.73: puede tratarse como una tarea periódica equivalente (Cs, Ts), y se aplica el test RMS con N + 1 tareas.")

g(L, "Servidor esporádico con Cs = 2 y Ts = 6, sin tareas periódicas. J1 llega en 2 con coste 2 y J2 en 5 con coste 1. ¿Cuándo termina J2?",
  "en 9",
  ["en 6", "en 8", "en 11", "en 12"],
  "Ejemplo 4.72: J1 gasta el presupuesto en [2,4); se repone una unidad en 8 y otra en 9. J2 espera hasta 8 y termina en 9 (RJ2 = 4).")

g(L, "¿Qué inconveniente tiene atender las aperiódicas en segundo plano?",
  "que pueden esperar mucho si la carga periódica es alta",
  ["que puede hacer fallar los plazos de las periódicas",
   "que necesita una cota de utilización especial",
   "que pierde la capacidad cuando no hay peticiones",
   "que obliga a dar a las aperiódicas la máxima prioridad del sistema"],
  "Diapositiva 4.60: el segundo plano tiene la prioridad más baja, así que nunca pone en peligro a las periódicas, pero las aperiódicas solo usan los huecos. Con poca carga periódica puede ser muy rápido (problema 100).")


# ============================================================================ Otros años (revisadas)
o("¿Qué problema resuelve la espera selectiva?",
  "La recepción no determinista de señales.",
  ["La prioridad entre alternativas.", "La reducción de recursos de hardware.", "El uso de búferes compartidos.", "La sincronización entre nodos paralelos."],
  "El select resuelve recibir una entre varias señales pendientes sin depender del orden temporal de envío (diap. 3.37).")
o("¿Qué ocurre si en un select todas las condiciones de las guardas son falsas?",
  "Se genera un error o una excepción.",
  ["Se selecciona una guarda potencialmente ejecutable.", "La instrucción select se bloquea.", "La instrucción termina sin hacer nada.", "El proceso emisor se bloquea."],
  "Revisada: la pregunta original decía «si ninguna guarda es ejecutable», pero entonces, si hay potencialmente ejecutables, el select espera (regla 3). El error es cuando no hay ni ejecutables ni potencialmente ejecutables, es decir, todas las condiciones falsas (regla 4).")
o("¿En qué caso la sentencia select selecciona no determinísticamente una alternativa?",
  "Cuando hay alternativas ejecutables sin orden de recibir mensajes en la guarda.",
  ["Cuando todas las alternativas contienen condiciones lógicas falsas.", "Cuando ninguna alternativa es ejecutable ni potencialmente ejecutable.",
   "Cuando todas las alternativas son ejecutables y tienen una orden de recibir mensajes.", "Cuando solo hay alternativas potencialmente ejecutables."],
  "Revisada: la clave original hablaba de alternativas «potencialmente» ejecutables sin receive, pero una guarda sin receive y condición cierta es ejecutable. Regla 2 de la diapositiva 3.41.")
o("¿Cuál es una ventaja principal de las arquitecturas con múltiples elementos de cómputo?",
  "Mejor rendimiento al evitar el cuello de botella.",
  ["Mayor coste de producción.", "Menor escalabilidad.", "Requieren más energía.", "Uso exclusivo de hardware especializado."],
  "Diapositiva 3.4: consumen menos energía, son más baratas y dan mejor rendimiento porque resuelven el cuello de botella.")
o("En el modelo SPMD, ¿qué característica principal lo distingue?",
  "Código idéntico ejecutado sobre diferentes datos.",
  ["Comunicación asíncrona entre nodos.", "Uso exclusivo de hardware SIMD.", "Uso de un procesador único.", "Código único ejecutado sobre datos idénticos."],
  "SPMD = Single Program, Multiple Data (diap. 3.9).")
o("¿Qué problema es común en sistemas distribuidos con paso de mensajes?",
  "Complejidad en la sincronización.",
  ["Facilidad de depuración.", "Baja interoperabilidad.", "Escalabilidad ilimitada.", "Dependencia de memoria compartida."],
  "No hay memoria compartida y la depuración es difícil (diap. 3.8); coordinar procesos solo con mensajes complica la sincronización.")
o("¿Qué tipo de operación de paso de mensajes no bloquea al emisor?",
  "Operación no bloqueante.",
  ["Operación con comunicación garantizada.", "Operación de cita.", "Operación síncrona.", "Operación bloqueante con búfer lleno."],
  "Revisada: la opción original «operación en búfer» era ambigua, porque el envío con búfer también bloquea si el búfer se llena. La que vuelve siempre de inmediato es la no bloqueante (diap. 3.17).")
o("¿Qué define una comunicación con cita en paso de mensajes?",
  "Comunicación síncrona sin búfer.",
  ["Comunicación de baja latencia.", "Comunicación no bloqueante con hardware especializado.", "Comunicación asíncrona sin búfer.", "Comunicación síncrona con búfer."],
  "Diapositiva 3.14: el mecanismo de citas es la operación bloqueante y sin búfer.")
o("¿Cuál de los siguientes lenguajes tiene una biblioteca MPI según las diapositivas?",
  "FORTRAN.",
  ["PHP.", "Ruby.", "JavaScript.", "Pascal."],
  "Diapositiva 3.19: biblioteca para C (mpi.h) y para FORTRAN (mpif.h). Revisada: se ha quitado Python de las opciones, porque también existen bindings de MPI para Python, aunque no estén en las diapositivas.")
o("¿Qué hace MPI_Comm_size?",
  "Determina el número de procesos en un comunicador.",
  ["Calcula el tamaño máximo del mensaje.", "Establece las etiquetas de los mensajes.", "Inicia la comunicación entre procesos.", "Define el tamaño del búfer de mensajes."],
  "MPI_Comm_size(MPI_COMM_WORLD, &nproc) (diap. 3.20).")
o("¿Qué es el cuello de botella en las arquitecturas de programa único almacenado?",
  "La limitación del bus compartido por instrucciones y datos.",
  ["Limitación en el número de instrucciones ejecutadas simultáneamente.", "Uso excesivo de la memoria compartida.", "Baja velocidad de las operaciones en paralelo.", "Alta latencia de las operaciones aritméticas."],
  "Diapositivas 3.2–3.3: no pueden producirse a la vez una búsqueda de instrucción y una operación de datos, y el bus limita la velocidad.")
o("¿Qué es una guarda en una instrucción select?",
  "Una condición (y opcionalmente un receive) que habilita una alternativa.",
  ["Un protocolo de comunicación síncrono.", "Un identificador único para procesos.", "Una sentencia que fuerza una condición.", "Un mecanismo que evita interbloqueos."],
  "Diapositiva 3.38: el texto entre when y do es la guarda: condición lógica y, opcionalmente, una orden de recibir.")
o("¿Qué afirmación es correcta para sistemas con paso de mensajes?",
  "Permiten la comunicación entre procesos con espacios de memoria independientes.",
  ["Siempre dependen de memoria compartida.", "Limitan la cantidad de procesos en ejecución.", "No requieren sincronización entre procesos.", "Excluyen las operaciones síncronas."],
  "Los procesos se comunican mediante mensajes, sin memoria común.")
o("¿Qué función de MPI inicia un envío no bloqueante?",
  "MPI_Isend",
  ["MPI_Send", "MPI_Irecv", "MPI_Recv", "MPI_Wait"],
  "Revisada: la pregunta original decía «inicia una comunicación no bloqueante», y MPI_Irecv también lo hace (recepción). Se precisa «envío».")
o("Frente a la cita, ¿qué ventaja ofrece el paso de mensajes bloqueante con búfer?",
  "El emisor no espera al receptor salvo que el búfer se llene.",
  ["Elimina la sobrecarga de gestión de memoria.", "Reduce la memoria utilizada.", "Elimina los interbloqueos.", "Garantiza la seguridad sin intervención del programador."],
  "Revisada: la opción original «reducción del tiempo de espera» se ha concretado. Con búfer el emisor vuelve enseguida (diap. 3.15); a cambio hay sobrecarga de gestión del búfer (3.16).")
o("¿Qué orden se usa para ejecutar aplicaciones MPI?",
  "mpirun",
  ["MPI_Get_count", "PVM", "mpicc", "mpi.h"],
  "Diapositiva 3.19: mpicc compila, mpirun ejecuta, mpi.h es la cabecera y PVM es otra biblioteca.")
o("¿Cuál es un ejemplo de comunicación síncrona?",
  "Las citas entre procesos.",
  ["El intercambio de mensajes en paralelo.", "La comunicación basada en búferes internos.", "Las operaciones no bloqueantes.", "La comunicación con hardware especializado."],
  "Diapositiva 3.13: sin búfer → sincronización por citas.")
o("¿Qué define a un cliente en el modelo cliente/servidor?",
  "Un proceso activo que solicita servicios.",
  ["Un proceso que almacena mensajes.", "Un proceso intermedio entre servidor y base de datos.", "Un proceso pasivo que recibe datos.", "Un controlador centralizado."],
  "Diapositiva 3.33: el cliente es activo; el servidor, pasivo.")
o("¿Qué representa una alternativa indexada en un select?",
  "Una forma de replicar alternativas usando un índice.",
  ["Varias alternativas que se ejecutan juntas.", "Una instrucción para manejar errores.", "Una comunicación síncrona.", "Un índice que prioriza procesos."],
  "Diapositiva 3.44: evita reescribir la misma alternativa; equivale a n alternativas, de las que se ejecuta una.")
o("¿Qué permite MPI_ANY_SOURCE?",
  "Recibir mensajes de cualquier origen.",
  ["Recibir mensajes sin etiqueta.", "Recibir solo mensajes con una etiqueta concreta.", "Recibir mensajes de un único proceso.", "Recibir de cualquier comunicador."],
  "Diapositiva 3.24: comodín del origen. El comunicador no tiene comodín.")
o("En el productor-consumidor con select, ¿qué proceso controla la sincronización?",
  "El búfer intermedio.",
  ["El consumidor.", "El productor.", "Un coordinador externo.", "El cliente."],
  "Diapositiva 3.43: el proceso intermedio, con sus guardas, decide cuándo acepta inserciones y extracciones.")
o("¿Qué modelo de Flynn usa múltiples procesadores que ejecutan instrucciones independientes sobre sus datos?",
  "MIMD",
  ["SISD", "SIMD", "MISD", "SPMD"],
  "SPMD es un estilo de programación (variante de MIMD), no una clase de Flynn.")
o("Una guarda ejecutable con receive en un select significa que…",
  "La condición es cierta y el emisor ya ha iniciado un send concordante.",
  ["Los datos se transmiten sin validación.", "El emisor se ejecuta inmediatamente.", "Se ejecutan varias alternativas.", "Todos los procesos quedan sincronizados."],
  "Revisada: la clave original («que el receptor esté listo») era imprecisa. Diapositiva 3.40.")
o("¿Qué función de MPI comprueba, sin bloquearse, si ha terminado una operación no bloqueante?",
  "MPI_Test",
  ["MPI_Get_count", "MPI_Comm_rank", "MPI_Wait", "MPI_Recv"],
  "Revisada: la pregunta original preguntaba qué «minimiza interbloqueos», algo que las diapositivas atribuyen a las operaciones no bloqueantes en general. MPI_Test comprueba sin bloquear; MPI_Wait bloquea (3.25, 3.28).")
o("¿Qué función libera explícitamente una solicitud en MPI?",
  "MPI_Request_free",
  ["MPI_Finalize", "MPI_Wait", "MPI_Recv", "MPI_Send"],
  "Diapositiva 3.28.")
o("La fluctuación (jitter) de una tarea se refiere a…",
  "Variaciones en su latencia de inicio entre activaciones.",
  ["Una holgura máxima constante.", "Prioridades dinámicas en cada activación.", "Plazos de respuesta arbitrarios.", "Activaciones a intervalos exactos."],
  "Revisada: RJ = max |J(k+1) − J(k)| (diap. 4.33); la redacción original mezclaba jitter con deriva.")
o("¿Qué propiedad define el determinismo en los STR?",
  "Poder predecir los tiempos de respuesta.",
  ["Interrupciones rápidas y eficientes.", "Asignación dinámica de prioridades.", "Acceso a recursos compartidos.", "Ejecutar tareas concurrentes."],
  "Es una de las cuatro propiedades definitorias (diap. 4.2). En concreto, poder determinar cuánto tarda una tarea en iniciarse; cuánto tarda en ejecutarse una vez atendida es la responsividad.")
o("El modelo simple de tareas asume…",
  "Tareas periódicas con plazo igual a su periodo.",
  ["Dependencia entre todas las tareas.", "Exclusión mutua en tiempo real.", "Acceso concurrente a recursos compartidos.", "Activaciones dinámicas no predecibles."],
  "Diapositiva 4.26.")
o("¿Qué reduce los bloqueos por recursos compartidos en un STR?",
  "Los protocolos de techo de prioridad.",
  ["La exclusión mutua en todos los recursos.", "Todas las anteriores.", "Los servidores diferidos.", "Los algoritmos dinámicos."],
  "Con techo, una tarea sufre como mucho un bloqueo por tareas menos prioritarias (diap. 4.55).")
o("En RMS, la prioridad relativa se basa en…",
  "Los periodos: más prioridad a menor periodo.",
  ["Los plazos de respuesta máximos.", "El número de recursos compartidos.", "El uso eficiente de CPU.", "El tiempo de respuesta más corto."],
  "Diapositiva 4.35.")
o("Con herencia de prioridad, el bloqueo indirecto ocurre cuando…",
  "Una tarea menos prioritaria retrasa a otra al ejecutar con prioridad heredada.",
  ["Dos tareas tienen igual prioridad.", "Las tareas tienen restricciones temporales flexibles.", "Ninguna de las anteriores.", "Una tarea depende de varios recursos."],
  "Revisada: la clave original («un recurso compartido interfiere en tareas no relacionadas») era imprecisa. Diapositiva 4.53.")
o("¿Qué ocurre en un STR durante una sobrecarga transitoria?",
  "Los esquemas estáticos son más predecibles.",
  ["Las tareas de menor prioridad se descartan.", "La planificación dinámica falla siempre.", "Todas las tareas se reinician.", "La prioridad máxima se asigna automáticamente."],
  "Diapositiva 4.43.")
o("Si se cumple su test, el análisis de planificabilidad con servidor diferido garantiza…",
  "Los plazos de las tareas periódicas.",
  ["El uso máximo de CPU.", "La exclusión de tareas esporádicas.", "La atención inmediata de las aperiódicas.", "Bloqueos mínimos en recursos compartidos."],
  "Diapositiva 4.65.")
o("Un sistema operativo de tiempo real garantiza…",
  "El servicio en un tiempo limitado y especificado a priori.",
  ["Máxima utilización de CPU.", "Acceso prioritario a memoria.", "Multitarea ilimitada.", "Exclusión mutua en todos los recursos."],
  "Diapositiva 4.3.")
o("¿Qué significa STR de misión crítica?",
  "Que un fallo temporal puede tener consecuencias graves.",
  ["Aplicaciones que solo usan recursos compartidos.", "Planificación exclusivamente dinámica.", "Tareas con alta tolerancia a fallos de plazo.", "Tareas con tiempo límite flexible."],
  "Diapositiva 4.4 (hard real-time; ejemplo: control de aterrizaje).")
o("Un ejemplo de STR permisivo es…",
  "La adquisición de datos meteorológicos.",
  ["Las reservas de vuelos.", "El control de aterrizaje.", "El control de tráfico aéreo.", "El frenado de un vehículo."],
  "Diapositiva 4.4: reservas de vuelos es estricto; aterrizaje, misión crítica.")
o("¿Qué tipo de medida de tiempo NO aparece en las diapositivas?",
  "Incremental.",
  ["Relativo.", "Absoluto.", "Atómico (IAT).", "GPS."],
  "Diapositiva 4.5: absoluto (local, UT0, IAT, UTC, GPS) e intervalos o relativo.")
o("¿Cuál es una característica de los relojes de tiempo real según las diapositivas?",
  "Tienen un periodo de desbordamiento.",
  ["Tienen baja precisión.", "Se sincronizan con el tiempo relativo.", "Tienen deriva acumulativa constante.", "Tienen granularidad variable."],
  "Diapositiva 4.6: resolución, exactitud y precisión, periodo de desbordamiento y rango representable.")
o("Un temporizador periódico se caracteriza por…",
  "Realizar activaciones repetitivas a intervalos definidos.",
  ["Permitir modificar dinámicamente los intervalos.", "Presentar una deriva acumulativa constante.", "Interrumpir la planificación actual.", "Activarse una vez y detenerse."],
  "Diapositiva 4.8: de un disparo o periódicos.")
o("¿Cuál es un atributo temporal principal de una tarea de tiempo real?",
  "El tiempo de cómputo máximo.",
  ["La prioridad dinámica asignada.", "El periodo mínimo de activación.", "El número máximo de interrupciones.", "El tiempo de respuesta variable."],
  "Diapositiva 4.13: C, R, D y T. El periodo mínimo solo define a las esporádicas.")
o("¿Cuál es una característica clave de los STR?",
  "Respuesta correcta dentro de un tiempo límite.",
  ["Alta disponibilidad de memoria.", "Uso de sistemas operativos generales.", "Uso exclusivo de tareas periódicas.", "Exclusión de tareas concurrentes."],
  "Diapositiva 4.2.")
o("¿Qué tipo de tarea se activa en instantes arbitrarios?",
  "Aperiódica.",
  ["Síncrona.", "Asíncrona.", "Periódica.", "Esporádica."],
  "Diapositiva 4.15.")
o("La planificación cíclica usa…",
  "Un hiperperiodo igual al mcm de los periodos.",
  ["Prioridades dinámicas.", "Algoritmos de análisis temporal en línea.", "Exclusión de tareas esporádicas por diseño.", "Acceso a varios procesadores."],
  "Diapositiva 4.18.")
o("Un algoritmo dinámico como EDF asigna la prioridad según…",
  "El plazo absoluto más próximo.",
  ["La holgura más alta.", "Los requisitos de memoria.", "Los periodos más cortos.", "El uso del procesador más bajo."],
  "Diapositiva 4.34.")
o("¿En qué consiste la inversión de prioridad?",
  "En que una tarea prioritaria puede quedar bloqueada mientras ejecutan otras menos prioritarias.",
  ["En un error en el orden de asignación de prioridades.", "En que la planificación cíclica falla en el análisis de Gantt.", "En que las tareas menos críticas expulsan a las más importantes.", "Ninguna de las anteriores."],
  "Diapositiva 4.46.")
o("El protocolo de herencia de prioridad…",
  "Cambia dinámicamente las prioridades según los bloqueos de recursos.",
  ["Desactiva las tareas aperiódicas.", "Reduce las prioridades de las tareas esporádicas.", "Asigna la prioridad máxima a todas las tareas.", "Evita todos los interbloqueos."],
  "Revisada: se ha cambiado la distracción «garantiza la exclusión mutua completa» por «evita todos los interbloqueos», que es la trampa real (PIP no los evita).")
o("¿Qué es el techo de prioridad de un recurso?",
  "La prioridad de la tarea más prioritaria que puede usarlo.",
  ["Un atributo dinámico definido por EDF.", "La prioridad mínima que puede acceder al recurso.", "La prioridad media de las tareas que lo usan.", "La prioridad asignada por el sistema operativo."],
  "Revisada: la clave original («la prioridad más alta que puede bloquear») era imprecisa. Diapositiva 4.55.")
o("Un servidor diferido sirve para…",
  "Atender peticiones aperiódicas.",
  ["Sustituir al protocolo de herencia.", "Sincronizar los relojes del sistema.", "Optimizar los tiempos de cómputo máximos.", "Planificar tareas periódicas críticas."],
  "Diapositiva 4.63.")
o("El test de Liu y Layland (RMS) es aplicable a…",
  "Tareas periódicas independientes con D = T.",
  ["Tareas aperiódicas con plazos fijos.", "Tareas esporádicas con plazos variables.", "Sistemas distribuidos concurrentes.", "Procesos con varios recursos compartidos."],
  "Diapositiva 4.36.")
o("¿Cuál es la cota de utilización de Liu y Layland para N tareas con RMS?",
  "N(2^(1/N) − 1)",
  ["U0 × N", "N × 2^(1/N)", "N² × T", "N(3^(1/N))"],
  "Diapositiva 4.36.")
o("¿Qué es el hiperperiodo de un conjunto de tareas periódicas?",
  "El mínimo común múltiplo de los periodos.",
  ["El mayor plazo.", "El mayor tiempo de cómputo.", "El tiempo de respuesta máximo.", "La suma de los periodos."],
  "Diapositiva 4.18.")
o("En una espera selectiva, si varias ramas con receive están habilitadas, según las diapositivas…",
  "Se ejecuta la que corresponde al send iniciado antes.",
  ["Se ejecuta una de ellas de forma no determinista.", "Se bloquea el proceso.", "Se ejecuta la última.", "Se ejecutan todas."],
  "Regla 1 de la diapositiva 3.41, y en el test mandan las diapositivas. La relación de problemas avisa de que su select no presupone ese orden, pero eso es un convenio de esos ejercicios.")
o("¿Qué algoritmo de planificación es óptimo en un monoprocesador con tareas expulsables?",
  "EDF",
  ["Round Robin", "FIFO", "DM", "RMS"],
  "EDF es óptimo en monoprocesador. RMS y DM solo son óptimos entre los de prioridades estáticas.")
o("¿Qué problema puede aparecer si todos los procesos usan exclusivamente s_send antes de recibir?",
  "Interbloqueo.",
  ["Expulsión del proceso en ejecución.", "Inanición de un único proceso.", "Pérdida de mensajes.", "Inversión de prioridad."],
  "Cada s_send espera una recepción que nadie ejecuta: espera circular (problemas 68 y 74).")
o("¿Por qué algunos problemas no pueden resolverse usando solo receive bloqueante?",
  "Porque no permite detectar la ausencia de mensajes.",
  ["Porque no es seguro.", "Porque no es síncrono.", "Porque no permite comunicación bidireccional.", "Porque no admite búferes."],
  "Problema 72: para saber que no hay mensajes hace falta select con else o una operación no bloqueante con test.")
o("En un búfer con varios consumidores que deben recibir todos los elementos, ¿qué estructura es fundamental?",
  "Un índice de lectura independiente por consumidor.",
  ["Un mutex global.", "Una pila LIFO.", "Un semáforo binario.", "Un reloj lógico."],
  "Problema 66: sig[c] por consumidor; se escribe si np − min(sig) < B.")
o("¿Qué ocurre si un proceso ejecuta receive bloqueante y no hay mensajes pendientes?",
  "El proceso se bloquea.",
  ["Se ejecuta otra instrucción.", "Se lanza una excepción.", "El proceso continúa.", "Se pierde el mensaje."],
  "Receive bloqueante espera a que llegue un mensaje concordante.")
o("¿Qué condición garantiza la planificabilidad con EDF en monoprocesador si D = T?",
  "Que la suma de las utilizaciones sea menor o igual que 1.",
  ["Que los plazos sean mayores que los periodos.", "Que todas las tareas sean armónicas.", "Que el hiperperiodo sea mínimo.", "Que las prioridades sean estáticas."],
  "Revisada: se añade «si D = T»; con D < T, U ≤ 1 no basta (problema 91).")
o("¿Qué operación permite un envío no bloqueante en la notación de la relación?",
  "i_send",
  ["receive", "send síncrono", "select", "s_send"],
  "i_send devuelve una solicitud que se comprueba con wait o waitall.")
o("¿Qué problema ayuda a evitar i_send (con las recepciones ya publicadas) cuando los mensajes son grandes?",
  "La acumulación de bloques en el sistema de mensajes, que tiene memoria limitada.",
  ["El desorden en la recepción.", "La inversión de prioridad.", "La pérdida de mensajes.", "Cualquier interbloqueo, de forma automática."],
  "Revisada: no bloqueante no significa memoria ilimitada ni ausencia automática de interbloqueo (problema 76).")
o("¿Cuál es la característica principal del envío síncrono (s_send)?",
  "El emisor se bloquea hasta que el receptor acepta el mensaje.",
  ["El mensaje puede perderse.", "El emisor nunca se bloquea.", "El mensaje se almacena en un búfer.", "El receptor se bloquea siempre."],
  "Convenio de la relación: s_send se completa cuando el receptor acepta el mensaje, no cuando termina de procesarlo.")
o("¿Qué construcción permite esperar a varios eventos de comunicación a la vez?",
  "select",
  ["receive", "while", "for", "if"],
  "La espera selectiva.")
o("En RMS, la prioridad de una tarea depende de…",
  "Su periodo.",
  ["Su plazo.", "Su tiempo de cómputo.", "Su instante de llegada.", "Su utilización."],
  "Diapositiva 4.35.")
o("¿Qué significa RMS?",
  "Rate Monotonic Scheduling.",
  ["Real Memory Scheduler.", "Random Monotonic Scheme.", "Response Maximum System.", "Real-Time Multicore Scheduler."],
  "Cadencia monótona.")


def build(qs, seed):
    rng = random.Random(seed)
    items = []
    for tema, texto, correcta, incorrectas, just in qs:
        opts = [correcta] + list(incorrectas)
        rng.shuffle(opts)
        items.append({"tema": tema, "q": texto, "opts": opts, "correct": opts.index(correcta), "justification": just})
    return items


def write(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


if __name__ == "__main__":
    out = sys.argv[1]
    gi = build(G, 3434)
    oi = build(O, 4343)
    base = {"subject": "informatica/sistemas-concurrentes-y-distribuidos", "type": "test", "group": "t34",
            "penalty": 0.5, "examSize": 35}
    write(f"{out}/test-t34-generadosia.json", {
        **base,
        "title": "Test Temas 3 y 4 · generadosIA",
        "description": f"{len(gi)} preguntas nuevas de nivel examen de paso de mensajes (MPI, select, diseño de servidores) y tiempo real (ejecutivo cíclico, RMS, EDF, protocolos de recursos y servidores de aperiódicas), cada una con su justificación. Están hechas para que la opción correcta no se note por la forma. Simulacro de 35 preguntas: un fallo resta medio acierto.",
        "order": -18,
        "items": gi,
    })
    write(f"{out}/test-t34-otros-anios.json", {
        **base,
        "title": "Test Temas 3 y 4 · otros años (revisado)",
        "description": f"{len(oi)} preguntas de los Temas 3 y 4 de InfoAdeHub y de las autoevaluaciones de losdeldgiim y elblogdeismael, sin repetidas, revisadas con las diapositivas de 2026 y con justificación. Las claves dudosas se han corregido y lo explica la propia justificación.",
        "order": -17,
        "items": oi,
    })
    print("generadosIA", len(gi), Counter(i["tema"] for i in gi))
    print("otros años", len(oi))
    pos = Counter()
    for _, _, c, inc, _ in G:
        rank = sorted([len(c)] + [len(x) for x in inc], reverse=True).index(len(c))
        pos[rank] += 1
    print("posición de la correcta por longitud (0 = más larga):", dict(sorted(pos.items())))
    print("índice correcto:", Counter(i["correct"] for i in gi))
