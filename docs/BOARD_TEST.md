# Board test (Step 12, task 33)

First run of the design on the DE2-70 and a VGA monitor. Work through the sections in
order: each one assumes the previous one passed. Note what you see in the "Result"
column (OK, or what was different) and send the table back; for anything not OK, a
photo of the screen helps more than a description.

## 0. What you need

- DE2-70 with its 12 V adapter and USB cable, a VGA monitor (any monitor that accepts
  640 x 480 @ 60 Hz, which is nearly all of them).
- The bitstream `output_files/Tetris_DE2_70.sof`. It is not stored in git: build it with
  Quartus II 13.0 SP1 (open `Tetris_DE2_70.qpf`, Processing > Start Compilation), or use
  the copy sent with this step.

## 1. Set up and program the FPGA (JTAG)

Steps from the DE2-70 user manual, section 5 ("Configuring the FPGA in JTAG Mode"):

1. Monitor on the board's VGA connector, USB cable on the **USB Blaster** port, 12 V
   adapter connected.
2. **RUN/PROG switch** (left edge of the board) on **RUN**. PROG is only for writing the
   EPCS16 flash, which this test does not do.
3. Switches: **SW17 down** (run), **SW16 up** (test pattern first). **SW15 down** (KEY
   buttons). The other switches are not used.
4. Power on. The board starts its factory demo; that is normal.
5. Program, either way:
   - Quartus: Tools > Programmer, Hardware Setup > USB-Blaster, Mode JTAG, Add File
     `output_files/Tetris_DE2_70.sof`, tick Program/Configure, Start.
   - Command line (PowerShell, from the project folder):

     ```powershell
     & "C:\altera\13.0sp1\quartus\bin\quartus_pgm.exe" -c USB-Blaster -m JTAG -o "p;output_files/Tetris_DE2_70.sof"
     ```

     If the cable is not found, `quartus_pgm -l` lists the cable names to use after `-c`.

The FPGA keeps the design until the power is turned off (JTAG does not write the flash).

## 2. Video: test pattern (SW16 up)

Expected image, 640 x 480:

- a white 1-pixel frame on all four edges of the picture;
- top half: ten vertical bars, 64 pixels wide, from left to right: **white, yellow,
  cyan, green, magenta, red, blue, orange, grey, black**;
- bottom half: black and white checkerboard of 32-pixel squares (the first row of
  squares, just under the bars, is half height).

| # | Check | Result |
|---|---|---|
| 2.1 | The monitor shows a picture (not "no signal" or "out of range"). Its info menu reports 640 x 480 at 60 Hz | |
| 2.2 | The white frame is visible on all four edges (if a side is missing, run the monitor's auto-adjust once, then check again) | OK, 1 January 2027 (photo) |
| 2.3 | The ten bars are in the order above, with clean colours | Order OK, 1 January 2027 (photo) |
| 2.4 | The grey bar is a mid grey (not dark, not white) and the black bar is as black as the borders | |
| 2.5 | No sparkles, noise or flicker, especially at the edges between bars and in the checkerboard | |
| 2.6 | The picture is stable: no rolling or horizontal tearing | |

## 3. Video: game screen (SW16 down)

The game runs underneath the test pattern, so with no key pressed it has probably
stacked up to game over (white outline) while you were in section 2. That is expected.
Flip **SW16 down**, then **SW17 up and back down** (reset) to start a fresh game.

| # | Check | Result |
|---|---|---|
| 3.1 | After the reset: black screen with a **red** rectangle outline in the top-left area (8 pixels from the top and left edges, 200 x 400 pixels) | |
| 3.2 | A **magenta** square (2 x 2 cells) falls from the top middle of the board, one row about every half second | |
| 3.3 | Each cell is a solid block with a thin black gap around it | |
| 3.4 | Flipping SW16 up and down again changes the screen at once and the game keeps going underneath | |

## 4. Controls (SW16 down)

The keys are read every 100 ms: one short press = one step, a held key repeats every
100 ms.

| # | Check | Result |
|---|---|---|
| 4.1 | **KEY3** moves the piece left, one column per step; it stops at the wall | |
| 4.2 | **KEY1** moves the piece right; it stops at the wall | |
| 4.3 | **KEY0** rotates the piece clockwise (the magenta square does not rotate, by design); rotation is refused next to a wall or a block | |
| 4.4 | **KEY2** held makes the piece fall fast (one row per 0.1 s); released, back to 0.5 s | |
| 4.5 | When a piece lands it stays, and a new piece appears at the top middle. Colours: T yellow, square magenta, stick orange, both L cyan, both S/Z green | |
| 4.6 | The pieces after the first one are mixed (all seven shapes appear over a few games) | |
| 4.7 | Pieces cannot go through other blocks sideways or when rotating | |

## 5. Rows and game over

| # | Check | Result |
|---|---|---|
| 5.1 | A full row disappears and everything above it moves down one row | |
| 5.2 | Two or more rows completed by the same piece all disappear (a vertical stick in a well is the easiest way) | |
| 5.3 | Stacking pieces up to the top: when a new piece cannot fall, the game stops and the outline turns **white**; the board stays visible | OK, 1 January 2027 (photo) |
| 5.4 | During game over nothing moves. Releasing the keys does not restart. A new press of any KEY clears the board and a new piece starts falling | |

## 6. Reset

| # | Check | Result |
|---|---|---|
| 6.1 | SW17 up: the game stops and the monitor loses the signal (no syncs during reset) | |
| 6.2 | SW17 down: the picture comes back and a new game starts with a magenta square | |

## 7. Gamepad (Step 13)

Wire it with the **board powered off**. Pin numbers are those of the 40-pin header J4
(GPIO_0), Figure 5.11 of the user manual:

| Gamepad J1 | Signal | Header J4 pin |
|---|---|---|
| 1 | 3V3 | 29 |
| 2 | GND | 30 |
| 3 | DATA | 31 |
| 4 | CLK | 33 |
| 5 | LOAD | 35 |

- **Pin 11 of the header is 5 V.** Never connect it to the gamepad.
- Jumper **JP1** must short pins **5-6** (3.3 V, Table 5.7): it sets the voltage of the
  header's signals.
- Before connecting, check with a meter that pin 29 gives 3.3 V.
- On the 74HC165: pins 8, 10 (DS) and 15 (CE) to GND, pin 16 to 3.3 V. With pin 15 open
  the register ignores CLK and only Left is seen. Put a 100 nF capacitor between 3.3 V
  and GND next to each of the three ICs.

Start in KEY mode (SW15 down), then flip **SW15 up**.

| # | Check | Result |
|---|---|---|
| 7.1 | With no button pressed, the piece only falls: no move, no rotation | |
| 7.2 | Left and Right: a short press moves one column; held, the piece starts to slide after about 0.2 s | Action OK, 1 January 2027 |
| 7.3 | Rotate turns the piece once per press; Down makes it fall faster | Action OK, 1 January 2027 |
| 7.4 | Drop: the piece is at the bottom at once and the next one appears | Action OK, 1 January 2027 |
| 7.5 | Hold: the piece goes to the HOLD box and another one appears; a second press does nothing until a piece has locked | Hold OK, 1 January 2027 (photo); second press not reported |
| 7.6 | Start: PAUSE appears and the piece stops; Start again resumes | Action OK, 1 January 2027 (photo) |
| 7.7 | After a game over, any button (not Spare) starts a new game with an empty HOLD box | |

## 8. If something is wrong

| Symptom | What to send back |
|---|---|
| No signal or "out of range" in section 2 | Is SW17 down? Did the programmer report success? The monitor's message, word for word |
| Picture shifted, or one edge of the frame missing after auto-adjust | Which edge, and roughly how many pixels |
| Wrong colours or wrong bar order | The colour you see for each of the ten bars |
| Sparkles or noise | Where on the screen (bars, checkerboard, game blocks) and a close-up photo |
| A key does the wrong action | Which key does what |
| More than one step per short press, or moves by themselves | Which key, and how often |
| Gamepad: moves by itself, or everything pressed at once | Are DATA, CLK and LOAD on pins 31, 33, 35? Is JP1 on 5-6? A scope picture of the three lines helps |
| Gamepad: one button does another's action | Which button does what (a wrong input of the 74HC165) |
| Game over too early or never | A photo of the board at that moment |
