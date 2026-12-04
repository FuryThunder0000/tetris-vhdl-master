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
set_false_path -from [get_ports {KEY[*] SW[*]}]
set_false_path -to [get_ports {VGA_*}]
