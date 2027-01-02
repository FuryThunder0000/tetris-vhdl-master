#!/usr/bin/env bash
# Reconstruit le rapport (PDF) et la présentation (PPTX) de docs/class_project_docs/.
# Usage : bash docs/class_project_docs/src/build.sh [dossier de sortie]
# Il faut Python 3 avec matplotlib, reportlab et Pillow, et Node avec pptxgenjs
# (npm install pptxgenjs ; si le module est ailleurs, donner son dossier dans NODE_PATH).
# Les noms de l'équipe sont en tête de rapport.py et de presentation.js.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE/../../.."
OUT="${1:-docs/class_project_docs}"
FIG="$(mktemp -d ./docs/class_project_docs/src/.fig_XXXXXX)"
trap 'rm -rf "$FIG"' EXIT
PY=python3
"$PY" -c "import matplotlib, reportlab, PIL" 2>/dev/null || PY=python
export PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8

"$PY" docs/class_project_docs/src/figures.py "$FIG"
"$PY" docs/pdf_src/schema_blocs.py "$FIG/schema.png" --sans-noms
"$PY" docs/class_project_docs/src/rapport.py "$OUT/Rapport_Tetris_FPGA.pdf" "$FIG"
node docs/class_project_docs/src/presentation.js "$OUT/Presentation_Tetris_FPGA.pptx" "$FIG"
