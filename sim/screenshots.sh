#!/usr/bin/env bash
# Render five screenshots of the game with the real design (GHDL) and
# convert them to PNG: sim/out/screen_*.png (640 x 480).
# Run from anywhere: bash sim/screenshots.sh
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
WORK=sim/work_screens
FLAGS=(--std=08 --workdir="$WORK")
SOURCES=(vga_package.vhd tetris_package.vhd Random_Shape.vhd VGA_Timing.vhd
         Tetris_Datapath.vhd Tetris_Controller.vhd Tetris_View.vhd
         sim/tb_tetris_model.vhd sim/tb_Tetris_Screenshots.vhd)

rm -rf "$WORK"
mkdir -p "$WORK" sim/out
for f in "${SOURCES[@]}"; do
	ghdl -a "${FLAGS[@]}" "$f"
done
ghdl -e "${FLAGS[@]}" tb_Tetris_Screenshots
ghdl -r "${FLAGS[@]}" tb_Tetris_Screenshots --assert-level=error "$@" 2>&1 | grep -v "metavalue\|^\.\./"
python sim/ppm2png.py sim/out/screen_*.ppm
