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
| D8 | `blank` is an "active display flag" | Old `BLANK = '1'` means blanking (outside the active area) | I will keep the old meaning (`blank = '1'` outside the active area, so `VGA_BLANK_N = not blank`) unless you prefer the opposite. |
| D9 | `CLEAR` exists | Controller ties `CLEAR <= '0'`; nothing ever clears the board | Step 11 drives it. |
| D10 | `NEW_PIECE_TYPE` | It is a full `piece_type` record (shape plus 4 block positions, 43 bits), not just a shape | Kept as is. |
| D11 | Buttons | `KEY` goes straight into the Controller with no synchroniser | Step 6 adds 2-flop synchronisers (the Step 13 `Synchroniser`). |
| D12 | `.qsf` file list | Case mismatches with the real file names: `VGA_package.vhd` vs `vga_package.vhd`, `VGA_Framebuffer.vhd` vs `VGA_FrameBuffer.vhd` (works on Windows only). References to missing files: `Tetris_DE1.dpf`, `../../Temp/testfpga2/signal_tap.stp`. `ram.qip` is empty and unreferenced. | Fixed in the Step 1 `.qsf` rewrite. |
| D13 | Portable VHDL | `'high` on scalar objects (`fall_speed'high`, `rnd_count_r'high`, `counter'high`) is accepted by Quartus but rejected by GHDL in every standard. Expressions in port maps (`not(KEY(3))`) need VHDL-2008. | Fixed in each file as it is touched. Simulation will use `--std=08`. |
| D14 | Square rotation | `PIECE_SQUARE` uses a corner as the pivot, so rotation moves the square by one cell | Open question 5. |
| D15 | Geometry "20 px cells with 1 px gap" | 19 x 19 px blocks on a 20 px pitch; gap lines at x = 8 + 20k and y = 8 + 20k; the red border lies on the outer gap lines (8..208, 8..408) | Step 2 reproduces this exactly. |

## Open questions (waiting for answers)

1. Resolution: keep the 512x480 active area or use 640x480?
2. Keep `Tetris_DE1` as the top-level and project name, or rename it?
3. 25 MHz pixel clock: toggle-flop divider on 50 MHz, or regenerate the PLL?
4. DE2-70 button, switch and gamepad header mapping, and where to take the pin file from.
5. Square rotation (Step 9).
