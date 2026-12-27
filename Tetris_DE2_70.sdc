# Timing constraints for Tetris_DE2_70.

# 50 MHz board oscillator: the only clock used by the logic.
create_clock -name CLOCK_50 -period 20.000 [get_ports {CLOCK_50}]

# VGA_CLK for the ADV7123 is a register toggling on CLOCK_50 (divide by 2).
# It only drives an output pin; the video logic itself runs on CLOCK_50 with
# a 25 MHz clock enable, so no other clock is needed inside the FPGA.
create_generated_clock -name VGA_CLK -source [get_ports {CLOCK_50}] -divide_by 2 [get_registers {vga_clk_r}]

derive_clock_uncertainty

# Push buttons, switches and VGA outputs are asynchronous to the board timing
# here (buttons/switches are synchronised in logic, VGA outputs leave through
# I/O registers), so they are not timed against CLOCK_50.
#
# Why the VGA false path is safe (Step 12 review): every VGA output, VGA_CLK
# included, comes from an I/O register clocked by CLOCK_50. Measured clock-to-
# output: 5.54 to 5.60 ns (slow model), 3.16 to 3.22 ns (fast model), i.e. at
# most 0.06 ns apart. RGB/BLANK change on one CLOCK_50 edge and VGA_CLK rises
# on the next one, so the ADV7123 sees about 20 ns of setup and 20 ns of hold
# (it needs 0.2 ns and 1.5 ns at 3.3 V).
set_false_path -from [get_ports {KEY[*] SW[*]}]
set_false_path -to [get_ports {VGA_*}]

# Gamepad: 1 us steps, DATA read at least 1 us after the edge that produced it
# and synchronised in logic, so these pins are not timed against CLOCK_50.
set_false_path -from [get_ports {GAMEPAD_DATA}]
set_false_path -to [get_ports {GAMEPAD_CLK GAMEPAD_LOAD_N}]
