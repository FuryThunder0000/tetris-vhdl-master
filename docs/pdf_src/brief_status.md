# Status of this brief (1 January 2027)

The brief on the previous pages is the original text, unchanged. This part says what was decided, what was done differently and what is left. It describes branch `main`; the full record is `docs/MIGRATION.md`.

## Answers to the open questions

1. **Resolution:** standard 640x480 at 60 Hz.
2. **Name:** the top level and the project are renamed `Tetris_DE2_70`.
3. **25 MHz pixel clock:** a toggle flip-flop on the 50 MHz clock, used as a clock enable. No PLL.
4. **Buttons:** KEY3 left, KEY2 down, KEY1 right, KEY0 rotate; SW17 reset, SW16 test pattern, SW15 gamepad. Gamepad on the GPIO_0 header: DATA pin 31, CLK pin 33, LOAD pin 35. Bit order: left, right, down, drop, rotate, hold, start, spare.
5. **Square piece:** it does not rotate.

## Steps

- **Steps 0 to 12:** done. The Step 12 version has run on the board.
- **Step 13 (gamepad):** the logic is done and tested in simulation with a model of the 74HC165. The gamepad works on the board: its seven used buttons do their action and its signals were measured. Still to do: the rest of the checklist (`docs/BOARD_TEST.md`).
- **Step 14 (extras):** score and next piece are done. Speed levels are not done.
- **Step 15 (verification):** done. 14 self-checking testbenches (15 runs) pass; the frame dumps and the README instructions are in place.

## What differs from the brief

- **Rotation** acts once per press, not at every `move_time` while the button is held (Step 6 asked for no edge detection). On the board it could not be controlled otherwise.
- **Game over** also happens when a new piece spawns on top of existing blocks, even if it could still fall (Step 11 only tested `CAN_MOVE_DOWN`).
- **Score and next piece** are drawn on the VGA screen. The 7-segment displays are not used, and the LCD messages were dropped.
- **Step 14 was done before Step 13.**
- **Hard drop, hold and pause** were added with the gamepad. They are not in the brief.
- **With the gamepad**, every move is done within 10 ms of the press, not only left and right.
- **HSYNC and VSYNC** are delayed by 60 ns to match the ADV7123 converter.

## Definition of done

- **Clean compile for EP2C70F896C6:** yes, with Quartus II 13.0 SP1. 6,282 logic elements (9 %), Fmax 68.2 MHz for 50 MHz, setup slack 5.34 ns. No SRAM, framebuffer, `REDRAW` or 100 MHz clock left.
- **Playable with the KEY buttons:** yes.
- **Interface document matches the code:** yes (`docs/INTERFACE.md`).
- **All testbenches pass:** yes.
- **Summary of changes:** `README.md` and `docs/MIGRATION.md`; the retired files are in `legacy/`.
