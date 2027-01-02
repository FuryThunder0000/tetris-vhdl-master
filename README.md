# Tetris-VHDL for the DE2-70

A Tetris game written entirely in hardware (VHDL, no processor, no software) for the
Terasic **DE2-70** board (Altera Cyclone II **EP2C70F896C6**). The game drives a VGA
monitor at 640 x 480 @ 60 Hz and is played with the board's push buttons or a custom
8-button gamepad.

This is a modified version of **[tetris-vhdl](https://github.com/primiano/tetris-vhdl)**
by **Primiano Tucci**, written for the Terasic DE1 board. See [Credits and license](#credits-and-license).

![Game screen rendered in simulation](docs/img/screens/2_playing.png)

![The gamepad on the DE2-70](docs/img/board/manette_ensemble.jpg)

## Status

- **Phases 1 and 2 are complete.** The game is playable with the KEY buttons: pieces
  fall, move, rotate with collision checks, lock, clear rows, spawn at random, end the
  game when blocked, and restart.
- **Screen extras (Step 14):** the next piece and the score are drawn on the screen,
  to the right of the board.
- **Gamepad (Step 13):** the design reads an 8-button gamepad through a 74HC165 shift
  register, and adds hard drop, hold and pause. Tested on the real board: the seven used
  buttons do their action, and the signals were measured with a logic analyser and an
  oscilloscope ([docs/MIGRATION.md](docs/MIGRATION.md), Step 13c).
- **Compile:** compiles cleanly with Quartus II 13.0 SP1 for the EP2C70F896C6.
  - Resources: 6,282 LEs (9 %), no memory blocks.
  - Fmax: 68.19 MHz (50 MHz needed); worst setup slack 5.336 ns.
- **Simulation:** all 14 self-checking testbenches pass in GHDL.
- **Not done yet:**
  - Speed levels: the pieces always fall at the same speed.
  - The full board checklist, [docs/BOARD_TEST.md](docs/BOARD_TEST.md), is only partly
    filled in.

## Controls

SW15 selects the inputs: down = KEY buttons, up = gamepad.

| Input | Action |
|---|---|
| KEY3 | Move left |
| KEY1 | Move right |
| KEY2 (held) | Fall faster |
| KEY0 | Rotate clockwise (once per press) |
| Any KEY after game over | Start a new game |
| SW15 up | Play with the gamepad (down = KEY buttons) |
| SW17 up | Reset (down = run) |
| SW16 up | Colour-bar test pattern (down = game) |

| Gamepad button | Action |
|---|---|
| Left, Right | One column per press; held, repeats every 50 ms after 200 ms |
| Down (held) | Fall faster |
| Drop | Fall to the bottom and lock at once |
| Rotate | Rotate clockwise (once per press) |
| Hold | Swap the falling piece with the held one (once per piece) |
| Start | Pause / resume |
| Spare | Not used |
| Any of the first seven after game over | Start a new game |

## Building

Open `Tetris_DE2_70.qpf` in Quartus II 13.0 SP1, the last version that supports
Cyclone II. Or compile from the command line:

```powershell
quartus_sh --flow compile Tetris_DE2_70
```

To program the board over JTAG (RUN/PROG switch on RUN):

```powershell
quartus_pgm -c USB-Blaster -m JTAG -o "p;output_files/Tetris_DE2_70.sof"
```

## Simulation

The testbenches are in `sim/` and use GHDL (VHDL-2008 mode for the testbenches; the
design itself is VHDL-93).

```powershell
bash sim/run_all.sh
```

- **`sim/run_all.sh`** analyses the design and runs every self-checking testbench, which
  takes about a minute.
- **`sim/screenshots.sh`** plays a scripted game and saves six 640 x 480 frames of the
  real View's output as PNG files. It isn't part of the regression run.

## Repository layout

| Path | Contents |
|---|---|
| `Tetris_DE2_70.vhd` | Top level: clock enables, reset, input selection, video output to the ADV7123 DAC |
| `Input_Unit.vhd` | Player inputs: KEY buttons or gamepad (SW15) |
| `Shift_Reader.vhd` | Reads the 8 gamepad buttons from the 74HC165, once per ms |
| `Auto_Repeat.vhd` | Press, delay, repeat timing for the gamepad's left and right |
| `Tetris_Controller.vhd` | Game FSM: fall and move timers, row check, game over and restart, next piece, score, hard drop, hold, pause |
| `Tetris_Datapath.vhd` | Board registers, falling piece, collision and rotation checks, `QUERY_CELL` |
| `Tetris_View.vhd` | Pixel-scan renderer: (x, y) to cell to colour; next-piece and hold boxes, text |
| `VGA_Timing.vhd` | 640 x 480 @ 60 Hz sync and pixel counters |
| `Random_Shape.vhd` | 16-bit LFSR piece generator |
| `Synchroniser.vhd` | 2-flip-flop input synchroniser |
| `tetris_package.vhd`, `vga_package.vhd` | Types, piece shapes, colours, score type, 5 x 7 font |
| `Tetris_DE2_70.qpf/.qsf/.sdc` | Quartus project, pin assignments, timing constraints |
| `sim/` | Testbenches, reference model, scripts |
| `docs/` | Interface reference, migration notes, board test procedure, diagrams |
| `legacy/` | Files of the original design that were retired (not compiled) |

## Changes from the original project

The original design targets the **DE1** (Cyclone II EP2C20F484C7, Quartus II 10.1). It
has a Model-View-Controller structure: `Tetris_Controller`, `Tetris_Datapath` and
`Tetris_View`. Video goes through a double-buffered **SRAM framebuffer**: the View sends
drawing commands to `VGA_FrameBuffer` and `VGA_RAMDAC` at 100 MHz.

The original MVC structure, entity names and signal names are kept. What changed:

### Board and project

- **Device:** re-targeted from the DE1 to the DE2-70 (EP2C70F896C6).
- **Project files:** the top level and project are renamed from `Tetris_DE1` to
  `Tetris_DE2_70` (`.qpf`, `.qsf`, `.sdc`).
- **Pins:** all pin assignments are rewritten from the DE2-70 user manual, and the SRAM
  pins are removed.
- **Clocking:** the design runs on `CLOCK_50` only, with clock enables. The PLL and the
  100 MHz video clock are removed.
- **Reset:** the reset is synchronised to the clock it resets (SW17).
- **Synchronisers:** the KEY inputs go through 2-flip-flop synchronisers.
- **Portability:** a few constructs that only Quartus accepted were fixed, so the design
  also analyses in GHDL.

### Video

- **No framebuffer:** the SRAM framebuffer (`VGA_FrameBuffer`, `VGA_RAMDAC`) is removed,
  together with the `FB_*` command interface and the `REDRAW` signal.
- **Pixel-scan View:** `Tetris_View` is rewritten as a renderer. For each pixel it asks
  the Datapath for the cell under the beam and outputs its colour. It uses counters
  instead of a divider and keeps the original geometry (20 px cell pitch, red border).
- **`VGA_Timing`:** rewritten for standard 640 x 480 @ 60 Hz timing (800 x 525, 25 MHz
  pixel enable). The original area was 512 x 480 with a non-standard 527-line frame.
- **DAC:** the colour is expanded from 4 to 10 bits per channel for the ADV7123.
  - `VGA_CLK`, `VGA_BLANK_N` and `VGA_SYNC_N` are driven as its datasheet requires.
  - HSYNC and VSYNC are delayed to match the DAC pipeline.
- **Test pattern:** a colour-bar test pattern can be selected with SW16.

### Game logic

- **Rotation:**
  - `CAN_ROTATE` is now a real check: walls, floor, top and filled cells. The original
    hard-wired it to `'1'`.
  - Moves and rotations are range-safe at the walls.
  - Rotation happens once per press of KEY0. Holding the key used to rotate the piece
    every 100 ms, which made it hard to control.
  - The square no longer rotates: rotating it around its corner pivot used to shift it
    by one cell.
- **Random pieces:** a 16-bit maximal-length LFSR replaces the counter. The old counter
  only produced 6 of the 7 shapes: the right-hand "dog" piece never appeared.
- **Spawn position:** the first piece after reset now spawns at the normal place, not in
  the top-left corner.
- **Game over and restart:** the Controller has a game state machine.
  - A blocked spawn ends the game, and the border turns white. A spawn is blocked when
    the new piece cannot fall or lands on existing blocks.
  - Any KEY clears the board and starts a new game. The original never cleared the board.
- **Timers:**
  - Sideways moves repeat every 100 ms instead of 200 ms.
  - Fixed a timer collision that blocked moves while the down button was held.
  - The fall speed is a signal, ready for levels.
- **Spawn check:** fixed a bug where a held button could move a new piece before the
  game checked whether its spawn was blocked.
- **Row clearing:** the scan algorithm is kept and is now verified with testbenches.

### Screen extras (new)

- **Next piece:** a box to the right of the board shows the piece that comes next.
  The Controller draws each random piece one spawn in advance.
- **Score:** six digits under the box. One lock earns 100, 300, 500 or 800 points for
  1, 2, 3 or 4 cleared rows. The score goes back to 0 when a new game starts.
- Both are drawn by the View as the beam scans, like the board: no framebuffer, no
  extra pins. The text uses a small 5 x 7 font stored in `tetris_package`.

### Gamepad (new)

- **Reading:** the 8 buttons come in over three wires (LOAD, CLK, DATA) from a 74HC165,
  scanned every millisecond with clock enables only: no extra clock domain.
- **Moves:** a press acts within about 10 ms, and left and right auto-repeat. The KEY
  buttons behave exactly as before.
- **New functions:** hard drop, hold (with a box on the screen) and pause. They are on
  the gamepad only, since the board has just four KEY buttons.

### Verification and documentation (new)

- **Testbenches:** 14 self-checking GHDL testbenches cover every module and the whole
  top level.
  - The top-level test uses a model of the ADV7123 DAC.
  - One testbench plays 100 complete games against a reference model, once with the
    KEY buttons and once in gamepad mode.
  - The gamepad tests use a model of the 74HC165.
- **Documentation in `docs/`:**
  - [INTERFACE.md](docs/INTERFACE.md): ports, clocks and signal flow;
  - [MIGRATION.md](docs/MIGRATION.md): step-by-step record, decisions, results;
  - [BOARD_TEST.md](docs/BOARD_TEST.md): board test procedure;
  - a block diagram (PNG and PDF), screenshots rendered in simulation, and photos of the
    real board and screen (`docs/img/board/`);
  - PDFs in French: a comparison of the original and final versions
    ([Tetris_DE2_70_comparaison.pdf](docs/Tetris_DE2_70_comparaison.pdf)), the code block by
    block, the state machines, the simulation, the system diagrams. `docs/pdf_src/build_all.sh` rebuilds every PDF;
  - the class report (PDF) and slides (PowerPoint), in French, in
    [class_project_docs/](docs/class_project_docs/).

### Retired files

The original files that are no longer used are kept, unmodified, in [legacy/](legacy/):

- `VGA_FrameBuffer`, `VGA_RAMDAC`, the old View, the PLL and the DE1 project files;
- the interface reference of the original design.

The original sources are also on the `main` branch, exactly as received.

## Credits and license

**Original author:** Primiano Tucci, who wrote
[tetris-vhdl](https://github.com/primiano/tetris-vhdl) while teaching a laboratory
course in digital systems at the University of Bologna
([project page](https://www.primianotucci.com/os/tetris-vhdl)). The game architecture,
the piece definitions and most of the Controller and Datapath logic come from that
project.

**This version:** the DE2-70 port, the video rewrite, the game fixes and the
testbenches listed above.

**License:** the original project is released under the
[GNU General Public License](https://www.gnu.org/licenses/gpl.html) without naming a
version. This modified version is a derivative work, distributed under the
**GNU General Public License version 3**. The full text is in [LICENSE](LICENSE).
