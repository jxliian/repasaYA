#!/usr/bin/env bash
# Temas 3 y 4 de SCD: regenera los cronogramas y compila teoría y relaciones.
cd "$(dirname "$0")" || exit 1
python3 gen_figuras.py > /dev/null || exit 1
for doc in teoria_t34 relaciones_t34; do
  pdflatex -interaction=nonstopmode "$doc.tex" > /dev/null
  pdflatex -interaction=nonstopmode "$doc.tex" > /dev/null || { echo "error en $doc"; exit 1; }
done
cp teoria_t34.pdf ../../../public/scd/teoria-temas-3-4-scd.pdf
cp relaciones_t34.pdf ../../../public/scd/relaciones-temas-3-4-resueltas-scd.pdf
echo "OK"
