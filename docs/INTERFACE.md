# Interface reference (baseline, before migration)

Derived from the source on branch `main` (commit `fe33d16`), not from older documentation.
This file describes the design **as it is today** (DE1, framebuffer video). It will be
updated at the end of the migration (Step 12) to describe the DE2-70 design.

Bit widths for integer and record types are the widths Quartus infers from the ranges.

## 1. Shared types

### `vga_package` (`vga_package.vhd`)

| Name | Definition | Width |
|---|---|---|
| `color_type` | `std_logic_vector(11 downto 0)`; R = 11..8, G = 7..4, B = 3..0 | 12 |
| `xy_coord_type` | `integer range 0 to 512` | 10 |
| `COLOR_BLACK` .. `COLOR_MAGENTA` | 12-bit constants: BLACK 000, WHITE FFF, RED F00, ORANGE F80, GREEN 0F0, BLUE 00F, YELLOW FF0, CYAN 0FF, MAGENTA F0F | 12 |

### `tetris_package` (`tetris_package.vhd`)

| Name | Definition | Width |
|---|---|---|
| `BOARD_COLUMNS`, `BOARD_ROWS`, `BLOCKS_PER_PIECE` | 10, 20, 4 | constants |
| `shape_type` | enum `SHAPE_T, SHAPE_SQUARE, SHAPE_STICK, SHAPE_L_L, SHAPE_L_R, SHAPE_DOG_L, SHAPE_DOG_R`, attribute `enum_encoding = "one-hot"` | 7 (one-hot) |
| `board_cell_type` | record `filled : std_logic; shape : shape_type` | 8 |
| `board_cell_array` | 2-D array `(col, row)` of `board_cell_type`, unconstrained | - |
| `board_type` | record `cells : board_cell_array(0 to 9, 0 to 19)` | 200 x 8 = 1600 |
| `block_pos_type` | record `col : integer range 0 to 9; row : integer range 0 to 19` | 4 + 5 = 9 |
| `block_pos_array` | array of `block_pos_type`, unconstrained | - |
| `piece_type` | record `shape : shape_type; blocks : block_pos_array(0 to 3)` | 7 + 36 = 43 |
| `PIECE_T`, `PIECE_SQUARE`, `PIECE_STICK`, `PIECE_L`, `PIECE_LR`, `PIECE_DOG_L`, `PIECE_DOG_R` | piece constants, block 0 used as rotation pivot (see section 4) | - |
| `Lookup_color(shape)` | function `shape_type -> color_type`: T yellow, SQUARE magenta, STICK orange, L_L/L_R cyan, DOG_L/DOG_R green | - |

## 2. Clocks and reset

| Net | Source | Frequency | Used by |
|---|---|---|---|
| `CLOCK_50` | board oscillator pin | 50 MHz | `PLL.inclk0`, `reset_sync` process |
| `clock_vga` | `PLL.c0` (multiply 2, divide 1) | 100 MHz | `VGA_Framebuffer` and, inside it, `VGA_Timing` and `VGA_RAMDAC` |
| `clock` | `PLL.c1` (multiply 1, divide 1) | 50 MHz | `Tetris_Controller`, `Tetris_Datapath`, `Tetris_View`, `timegen` process |
| `RESET_N` | `SW(9)` through 2 flip-flops clocked by `CLOCK_50` | - | asynchronous active-low reset of every process in both PLL domains |

Notes:
- The PLL compensates `c0` (`compensate_clock => "CLK0"`). The reset synchroniser runs on
  the raw `CLOCK_50`, not on either PLL output, so `RESET_N` is asynchronous to both
  domains it resets.
- `VGA_Timing` divides `clock_vga` by `CLOCK_DIV = 4`: pixel rate 25 MHz.
- Commands from `Tetris_View` (50 MHz) to `VGA_Framebuffer` (100 MHz) cross between two
  related PLL clocks with no synchroniser; this relies on the 2:1 phase-locked ratio.

## 3. Entities

Direction is from the entity's point of view.

### 3.1 `Tetris_DE1` (top, `Tetris_DE1.vhd`)

| Port | Dir | Type | Width | Pin use |
|---|---|---|---|---|
| `CLOCK_50` | in | `std_logic` | 1 | 50 MHz oscillator |
| `KEY` | in | `std_logic_vector(3 downto 0)` | 4 | push buttons, active low: KEY3 left, KEY2 right, KEY1 down (fast fall), KEY0 rotate |
| `SW` | in | `std_logic_vector(9 downto 9)` | 1 | SW9 = `RESET_N` (switch low = reset) |
| `VGA_R`, `VGA_G`, `VGA_B` | out | `std_logic_vector(3 downto 0)` | 4 each | DE1 resistor DAC |
| `VGA_HS`, `VGA_VS` | out | `std_logic` | 1 each | sync, active low |
| `SRAM_ADDR` | out | `std_logic_vector(17 downto 0)` | 18 | framebuffer SRAM |
| `SRAM_DQ` | inout | `std_logic_vector(15 downto 0)` | 16 | framebuffer SRAM |
| `SRAM_CE_N`, `SRAM_OE_N`, `SRAM_WE_N`, `SRAM_UB_N`, `SRAM_LB_N` | out | `std_logic` | 1 each | framebuffer SRAM |

Internal processes:
- `reset_sync` (`CLOCK_50`): `reset_sync_reg <= SW(9); RESET_N <= reset_sync_reg`.
- `timegen` (`clock`, async `RESET_N`): counter 0..499 999, one-cycle `time_10ms` pulse
  every 500 000 cycles = 10 ms at 50 MHz.

Top-level signal connectivity:

| Signal | Type | Driver | Consumers |
|---|---|---|---|
| `clock_vga` | `std_logic` | `PLL.c0` | `VGA_Framebuffer.CLOCK` |
| `clock` | `std_logic` | `PLL.c1` | Controller, Datapath, View, `timegen` |
| `RESET_N` | `std_logic` | `reset_sync` | all entities, `timegen` |
| `time_10ms` | `std_logic` | `timegen` | `Tetris_Controller.TIME_10MS` |
| `not KEY(3..0)` | `std_logic` | top (inversion in port map) | `Tetris_Controller.BUTTON_LEFT/RIGHT/DOWN/ROTATE` |
| `can_move_left`, `can_move_right`, `can_move_down`, `can_rotate` | `std_logic` | Datapath | Controller |
| `row_is_complete` | `std_logic` | Datapath | Controller |
| `row_index` | `integer 0..19` | Controller | Datapath |
| `clear`, `move_left`, `move_right`, `move_down`, `rotate`, `merge`, `remove_row`, `new_piece` | `std_logic` | Controller | Datapath |
| `new_piece_type` | `piece_type` | Controller | Datapath |
| `redraw` | `std_logic` | Controller | View |
| `query_cell` | `block_pos_type` | View | Datapath |
| `query_cell_content` | `board_cell_type` | Datapath | View (`CELL_CONTENT`) |
| `fb_clear`, `fb_draw_rect`, `fb_fill_rect`, `fb_draw_line`, `fb_flip` | `std_logic` | View | Framebuffer |
| `fb_color` | `color_type` | View | Framebuffer |
| `fb_x0`, `fb_y0`, `fb_x1`, `fb_y1` | `xy_coord_type` | View | Framebuffer |
| `fb_ready` | `std_logic` | Framebuffer | View |

### 3.2 `Tetris_Controller` (`Tetris_Controller.vhd`), clock `clock` (50 MHz)

| Port | Dir | Type | Width | Peer |
|---|---|---|---|---|
| `CLOCK` | in | `std_logic` | 1 | `clock` |
| `RESET_N` | in | `std_logic` | 1 | top |
| `TIME_10MS` | in | `std_logic` | 1 | top `timegen` |
| `BUTTON_LEFT`, `BUTTON_RIGHT`, `BUTTON_DOWN`, `BUTTON_ROTATE` | in | `std_logic` | 1 each | top (`not KEY(n)`, active high, not synchronised) |
| `CAN_MOVE_LEFT`, `CAN_MOVE_RIGHT`, `CAN_MOVE_DOWN`, `CAN_ROTATE` | in | `std_logic` | 1 each | Datapath |
| `ROW_IS_COMPLETE` | in | `std_logic` | 1 | Datapath |
| `CLEAR` | out | `std_logic` | 1 | Datapath (constant `'0'`) |
| `MOVE_DOWN`, `MOVE_LEFT`, `MOVE_RIGHT`, `ROTATE`, `MERGE`, `NEW_PIECE` | out | `std_logic` | 1 each | Datapath, registered one-cycle pulses |
| `REMOVE_ROW` | out | `std_logic` | 1 | Datapath, registered pulse |
| `ROW_INDEX` | out | `integer range 0 to 19` | 5 | Datapath (= `row_check_counter`) |
| `NEW_PIECE_TYPE` | out | `piece_type` | 43 | Datapath, registered, loaded with `NEW_PIECE` |
| `REDRAW` | out | `std_logic` | 1 | View, registered pulse |

Internal behaviour:
- `TimedFall`: `move_piece_down` pulse every `fall_speed` `TIME_10MS` ticks. `fall_speed`
  is already a signal: 10 when `BUTTON_DOWN = '1'`, else 50.
- `TimedMove`: `move_time` pulse every `MOVEMENT_SPEED = 20` ticks (200 ms).
- `Controller_RTL`: on `move_piece_down`: `MOVE_DOWN` (+`REDRAW`) if `CAN_MOVE_DOWN`,
  else `MERGE` + `NEW_PIECE` + `row_check_req`. Else on `move_time`, priority
  rotate > left > right, each gated by its `CAN_*` flag, each with `REDRAW`.
  `row_check_ack` also produces `REDRAW`.
- `Row_check` FSM `IDLE / CHECKING_ROW / WAIT_ROW_REMOVAL`: starts at row 19, on a
  complete row pulses `REMOVE_ROW` and re-checks the same row after one wait cycle,
  otherwise decrements, ends at row 0 with `row_check_ack`.
- `rand_shape`: integer counter `rnd_count_r`, advanced on `TIME_10MS` or while any of
  left/right/rotate is held; mapped to a piece by a `with ... select`.

### 3.3 `Tetris_Datapath` (`Tetris_Datapath.vhd`), clock `clock` (50 MHz)

| Port | Dir | Type | Width | Peer |
|---|---|---|---|---|
| `CLOCK`, `RESET_N` | in | `std_logic` | 1 each | top |
| `CLEAR`, `MOVE_DOWN`, `MOVE_LEFT`, `MOVE_RIGHT`, `ROTATE`, `MERGE`, `REMOVE_ROW`, `NEW_PIECE` | in | `std_logic` | 1 each | Controller |
| `NEW_PIECE_TYPE` | in | `piece_type` | 43 | Controller |
| `ROW_INDEX` | in | `integer range 0 to 19` | 5 | Controller |
| `CAN_MOVE_LEFT`, `CAN_MOVE_RIGHT`, `CAN_MOVE_DOWN`, `CAN_ROTATE` | out | `std_logic` | 1 each | Controller, combinational |
| `ROW_IS_COMPLETE` | out | `std_logic` | 1 | Controller, combinational on `ROW_INDEX` |
| `QUERY_CELL` | in | `block_pos_type` | 9 | View |
| `CELL_CONTENT` | out | `board_cell_type` | 8 | View, combinational on `QUERY_CELL` |

Internal state and processes:
- `board : board_type` (registers). `Board_rtl` priority: `CLEAR` > `REMOVE_ROW` > `MERGE`.
  `REMOVE_ROW`: rows `1..ROW_INDEX` take the row above, row 0 is emptied (only
  `filled` is cleared). `MERGE`: cells under the 4 falling-piece blocks become filled with
  the piece shape. Reset clears `filled` only.
- `falling_piece : piece_type` (registers). `NEW_PIECE` loads `NEW_PIECE_TYPE` with
  columns offset by `BOARD_COLUMNS/2 - 2 = 3`; otherwise takes `next_falling_piece`.
  Reset loads `PIECE_SQUARE` **without** the column offset.
- `NextFallingPiece` (comb.): priority `MOVE_DOWN` > `ROTATE` > `MOVE_LEFT` > `MOVE_RIGHT`.
  Rotation about block 0: `col' = pc - (row - pr)`, `row' = pr + (col - pc)`.
- `CanMove_Signals` (comb.): per block, wall/floor check and neighbour `filled` check.
  `CAN_ROTATE` is hard-wired to `'1'` (TODO in the code).
- `AffectedByMerge` (comb.): 10x20 mask of falling-piece cells.
- `RowCheck` (comb.): AND of `filled` across row `ROW_INDEX`.
- `CellQuery` (comb.): `board.cells(QUERY_CELL)` (200:1 mux), overridden with
  `filled = '1'` and the falling-piece shape when any of the 4 blocks equals `QUERY_CELL`.
  The falling piece is never written into `board` before `MERGE`.

### 3.4 `Tetris_View` (`Tetris_View.vhd`), clock `clock` (50 MHz)

| Port | Dir | Type | Width | Peer |
|---|---|---|---|---|
| `CLOCK`, `RESET_N` | in | `std_logic` | 1 each | top |
| `REDRAW` | in | `std_logic` | 1 | Controller |
| `FB_READY` | in | `std_logic` | 1 | Framebuffer |
| `FB_CLEAR`, `FB_DRAW_RECT`, `FB_DRAW_LINE`, `FB_FILL_RECT`, `FB_FLIP` | out | `std_logic` | 1 each | Framebuffer, registered pulses (`FB_DRAW_LINE` never asserted) |
| `FB_COLOR` | out | `color_type` | 12 | Framebuffer |
| `FB_X0`, `FB_Y0`, `FB_X1`, `FB_Y1` | out | `xy_coord_type` | 10 each | Framebuffer |
| `QUERY_CELL` | out | `block_pos_type` | 9 | Datapath (registered `query_cell_r`) |
| `CELL_CONTENT` | in | `board_cell_type` | 8 | Datapath |

Behaviour: FSM `IDLE / WAIT_FOR_READY / DRAWING` with substates
`CLEAR_SCENE / DRAW_BOARD_OUTLINE / DRAW_BOARD_BLOCKS / FLIP_FRAMEBUFFER`, started by `REDRAW`.
Geometry: `LEFT_MARGIN = 8`, `TOP_MARGIN = 8`, `BLOCK_SIZE = 20`, `BLOCK_SPACING = 1`.
- Background black (full-screen clear).
- Red rectangle outline from (8, 8) to (208, 408) inclusive.
- Cell (c, r) filled with `Lookup_color(shape)` from
  (8 + 20c + 1, 8 + 20r + 1) to (8 + 20c + 19, 8 + 20r + 19) inclusive:
  19 x 19 px blocks, gap lines at x = 8 + 20k and y = 8 + 20k (the outer gap lines are
  the red border).

### 3.5 `VGA_Framebuffer` (`VGA_FrameBuffer.vhd`), clock `clock_vga` (100 MHz). Retired by the plan

Generics: `SCREEN_WIDTH = 512`, `SCREEN_HEIGHT = 480`, `COLOR_DEPTH = 12`.

| Port | Dir | Type | Width |
|---|---|---|---|
| `CLOCK`, `RESET_N` | in | `std_logic` | 1 each |
| `CLEAR`, `DRAW_RECT`, `DRAW_LINE`, `FILL_RECT`, `FLIP` | in | `std_logic` | 1 each |
| `COLOR` | in | `color_type` | 12 |
| `X0`, `Y0`, `X1`, `Y1` | in | `xy_coord_type` | 10 each |
| `READY` | out | `std_logic` | 1 (combinational) |
| `VGA_R`, `VGA_G`, `VGA_B` | out | `std_logic_vector(3 downto 0)` | 4 each |
| `VGA_HS`, `VGA_VS` | out | `std_logic` | 1 each |
| `SRAM_*` | out / inout | as top level | 18 / 16 / 1 |

Instantiates `VGA_Timing` and `VGA_RAMDAC`. Double-buffered: buffer flip on the next
`V_SYNC` low after `FLIP`.

### 3.6 `VGA_RAMDAC` (`VGA_RAMDAC.vhd`), clock `clock_vga` (100 MHz). Retired by the plan

Generics `FB_WIDTH = 512`, `FB_HEIGHT = 480`, `FB_DEPTH = 12`.

| Port | Dir | Type | Width |
|---|---|---|---|
| `CLOCK`, `RESET_N` | in | `std_logic` | 1 each |
| `BUFFER_INDEX` | in | `std_logic` | 1 |
| `WR_X`, `WR_Y`, `RD_X`, `RD_Y` | in | `std_logic_vector(10 downto 0)` | 11 each |
| `WR_COLOR` | in | `std_logic_vector(FB_DEPTH-1 downto 0)` | 12 |
| `WR_REQ`, `RD_REQ` | in | `std_logic` | 1 each |
| `WR_ACK`, `RD_ACK` | out | `std_logic` | 1 each (combinational) |
| `RD_COLOR` | out | `std_logic_vector(FB_DEPTH-1 downto 0)` | 12 |
| `SRAM_*` | out / inout | as top level | |

Pixels are stored as 8 bits (R3 G2 B3); buffer 0 in the low byte, buffer 1 in the high
byte of each SRAM word; address = `y(8..0) & x(8..0)`. Reads have priority over writes.

### 3.7 `VGA_Timing` (`VGA_Timing.vhd`), clock `clock_vga` (100 MHz)

| Generic | Default |
|---|---|
| `CLOCK_DIV` | 4 (100 MHz / 4 = 25 MHz pixel) |
| `H_DISP`, `H_FRONT_PORCH`, `H_SYNC_LEN`, `H_BACK_PORCH` | 512, 80, 96, 112 (total 800) |
| `V_DISP`, `V_FRONT_PORCH`, `V_SYNC_LEN`, `V_BACK_PORCH` | 480, 11, 2, 34 (total 527) |

| Port | Dir | Type | Width | Meaning |
|---|---|---|---|---|
| `CLOCK`, `RESET_N` | in | `std_logic` | 1 each | |
| `H_SYNC`, `V_SYNC` | out | `std_logic` | 1 each | active low, combinational from state |
| `BLANK` | out | `std_logic` | 1 | `'1'` outside the active area (blanking flag, not "active") |
| `PIXEL_STROBE` | out | `std_logic` | 1 | one 100 MHz cycle per pixel in the active area |
| `PIXEL_X`, `PIXEL_Y` | out | `std_logic_vector(10 downto 0)` | 11 each | |

FSM per axis `FRONT_PORCH / SYNC / BACK_PORCH / DATA`, timing order per line is
front porch, sync, back porch, data.

### 3.8 `PLL` (`PLL.vhd`, generated ALTPLL, Quartus 10.1)

| Port | Dir | Type | Notes |
|---|---|---|---|
| `inclk0` | in | `std_logic` | 50 MHz |
| `c0` | out | `std_logic` | 100 MHz |
| `c1` | out | `std_logic` | 50 MHz |

## 4. Piece constants (block 0 = pivot)

All 7 constants have exactly 4 blocks. Coordinates are (col, row) before the spawn offset of +3 columns.

| Constant | Shape | Blocks (0 = pivot first) | Pivot position |
|---|---|---|---|
| `PIECE_T` | `SHAPE_T` | (1,0) (0,0) (2,0) (1,1) | centre of the bar |
| `PIECE_SQUARE` | `SHAPE_SQUARE` | (0,0) (1,0) (0,1) (1,1) | a corner: rotation moves the square |
| `PIECE_STICK` | `SHAPE_STICK` | (0,1) (0,0) (0,2) (0,3) | second block of the vertical bar |
| `PIECE_L` | `SHAPE_L_L` | (1,0) (0,0) (2,0) (0,1) | centre of the bar |
| `PIECE_LR` | `SHAPE_L_R` | (1,0) (0,0) (2,0) (2,1) | centre of the bar |
| `PIECE_DOG_L` | `SHAPE_DOG_L` | (1,0) (1,1) (2,0) (0,1) | top middle |
| `PIECE_DOG_R` | `SHAPE_DOG_R` | (1,0) (1,1) (0,0) (2,1) | top middle |

## 5. Project files

| File | Role |
|---|---|
| `Tetris_DE1.qpf` | project, revision `Tetris_DE1`, Quartus 10.1 |
| `Tetris_DE1.qsf` | device `EP2C20F484C7`, top `Tetris_DE1`, full DE1 pin list (278 location assignments), file list below |
| `Tetris_DE1.sdc` | `create_clock` 20 ns on `CLOCK_50`, `derive_pll_clocks -use_tan_name` |
| `PLL.vhd`, `PLL.qip`, `PLL.ppf` | generated ALTPLL |
| `ram.qip` | empty, not referenced by the `.qsf` |
| `Tetris_DE1.srf` | message suppression file |
| `clean.bat` | deletes Quartus output |

`.qsf` VHDL file list: `VGA_RAMDAC.vhd`, `VGA_package.vhd`, `Tetris_View.vhd`,
`Tetris_Datapath.vhd`, `Tetris_Controller.vhd`, `tetris_package.vhd`, `PLL.vhd`,
`Tetris_DE1.vhd`, `VGA_Framebuffer.vhd`, `VGA_Timing.vhd`, plus `PLL.qip`.
