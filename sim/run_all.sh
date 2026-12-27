#!/usr/bin/env bash
# Analyse the design with GHDL and run every self-checking testbench.
# Usage: sim/run_all.sh   (from any directory; needs ghdl on PATH)
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$ROOT/sim/work"
FLAGS=(--std=08 --workdir="$WORK")

# Testbench support packages, analysed after the design.
TB_PACKAGES=(
	sim/tb_tetris_model.vhd
	sim/hc165_model.vhd
)

# Design sources in compile order (same list as the .qsf).
SOURCES=(
	vga_package.vhd
	tetris_package.vhd
	Synchroniser.vhd
	Shift_Reader.vhd
	Auto_Repeat.vhd
	Input_Unit.vhd
	VGA_Timing.vhd
	Tetris_Datapath.vhd
	Random_Shape.vhd
	Tetris_Controller.vhd
	Tetris_View.vhd
	Tetris_DE2_70.vhd
)

# Testbenches: file in sim/ and top entity name, then generics if any. Image dumps go to sim/out/.
TESTBENCHES=(
	tb_Synchroniser
	tb_Input_Unit
	tb_Random_Shape
	tb_VGA_Timing
	tb_Tetris_View
	tb_Tetris_Datapath_board
	tb_Tetris_Datapath_View
	tb_Tetris_Datapath_moves
	tb_Tetris_Controller
	tb_Tetris_Controller_rows
	tb_Tetris_Game
	tb_Tetris_Gamepad
	tb_Tetris_Random_Play
	"tb_Tetris_Random_Play -gGAMEPAD=true"
	tb_Tetris_DE2_70
)

rm -rf "$WORK"
mkdir -p "$WORK" "$ROOT/sim/out"
cd "$ROOT"

echo "== Analysing design"
for f in "${SOURCES[@]}"; do
	ghdl -a "${FLAGS[@]}" "$f"
done
ghdl -e "${FLAGS[@]}" Tetris_DE2_70
for f in "${TB_PACKAGES[@]}"; do
	ghdl -a "${FLAGS[@]}" "$f"
done

failed=0
for tb in "${TESTBENCHES[@]}"; do
	echo "== $tb"
	read -r name options <<< "$tb"      # options: generics, may be empty
	ghdl -a "${FLAGS[@]}" "sim/$name.vhd"
	ghdl -e "${FLAGS[@]}" "$name"
	if ! ghdl -r "${FLAGS[@]}" "$name" $options --assert-level=error; then
		echo "!! $tb FAILED"
		failed=$((failed + 1))
	fi
done

if [ "$failed" -ne 0 ]; then
	echo "== $failed testbench(es) failed"
	exit 1
fi
echo "== All testbenches passed"
