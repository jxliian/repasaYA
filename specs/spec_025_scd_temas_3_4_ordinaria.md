# Spec 025 — SCD: Temas 3 y 4 para la evaluación ordinaria

## Contexto
El usuario añadió en `tipo-test/SCD/` las diapositivas del Tema 3 (paso de mensajes, 18/11/2026, 47 diap.) y del
Tema 4 (tiempo real, 3/12/2026, 74 diap.) y sus relaciones (problemas 64–76 y S1–S3; 77–106). Pidió teoría detallada
con todo lo de las presentaciones, los ejercicios bien resueltos y tests nuevos de nivel examen, «no muy obvios ni con
la opción más larga», marcados como **generadosIA**.

## Cambios
- **Teoría** (`relaciones/SCD/temas34/teoria_t34.tex` → `public/scd/teoria-temas-3-4-scd.pdf`, 26 págs.): las dos
  presentaciones en orden, con la diapositiva de cada apartado, caja «la idea en sencillo», claves de examen y
  trampas de test, y un resumen de una página por tema. Contrastado con los apuntes de Ismael y el temario de Infomates.
- **Relaciones resueltas** (`relaciones_t34.tex`, `rel_t3.tex`, `rel_t4.tex` →
  `public/scd/relaciones-temas-3-4-resueltas-scd.pdf`, 50 págs.): enunciados oficiales tal cual y solución de los 43
  problemas y las tres cuestiones de síntesis.
- **Simulador** (`relaciones/SCD/temas34/str_sim.py`) y **figuras** (`gen_figuras.py` → `fig/*.tex`): prioridades fijas,
  EDF, LLF, búsqueda exhaustiva de planes de ejecutivo cíclico, análisis del tiempo de respuesta, protocolos de recursos
  (sin protocolo, no expulsable, PIP transitivo, PPP) y servidores (segundo plano, sondeante, diferido, esporádico).
  Todos los cronogramas y cifras del Tema 4 salen de ahí. `compilar.sh` regenera figuras, compila y copia a `public/`.
- **Tests** (`tipo-test/SCD/build_test_t34.py`, grupo `t34`, penalty 0.5, examSize 35):
  - `test-t34-generadosia.json`: 112 preguntas nuevas de 5 opciones con justificación, en 11 bloques
    «generadosIA · T3/T4 · …». El generador **falla si la opción correcta es la más larga** (en las numéricas cortas
    basta con que no sea estrictamente la más larga).
  - `test-t34-otros-anios.json`: las 64 preguntas distintas de los Temas 3 y 4 de InfoAdeHub y de las autoevaluaciones
    de losdeldgiim y elblogdeismael, revisadas. Las «Examen Parcial II» y «Prado» del banco eran de los temas 1–2 y no
    entran.
- `lowerUi()` en `src/lib/catalog.ts`: la interfaz en minúsculas respeta palabras como «generadosIA».
- Descripción de la asignatura actualizada (564 preguntas).

## Decisiones
- Claves corregidas del banco antiguo (lo explica cada justificación): «si ninguna guarda es ejecutable → error» (solo
  si tampoco hay potencialmente ejecutables); selección no determinista con guardas *potencialmente* ejecutables sin
  receive (son ejecutables); «MPI_Test minimiza interbloqueos»; «techo = la prioridad más alta que puede bloquear»;
  «bloqueo indirecto»; «inicia una comunicación no bloqueante» (también MPI_Irecv); la opción Python en bindings MPI.
- La regla 1 del `select` de las diapositivas (gana el `send` iniciado antes) choca con el convenio de la relación
  (sin orden ni justicia): la teoría, las soluciones (64, 65, 71, 73) y las preguntas lo señalan.
- Problema 102: con Ts = 4 ni la cota finita (Cs ≤ 0,998) ni la asintótica (0,808) certifican presupuesto: Cs = 0.
- Problema 87: con estos datos EDF y RMS dan el mismo cronograma (se dice en la solución).
- No hay guía con plan por días: falta la fecha de la ordinaria.

## Verificación
- Cronogramas del simulador revisados a mano contra las diapositivas: 4.19 (plan ABC|ABDE|ABC|ABD), 4.40–4.41 (sin
  fallos hasta 600), 4.44 (RMS falla en 7, EDF no) y 4.72 (J2 acaba en 9).
- `npm run build`: 132 páginas, sin errores. Capturas del hub de SCD y del test generadosIA revisadas.
- `npm run stats`: 33 PDF, 64 asignaturas, 82 bloques.
