# DE2-70 migration notes

Working notes for moving Tetris-VHDL from the DE1 (framebuffer video) to the DE2-70
(pixel-scan video). `docs/INTERFACE.md` describes the code; this file records the
process, tools, and the places where the code differs from the plan.

## Branches

`main` holds the original sources, imported as received (commit `fe33d16`). Each step
gets its own branch, cut from the tip of the previous step, and is never merged into
`main` without review.

| Step | Branch |
|---|---|
| 0 | `step-00-setup` |
| 1 | `step-01-vga-cleanup` |
| 2 | `step-02-grid` |
| 3 | `step-03-board` |
| 4 | `step-04-pieces` |
| 5 | `step-05-controller-timing` |
| 6 | `step-06-movement` |
| 7 | `step-07-collisions` |
| 8 | `step-08-row-clear` |
| 9 | `step-09-rotation` |
| 10 | `step-10-lfsr` |
| 11 | `step-11-game-over` |
| 11b | `step-11b-dac-timing` (ADV7123 alignment) |
| 12 | `step-12-freeze` |
| 13 | `step-13-input-unit` |
| 14 | `step-14-extras` (only if requested) |
| 15 | `step-15-verification` |

## Tools on the development machine

| Tool | Version | Notes |
|---|---|---|
| Quartus II | 13.0 SP1 Web Edition (`C:\altera\13.0sp1`) | Not on `PATH`. Last release with Cyclone II support; `EP2C70F896C6` is available. The project was created with 10.1. |
| GHDL | 6.0.0 | On `PATH`. `altera_mf` can be analysed from `quartus/eda/sim_lib` with `-fsynopsys`. |
| ModelSim-Altera Starter | from Quartus 13.0 SP1 | Available, not used so far. |

## Baseline results (`main`, untouched, EP2C20F484C7, Quartus 13.0 SP1)

- Full compile succeeds: 0 errors, 425 warnings.
- 4,974 LEs (27 %), 1,472 registers, 59 pins, 1 PLL, no memory bits.
- Worst setup slack: 2.792 ns on the 100 MHz video clock, 6.223 ns on the 50 MHz game
  clock. Hold slack: 0.445 ns.
- Design Assistant: 36 unsynchronised clock-domain crossings (View at 50 MHz to Framebuffer
  at 100 MHz, and the reset).
- GHDL: does not analyse as-is (see D13). With those three lines patched (in a scratch
  copy only), the whole design elaborates with `--std=08`.

## Discrepancies between the brief and the code

| # | Brief says | Code does | Effect on the plan |
|---|---|---|---|
| D1 | `rand_shape` is a 3-bit counter | `integer range 0 to 6` counter that wraps at `'high-1`, so it only takes values 0..5. **`PIECE_DOG_R` never spawns.** It advances on every `TIME_10MS` and on every 50 MHz cycle while left, right or rotate is held. | Step 10 replaces it anyway. |
| D2 | Step 5: make `fall_speed` a signal | It is already a signal (`10` when `BUTTON_DOWN`, else `50`) | Step 5 only needs the 10-tick `MOVEMENT_SPEED` and the `REDRAW` removal. |
| D3 | Step 8: change the row check to re-check the same row after a removal | The FSM already does this: after `REMOVE_ROW` it goes through `WAIT_ROW_REMOVAL` back to `CHECKING_ROW` without decrementing, scans 19 down to 0, then returns to `IDLE` | Step 8 becomes a testbench plus small fixes (`row_check_counter` has no reset value). |
| D4 | Step 9: replace rotation with `x_new = x_p - (y - y_p)`, `y_new = y_p + (x - x_p)` | Same formula already in `NextFallingPiece` (clockwise on screen, y down). No range protection: a rotation near a wall produces an out-of-range integer. `CAN_ROTATE <= '1'` confirmed. | Step 9 adds the real `CAN_ROTATE` check; the formula stays. |
| D5 | Step 4: falling piece not written into the board | Confirmed: `CellQuery` overlays it, `MERGE` writes it | Holds. But the reset piece is `PIECE_SQUARE` **without** the spawn offset, so after reset the first piece is always a square in the top-left corner. |
| D6 | 50 MHz game clock | 50 MHz comes from `PLL.c1`, not from `CLOCK_50`; the reset synchroniser runs on `CLOCK_50`, so `RESET_N` is asynchronous to the logic it resets | Step 1 moves everything onto `CLOCK_50` and synchronises reset on that clock. |
| D7 | Old active area 512x480 | `VGA_Timing` uses 800 x 527 total (vertical front porch 11 and back porch 34; standard is 10 and 33, total 525), about 59.3 Hz. Its registered state machine is off by one: 513 active pixels per line (x reaches 512) and 481 active lines (y reaches 480). | Step 1 rewrites `VGA_Timing` with standard counters. |
| D8 | `blank` is an "active display flag" | Old `BLANK = '1'` means blanking (outside the active area) | Resolved in Step 1: the new `VGA_Timing` outputs `ACTIVE` (`'1'` inside the visible area) and `VGA_BLANK_N <= active`, as in your reference design. |
| D9 | `CLEAR` exists | Controller ties `CLEAR <= '0'`; nothing ever clears the board | Step 11 drives it. |
| D10 | `NEW_PIECE_TYPE` | It is a full `piece_type` record (shape plus 4 block positions, 43 bits), not just a shape | Kept as is. |
| D11 | Buttons | `KEY` goes straight into the Controller with no synchroniser | Step 6 adds 2-flop synchronisers (the Step 13 `Synchroniser`). |
| D12 | `.qsf` file list | Case mismatches with the real file names: `VGA_package.vhd` vs `vga_package.vhd`, `VGA_Framebuffer.vhd` vs `VGA_FrameBuffer.vhd` (works on Windows only). References to missing files: `Tetris_DE1.dpf`, `../../Temp/testfpga2/signal_tap.stp`. `ram.qip` is empty and unreferenced. | Fixed in the Step 1 `.qsf` rewrite. |
| D13 | Portable VHDL | `'high` on scalar objects (`fall_speed'high`, `rnd_count_r'high`, `counter'high`) is accepted by Quartus but rejected by GHDL in every standard. Expressions in port maps (`not(KEY(3))`) need VHDL-2008. `Tetris_Datapath` also wrapped a 2-D `others` aggregate in an extra pair of parentheses, which GHDL rejects without `-frelaxed`. | All fixed in Step 1 without behaviour changes (subtypes in the Controller, constant in the top level, intermediate button signals, aggregate parentheses removed). The design is VHDL-93; testbenches use `--std=08`. |
| D14 | Square rotation | `PIECE_SQUARE` uses a corner as the pivot, so rotation moves the square by one cell | Open question 5. |
| D15 | Geometry "20 px cells with 1 px gap" | 19 x 19 px blocks on a 20 px pitch; gap lines at x = 8 + 20k and y = 8 + 20k; the red border lies on the outer gap lines (8..208, 8..408) | Step 2 reproduces this exactly. |

## Decisions

| # | Question | Decision |
|---|---|---|
| 1 | Resolution | 640x480 @ 60 Hz, standard timing (800 x 525, 25 MHz) |
| 2 | Project name | Renamed to `Tetris_DE2_70` (entity, top file, `.qpf`, `.qsf`, `.sdc`) |
| 3 | Pixel clock | Toggle flip-flop on `CLOCK_50` gives the 25 MHz `pixel_tick` enable; `VGA_CLK` is a second toggle register on an output pin |
| 4 | Temporary inputs | KEY3 = left, KEY2 = down (soft drop), KEY1 = right, KEY0 = rotate, all active low. SW0 = start/pause, SW1 = hard drop, SW2 = hold, SW3 = spare, SW17 = global reset. Left/right/down auto-repeat; rotate on the press edge only; any switch change is one action (synchroniser + debounce + edge detector). An 8-bit `buttons` vector (0 left, 1 right, 2 down, 3 up/hard drop, 4 rotate, 5 hold, 6 start/pause, 7 spare) is built by one module, so the gamepad later replaces only that module. |
| 5 | Blanking signal | `ACTIVE = '1'` inside the visible area; `VGA_BLANK_N <= active` |
| - | SW17 polarity | Chosen in Step 1: SW17 **up** (logic 1) holds the design in reset; down = run |
| 6 | Phase 2 inputs | Task-list version (task 15): KEY buttons, no edge detection, moves only on `move_time` (10 ticks), KEY2 held = faster fall; plus a 2-flop synchroniser per button. Mapping KEY3 left, KEY2 down/accelerate, KEY1 right, KEY0 rotate. The richer scheme (auto-repeat, rotate on press, switch actions, 8-bit `buttons` vector) moves to Phase 3 with the gamepad; hard drop, hold and pause are not planned unless requested. |
| 5b | Square rotation | The square does not rotate (`CAN_ROTATE = 0`, `ROTATE` ignored) |
| 7 | Game over | Any KEY restarts (`CLEAR` then `NEW_PIECE`); the View shows game over with a white border |
| 8 | Test pattern | On SW16 (up = colour bars, down = game) instead of a generic, so one bitstream gives both |

## Step 1 results (`step-01-vga-cleanup`)

- Pins: Terasic DE2-70 user manual v1.01, Tables 5.1, 5.2, 5.5, 5.11. The text of
  Table 5.5 came out of the PDF with misaligned rows; `CLOCK_50 = PIN_AD15` follows the
  row order and the description column, and the fitter confirms AD15 is a dedicated clock
  input (it drives global clock GCLK14).
- `SW[7]` is on the nCEO dual-purpose pin (AD25), so the `.qsf` releases nCEO as regular
  I/O after configuration.
- ADV7123: `VGA_BLANK_N <= active` (from your reference design), `VGA_SYNC_N <= '0'`
  (no sync on green), RGB forced to 0 outside the visible area, `VGA_CLK` rising halfway
  through each pixel. **Not checked against the ADV7123 datasheet**: analog.com refused
  the download from this machine.
- Compile (Quartus 13.0 SP1, EP2C70F896C6): 0 errors, 34 warnings; 89 LEs, 61 registers,
  58 pins, no PLL. Worst setup slack 13.482 ns, hold 0.391 ns (slow model). The Controller
  and Datapath are synthesised away for now because the View stub does not read
  `CELL_CONTENT` and nothing else uses their outputs.
- `sim/tb_VGA_Timing` passes: HSYNC 32 us / 96 px low / falls at x = 656, VSYNC 16.8 ms /
  2 lines low / falls at y = 490, 640 x 480 active, x 0..639, y 0..479.

## Task list (`Tetris_Taches_et_Etapes.pdf`)

Current scope: Phase 1 (tasks 4, 5, 6) and Phase 2 (tasks 7 to 16), plus the testbenches
of task 29 as each module is written. Setup tasks 1 to 3 are not tracked further.
Steps 1 to 11 of the brief are the same as the PDF's steps 1 to 11.

The pin list was re-checked against the user manual the team uses
(`DE2_70_User_manual_v105.pdf`, cover "Version 1.03", history up to V1.04): all 58
location assignments in the `.qsf` match, and its clock table (Table 5.5) is aligned,
confirming `CLOCK_50 = PIN_AD15`.

## Step 2 results (`step-02-grid`, task 5)

- `Tetris_View` is now the pixel-scan renderer. Per axis, a cell counter and a 0..19
  sub-pixel counter advance with the beam (no divider). They are loaded on each pixel
  tick with the values of the next pixel, so they always match `PIXEL_X` / `PIXEL_Y`.
- Latency choice: **one pixel**. `QUERY_CELL` comes straight from the counter registers,
  the Datapath answers combinationally within the same pixel (2 clock cycles), and
  `COLOR` is registered on the next pixel tick. The top level delays HSYNC, VSYNC and
  ACTIVE by one pixel (`video_align`) so colour, syncs and blanking stay aligned; the
  test pattern goes through the same stage.
- `REDRAW` is no longer an input of the View. The Controller still drives it (unused)
  until Step 5 removes it.
- `TEST_PATTERN` now defaults to `false`: the board shows the View.
- `sim/tb_Tetris_View` renders one frame from a fixed test board and compares all
  307,200 visible pixels with a reference model of the old geometry (division-based,
  independent of the counters); it also checks the outline pixel count (1,200) and the
  block pixel count (19 x 19 per filled cell). Image: `docs/img/step02_view_frame.png`.
- Compile: 0 errors; 4,634 LEs (7 %), 1,389 registers. The Controller and Datapath are
  now used, so they are no longer optimised away. Worst setup slack 6.344 ns, on the
  game logic (Datapath `falling_piece`/`board` -> `CAN_MOVE_DOWN` -> Controller
  `NEW_PIECE_TYPE`). The View path (`v_cell` -> CellQuery mux -> `COLOR`) has 7.127 ns
  of slack even when timed as a single 20 ns cycle; it really has two cycles because it
  only updates on the pixel enable.
- Critical warning 18010 "will power up to High" for `h_cell` / `v_cell`: their reset
  value ("outside the board", 11 and 21) has bits at 1, which Cyclone II registers
  implement by inverting the register. The registers still power up and reset to the
  right value; the old project showed the same warning.

## Step 3 results (`step-03-board`, task 6)

- The board register logic already matched the brief; no functional change:
  - `board` is a 10 x 20 array of `filled` + `shape` registers;
  - priority `CLEAR` > `REMOVE_ROW` > `MERGE`; `REMOVE_ROW` copies rows
    1..`ROW_INDEX` from the row above and empties row 0; rows below `ROW_INDEX` keep
    their contents;
  - `RowCheck` looks at the board only (the falling piece never counts);
  - `CellQuery` returns the board cell overridden by the falling piece.
- Tidy-ups with no effect on the netlist: `AffectedByMerge` no longer lists `board` in
  its sensitivity list; dead default assignments removed from `CellQuery`.
- `CellQuery` speed: one 200:1 mux on 8 bits plus four comparators. The View path has
  7.127 ns of slack at a single 20 ns cycle (it really has two), so no restructuring is
  needed; Step 12 re-checks it.
- `sim/tb_Tetris_Datapath_board` drives the Datapath like the Controller and keeps its
  own model of the board and falling piece. After every command it queries all 200
  cells and all 20 rows (2,200 checks): reset, five squares filling rows 18-19 (checked
  before and after `MERGE`, `MERGE` together with `NEW_PIECE`), a stack on top,
  `REMOVE_ROW(19)` twice, `REMOVE_ROW(17)` with rows 18-19 left untouched, `CLEAR`.
  It also checks `CAN_MOVE_DOWN` while dropping. Three injected bugs (off-by-one in
  `REMOVE_ROW`, wrong overlay shape, wrong merged shape) are all caught.
- Finding: the combinational `NextFallingPiece` computes `col + 1`, `col - 1` or
  rotated positions with no range guard. It is safe with the Controller's one-cycle
  pulses but fails a simulation bound check if a move command is held while the piece
  is at a wall. Step 9 (rotation) will make these computations range-safe.
- Compile: identical to Step 2 (4,634 LEs, worst setup slack 6.344 ns).

## Step 4 results (`step-04-pieces`, tasks 8 and 7)

- Piece constants checked: all 7 have exactly 4 blocks and use block 0 as the pivot
  (centre of the bar for T, L and LR; top middle for both DOG pieces; the second block
  of the vertical STICK; a corner for the SQUARE, which will not rotate, see Step 9).
  Documented in `tetris_package`.
- New `NEW_PIECE_OFFSET` constant and `Spawn_position` function in `tetris_package`.
  The Datapath uses it both for `NEW_PIECE` and at reset, so the reset piece now appears
  at the normal spawn place (columns 3..5) instead of the top-left corner (D5 fixed).
- Confirmed: the falling piece is never written into the board; `CellQuery` overlays it
  and `MERGE` copies it.
- New `sim/tb_tetris_model.vhd`: an independent reference model (board, overlay, merge,
  row removal, moves, rotation, fit test) shared by the testbenches.
- `sim/tb_Tetris_Datapath_View`: real Datapath + VGA_Timing + View. It spawns each of
  the 7 pieces, renders a frame each time and checks the on-screen colour at the centre
  of all 200 cells (1,800 checks over 9 frames). The pieces are then dropped and merged;
  the last frame is `docs/img/step04_pieces_frame.png`.
- `sim/ppm2png.py` converts the testbench frames to PNG.
- Compile: 4,639 LEs, worst setup slack 6.788 ns.

## Step 5 results (`step-05-controller-timing`, tasks 9 and 10)

- `MOVEMENT_SPEED` changed from 20 to 10 ticks.
- `fall_speed` is a signal fed by a new `normal_fall_speed` signal (50 ticks today) so
  that Step 14 levels can lower it; `BUTTON_DOWN` selects 10 ticks.
- When `BUTTON_DOWN` is pressed in the middle of a slow countdown, the countdown is cut
  to the fast period instead of finishing the remaining (up to 49) slow ticks.
- **Bug found and fixed.** Both timers count the same ticks from reset, and 50 and 10 are
  both multiples of 10, so every fall pulse coincided with a move pulse and the fall had
  priority. With the original code (and the new 10-tick move period) left, right and
  rotate never worked while `BUTTON_DOWN` was held, and one move in five was lost
  otherwise. `move_time` is now delayed by two clock cycles (three after the tick), so
  it never coincides with `move_piece_down`, and the move decision always sees `CAN_*`
  flags that already include the previous command.
- `REDRAW` removed from the Controller ports, from every assignment and from the top level.
  `row_check_ack` is now unread (Quartus warning 10036); Step 11 uses it.
- `sim/tb_Tetris_Controller` (Controller alone, `TIME_10MS` every 4 clocks): fall period
  50 ticks, fast period 10 ticks and quick switch, move period 10 ticks with and without
  `BUTTON_DOWN`, aligned timers from reset (10 moves and 10 falls in 100 ticks),
  `CAN_*` gating, priority rotate > left > right, lock = `MERGE` + `NEW_PIECE` in one
  cycle and no `MOVE_DOWN`. A monitor checks every cycle that at most one piece command
  is issued and never in two consecutive cycles. The original undelayed `move_time` is
  caught (0 moves in 100 ticks while down is held).
- `sim/tb_Tetris_Game` (Controller + Datapath): the reset square falls 18 rows, locks on
  the floor, and the next piece locks on top of it.
- Compile: 4,635 LEs, worst setup slack 6.773 ns.

## Step 6 results (`step-06-movement`, task 15)

- Option A (task list): KEY3 left, KEY2 down (faster fall), KEY1 right, KEY0 rotate,
  active low, no edge detection; the Controller moves only on `move_time` and only when
  the matching `CAN_*` flag is set.
- New `Synchroniser` entity (task 18, generic width, two flip-flops per input). The four
  KEY inputs go through it before the inversion. SW17 already had its own 2-flop reset
  synchroniser.
- `sim/tb_Synchroniser`: inputs change at random times; after every edge the output
  must equal the input of the previous edge (2,000 edges). A single-flop version is
  caught.
- `sim/tb_Tetris_Game` extended: holding left moves the piece to column 0 and the moves
  stop by themselves (`CAN_MOVE_LEFT` = 0); same to column 9 with right; holding down
  gives one row every 10 ticks.
- Compile: 4,639 LEs, worst setup slack 6.369 ns. The `KEY[*]` false path in the `.sdc`
  now matches real pins.
- Still to do on the board: check that the buttons move and drop the piece.

## Step 7 results (`step-07-collisions`, task 11)

- `CanMove_Signals` confirmed correct, no change: for each of the 4 blocks, left/right
  test the wall and the neighbouring cell, down tests the floor and the cell below.
- `sim/tb_Tetris_Datapath_moves`: model-based random play. 400 pieces with random
  shapes; half get random moves, half are played where they land lowest (fills rows);
  each is dropped and merged, complete rows are removed bottom-up, and a blocked spawn
  clears the board. Before every action the four `CAN_*` flags are compared with the
  model (about 10,500 checks), and all 200 cells after every lock.
- Coverage counters show every refusal reason was exercised: left wall about 1,600,
  left cell about 1,100, right wall about 1,100, right cell about 1,100, floor 65, cell
  below about 2,700; 10 rows cleared, 12 restarts. Two injected bugs (left neighbour
  ignored, floor one row too high) are both caught.
- Rotation checks are built in (`CHECK_ROTATION` generic) and switched on in Step 9.
- Design unchanged since Step 6 (same compile result).

## Step 8 results (`step-08-row-clear`, task 12)

- The row-check FSM (`IDLE`, `CHECKING_ROW`, `WAIT_ROW_REMOVAL`) already scans from
  row 19 to row 0, pulses `REMOVE_ROW` on a complete row, re-checks the same row, moves
  up only when the row is not complete, and returns to `IDLE` (D3). Changes: a reset
  value for `row_check_counter` and a comment describing the algorithm.
- `sim/tb_Tetris_Controller_rows`: Controller + a row model that behaves like the
  Datapath. The pass criterion is the specification itself: after the check, no row is
  complete, the incomplete rows keep their order packed at the bottom, the number of
  `REMOVE_ROW` pulses equals the number of complete rows, and `REMOVE_ROW` never hits an
  incomplete row. 11 cases: none, 1, 2, 3 and 4 stacked rows, non-adjacent rows
  (19, 17, 10), two pairs around a gap, 4 rows in the middle, the top row, top and
  bottom, every row. Moving up after a removal instead of re-checking is caught.
- Compile: 4,644 LEs, worst setup slack 6.946 ns.

## Step 9 results (`step-09-rotation`, task 13)

- Rotation stays clockwise around block 0: `col' = pc - (row - pr)`,
  `row' = pr + (col - pc)` (rows grow downwards). New `RotatedBlocks` process computes
  the 4 rotated blocks once; both `CAN_ROTATE` and `NextFallingPiece` use it.
- `CAN_ROTATE` is real (was hard-wired to `'1'`): `'0'` if a rotated block is outside
  the board (sides, floor or above row 0) or on a filled cell.
- Square (decision 5): `CAN_ROTATE = '0'` and `ROTATE` is ignored for `SHAPE_SQUARE`.
  A 2x2 square has no centre cell, so no integer pivot keeps it in place.
- `NextFallingPiece` is range-safe: moves and rotations are computed in a wider range
  (`wide_pos_type`) and applied only if the whole piece stays inside the board, so a
  command issued at a wall can no longer produce out-of-range positions (Step 3 finding).
- Behaviour to know: a piece touching row 0 cannot rotate if a block would go above the
  board (for example a freshly spawned T); it can once it has fallen one row.
- `sim/tb_Tetris_Datapath_moves` now runs with `CHECK_ROTATION = true`: about 6,700
  allowed rotations, refusals at the wall (about 680), floor (5), top (about 1,100) and
  onto cells (about 900), square refused about 1,500 times, every rotating shape seen
  allowed, refused at an edge and refused by a cell, all 200 cells compared after every
  rotation. Caught mutations: `CAN_ROTATE` hard-wired to `'1'`, counter-clockwise
  formula, square allowed to rotate.
- Compile: 5,599 LEs (+950 for the rotation checks), worst setup slack 5.345 ns (Datapath
  collision logic -> Controller `NEW_PIECE_TYPE`).

## Step 10 results (`step-10-lfsr`, task 16)

- New `Random_Shape` entity replaces the old counter (which only produced 0..5, so
  `DOG_R` never appeared, D1). A 16-bit Fibonacci LFSR, x^16 + x^14 + x^13 + x^11 + 1,
  seed `X"ACE1"` (a generic, asserted non-zero), runs freely on the 50 MHz clock. The
  Controller samples it when it issues `NEW_PIECE` (unchanged `NEW_PIECE_TYPE <=
  random_piece`).
- Mapping to 0..6 without a divider: bits 10, 5 and 0 form a value 0..7; a 7 is
  rejected (the previous value is kept and the next cycle draws again). The window bits
  are 5 apart and the LFSR shifts one bit per cycle, so consecutive draws share no bit.
  Remaining bias: over a full period window value 0 occurs 8,191 times against 8,192 for
  the others (the all-zero state is excluded), 1 in 8,192.
- Known limitation: the first piece after reset is always the same, because the LFSR
  starts from a fixed seed and the first spawn happens at a fixed time after reset (see
  Step 11). Later pieces depend on when the player's moves lock pieces.
- `sim/tb_Random_Shape`: never all-zero, first return to the seed after exactly 65,535
  cycles (maximal length), and over two periods each of the 7 values holds 18,723 to
  18,728 cycles (1/7 each). Removing one tap is caught (period 1,533).
- `sim/tb_Tetris_Controller`: 700 locks spawn all 7 shapes (82 to 118 each, 100
  expected) with the matching block layout.
- Compile: 5,633 LEs, worst setup slack 5.387 ns.

## Step 11 results (`step-11-game-over`, task 14)

- Controller: new game state machine `ST_PLAYING`, `ST_GAME_OVER`, `ST_RESTART` and a
  new `GAME_OVER` output.
  - Blocked spawn: after every `NEW_PIECE`, on the first `TIME_10MS` tick at which the
    row check is idle, `CAN_MOVE_DOWN = '0'` means game over. Waiting for the row check
    avoids a false game over when the lock that spawned the piece also cleared rows.
  - In `ST_GAME_OVER` there is no gravity and no move; the final board stays on screen.
  - Restart (decision 7): a new press of any KEY (rising edge of "any button", so a
    button still held when the game ends does not restart it) issues `CLEAR`, then
    `NEW_PIECE` on the next cycle, and play resumes.
  - `CLEAR` is now driven (was tied to `'0'`, D9). `row_check_ack` (unused since
    `REDRAW` went away) is removed.
- View: new `GAME_OVER` input; the outline is white during game over (decision 7).
- After power-up the game starts directly with the reset piece (a square); there is no
  "press a key to start" screen.
- Limitation: a spawned piece that overlaps the stack but still has free cells under
  every block is not detected (the rule is the brief's `CAN_MOVE_DOWN` test).
- Testbenches:
  - `tb_Tetris_Game`: with down held, pieces stack in the middle until a spawn is
    blocked (game over after 8 locks); nothing moves for 100 ticks during game over,
    even with down still held; releasing does not restart; a rotate press gives `CLEAR`
    and `NEW_PIECE` exactly one cycle apart, the board holds only the new piece, and it
    falls normally. Restarting on a held button is caught.
  - `tb_Tetris_View`: a second frame with `GAME_OVER = '1'` checks the white outline
    pixel by pixel.
  - `tb_Tetris_Controller` and `tb_Tetris_Controller_rows`: they now free the piece
    after each lock (as a real spawn would) and fail on any unexpected game over.
- Compile: 5,633 LEs (8 %), 1,388 registers, worst setup slack 5.986 ns, hold 0.391 ns.
  The View path (`v_cell` -> CellQuery -> `COLOR`) has 7.237 ns. Critical warning 18010
  ("will power up to High") lists 21 registers whose reset value has bits at 1 (View
  counters, falling piece, `NEW_PIECE_TYPE`, `row_check_counter`). They are harmless:
  the reset synchroniser powers up with `RESET_N = '0'`, so every one of them takes its
  reset value before the game starts.

## Step 11b results (`step-11b-dac-timing`, ADV7123 interface)

Checked against the ADV7123 datasheet (Rev. D) supplied by the user:

| Datasheet fact | Design | Status |
|---|---|---|
| R, G, B, BLANK and SYNC are latched on the rising edge of CLOCK | `VGA_CLK` rises in the middle of each 40 ns pixel; data change on its falling edge | OK: 20 ns setup and hold (minimum 0.2 ns / 1.5 ns at 3.3 V) |
| CLOCK pulse width at least 8 ns (50 MHz grade) | 20 ns high, 20 ns low | OK |
| BLANK is active low: `BLANK = 0` gives the blanking level | `VGA_BLANK_N <= active_r`, RGB also forced to 0 outside the visible area | OK |
| SYNC: tie to 0 when no sync on green is needed | `VGA_SYNC_N <= '0'` | OK |
| Pipeline delay of one clock from the latch to the analog outputs | HSYNC and VSYNC do not go through the DAC | **Fixed** (see below) |

- The fix: the analog RGB and BLANK reach the connector 1.5 pixels (60 ns) after they
  leave the FPGA (half a pixel to the `VGA_CLK` rising edge, plus one clock of pipeline
  delay). HSYNC and VSYNC go straight to the connector, so until now the monitor saw a
  front porch of 14.5 pixels and a back porch of 49.5 pixels. In the top level they now
  go through the same 60 ns: one pixel-enabled stage (`hs_dly`, `vs_dly`) and one
  50 MHz register (`hs_pin`, `vs_pin`, packed into the I/O output registers by
  `FAST_OUTPUT_REGISTER`). The porches at the connector are now exactly 16 / 96 / 48
  pixels and 10 / 2 / 33 lines.
- New top-level testbench `tb_Tetris_DE2_70`: the whole `Tetris_DE2_70` with
  `TEST_PATTERN => true` drives a model of the ADV7123 (latch on the `VGA_CLK` rising
  edge, output one clock later). It checks:
  - the `VGA_CLK` waveform (40 ns period, 20 ns high);
  - setup and hold of every DAC input around every `VGA_CLK` rising edge (at least 10 ns);
  - `VGA_SYNC_N = '0'` always, RGB at 0 whenever `VGA_BLANK_N = '0'`;
  - at the connector (DAC output vs HSYNC/VSYNC pins): 640 visible pixels per line,
    front porch 640 ns, HSYNC 3840 ns, back porch 1920 ns, 480 visible lines, vertical
    front porch 10 lines, VSYNC 2 lines, vertical back porch 33 lines (1438 lines
    measured over 2 frames);
  - the test pattern at the DAC output (white frame on the first and last pixels of
    every line, yellow second colour bar; 3533 pixels checked).
  - Mutation check: without the delay (`VGA_HS <= hs_r`) the testbench fails with
    "front porch 580 ns at the connector, expected 640 ns".
- Compile: 5,636 LEs (8 %), 1,392 registers, worst setup slack 5.686 ns, hold 0.391 ns.
  Same 21 benign "power up to High" registers as in Step 11, no new warning.

## Step 12 results (`step-12-freeze`, minimal playable version)

No new game features from here on: this step reviews, tests and documents.

- Code review for the freeze: the only leftovers of the framebuffer design were
  `xy_coord_type` (used only by files in `legacy/`) and a commented-out `use` clause;
  both removed.
- Test pattern on **SW16** (decision 8) instead of the `TEST_PATTERN` generic: one
  bitstream gives both screens. SW16 goes through a 2-flop synchroniser.
  `tb_Tetris_DE2_70` now drives SW16 and, after two pattern frames, switches it off
  and checks the game screen at the DAC output (red outline at x = 8, black at x = 0
  and 300).
- New testbench `tb_Tetris_Random_Play`: Controller + Datapath play 100 full games.
  A player places 2 pieces in 3 with a greedy search on the model (rotation and column
  scored by rows, height, holes and bumpiness) and presses random buttons for the
  third, then restarts after each game over. Every command is checked against
  `tb_tetris_model` (legal moves only, `MERGE` only when the piece cannot fall,
  `REMOVE_ROW` only on a complete row, no complete row left at the next fall,
  `CLEAR` only to end a game over, then `NEW_PIECE`), the four `CAN_*` flags on every
  cycle, and all 200 cells after every board change. Default seed: 4,562 pieces,
  613 rows removed (up to 3 at once), 1,027 board comparisons; a second seed removed
  4 rows at once.
- **Bug found and fixed (Step 11 spawn check).** After a lock, the move pulse comes
  one cycle after the spawn, so a held left/right/rotate KEY moved the new piece
  before the blocked-spawn check, which then tested the moved piece. A free spawn
  could end the game (the testbench's first failure: game over for a piece whose
  spawn position could fall), and a blocked spawn could escape sideways. Fix in
  `Tetris_Controller`: the new piece neither moves nor falls until its spawn check,
  at most one 10 ms tick later. With the Step 11 Controller the testbench fails in
  the first game; the testbench also checks that the first command of every piece
  never moves it out of a blocked spawn.
- Known limitation (Step 11) measured: a spawn that overlaps the stack but can still
  fall is not game over. It happened 0 times in 4,562 pieces with the default seed and
  2 times in 4,556 with the second seed.
- `docs/INTERFACE.md` rewritten for the DE2-70 design (block diagram, types, clock and
  enables, all entities, video pipeline latencies, Controller timing, controls, pins).
  The DE1 reference moved to `legacy/INTERFACE_DE1.md`.
- Timing and resource review (task 31, Quartus 13.0 SP1, slow model unless noted):

  | Item | Result |
  |---|---|
  | Logic | 5,679 LEs (8 %), 1,400 registers + 34 I/O registers; no RAM, PLL or multiplier |
  | By module | Datapath 5,319 LEs / 1,241 registers (the board and its 200:1 multiplexers), Controller 156 (with LFSR), View 90, VGA_Timing 42, top 68, synchronisers 11 |
  | Fmax `CLOCK_50` | 67.7 MHz (50 MHz needed) |
  | Worst setup | 5.232 ns: `falling_piece` -> `CAN_MOVE_RIGHT` lookup -> Controller `MOVE_RIGHT` |
  | View board read (`v_cell` -> CellQuery -> `COLOR`) | 6.106 ns slack against one 20 ns clock, although it has a full 40 ns pixel: no multicycle constraint needed |
  | Hold | 0.391 ns (slow), 0.215 ns (fast) |
  | Unconstrained paths | none |
  | VGA pins clock-to-output | 5.54 to 5.60 ns (slow), 3.16 to 3.22 ns (fast), at most 0.06 ns apart: about 20 ns setup and 20 ns hold at the ADV7123 (needs 0.2 / 1.5 ns). Recorded in the `.sdc` as the reason for the VGA false path |
  | Critical warnings | the same benign "power up to High" group as Step 11 |

  SignalTap is not used yet; it is only needed if the board test shows a problem the
  simulations do not.
- `docs/BOARD_TEST.md`: programming steps from the DE2-70 manual (JTAG, RUN/PROG on
  RUN), then the checks in order: test pattern, game screen, controls, rows, game over,
  reset, and what to send back when something is wrong.
- Final state: 14 testbenches pass; the `.sof` is built from commit `7b8d228`.
- Screenshots from simulation (`bash sim/screenshots.sh`, testbench
  `tb_Tetris_Screenshots`, not part of the regression): the real Controller, Datapath,
  VGA_Timing and View play a game with a scripted player; the game is paused (no
  `TIME_10MS`) for each full 640 x 480 frame of the View's output. Five frames, scaled
  2x pixel for pixel, in `docs/img/screens/`: start, playing, before a 2-row clear,
  after it, game over. Block diagram: `docs/img/block_diagram.png`.
- Not done yet: the board test itself (task 33). The board is not connected.

## Step 12b: game over when a new piece spawns on the stack

Found on the board: near the end of a game the new piece was drawn over existing
blocks. A piece spawned partly inside the stack could also go on falling, then wrote
over those blocks when it locked (the Step 11 limitation).

- Datapath: new output `PIECE_OVERLAPS`, `'1'` when a block of the falling piece is on
  a filled board cell. Computed in `CanMove_Signals` with the `CAN_*` flags.
- Controller: new input `PIECE_OVERLAPS`, read only in the spawn check. The spawn is
  blocked if `CAN_MOVE_DOWN = '0'` or `PIECE_OVERLAPS = '1'`. A fall, move or rotation
  never ends the game, whatever the flag says.
- Top level: `PIECE_OVERLAPS` wired from the Datapath to the Controller.
- Unchanged: the screen still draws the falling piece over the board, so at game over
  the new piece is shown on top of the stack.
- Testbenches:
  - `tb_Tetris_Controller`: `PIECE_OVERLAPS = '1'` during play changes nothing (10
    falls in 100 ticks, no game over); `PIECE_OVERLAPS = '1'` at the spawn check of a
    piece that could fall gives game over, and nothing moves afterwards. With the
    Step 12 Controller this test fails.
  - `tb_Tetris_Datapath_board`: `PIECE_OVERLAPS` compared with the model after every
    command, plus a piece merged in place, then moved down one row (still
    overlapping) and two rows (free).
  - `tb_Tetris_Random_Play`: `PIECE_OVERLAPS` compared with the model on every cycle;
    a spawn that overlaps the stack must end the game (no command, no lock); game
    over only on a spawn that cannot fall or overlaps.
  - The other testbenches only connect the new port.
- All 12 regression testbenches pass.
- Quartus 13.0 SP1: compiles with no error; 5,724 LEs (was 5,679); worst setup slack
  5.446 ns, hold 0.391 ns (slow model); only the known "power up to High" critical
  warnings.

## Step 12c: rotate once per press

Found on the board: the piece rotated several times per press of KEY0. The Controller
rotated on every 100 ms move pulse while KEY0 was held (Step 6: no edge detection),
so a normal press gave 1 to 3 rotations depending on when it started.

- Controller: `rotate_prev` and `rotate_pending` registers. A rising edge of
  `BUTTON_ROTATE` sets `rotate_pending`; the next `move_time` rotates if `CAN_ROTATE =
  '1'` and clears it either way, so a refused rotation is dropped, not done later. A
  pending press is dropped when the piece locks and during game over, so the press
  that restarts a game does not rotate the new piece. Reset sets `rotate_prev` to `'1'`
  (a key held through reset is not a press).
- Unchanged: left, right and down still act on every move pulse while held; rotate
  still has priority over left and right on the move pulse it uses; the reaction time
  is still up to one move period (100 ms).
- Holding KEY0 no longer blocks left and right (it used to win every move pulse).
- Testbenches:
  - `tb_Tetris_Controller`: rotate held for 100 ticks rotates once (and left moves on
    the other move pulses); three separate presses rotate three times; a 1-tick tap
    rotates; two taps before one move pulse rotate once; a refused rotation is not
    done later; right moves every move pulse while rotate is held. With the Step 12b
    Controller this test fails (5 rotations while held, none for a short tap).
  - `tb_Tetris_Random_Play` and `tb_Tetris_Screenshots`: the players press KEY0 once
    per rotation (`Press_rotate`) instead of holding it.
- All 12 regression testbenches pass; `sim/screenshots.sh` still renders the 5 frames.
- Quartus 13.0 SP1: no error; 5,734 LEs, 1,436 registers; worst setup slack 5.479 ns,
  hold 0.391 ns (slow model); same "power up to High" critical warnings as before.

## Step 14 (updated): next piece and score on the VGA screen

Decision (user, after the board test): Step 13 (gamepad) is on hold and Step 14 comes
first. The plan for Step 14 changed: the score is drawn on the VGA screen instead of
the 7-segment displays, the next-piece preview is done at the same time, and the LCD
messages are dropped. Levels are not part of this step.

Choices (proposed and accepted): points with a bonus (100 / 300 / 500 / 800 for 1 /
2 / 3 / 4 rows), 6 digits, a 5 x 7 bitmap font at 2x, the labels "NEXT" and "SCORE",
20 px preview cells.

- `tetris_package`: `score_type` (6 BCD digits), `SCORE_ZERO`, `LOCK_HUNDREDS`, the
  character codes and the 5 x 7 `FONT` (digits and N E X T S C O R). No new source
  file, so the `.qsf` file list is unchanged.
- Controller:
  - `next_piece` register and new output `NEXT_PIECE_TYPE`. At each spawn (lock or
    restart) `NEW_PIECE_TYPE <= next_piece` and `next_piece <= random_piece`. The
    first preview after reset is the T.
  - `Row_check` counts its `REMOVE_ROW` pulses (at most 4) and pulses `check_done`
    with the count when it returns to `IDLE`.
  - `Score_counter`: adds `LOCK_HUNDREDS(rows)` to the hundreds digit with BCD carry;
    stops at 999900; 0 on reset and in `ST_RESTART`. New output `SCORE`.
- View: new inputs `NEXT_PIECE` and `SCORE`. Side panel at x = 240: "NEXT" (y = 8), a
  4 x 4 preview box with outline (240, 32)-(320, 112) in the board outline colour,
  "SCORE" (y = 136) and the digits (y = 160, yellow). Its own counters follow the beam
  like the board's (no divider, `/ 2` only for the 2x font), so `COLOR` is still one
  pixel late and the top-level alignment is unchanged.
- Top level: the two new signals wired from the Controller to the View.
- Testbenches:
  - `tb_Tetris_View`: reference model of the panel written with division and modulo;
    frame 0 shows an L and 123456, frame 1 a stick and 789000, so every digit is
    drawn; counts of preview outline (320 px) and next-piece blocks (4 x 19 x 19 px).
  - `tb_Tetris_Controller`: every spawned piece (700 locks) is the one the preview
    showed just before.
  - `tb_Tetris_Controller_rows`: score after each of the 11 cases (5000 in total; the
    20-row case counts as 4 rows).
  - `tb_Tetris_Random_Play`: next piece checked at every spawn; score compared with the
    model at every lock and at every game over (4,648 comparisons, best game 2,600).
  - `tb_Tetris_Game`: score 0 after the restart.
  - `tb_Tetris_DE2_70`: preview outline red at x = 240 at the DAC output; the "black"
    column moved from x = 300 (now in the panel) to x = 400.
  - `tb_Tetris_Datapath_View` and `tb_Tetris_Screenshots`: wiring only.
  - Mutation checks: spawning `random_piece` directly (no look-ahead) fails
    `tb_Tetris_Controller`; adding the row count instead of the points fails
    `tb_Tetris_Controller_rows`.
  - Not covered: the 999900 limit (it needs 1,250 four-row locks).
- Screenshots regenerated (`docs/img/screens/`); the five frames now show the panel.
- All 12 regression testbenches pass.
- Quartus 13.0 SP1: no error; 6,043 LEs (9 %), 1,502 registers, no memory blocks; Fmax
  67.06 MHz, worst setup slack 5.088 ns (the board read in the View, `h_cell` ->
  CellQuery -> `COLOR`, as before), hold 0.391 ns. "Power up to High" critical
  warnings: 31 instead of 21, the same kind (the new `next_piece` register and the
  panel counters reset to non-zero values).
- The block diagram and the PDFs in `docs/` were updated later, in Step 13.

## Step 13: gamepad, hard drop, hold and pause

Source: `Gamepad_Circuit_Design_74HC165.pdf` (team document): button-to-bit mapping, 1 =
pressed, read sequence. Branch `step-13-gamepad`, on top of Step 14.

Decisions (user):

- J1 is wired to the GPIO_0 header (J4): 3V3 = pin 29, GND = pin 30, DATA = pin 31
  (PIN_J24), CLK = pin 33 (PIN_L22), LOAD = pin 35 (PIN_L21). Pins from Table 5.8 and
  Figure 5.11 of `DE2_70_User_manual_v105.pdf`.
- Drop, Hold and Start / Pause get their functions now (they were "not planned unless
  requested").

Choices made here:

- SW15 selects the source (down = KEY buttons, up = gamepad).
- Auto-repeat of left / right: 200 ms, then every 50 ms.
- With the gamepad, moves (rotation included) are done on every 10 ms tick instead of
  every 100 ms, since `Auto_Repeat` already sets the pace. KEY play is unchanged.
- The hard drop gives no extra points. Hold works once per piece.
- Any of the 7 used buttons restarts after a game over.
- The hold box is always drawn; with the KEY buttons it stays empty.

What was added: `Shift_Reader`, `Auto_Repeat`, `Input_Unit` (sections 4.8 of
`INTERFACE.md`); in the Controller, `ST_DROP`, `ST_DROP_WAIT`, `ST_PAUSED` and the hold
registers; in the View, the hold box and the "PAUSE" text; 6 letters in the font.

Testbenches:

- `tb_Input_Unit` (new), with a 74HC165 model that also checks the pulse widths: each
  button alone, 300 random patterns, buttons changing during a scan, auto-repeat timing,
  KEY mode, real scan timing (1 ms, 8 clocks).
- `tb_Tetris_Gamepad` (new): moves, hard drop, pause, hold and restart with the real
  Controller and Datapath.
- `tb_Tetris_Random_Play` runs a second time in gamepad mode: 100 games, 1,573 holds,
  680 pauses, 20,323 rows of hard drop, all compared with the model.
- `tb_Tetris_DE2_70`: Start pressed on the 74HC165 model shows PAUSE at the DAC output.
- `tb_Tetris_View`: hold box (filled and empty) and PAUSE (shown and hidden).
- Broken copies of the design (wrong bit order, partial scans, no edge detection, no
  wait between drop steps, spawn check lost by a pause, unlimited holds, and others)
  each fail at least one of these.
- All 15 regression runs (14 testbenches) pass.

Quartus 13.0 SP1: no error; 6,304 LEs (9 %), 1,597 registers, 61 pins; Fmax 60.31 MHz,
worst setup slack 3.420 ns (5.088 before), hold 0.391 ns; only the known "power up to
High" critical warnings (37).

The gamepad itself was tested later, on the board: see Step 13c. If SW15 is up with no gamepad connected,
`GAMEPAD_DATA` floats and the game may move by itself; put SW15 down.

Documents: the six PDFs in `docs/` and `docs/img/block_diagram.png` now describe this
version. Their sources are in `docs/pdf_src/`, `docs/diagrams/` and `docs/img/`;
`bash docs/pdf_src/build_all.sh` rebuilds them all. `Tetris_Migration_Brief.pdf` keeps the
original brief unchanged, followed by a status page.

## Step 13b: a blocked piece no longer covers the stack

Found on the board: Step 12b ended the game when a new piece spawned on the stack, but
the screen still drew that piece over the existing blocks at game over. Branch
`fix-game-over-piece-display`, on top of Step 13.

- Datapath: `CellQuery` does not show the falling piece while it overlaps the board
  (internal signal `overlaps`, the same as `PIECE_OVERLAPS`). The stack stays visible as
  it was. Ports, game rules and the Controller are unchanged.
- A blocked piece that only touches the stack (it fits but cannot fall) is still shown.
- Testbenches: the model hides an overlapping piece; `tb_Tetris_Datapath_board` spawns
  all 7 shapes over a locked square; `tb_Tetris_Random_Play` compares all 200 cells at
  every game over (94 of its 200 games end with an overlapping piece). The Step 13
  Datapath fails the new `tb_Tetris_Datapath_board`.
- All 15 regression runs pass. `docs/img/screens/5_game_over.png` replaced.
- Quartus 13.0 SP1: no error; 6,282 LEs (9 %), 1,597 registers; Fmax 68.19 MHz, worst
  setup slack 5.336 ns, hold 0.391 ns. Confirmed on the board later: see Step 13c.
- The PDFs in `docs/`, the class report and the slides use these figures and the new game
  over picture. The video part is now under Anir's name in all of them.

## Step 13c: gamepad and game over checked on the board

Measured by the team on 1 January 2027, on the real gamepad. No change to the VHDL.

- **Buttons:** the seven used buttons do their action in the game. Game over shows the
  full stack with a white outline and no extra piece over it (Step 13b fix).
- **Order:** left, right, down, drop, rotate, hold, start, spare = D7 down to D0. D7
  (left) comes out of the 74HC165 first, as `Shift_Reader` expects.
- **Serial link** (logic analyser, 24 MS/s):

  | Quantity | Design | Measured |
  |---|---|---|
  | CLK | 8 pulses, 2 us period | 8 pulses, 2 us, 50 % duty (500 kHz) |
  | LOAD low | 1 us | 1 us |
  | Scan period | 1 ms | 1.00004 ms (one 42 ns sample off) |
  | DATA after an edge | well under 1 us | less than 0.1 us |

  Each button pressed alone sets DATA only in its own 2 us slot, for all 8 buttons.
- **RC filter** (oscilloscope, 9 presses of Spare): time constant 9.8 ms (10 ms
  calculated); the 74HC14 switches 8 to 14 ms after the release, 11.6 ms on average
  (9.3 ms calculated, with a typical threshold). One visible edge per press and per release.
  The capture has one sample every 2 ms, so it does not show the bounces themselves.
- **Decoupling:** a 100 nF ceramic capacitor next to each of the three ICs.
- **To do on the gamepad:** DATA goes back to 1 after the 8th clock, so the serial input
  DS (pin 10) is not at 0 V. The design ignores those bits; tie the pin to GND.
- Photos in `docs/img/board/`; measured edges in
  `docs/class_project_docs/src/assets/mesures.json`. The report, the slides and the PDFs
  that mention the gamepad are updated.

## Open questions (waiting for answers)

None at the moment.
