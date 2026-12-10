# Spec 024 — Rediseño con estilo de aparato (inspirado en Teenage Engineering)

Dirección aprobada el 25/11/2026 sobre la maqueta de `.agents/maquetas/te/` (fuera de git) y aplicada a toda la
web el 10/12/2026. Sustituye la apariencia del spec 019; la marca, el granate y el oro se mantienen.

## Sistema visual (`src/styles/tokens.css`, `base.css`)
- Fondo gris claro `#e4e4e1`, fichas `#efefec` pegadas con 2 px de separación, blanco solo bajo el cursor o en
  campos activos, reglas negras de 1 px. Granate `#7a1f2b`, oro `#d9a13a` y azul `#2f5d8a` (informática) solo
  como acentos.
- Jost variable (Fontsource) en todo, fina (300) en titulares y cifras, 400 en texto, 500 como máximo. La marca
  sigue en IBM Plex Sans Condensed con el punto dorado. Textos de interfaz en minúsculas.
- Esquinas rectas (`--radius*: 0`), sin sombras salvo en paneles flotantes. Botones: tecla granate con canto
  (`.btn-primary`) y contorno negro (`.btn-ghost`).
- Los tokens antiguos siguen como alias: el motor de tests, las guías, el mapa y privacidad cambian sin
  reescribirse. En ellos se bajaron los pesos a 500 y se quitaron las mayúsculas y el monoespaciado de rótulos.
- Fuera: Source Serif 4, Source Sans 3, Space Grotesk, Unbounded y `three`; `PixelMe` (el Julián en vóxeles),
  `Changelog` y `SubjectCard`.

## Datos automáticos (`src/lib/catalog.ts`)
- Cifras de cada asignatura (preguntas, fichas, PDF, guías) y de cada material.
- Páginas de cada PDF leyendo el `/Count` del árbol de páginas, descomprimiendo los flujos con zlib (pdfLaTeX
  los comprime). Comprobado contra `pdfinfo` en los 32 PDF de `public/`.
- Fecha de cada material: último commit de su JSON o de su PDF (`git log`, una sola llamada por build; el CI
  clona con `fetch-depth: 0`). Sin git no hay fechas ni pegatinas, y nada más falla.
- Pegatina «nuevo + fecha» si la asignatura cambió en los últimos 15 días (`NEW_DAYS`). Nada que mantener a mano.
- Sigla para mostrar: `subjectSigla()` (campo opcional `code` en la asignatura: DFIN, ECO; sin tildes; números
  romanos al final, TC1/TC2; tres letras si la inicial es una sola). **`subjectCode()` no cambia**: es la clave
  del progreso guardado en el navegador.

## Páginas
- Cabecera: marca, pictogramas de ADE e Informática con su cifra, buscador (Ctrl K / ⌘K) y «seguir con», que
  lee `ry-recent`. Ahora apuntan ahí la página de asignatura y la de cada material (`RememberVisit.astro`).
- Buscador: el índice incluye cada material publicado además de las asignaturas; Zero sigue leyendo solo las
  asignaturas (`kind !== 'material'`, con `slug` y `materialLabels` de siempre).
- Portada: línea de cifras (asignaturas, preguntas, fichas, visitas, última subida), filtro de grado en texto
  (se recuerda en `ry-grado`, sessionStorage), una fila por curso de 5º a 1º con las fichas, opiniones,
  sobre mí con la foto y escríbeme con el QR. «Sobre mí» y el contacto ya solo salen en la portada.
- Asignatura: sigla enorme, panel tipo aparato (la pantalla enseña el primer material; las teclas, hasta 9,
  se filtran por tipo con la tira superior), índice numerado de todo el material y fichas del resto del
  cuatrimestre. A igual `order`, el material más reciente va antes.
- Grado, curso y cuatrimestre: cabecera grande, línea de cifras, filtros en texto y filas de fichas (las vacías
  con borde discontinuo que llevan a pedirlas).
- Pie de cuatro columnas sobre el fondo gris; Zero como tecla oscura; aviso de cookies y pantalla de carga en
  la paleta nueva.

## Verificación
- `npm run build` sin errores.
- Capturas revisadas en escritorio (1440) y móvil (390): portada, ADE, SCD, Dirección Financiera, test,
  flashcards, PDF, guía, mapa, privacidad y guía de Organización de Empresas.
- `npm run stats`: sin cambios de contenido (31 PDF, 64 asignaturas, 78 bloques).

## Icono (10/12/2026)
- Nuevo `public/favicon.svg`: cuadrado granate sin redondear con el canto inferior oscuro de las teclas, la «r» de
  Jost (peso 500, contorno sacado de la fuente) en blanco y el punto de la marca como un cuadrado dorado.
- Regenerados con Inkscape `favicon-512/192/48/32.png`, `apple-touch-icon.png` y `favicon.ico` (16, 32 y 48).
  Es la misma imagen de Google (resultados), Open Graph y los datos estructurados.
- Los enlaces llevan `?v=3` para que los navegadores no sigan enseñando el icono guardado.
