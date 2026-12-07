# Spec 023: Dirección Financiera · Segundo parcial (Temas 5 a 8)

- **Fecha**: 2026-12-05 (examen: 15/12/2026)
- **Estado**: Implementado
- **Ámbito**: Contenido / Dirección Financiera (ADE) · Corrección de `GuideLayout`

## Contexto
Material para la prueba parcial 2 de Dirección Financiera (Temas 5 a 8). Fuentes en `tipo-test/DFIN/segundo_parcial/`
(presentaciones de los Temas 5, 6, 7 y 8; soluciones de clase de los problemas 26, 27, 32, 34, 35 y 48; la prueba parcial 1
del 10/11/2026 escaneada de Wuolah) y en `tipo-test/DFIN/primer_parcial/` (relación de problemas 2025/26 y el banco de test de
la ordinaria, que también tiene preguntas de los Temas 5 a 8). Formato de la prueba parcial 1: 5 preguntas de test (1 punto,
−0,25 por fallo) y un caso práctico integrado de 5 puntos.

## Cambios
- `apuntes/direccion-financiera/apuntes_dfin_p2.tex` (+ `p2/apuntes_body.tex`) → `public/ade/direccion-financiera/apuntes-segundo-parcial.pdf`
  (15 págs.): análisis del primer parcial, teoría de los Temas 5 a 8, método del problema con financiación, formulario y 30 V/F.
- `apuntes/direccion-financiera/relacion_dfin_p2.tex` (+ `p2/rel_t5.tex` … `rel_t8.tex`) → `relacion-problemas-p2-resueltos.pdf`
  (33 págs.): problemas 26 a 65 con enunciado y solución, con el mismo estilo que la relación P1–P25.
- `tipo-test/DFIN/build_p2.py` genera `test-p2.json` (87, `penalty` 0,25, `examSize` 5), `vf-p2.json` (30) y
  `flashcards-p2.json` (40). Test y V/F llevan `group: "p2"` para no mezclarse con los bancos del primer parcial.
- `apuntes-p2.json`, `relacion-p2.json` y `guia-p2.json` (órdenes negativos: el segundo parcial sale primero).
- Guía `src/pages/direccion-financiera/guia-p2.md` (`/direccion-financiera/guia-p2/`) con un plan de cinco tardes de 3 h.
- `compilar.sh` compila también los dos PDF nuevos. Asignatura: descripción y `materials` actualizados.
- **`src/layouts/GuideLayout.astro`**: la ruta de navegación y el enlace final estaban fijados a SCD para toda guía que no
  fuera de Fiscal (la guía de MDA enlazaba a SCD). Ahora, si el frontmatter trae `subject: "<grado>/<asignatura>"`, se
  construyen desde la colección `subjects`. Las guías de SCD y Fiscal siguen igual. La guía de MDA lleva ya su `subject`.

## Verificación
- Todas las soluciones que da el enunciado cuadran al céntimo (P29, P31, P33–P35, P47, P48, P52, P60, P61, P63, P64 y P65),
  calculadas con scripts de Python. Convenciones que hacen cuadrar las soluciones: gastos de formalización restados en t=0
  netos de impuestos; FM operativo = existencias + clientes − proveedores (P65 solo cuadra así).
- Erratas y discrepancias señaladas en la relación: P60 (ingresos mínimos 43.331,59, no 432.331,67), P32 (la solución de
  clase usa ρ = +0,2 aunque el enunciado dice −0,2), P35 (la diapositiva escribe σ en lugar de E), P56 (criterio dudoso),
  P62 (el rA = 12 % del enunciado no es coherente con rE por CAPM).
- `npm run build`: 127 páginas, sin errores. `npm run stats`: 3.504 preguntas activas.

## Plan por días (2026-12-05)
- Examen el martes 15/12/2026. La guía pasa de cinco tardes de 3 h a un plan de 2 h diarias del 5 al 14 de diciembre.
- Se suben a git las fuentes reorganizadas de `tipo-test/DFIN/` (primer_parcial/ y segundo_parcial/) y el formulario `formulario_dfin.tex/.pdf`, por petición del usuario.

## Revisión de cobertura (2026-12-07)
- Se cotejaron los apuntes con las diapositivas de los Temas 5 a 8. Faltaba desarrollar el apartado 8.3 sobre subvenciones de capital y préstamos subvencionados: se añade la subsección 8.3.2 con la fórmula, el ejemplo de las diapositivas (préstamo de 100.000 al 5 % frente al 13 % de mercado, VAN 20.518,16, verificado) y una fila en el formulario.

## Explicado desde cero (2026-12-07)
- A petición del usuario («para saberlo todo al pie de la letra»): `apuntes/direccion-financiera/explicado_dfin_p2.tex` (+ `p2/explicado_intro.tex`, `explicado_t5.tex` … `explicado_t8.tex`, `explicado_final.tex`) → `public/ade/direccion-financiera/explicado-desde-cero-p2.pdf` (35 págs.).
- Sigue las diapositivas de los Temas 5 a 8 apartado por apartado. Cada concepto lleva la idea en sencillo, la fórmula con qué significa cada letra, el ejemplo de clase resuelto paso a paso (Coca-Cola y Reebok, ABC/Big/New Corp, farmacéutica, fase piloto, equivalentes ciertos, Brealey D = E, impuestos 17.500 y 28, Fichero Circular, Sangría, caso práctico CMPC/VAA, subvenciones y préstamo subvencionado) y cómo cae en el examen. Cierra con un problema con financiación resuelto de principio a fin (americano y francés) y 40 preguntas de autocomprobación.
- Todos los números se recalcularon con Python. Material `explicado-p2.json` (orden −11; la guía pasa a −12), enlazado en la guía y en el plan de los días 7 a 9. `compilar.sh` lo compila.
