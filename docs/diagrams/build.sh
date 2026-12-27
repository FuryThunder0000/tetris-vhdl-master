#!/usr/bin/env bash
# Regenerate docs/Tetris_Diagrams.pdf from docs/diagrams/tetris_diagrams.py.
# Needs Python 3 with matplotlib. Usage: bash docs/diagrams/build.sh (from any directory)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PY=""
for c in python3 python; do
	if command -v "$c" >/dev/null 2>&1 && "$c" -c "import matplotlib" >/dev/null 2>&1; then
		PY="$c"
		break
	fi
done
if [ -z "$PY" ]; then
	echo "Python 3 with matplotlib not found (pip install matplotlib)" >&2
	exit 1
fi
"$PY" "$HERE/tetris_diagrams.py" "$HERE/../Tetris_Diagrams.pdf"
