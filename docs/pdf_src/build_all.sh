#!/usr/bin/env bash
# Regenerate every PDF of docs/ (and docs/img/block_diagram.png).
# Usage: bash docs/pdf_src/build_all.sh [output folder, default docs/]
# Needs Python 3 with matplotlib, reportlab and Pillow. Two pictures of the simulation PDF
# come from sim/out/: run sim/run_all.sh first. The brief needs CLAUDE.md, which is not in
# git: without it, that PDF is left as it is.
# The code excerpts are read from the sources; the figures quoted in the text (Quartus,
# test results, BRANCH and COMMIT in common.py) must be checked by hand after a change.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE/../.."
OUT="${1:-docs}"
TMP="$(mktemp -d ./sim/out/pdf_XXXXXX)"
trap 'rm -rf "$TMP"' EXIT
PY=python3
"$PY" -c "import matplotlib, reportlab, PIL" 2>/dev/null || PY=python
export PYTHONDONTWRITEBYTECODE=1

"$PY" docs/img/block_diagram.py docs/img/block_diagram.png
"$PY" docs/img/block_diagram.py "$OUT/Tetris_DE2_70_block_diagram.pdf"
"$PY" docs/diagrams/tetris_diagrams.py "$OUT/Tetris_Diagrams.pdf"

"$PY" docs/pdf_src/schema_blocs.py "$TMP/schema.png"
"$PY" docs/pdf_src/blocs.py "$OUT/Tetris_DE2_70_explication_blocs.pdf" "$TMP/schema.png"

"$PY" docs/pdf_src/etats_fig.py "$TMP/etats"
"$PY" docs/pdf_src/etats.py "$OUT/Tetris_DE2_70_machines_a_etats.pdf" "$TMP/etats"

cp sim/out/tb_Tetris_View.ppm sim/out/tb_Tetris_Datapath_View.ppm "$TMP/"
"$PY" sim/ppm2png.py "$TMP/tb_Tetris_View.ppm" "$TMP/tb_Tetris_Datapath_View.ppm"
"$PY" docs/pdf_src/simu_fig.py "$TMP/simu"
"$PY" docs/pdf_src/simu.py "$OUT/Tetris_DE2_70_simulation.pdf" "$TMP/simu" "$TMP"

"$PY" docs/pdf_src/comparaison_fig.py "$TMP/compare"
"$PY" docs/pdf_src/comparaison.py "$OUT/Tetris_DE2_70_comparaison.pdf" "$TMP/compare"

if [ -f CLAUDE.md ]; then
	"$PY" docs/pdf_src/brief.py CLAUDE.md docs/pdf_src/brief_status.md "$OUT/Tetris_Migration_Brief.pdf"
else
	echo "CLAUDE.md not found: Tetris_Migration_Brief.pdf not rebuilt"
fi
