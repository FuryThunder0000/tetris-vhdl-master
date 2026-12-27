"""Block diagram of Tetris_DE2_70 (state at Step 13, after Step 14).

Usage: python docs/img/block_diagram.py <out.png | out.pdf>
  .png: the hardware block diagram only.
  .pdf: two vector pages: 1 the hardware block diagram, 2 verification
        coverage, project status and the simulated screens
        (needs docs/img/screens/*.png, made by sim/screenshots.sh).
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Polygon, FancyArrowPatch
import matplotlib.patheffects as pe

OUT = sys.argv[1]

C_GAME = ("#dbe8f7", "#2f5d8a")    # fill, edge
C_VIDEO = ("#dff1df", "#2e7d32")
C_CLK = ("#fde9cf", "#b26a00")
C_EXT = ("#f2f2f2", "#555555")
C_SUB = ("#ffffff", "#7a8ea6")
LINE = "#333333"

fig = plt.figure(figsize=(23, 15.4), dpi=150)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 230)
ax.set_ylim(-16, 138)
ax.axis("off")


def box(x, y, w, h, text, colors, size=9, title=None, title_size=10.5, radius=1.2, lw=1.6, va="center"):
    fill, edge = colors
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                                fc=fill, ec=edge, lw=lw, zorder=2))
    if title:
        ax.text(x + w / 2, y + h - 1.0, title, ha="center", va="top", fontsize=title_size,
                fontweight="bold", color=edge, zorder=3)
    if text:
        ty = y + h / 2 if va == "center" else y + h - 4.2
        ax.text(x + w / 2, ty, text, ha="center", va="center" if va == "center" else "top",
                fontsize=size, zorder=3, linespacing=1.25)


def wire(points, label=None, lpos=None, lsize=8, color=LINE, lw=1.4, ha="center", bridge=False, head=True):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    effects = [pe.withStroke(linewidth=6, foreground="white"), pe.Normal()] if bridge else None
    ax.plot(xs[:-1] + [xs[-1]], ys, color=color, lw=lw, zorder=4 if bridge else 1,
            solid_capstyle="butt", path_effects=effects)
    if head:
        ax.add_patch(FancyArrowPatch(points[-2], points[-1], arrowstyle="-|>", mutation_scale=14,
                                     color=color, lw=lw, zorder=5 if bridge else 1, shrinkA=0, shrinkB=0))
    if label:
        ax.text(lpos[0], lpos[1], label, fontsize=lsize, ha=ha, va="center", color="#222222",
                zorder=6, linespacing=1.2,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))


# ---------------------------------------------------------------- FPGA outline
ax.add_patch(Rectangle((27, -9), 153, 143, fc="#fbfbfb", ec="#222222", lw=2.2, ls=(0, (6, 3)), zorder=0))
ax.text(29.5, 132.2, "FPGA  ·  Cyclone II EP2C70F896C6  ·  top level: Tetris_DE2_70",
        fontsize=13, fontweight="bold", va="top")
ax.text(29.5, 128.6, "one 50 MHz clock domain, clock enables only (no PLL, no framebuffer, no SRAM)",
        fontsize=9.5, va="top", color="#444444")

# ---------------------------------------------------------------- external inputs
box(2, 116, 20, 9, "CLOCK_50\n50 MHz · pin AD15", C_EXT, size=8.5)
box(2, 99, 20, 9, "SW17\nup = reset", C_EXT, size=8.5)
box(2, 63, 20, 15, "KEY[3:0]\nactive low\nKEY3 left · KEY1 right\nKEY2 down · KEY0 rotate", C_EXT, size=8)
box(2, 82, 20, 13, "Gamepad (74HC165)\n8 buttons, 1 = pressed\nGPIO_0 pins 31, 33, 35", C_EXT, size=8)
box(2, 7, 20, 9, "SW16 up = test pattern\nSW15 up = gamepad", C_EXT, size=8)
ax.text(12, 128, "Board inputs", ha="center", fontsize=10.5, fontweight="bold", color="#555555")

# ---------------------------------------------------------------- clock / reset / time base
box(32, 99, 30, 15, "2 flip-flops on not SW17\nRESET_N: async reset of\nevery register", C_CLK,
    title="reset_sync", size=8, va="top")
box(68, 99, 32, 15, "counter 0 .. 499 999\none-cycle TIME_10MS\nevery 10 ms", C_CLK,
    title="timegen", size=8, va="top")
box(106, 99, 36, 15, "toggle flip-flops\npixel_tick: 25 MHz enable of all\nvideo registers · vga_clk_r", C_CLK,
    title="pixel_clock", size=8, va="top")

wire([(22, 120.5), (125, 120.5)], head=False, lw=1.8)
for x in (47, 84, 124):
    wire([(x, 120.5), (x, 114)])
ax.text(70, 122.2, "clock (CLOCK_50) to every register", fontsize=8, ha="center", color="#222222")
wire([(22, 103.5), (32, 103.5)])

# legend
lx, ly = 32.5, 54
ax.text(lx, ly + 3.2, "Legend", fontsize=9.5, fontweight="bold")
for i, (c, name) in enumerate([(C_GAME, "game logic (Phase 2)"), (C_VIDEO, "video path (Phase 1)"),
                               (C_CLK, "clock, reset, inputs"), (C_EXT, "outside the FPGA")]):
    ax.add_patch(Rectangle((lx, ly - 3.6 * i - 1.2), 4, 2.4, fc=c[0], ec=c[1], lw=1.3))
    ax.text(lx + 5.5, ly - 3.6 * i, name, fontsize=8.5, va="center")

# ---------------------------------------------------------------- key synchroniser
box(30, 62, 19, 34, None, C_CLK, title="Input_Unit", title_size=10)
for y, h, t in [(83, 7.5, "Shift_Reader\n8 buttons every 1 ms"), (74.2, 7.5, "Auto_Repeat (x2)\n200 ms, then 50 ms"),
                (65.4, 7.5, "Synchroniser, 2 FF\nKEY and DATA")]:
    box(31.2, y, 16.6, h, t, C_SUB, size=7.2, radius=0.6, lw=1.0)
wire([(22, 91), (30, 91)])
wire([(30, 86), (22, 86)])
ax.text(24.4, 92.4, "DATA", fontsize=7, ha="center")
ax.text(24.4, 83.6, "CLK,\nLOAD_N", fontsize=7, ha="center", va="center")
wire([(22, 70.5), (30, 70.5)])
wire([(49, 76), (56, 76)])
ax.text(52.5, 77.2, "BUTTON_*", fontsize=6.6, ha="center")
ax.text(52.5, 74.0, "REPEAT_*", fontsize=6.6, ha="center")
# SW15 selects the source
wire([(31, 17), (31, 19), (28.3, 19), (28.3, 59.5), (33, 59.5), (33, 62)])
ax.text(29.1, 38, "GAMEPAD_ON (KEYs or gamepad)", fontsize=7, rotation=90, ha="left", va="center")

# ---------------------------------------------------------------- controller
box(56, 44, 42, 50, None, C_GAME, title="Tetris_Controller", title_size=11.5)
subs = [
    (81.5, 6.5, "TimedFall: fall every 50 ticks\n(10 while down is held; stops in pause)"),
    (74, 6.5, "TimedMove: moves every 10 ticks (KEYs) or\nevery tick (gamepad), 2 cycles after the fall"),
    (62.5, 10, "Game FSM: PLAYING · DROP · PAUSED ·\nGAME_OVER · RESTART · spawn check\none rotation per press · hold piece"),
    (54.5, 6.5, "Row_check FSM: row 19 up to 0; counts the\nremoved rows → score (6 decimal digits)"),
    (46.5, 6.5, "Random_Shape: 16-bit LFSR → next piece\n(preview) → NEW_PIECE_TYPE"),
]
for y, h, t in subs:
    box(58.5, y, 37, h, t, C_SUB, size=7.6, radius=0.6, lw=1.0)
wire([(84, 99), (84, 94)])
ax.text(85.2, 96.5, "TIME_10MS", fontsize=7.5, ha="left", va="center")

# ---------------------------------------------------------------- datapath
box(126, 44, 50, 50, None, C_GAME, title="Tetris_Datapath", title_size=11.5)
subs = [
    (80, 7, "board: 10 × 20 cells (filled + shape)\nregisters · CLEAR > REMOVE_ROW > MERGE"),
    (71.5, 7, "falling_piece: spawn, move, rotate about block 0\n(not in the board until MERGE)"),
    (63, 7, "CAN_MOVE_LEFT / RIGHT / DOWN, CAN_ROTATE,\nPIECE_OVERLAPS · square never rotates"),
    (55.5, 6, "RowCheck: is row ROW_INDEX complete?"),
    (46.5, 7, "CellQuery: board cell, replaced by the\nfalling piece where it is (for the View)"),
]
for y, h, t in subs:
    box(128.5, y, 45, h, t, C_SUB, size=7.6, radius=0.6, lw=1.0)

wire([(98, 85), (126, 85)], "MOVE_DOWN / LEFT / RIGHT\nROTATE · MERGE · CLEAR\nNEW_PIECE + NEW_PIECE_TYPE\nREMOVE_ROW · ROW_INDEX",
     (112, 90.5), lsize=7.3)
wire([(126, 62), (98, 62)], "CAN_MOVE_*, CAN_ROTATE\nPIECE_OVERLAPS\nROW_IS_COMPLETE", (112, 67.2), lsize=7.3)

# ---------------------------------------------------------------- video path
box(36, 21, 28, 15, "640 × 480 @ 60 Hz\n800 × 525 counters\nx, y, ACTIVE, HS, VS", C_VIDEO,
    title="VGA_Timing", size=8, va="top")
box(72, 21, 30, 15, "pixel scan, no framebuffer\nboard · next and hold boxes ·\nscore · COLOR one pixel later", C_VIDEO,
    title="Tetris_View", size=8, va="top")
box(72, 5, 30, 11, "colour bars +\ncheckerboard", C_VIDEO, title="test pattern", title_size=9.5, size=8, va="top")
ax.add_patch(Polygon([(108, 4), (116, 7), (116, 34), (108, 37)], closed=True,
                     fc=C_VIDEO[0], ec=C_VIDEO[1], lw=1.6, zorder=2))
ax.text(112, 20.5, "M\nU\nX", fontsize=9, fontweight="bold", ha="center", va="center", color=C_VIDEO[1])
box(122, 17, 30, 17, "align HS / VS / ACTIVE\noutput registers\nRGB black outside\nthe visible area", C_VIDEO,
    title="video_align + video_out", title_size=9, size=7.8, va="top")
box(155, -3, 22, 11, "HS / VS\n+ 60 ns (DAC delay)", C_VIDEO, title="dac_sync_delay", title_size=9, size=7.8,
    va="top")

wire([(64, 30), (72, 30)])
ax.text(68, 32.6, "x, y,\nACTIVE", fontsize=7, ha="center", va="center")
wire([(58, 21), (58, 10.5), (72, 10.5)])
ax.text(65, 12.3, "x, y", fontsize=7, ha="center")
wire([(102, 28.5), (108, 28.5)])
wire([(102, 10.5), (108, 10.5)])
wire([(116, 25.5), (122, 25.5)])
ax.text(119, 27.6, "RGB", fontsize=7, ha="center")
# HS / VS / ACTIVE to the output stage, under the multiplexer
wire([(48, 21), (48, 1), (137, 1), (137, 17)], "HS, VS, ACTIVE", (90, 1), lsize=7.5)
# SW16
box(29, 6, 15, 11, "2 FF", C_CLK, title="Synchroniser", title_size=8, size=7.5, va="top")
wire([(22, 11.5), (29, 11.5)])
wire([(36.5, 6), (36.5, -5.5), (112, -5.5), (112, 4)], "test_pattern_on (selects the test pattern)",
     (74, -5.5), lsize=7.5, bridge=True)
# output stage to the sync delay
wire([(146, 17), (146, 2.5), (155, 2.5)])
ax.text(147, 9.5, "HS, VS", fontsize=7, ha="left")

# ---------------------------------------------------------------- View <-> Datapath, GAME_OVER
wire([(84, 36), (84, 40.5), (140, 40.5), (140, 44)], "QUERY_CELL (col, row)", (108, 40.5), lsize=7.5)
wire([(165, 44), (165, 38.3), (96, 38.3), (96, 36)], "CELL_CONTENT (filled, shape)", (134, 38.3), lsize=7.5)
wire([(76, 44), (76, 36)])
ax.text(74.8, 40.2, "GAME_OVER, PAUSED, SCORE,\nnext and held piece", fontsize=7, ha="right", va="center")

# ---------------------------------------------------------------- outside: DAC, connector
box(188, 16, 30, 18, "10-bit R, G, B\nlatches on VGA_CLK rise\n+1 clock pipeline\nBLANK = 0: blanking level", C_EXT,
    title="ADV7123 video DAC", title_size=9.5, size=7.8, va="top")
box(188, -9, 30, 14, "→ monitor\n640 × 480 @ 60 Hz", C_EXT, title="VGA connector", title_size=9.5, size=8,
    va="top")
ax.text(203, 37.5, "DE2-70 board", fontsize=10.5, fontweight="bold", color="#555555", ha="center")

wire([(152, 25.5), (188, 25.5)])
ax.text(170, 29.3, "VGA_R/G/B (10 bit each,\n4-bit colour repeated)\nVGA_BLANK_N", fontsize=7.3,
        ha="center", va="center")
ax.text(170, 20.5, "VGA_SYNC_N = 0", fontsize=7.3, ha="center", color="#444444")
wire([(203, 16), (203, 5)])
ax.text(204.5, 10.5, "analog\nR, G, B", fontsize=7.3, ha="left", va="center")
wire([(177, 2.5), (188, 2.5)])
ax.text(182.5, -1, "VGA_HS\nVGA_VS", fontsize=7.3, ha="center", va="center")
wire([(142, 106.5), (210, 106.5), (210, 34)])
ax.text(161, 108.6, "VGA_CLK (25 MHz, rises mid-pixel)", fontsize=8, ha="center")

# ---------------------------------------------------------------- footer
ax.text(2, -13.5,
        "Tetris on the Terasic DE2-70: branch step-13-gamepad. The Step 12 version has run on the board; the "
        "preview, score, gamepad, drop, hold and pause are checked in simulation only.   "
        "6,304 LEs (9 %) · Fmax 60.3 MHz for 50 MHz · 14 GHDL testbenches pass.",
        fontsize=9, color="#333333", va="center")



# ================================================================ page 2
def status_page():
    import os
    from PIL import Image

    f2 = plt.figure(figsize=(23, 15.4), dpi=150)
    a = f2.add_axes([0, 0, 1, 1])
    a.set_xlim(0, 230)
    a.set_ylim(0, 154)
    a.axis("off")

    def rbox(x, y, w, h, colors, lw=1.4):
        a.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
                                   fc=colors[0], ec=colors[1], lw=lw, zorder=1))

    a.text(2, 150, "Tetris on the DE2-70: verification and project status", fontsize=16, fontweight="bold", va="top")
    a.text(2, 145.5, "Branch step-13-gamepad. Everything below is checked in simulation (GHDL) and compiled with "
           "Quartus II 13.0 SP1; the test of the gamepad on the board is the next step.",
           fontsize=10, color="#444444", va="top")

    # ---------------- coverage matrix
    blocks = ["Input_Unit and\nits parts", "Random_Shape", "VGA_Timing", "Tetris_View", "Tetris_Datapath",
              "Tetris_Controller", "Top level +\nADV7123 model"]
    block_col = [C_CLK, C_GAME, C_VIDEO, C_VIDEO, C_GAME, C_GAME, C_EXT]
    rows = [
        ("tb_Synchroniser", "2-cycle latency on 2,000 random input edges", "S"),
        ("tb_Input_Unit", "74HC165 model: every button, 300 patterns, auto-repeat, KEY mode", "S"),
        ("tb_Random_Shape", "period 65,535, never zero, the 7 shapes about 1/7 each", "R"),
        ("tb_VGA_Timing", "640 x 480 @ 60 Hz syncs and visible area, 2 frames", "V"),
        ("tb_Tetris_View", "every pixel of 2 frames vs a reference (panel, pause, game over)", "VW"),
        ("tb_Tetris_Datapath_board", "CLEAR, MERGE, REMOVE_ROW, row check, cell query (2,873 checks)", "D"),
        ("tb_Tetris_Datapath_View", "each of the 7 pieces spawned, moved, merged and seen on screen", "VWD"),
        ("tb_Tetris_Datapath_moves", "400 random pieces: CAN_* flags and rotation vs the model", "D"),
        ("tb_Tetris_Controller", "fall / move timing, one rotation per press, preview, 700 spawns", "RC"),
        ("tb_Tetris_Controller_rows", "row-check FSM and score, 11 cases (up to 4 rows, every row)", "RC"),
        ("tb_Tetris_Game", "lock, moves to both walls, faster fall, game over, restart", "RDC"),
        ("tb_Tetris_Gamepad", "repeat, hard drop, pause, hold, restart", "SRDC"),
        ("tb_Tetris_Random_Play", "100 full games with the KEYs, 100 with the gamepad, vs the model", "SRDC"),
        ("tb_Tetris_DE2_70", "VGA porches, DAC setup / hold, SW16, Start on the pad shows PAUSE", "SRVWDCT"),
        ("tb_Tetris_Screenshots", "6 frames of played games (not in the regression)", "RVWDC"),
    ]
    key = {"S": 0, "R": 1, "V": 2, "W": 3, "D": 4, "C": 5, "T": 6}

    x_name, x_desc, x_mat, col_w, row_h = 2, 33, 92, 7.2, 5.0
    top = 126
    a.text(x_name, top + 10.5, "Testbench coverage", fontsize=12.5, fontweight="bold")
    a.text(x_name, top + 2.2, "testbench", fontsize=9, fontweight="bold", color="#555555")
    a.text(x_desc, top + 2.2, "what it checks", fontsize=9, fontweight="bold", color="#555555")
    for j, (name, colors) in enumerate(zip(blocks, block_col)):
        cx = x_mat + j * col_w + col_w / 2
        a.text(cx, top + 1.0, name, fontsize=8, rotation=50, ha="left", va="bottom",
               color=colors[1], fontweight="bold", rotation_mode="anchor")
    for i, (tb, desc, cov) in enumerate(rows):
        y = top - (i + 1) * row_h
        if i % 2 == 0:
            a.add_patch(Rectangle((x_name - 1, y), x_mat + 7 * col_w - x_name + 1, row_h,
                                  fc="#f4f6f9", ec="none", zorder=0))
        a.text(x_name, y + row_h / 2, tb, fontsize=8.6, va="center", family="monospace")
        a.text(x_desc, y + row_h / 2, desc, fontsize=8.4, va="center")
        for c in cov:
            j = key[c]
            a.add_patch(matplotlib.patches.Circle((x_mat + j * col_w + col_w / 2, y + row_h / 2), 1.5,
                                                  fc=block_col[j][1], ec="none", zorder=2))
    bottom = top - len(rows) * row_h
    for j in range(8):
        xx = x_mat + j * col_w
        a.plot([xx, xx], [bottom, top], color="#cccccc", lw=0.8, zorder=0)
    a.plot([x_name - 1, x_mat + 7 * col_w], [top, top], color="#888888", lw=1)
    a.plot([x_name - 1, x_mat + 7 * col_w], [bottom, bottom], color="#888888", lw=1)
    a.text(x_name, bottom - 3.2,
           "A dot means the real RTL of that block runs in the testbench. tb_tetris_model (board and piece "
           "model written independently of the RTL)\nis the reference for Datapath_View, Datapath_moves, "
           "Gamepad, Random_Play and Screenshots. All 14 self-checking testbenches pass with sim/run_all.sh "
           "(15 runs, 76 s).",
           fontsize=8.3, va="top", color="#333333", linespacing=1.35)

    # ---------------- status panel (boxes sized from their contents)
    px, pw = 152, 76
    a.text(px, 136.5, "Project status", fontsize=12.5, fontweight="bold")
    LINE_H = 1.65

    def panel(y_top, title, colors, items, col2, mark, gap):
        yy = y_top - 7.0
        for head, body in items:
            a.text(px + 2, yy, mark + head, fontsize=9, fontweight="bold", va="top")
            a.text(px + col2, yy, body, fontsize=8.4, va="top", linespacing=1.3)
            yy -= LINE_H * (body.count("\n") + 1) + gap
        y_bot = yy + gap - 2.5
        rbox(px, y_bot, pw, y_top - y_bot, colors)
        a.text(px + 2, y_top - 2, title, fontsize=10, fontweight="bold", color=colors[1], va="top")
        return y_bot

    done = [
        ("Phase 1, video base", "tasks 4 VGA cleanup, 5 grid drawing, 6 board registers"),
        ("Phase 2, game core", "tasks 7 to 16: pieces, fall timer, temporary inputs,\ncontroller, "
                               "collisions, row removal, rotation, LFSR,\ngame over and restart"),
        ("ADV7123 interface", "checked against the datasheet; HSYNC / VSYNC\ndelayed 60 ns to match the DAC pipeline"),
        ("Step 12 freeze", "code review, test pattern on SW16, random-play\ntest (spawn-check bug fixed), "
                           "INTERFACE.md,\ntiming review, board test checklist"),
        ("Phase 3, gamepad logic", "17 shift-register reader, 18 synchroniser,\n19 auto-repeat; hard drop, hold and pause added"),
        ("Extras", "score and next piece on the VGA screen"),
        ("On the board", "Step 12 version: game playable; two bugs found\nand fixed (rotation repeat, overlapping spawn)"),
        ("Also done", "29 testbenches, 30 image output,\n31 timing and resources (no SignalTap yet)"),
    ]
    todo = [
        ("Task 33", "board test of the current version, gamepad included\n(docs/BOARD_TEST.md)"),
        ("Phase 3", "20 to 23: gamepad hardware and measurements"),
        ("Phase 5", "speed levels (the LCD messages were dropped)"),
        ("Phase 6", "34 report, 35 demonstration"),
    ]
    y = panel(131, "Done (simulation + Quartus)", ("#eef6ee", "#2e7d32"), done, 25, "\u2713 ", 2.4)
    y = panel(y - 3, "Not done yet", ("#fdf3e6", "#b26a00"), todo, 17, "\u2022 ", 2.4)
    nums = [("Logic", "6,304 LEs (9 %), 1,597 registers;\nno RAM block, no PLL, no multiplier"),
            ("Timing", "Fmax 60.3 MHz on CLOCK_50 (50 MHz needed);\nsetup slack 3.42 ns, hold 0.39 ns"),
            ("VGA pins", "leave within 0.06 ns of each other:\nabout 20 ns setup and hold at the DAC"),
            ("Known limit", "with SW15 up and no gamepad connected, DATA\nfloats: the game may move by itself")]
    panel(y - 3, "Key numbers (Quartus, EP2C70F896C6)", ("#eef2f8", "#2f5d8a"), nums, 17, "", 2.4)

    # ---------------- simulated screens
    a.text(2, 39.5, "The game as rendered by the design in simulation (left part of the 640 x 480 frame)",
           fontsize=12.5, fontweight="bold")
    here = os.path.dirname(os.path.abspath(__file__))
    shots = [("1_start", "start"), ("2_playing", "playing"), ("3_before_clear", "before a 2-row clear"),
             ("4_after_clear", "after it: + 300 points"), ("5_game_over", "game over"),
             ("6_pause", "held piece, pause")]
    h, w = 29.0, 29.0 * 648 / 809
    for i, (fname, cap) in enumerate(shots):
        path = os.path.join(here, "screens", fname + ".png")
        x0 = 2 + i * 24.8
        if os.path.exists(path):
            # 2x frame: board outline (16, 16) to (416, 816), panel up to x = 640
            img = Image.open(path).convert("RGB").crop((12, 12, 660, 821))
            a.imshow(img, extent=(x0, x0 + w, 5, 5 + h), interpolation="none", zorder=2)
        a.text(x0 + w / 2, 2.2, cap, fontsize=8.6, ha="center", va="center")
    return f2


if OUT.lower().endswith(".pdf"):
    from matplotlib.backends.backend_pdf import PdfPages
    with PdfPages(OUT, metadata={"Title": "Tetris_DE2_70 block diagram and status (Step 13)"}) as pdf:
        pdf.savefig(fig, facecolor="white")
        pdf.savefig(status_page(), facecolor="white")
else:
    fig.savefig(OUT, dpi=150, facecolor="white")
print("written", OUT)
