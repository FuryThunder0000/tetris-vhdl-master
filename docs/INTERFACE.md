# Interface reference (DE2-70, pixel-scan video)

Derived from the source on branch `step-13-gamepad`. It describes the design as it is
now; the original DE1 design is described in `legacy/INTERFACE_DE1.md`, and
`docs/MIGRATION.md` records how one became the other.

Bit widths for integer and record types are the widths Quartus infers from the ranges.

## 1. Block diagram

Drawn version: `docs/img/block_diagram.png` (regenerate with
`python docs/img/block_diagram.py docs/img/block_diagram.png`).
A two-page PDF (this diagram, then testbench coverage, project status and the
simulated screens) is `docs/Tetris_DE2_70_block_diagram.pdf` (same script, `.pdf` output).

![Block diagram](img/block_diagram.png)

```
                 SW17 ──► reset_sync ──► RESET_N (all blocks)
 CLOCK_50 ──────────────────────────────► clock  (all blocks, the only clock)

 KEY[3:0], 74HC165 ──► Input_Unit ──► BUTTON_*, REPEAT_* ──► Tetris_Controller ◄── TIME_10MS ── timegen
                                               │  ▲      │
                          MOVE_*, ROTATE, MERGE,  │  CAN_*, ROW_IS_COMPLETE
              REMOVE_ROW, ROW_INDEX, NEW_PIECE(_TYPE), CLEAR
                                               ▼  │      │ GAME_OVER
                                          Tetris_Datapath │
                                    QUERY_CELL ▲  │ CELL_CONTENT
                                               │  ▼      ▼
 pixel_clock ── pixel_tick ──► VGA_Timing ──► Tetris_View ──► COLOR
                                  │ x, y, ACTIVE               │
                                  │ HS, VS, ACTIVE             ▼
 SW16, SW15 ──► Synchroniser (SW15 ──► GAMEPAD_ON: Input_Unit, Controller)
 SW16 ────────────────────────────┼──────────► test pattern / View select
                                  ▼                            ▼
                          video_align ──► video_out ──► VGA_R/G/B, VGA_BLANK_N
                                                   └──► dac_sync_delay ──► VGA_HS, VGA_VS
                                   vga_clk_r ──────────────────────────► VGA_CLK
```

## 2. Shared types

### `vga_package` (`vga_package.vhd`)

| Name | Definition | Width |
|---|---|---|
| `color_type` | `std_logic_vector(11 downto 0)`; R = 11..8, G = 7..4, B = 3..0 | 12 |
| `COLOR_BLACK` .. `COLOR_MAGENTA` | 12-bit constants: BLACK 000, WHITE FFF, RED F00, ORANGE F80, GREEN 0F0, BLUE 00F, YELLOW FF0, CYAN 0FF, MAGENTA F0F | 12 |

### `tetris_package` (`tetris_package.vhd`)

| Name | Definition | Width |
|---|---|---|
| `BOARD_COLUMNS`, `BOARD_ROWS`, `BLOCKS_PER_PIECE` | 10, 20, 4 | constants |
| `shape_type` | enum `SHAPE_T, SHAPE_SQUARE, SHAPE_STICK, SHAPE_L_L, SHAPE_L_R, SHAPE_DOG_L, SHAPE_DOG_R`, `enum_encoding = "one-hot"` | 7 |
| `board_cell_type` | record `filled : std_logic; shape : shape_type` | 8 |
| `board_cell_array` | 2-D array `(col, row)` of `board_cell_type`, unconstrained | - |
| `board_type` | record `cells : board_cell_array(0 to 9, 0 to 19)` | 1600 |
| `block_pos_type` | record `col : integer range 0 to 9; row : integer range 0 to 19` | 9 |
| `block_pos_array` | array of `block_pos_type`, unconstrained | - |
| `piece_type` | record `shape : shape_type; blocks : block_pos_array(0 to 3)` | 43 |
| `PIECE_T` .. `PIECE_DOG_R` | the 7 pieces, block 0 = rotation pivot (section 6) | - |
| `NEW_PIECE_OFFSET` | `BOARD_COLUMNS/2 - 2` = 3 columns added at spawn | constant |
| `Lookup_color(shape)` | T yellow, SQUARE magenta, STICK orange, L_L/L_R cyan, DOG_L/DOG_R green | - |
| `Spawn_position(piece)` | the piece with every column + `NEW_PIECE_OFFSET` (columns 3..5, rows 0..1, stick rows 0..3) | - |
| `SCORE_DIGITS`, `bcd_digit_type`, `score_type` | 6; `integer range 0 to 9`; array `(0 to 5)` of digits, digit 0 = units | 24 |
| `SCORE_ZERO`, `LOCK_HUNDREDS` | all digits 0; hundreds added per lock for 0..4 rows: `(0, 1, 3, 5, 8)` | constants |
| `char_code_type`, `CHAR_N` .. `CHAR_SPACE` | `integer range 0 to 24`: 0..9 digits, then N E X T S C O R P A U H L D and space | 5 |
| `FONT` | 5 x 7 glyph per character code; bit 4 of a row is the leftmost pixel | constant |

## 3. Clock, reset and timing

| Net | Source | Rate | Notes |
|---|---|---|---|
| `clock` | `CLOCK_50` pin (`PIN_AD15`, dedicated clock input) | 50 MHz | the only clock of the design |
| `RESET_N` | `not SW(17)` through 2 flip-flops | - | SW17 **up** = reset; asynchronous active-low reset of every process, released synchronously. Powers up as `'0'` |
| `pixel_tick` | `pixel_clock` toggle flip-flop | 25 MHz enable | `'1'` on every second clock; every video register advances only when it is `'1'` |
| `vga_clk_r` -> `VGA_CLK` | second toggle register, in the pin's I/O register | 25 MHz output | rises in the middle of each pixel (one clock after the video registers change); only drives the pin |
| `time_10ms` | `timegen`: counter 0 .. 499 999 | one-cycle pulse every 10 ms | game time base |

There are no derived or gated clocks: everything is `rising_edge(clock)` with clock
enables. The `.sdc` declares `CLOCK_50` (20 ns) and `VGA_CLK` as a divide-by-2 generated
clock on `vga_clk_r`, and makes the KEY/SW and gamepad pins and the VGA outputs false paths (the inputs
are synchronised in logic; the outputs leave through I/O registers with half a pixel of
margin on each side of the DAC's latching edge).

## 4. Entities

Direction is from the entity's point of view.

### 4.1 `Tetris_DE2_70` (top, `Tetris_DE2_70.vhd`)

| Port | Dir | Type | Width | Use |
|---|---|---|---|---|
| `CLOCK_50` | in | `std_logic` | 1 | 50 MHz oscillator |
| `KEY` | in | `std_logic_vector(3 downto 0)` | 4 | push buttons, active low: KEY3 left, KEY2 down (faster fall), KEY1 right, KEY0 rotate |
| `SW` | in | `std_logic_vector(17 downto 0)` | 18 | SW17 reset (up = reset), SW16 test pattern (up = colour bars), SW15 inputs (up = gamepad); SW0..SW14 unused |
| `GAMEPAD_DATA` | in | `std_logic` | 1 | 74HC165 Q7 |
| `GAMEPAD_CLK` | out | `std_logic` | 1 | 74HC165 CP, registered, 500 kHz during a scan; an output only, it clocks nothing in the FPGA |
| `GAMEPAD_LOAD_N` | out | `std_logic` | 1 | 74HC165 SH/LD, registered, active low |
| `VGA_R`, `VGA_G`, `VGA_B` | out | `std_logic_vector(9 downto 0)` | 10 each | ADV7123 data; 4-bit colour expanded as `c & c & c(3 downto 2)` (0 -> 0, F -> 3FF) |
| `VGA_HS`, `VGA_VS` | out | `std_logic` | 1 each | to the connector, active low, delayed 60 ns to match the DAC |
| `VGA_CLK` | out | `std_logic` | 1 | ADV7123 CLOCK, 25 MHz |
| `VGA_BLANK_N` | out | `std_logic` | 1 | ADV7123 BLANK, active low: `'1'` inside the 640 x 480 visible area |
| `VGA_SYNC_N` | out | `std_logic` | 1 | ADV7123 SYNC, constant `'0'` (no sync on green) |

Processes and instances:

| Name | Role |
|---|---|
| `inputs` (`Input_Unit`) | KEY or gamepad -> `button_*`, `repeat_*` (section 4.8) |
| `switch_synchroniser` (`Synchroniser`, 2 bits) | SW16 -> `test_pattern_on`, SW15 -> `gamepad_on` |
| `reset_sync` | `reset_sync_reg <= not SW(17); RESET_N <= reset_sync_reg` |
| `timegen` | `time_10ms` pulse every 500 000 cycles |
| `pixel_clock` | `pixel_tick` and `vga_clk_r` toggles |
| `vga_timing` (`VGA_Timing`) | 640 x 480 @ 60 Hz counters and syncs |
| `video_align` | on the pixel tick: test pattern colour, and HS / VS / ACTIVE delayed by one pixel to match the View's latency |
| `video_out` | on the pixel tick: output registers; RGB forced to black outside the visible area |
| `dac_sync_delay` | HS / VS delayed by one pixel plus one clock (60 ns) = the ADV7123's latch and pipeline delay |
| `controller`, `datapath`, `view` | game (sections 4.2 to 4.4) |

Video pipeline, in pixels after `VGA_Timing` presents a pixel on `PIXEL_X` / `PIXEL_Y`:

| Stage | Colour | HS / VS / ACTIVE |
|---|---|---|
| `VGA_Timing` outputs | - | pixel n |
| `Tetris_View.COLOR` / `pattern_color_r` | +1 | `video_align` +1 |
| `video_out` (`rgb_r`, `active_r`, `hs_r`, `vs_r`) -> pins | +2 | +2 |
| ADV7123 latch (VGA_CLK rise, +0.5) and pipeline (+1) | +3.5 at the connector | `dac_sync_delay` +1.5: +3.5 at the connector |

### 4.2 `Tetris_Controller` (`Tetris_Controller.vhd`)

| Port | Dir | Type | Width | Peer |
|---|---|---|---|---|
| `CLOCK`, `RESET_N` | in | `std_logic` | 1 each | top |
| `TIME_10MS` | in | `std_logic` | 1 | top `timegen` |
| `BUTTON_LEFT`, `BUTTON_RIGHT`, `BUTTON_DOWN`, `BUTTON_ROTATE` | in | `std_logic` | 1 each | `Input_Unit`, active high, synchronised, levels. The Controller detects the press (rising edge) of `BUTTON_ROTATE` |
| `BUTTON_DROP`, `BUTTON_HOLD`, `BUTTON_START` | in | `std_logic` | 1 each | `Input_Unit`, levels, acts on the press; always `'0'` with the KEY buttons. Default `'0'` |
| `GAMEPAD_ON` | in | `std_logic` | 1 | top (SW15). `'1'`: left and right follow `REPEAT_*`, and moves are done on every tick. Default `'0'` |
| `REPEAT_LEFT`, `REPEAT_RIGHT` | in | `std_logic` | 1 each | `Input_Unit`, one-cycle pulses: one column each. Default `'0'` |
| `CAN_MOVE_LEFT`, `CAN_MOVE_RIGHT`, `CAN_MOVE_DOWN`, `CAN_ROTATE` | in | `std_logic` | 1 each | Datapath |
| `PIECE_OVERLAPS` | in | `std_logic` | 1 | Datapath; read only in the spawn check |
| `ROW_IS_COMPLETE` | in | `std_logic` | 1 | Datapath |
| `CLEAR` | out | `std_logic` | 1 | Datapath, registered pulse (restart) |
| `MOVE_DOWN`, `MOVE_LEFT`, `MOVE_RIGHT`, `ROTATE`, `MERGE`, `NEW_PIECE` | out | `std_logic` | 1 each | Datapath, registered one-cycle pulses |
| `REMOVE_ROW` | out | `std_logic` | 1 | Datapath, registered pulse |
| `ROW_INDEX` | out | `integer range 0 to 19` | 5 | Datapath (row being checked) |
| `NEW_PIECE_TYPE` | out | `piece_type` | 43 | Datapath, registered, valid with `NEW_PIECE` |
| `GAME_OVER` | out | `std_logic` | 1 | View, `'1'` in `ST_GAME_OVER` |
| `NEXT_PIECE_TYPE` | out | `piece_type` | 43 | View, registered: the piece the next `NEW_PIECE` will spawn |
| `SCORE` | out | `score_type` | 24 | View, registered, 6 BCD digits |
| `PAUSED` | out | `std_logic` | 1 | View, `'1'` in `ST_PAUSED` |
| `HOLD_PIECE`, `HOLD_VALID` | out | `piece_type`, `std_logic` | 43, 1 | View, registered: the held piece (its constant, spawn orientation); `HOLD_VALID = '0'` = none |

Timing, counted in clocks from the edge where `TIME_10MS = '1'` (call it E0):

| Process | Behaviour |
|---|---|
| `TimedFall` | `move_piece_down` pulse (seen at E1) every `fall_speed` ticks: 50 (500 ms), or 10 (100 ms) while `BUTTON_DOWN`. When down is pressed during a slow countdown the countdown is clamped, so the first fast fall comes within 100 ms. The countdown stops in `ST_PAUSED` |
| `TimedMove` | `move_time` pulse (seen at E3) every `MOVEMENT_SPEED = 10` ticks (100 ms). The 2-cycle delay after the fall pulse keeps the two from coinciding and lets the Datapath apply a fall or lock first. `pad_time` is the same position (E3) after **every** tick. `action_time` = `move_time` with the KEY buttons, `pad_time` with the gamepad |
| `Controller_RTL` (game FSM) | `ST_PLAYING`: on `move_piece_down`, `MOVE_DOWN` if `CAN_MOVE_DOWN`, else lock: `MERGE` + `NEW_PIECE` (with the next random piece) + row check request + spawn check. On `action_time`, priority rotate > left > right, each only if its `CAN_*` flag is `'1'`. With the KEY buttons, left and right act on every `move_time` while held. Rotate acts once per press: a rising edge of `BUTTON_ROTATE` sets `rotate_pending`; the next `action_time` rotates if `CAN_ROTATE = '1'` and clears it either way (a refused rotation is dropped). A pending press is also dropped when the piece locks and during game over. The new piece does not move or fall until its spawn check, done on the first tick at which the row check is idle: `CAN_MOVE_DOWN = '0'` or `PIECE_OVERLAPS = '1'` -> `ST_GAME_OVER`. `PIECE_OVERLAPS` is read nowhere else, so a fall, move or rotation never ends the game. `ST_GAME_OVER`: nothing moves; a rising edge of "any button" issues `CLEAR` -> `ST_RESTART`. `ST_RESTART` (1 cycle): `NEW_PIECE`, spawn check, -> `ST_PLAYING` |
| Gamepad functions (in `Controller_RTL`) | Presses are kept (`*_pending`) until `action_time`, then used or dropped; a spawn clears them. Priority hold > rotate > left > right > drop. **Hold**: stores `current_piece`, spawns the held piece (or the next one the first time), spawn check as for any spawn; refused if `hold_used` (set by a hold, cleared by a lock). **Drop**: `ST_DROP` issues `MOVE_DOWN` every 2 cycles (`ST_DROP_WAIT` in between) until `CAN_MOVE_DOWN = '0'`, then locks: at most 40 cycles. **Start**: `ST_PLAYING` <-> `ST_PAUSED` at once; in pause no command is issued and other presses are forgotten; `GAMEPAD_ON = '0'` also resumes. A restart empties the hold |
| `Row_check` | FSM `IDLE / CHECKING_ROW / WAIT_ROW_REMOVAL`. Starts at row 19 after each lock. Complete row: `REMOVE_ROW`, one wait cycle, check the **same** row again. Otherwise move up one row; after row 0, back to `IDLE`. Duration: 20 cycles + 2 per removed row |
| `random_generator` (`Random_Shape`) | free-running LFSR; `random_piece` is sampled into `next_piece` when `NEW_PIECE` is issued, and the piece that spawns is the previous `next_piece` (one piece of look-ahead for the preview) |
| `Score_counter` | `Row_check` counts its `REMOVE_ROW` pulses (at most 4) and pulses `check_done` when it returns to `IDLE`. For 1/2/3/4 rows, 1/3/5/8 is added to the hundreds digit with BCD carry (100/300/500/800 points); stops at 999900. Back to 0 in `ST_RESTART` and on reset |

Reset state: `ST_PLAYING`, all pulses `'0'`, `NEW_PIECE_TYPE = PIECE_T`, `NEXT_PIECE_TYPE = PIECE_T`, score 0, nothing held, row check
`IDLE` at row 19, no spawn check pending (the reset piece starts falling at once).

### 4.3 `Tetris_Datapath` (`Tetris_Datapath.vhd`)

| Port | Dir | Type | Width | Peer |
|---|---|---|---|---|
| `CLOCK`, `RESET_N` | in | `std_logic` | 1 each | top |
| `CLEAR`, `MOVE_DOWN`, `MOVE_LEFT`, `MOVE_RIGHT`, `ROTATE`, `MERGE`, `REMOVE_ROW`, `NEW_PIECE` | in | `std_logic` | 1 each | Controller |
| `NEW_PIECE_TYPE` | in | `piece_type` | 43 | Controller |
| `ROW_INDEX` | in | `integer range 0 to 19` | 5 | Controller |
| `CAN_MOVE_LEFT`, `CAN_MOVE_RIGHT`, `CAN_MOVE_DOWN`, `CAN_ROTATE` | out | `std_logic` | 1 each | Controller, combinational |
| `PIECE_OVERLAPS` | out | `std_logic` | 1 | Controller (spawn check), combinational; also used inside the Datapath by `CellQuery` |
| `ROW_IS_COMPLETE` | out | `std_logic` | 1 | Controller, combinational on `ROW_INDEX` |
| `QUERY_CELL` | in | `block_pos_type` | 9 | View |
| `CELL_CONTENT` | out | `board_cell_type` | 8 | View, combinational on `QUERY_CELL` |

| Process | Behaviour |
|---|---|
| `Board_rtl` | `board : board_type` registers. Priority `CLEAR` > `REMOVE_ROW` > `MERGE`. `REMOVE_ROW`: rows `1 .. ROW_INDEX` take the row above, row 0 is emptied. `MERGE`: the 4 cells of the falling piece become filled with its shape. Reset and `CLEAR` empty the board (`filled` only) |
| `FallingPiece_RTL` | `falling_piece : piece_type` registers. Never stored in the board before `MERGE`. `NEW_PIECE` loads `Spawn_position(NEW_PIECE_TYPE)`, else `next_falling_piece`. Reset loads `Spawn_position(PIECE_SQUARE)` |
| `NextFallingPiece` (comb.) | priority `MOVE_DOWN` > `ROTATE` > `MOVE_LEFT` > `MOVE_RIGHT`; computed in a wider range and applied only if the whole piece stays inside the board; the square never rotates |
| `RotatedBlocks` (comb.) | clockwise about block 0: `col' = pc - (row - pr)`, `row' = pr + (col - pc)` |
| `CanMove_Signals` (comb.) | per block: wall / floor, or the neighbouring cell filled -> flag `'0'`. `CAN_ROTATE`: every rotated block inside the board and on an empty cell; always `'0'` for the square. `PIECE_OVERLAPS`: `'1'` when a block of the falling piece is on a filled board cell (only a spawn onto the stack can cause it) |
| `AffectedByMerge` (comb.) | 10 x 20 mask of the falling piece's cells |
| `RowCheck` (comb.) | AND of `filled` across row `ROW_INDEX` |
| `CellQuery` (comb.) | `board.cells(QUERY_CELL)` (200:1 mux), replaced by `filled = '1'` and the falling piece's shape when one of its 4 blocks is at `QUERY_CELL`. A piece that overlaps the board (`PIECE_OVERLAPS = '1'`, blocked spawn) is not shown, so it never covers the stack |

All `CAN_*` flags and `ROW_IS_COMPLETE` are valid one cycle after a command is applied
(they depend only on registers), which is before the Controller next looks at them.

### 4.4 `Tetris_View` (`Tetris_View.vhd`)

| Port | Dir | Type | Width | Peer |
|---|---|---|---|---|
| `CLOCK`, `RESET_N`, `PIXEL_TICK` | in | `std_logic` | 1 each | top |
| `PIXEL_X` | in | `integer range 0 to 799` | 10 | `VGA_Timing` |
| `PIXEL_Y` | in | `integer range 0 to 524` | 10 | `VGA_Timing` |
| `ACTIVE` | in | `std_logic` | 1 | `VGA_Timing` |
| `QUERY_CELL` | out | `block_pos_type` | 9 | Datapath (from registers) |
| `CELL_CONTENT` | in | `board_cell_type` | 8 | Datapath |
| `GAME_OVER` | in | `std_logic` | 1 | Controller |
| `NEXT_PIECE` | in | `piece_type` | 43 | Controller (`NEXT_PIECE_TYPE`) |
| `SCORE` | in | `score_type` | 24 | Controller |
| `PAUSED` | in | `std_logic` | 1 | Controller; default `'0'` |
| `HOLD_PIECE`, `HOLD_VALID` | in | `piece_type`, `std_logic` | 43, 1 | Controller; default none held |
| `COLOR` | out | `color_type` | 12 | top, registered, one pixel after `PIXEL_X` / `PIXEL_Y` |

Pixel by pixel, no framebuffer and no redraw request: each frame shows the current
board. Per axis a cell counter and a sub-pixel counter (0..19) follow the beam and are
loaded with the values of the next pixel, so `QUERY_CELL` is stable for the whole pixel
(2 clocks) before `COLOR` is registered. No divider.

Geometry: `LEFT_MARGIN = 8`, `TOP_MARGIN = 8`, `BLOCK_SIZE = 20`, `BLOCK_SPACING = 1`.

- Black background.
- 1-pixel outline from (8, 8) to (208, 408) inclusive: red, white while `GAME_OVER = '1'`.
- Cell (c, r), when filled: `Lookup_color(shape)` from (8 + 20c + 1, 8 + 20r + 1) to
  (8 + 20c + 19, 8 + 20r + 19) inclusive (19 x 19 blocks, 1-pixel gaps).

Side panel (Step 14), left edge `PANEL_LEFT = 240`, followed by its own counters
(preview cell and sub-pixel, text character 0..5 and sub-pixel 0..11, text line and
line sub-pixel 0..15), loaded the same way:

- "NEXT" at (240, 8), white.
- Next-piece box: 4 x 4 cells of 20 px, outline from (240, 32) to (320, 112) in the
  board outline colour (red, white during game over). The piece is drawn with the
  board's 19 x 19 blocks in `Lookup_color(shape)`, shifted inside the box: stick one
  column right, square one column right and one row down, the others one row down.
- "SCORE" at (240, 136), white; the 6 digits at (240, 160), yellow, most significant
  first, leading zeros shown.
- "HOLD" at (240, 200), white; hold box from (240, 224) to (320, 304), drawn like the
  next-piece box, empty while `HOLD_VALID = '0'` (Step 13). Both boxes share the same
  counters; `p_is_hold` tells which one the beam is on.
- "PAUSE" at (240, 328), white, only while `PAUSED = '1'` (Step 13).
- Text: `FONT` glyphs drawn at 2x (10 x 14 px), one character every 12 px.

### 4.5 `VGA_Timing` (`VGA_Timing.vhd`)

| Generic | Default |
|---|---|
| `H_VISIBLE`, `H_FRONT_PORCH`, `H_SYNC_LEN`, `H_BACK_PORCH` | 640, 16, 96, 48 (800 per line) |
| `V_VISIBLE`, `V_FRONT_PORCH`, `V_SYNC_LEN`, `V_BACK_PORCH` | 480, 10, 2, 33 (525 per frame) |
| `H_SYNC_ACTIVE`, `V_SYNC_ACTIVE` | `'0'` (negative syncs) |

| Port | Dir | Type | Width | Meaning |
|---|---|---|---|---|
| `CLOCK`, `RESET_N`, `PIXEL_TICK` | in | `std_logic` | 1 each | advances one pixel per tick |
| `H_SYNC`, `V_SYNC` | out | `std_logic` | 1 each | registered |
| `ACTIVE` | out | `std_logic` | 1 | registered, `'1'` inside the visible area |
| `PIXEL_X` | out | `integer range 0 to 799` | 10 | registered |
| `PIXEL_Y` | out | `integer range 0 to 524` | 10 | registered |

Counters run visible area first (x 0..639, y 0..479), then front porch, sync, back
porch. All outputs describe the same pixel and change together on the tick.

### 4.6 `Synchroniser` (`Synchroniser.vhd`)

Generic `WIDTH`. Ports `CLOCK`, `D(WIDTH-1 downto 0)` (asynchronous), `Q` (synchronised,
2 clocks later). Two flip-flops per bit, no reset, marked for Quartus's synchroniser
identification.

### 4.7 `Random_Shape` (`Random_Shape.vhd`)

Generic `SEED` (16 bits, non-zero, default `X"ACE1"`). Ports `CLOCK`, `RESET_N`,
`SHAPE : integer range 0 to 6`, `STATE : std_logic_vector(15 downto 0)` (for
testbenches). 16-bit Fibonacci LFSR x^16 + x^14 + x^13 + x^11 + 1, one shift per
clock; bits (10, 5, 0) form 0..7, a 7 is rejected (`SHAPE` keeps its value).
`Tetris_Controller` maps 0..6 to T, SQUARE, STICK, L, LR, DOG_L, DOG_R.

### 4.8 `Input_Unit` (`Input_Unit.vhd`)

| Port | Dir | Type | Width | Peer |
|---|---|---|---|---|
| `CLOCK`, `RESET_N`, `TIME_10MS`, `GAMEPAD_ON` | in | `std_logic` | 1 each | top (`GAMEPAD_ON` already synchronised) |
| `KEY` | in | `std_logic_vector(3 downto 0)` | 4 | pins, active low |
| `GAMEPAD_DATA` / `GAMEPAD_CLK`, `GAMEPAD_LOAD_N` | in / out | `std_logic` | 1 each | pins |
| `BUTTON_LEFT`, `_RIGHT`, `_DOWN`, `_ROTATE`, `_DROP`, `_HOLD`, `_START` | out | `std_logic` | 1 each | Controller, levels |
| `REPEAT_LEFT`, `REPEAT_RIGHT` | out | `std_logic` | 1 each | Controller, pulses, gamepad only |

`KEY` and `GAMEPAD_DATA` go through a `Synchroniser`. `GAMEPAD_ON` selects the source of
an 8-bit vector: 0 left (74HC165 D7), 1 right (D6), 2 down (D5), 3 drop (D4), 4 rotate
(D3), 5 hold (D2), 6 start (D1), 7 spare (D0, not used). Right is not repeated while
left is held. Its generics are those of the two blocks below.

- **`Shift_Reader`**: generics `STEP_CYCLES = 50` (1 us), `SCAN_STEPS = 1000` (1 ms).
  Moore FSM `IDLE / LOAD / SAMPLE / SHIFT`: `LOAD_N` low for 1 us, then 8 times sample
  `DATA` (clock low, 1 us) and shift (clock high, 1 us). `BUTTONS` is updated once per
  scan, all bits together. `LOAD_N` and `SHIFT_CLK` are registered.
- **`Auto_Repeat`**: generics `DELAY_TICKS = 20`, `PERIOD_TICKS = 5`. FSM `RELEASED /
  WAIT_DELAY / REPEATING`: a pulse at the press, one after 200 ms, then every 50 ms.

## 5. Inputs and outputs on the board

| Control | Function |
|---|---|
| KEY3 | left (one column per 100 ms while held) |
| KEY2 | faster fall (one row per 100 ms while held) |
| KEY1 | right |
| KEY0 | rotate clockwise, once per press (at the next 100 ms move pulse); holding it does not repeat |
| any KEY, during game over | restart (a new press) |
| SW15 | up = gamepad, down = KEY buttons |
| gamepad | see the README; the moves act within about 10 ms |
| SW17 | up = reset (game restarts with a square), down = run |
| SW16 | up = test pattern (colour bars, white frame, checkerboard), down = game |
| VGA connector | 640 x 480 @ 60 Hz |

Pin assignments (`Tetris_DE2_70.qsf`, checked against the DE2-70 user manual):

| Signal | Pins (bit 9 or highest first) |
|---|---|
| `CLOCK_50` | AD15 |
| `KEY[3..0]` | U29, U30, T28, T29 |
| `SW[17..0]` | L8, L7, L4, L5, T9, U9, V10, W5, AE27, AD24, AD25, AC23, AC24, AC26, AC27, AB25, AB26, AA23 |
| `GAMEPAD_DATA`, `GAMEPAD_CLK`, `GAMEPAD_LOAD_N` | J24, L22, L21 = GPIO_0 header (J4) pins 31, 33, 35 |
| `VGA_R[9..0]` | G20, E20, F20, H20, G21, H21, D22, E22, E23, D23 |
| `VGA_G[9..0]` | A14, B14, B13, C13, A12, B12, C12, A11, B11, A10 |
| `VGA_B[9..0]` | D19, C19, A19, B19, B18, C18, B17, A17, C16, B16 |
| `VGA_CLK`, `VGA_BLANK_N`, `VGA_SYNC_N` | D24, C15, B15 |
| `VGA_HS`, `VGA_VS` | J19, H19 |

SW7 (AD25) is also the nCEO configuration pin; the `.qsf` releases it as a regular I/O
after configuration. The VGA outputs use `FAST_OUTPUT_REGISTER`.

## 6. Piece constants (block 0 = pivot)

Coordinates are (col, row) before the spawn offset of +3 columns.

| Constant | Shape | Blocks (pivot first) | Colour |
|---|---|---|---|
| `PIECE_T` | `SHAPE_T` | (1,0) (0,0) (2,0) (1,1) | yellow |
| `PIECE_SQUARE` | `SHAPE_SQUARE` | (0,0) (1,0) (0,1) (1,1) | magenta, never rotates |
| `PIECE_STICK` | `SHAPE_STICK` | (0,1) (0,0) (0,2) (0,3) | orange |
| `PIECE_L` | `SHAPE_L_L` | (1,0) (0,0) (2,0) (0,1) | cyan |
| `PIECE_LR` | `SHAPE_L_R` | (1,0) (0,0) (2,0) (2,1) | cyan |
| `PIECE_DOG_L` | `SHAPE_DOG_L` | (1,0) (1,1) (2,0) (0,1) | green |
| `PIECE_DOG_R` | `SHAPE_DOG_R` | (1,0) (1,1) (0,0) (2,1) | green |

## 7. Project files

| File | Role |
|---|---|
| `Tetris_DE2_70.qpf`, `.qsf` | Quartus 13.0 SP1 project; device EP2C70F896C6, top `Tetris_DE2_70`, VHDL-1993, output in `output_files/` |
| `Tetris_DE2_70.sdc` | timing constraints (section 3) |
| `vga_package.vhd`, `tetris_package.vhd` | shared types |
| `Synchroniser.vhd`, `VGA_Timing.vhd`, `Random_Shape.vhd` | building blocks |
| `Input_Unit.vhd`, `Shift_Reader.vhd`, `Auto_Repeat.vhd` | player inputs |
| `Tetris_Controller.vhd`, `Tetris_Datapath.vhd`, `Tetris_View.vhd` | game |
| `Tetris_DE2_70.vhd` | top level |
| `sim/` | GHDL testbenches (`bash sim/run_all.sh`), reference model `tb_tetris_model.vhd`, 74HC165 model `hc165_model.vhd` |
| `legacy/` | retired files of the DE1 design, not compiled |
