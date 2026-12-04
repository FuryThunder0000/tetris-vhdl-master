library ieee;
use ieee.std_logic_1164.all;
use work.tetris_package.all;
use work.vga_package.all;

-- Step 1 stub of the pixel-scan View: final ports, no rendering yet.
-- The framebuffer-based View is kept in legacy/Tetris_View_framebuffer.vhd.
-- Step 2 replaces this architecture with the real renderer.

entity Tetris_View is
	port
	(
		CLOCK          : in  std_logic;
		RESET_N        : in  std_logic;
		PIXEL_TICK     : in  std_logic;

		-- From VGA_Timing
		PIXEL_X        : in  integer range 0 to 799;   -- 640x480: 800 pixels per line
		PIXEL_Y        : in  integer range 0 to 524;   -- 525 lines per frame
		ACTIVE         : in  std_logic;

		-- Connections with Tetris_Datapath
		QUERY_CELL     : out block_pos_type;
		CELL_CONTENT   : in  board_cell_type;

		-- Pixel colour, black outside the visible area
		COLOR          : out color_type
	);
end entity;


architecture Stub of Tetris_View is
begin
	QUERY_CELL <= (col => 0, row => 0);
	COLOR      <= COLOR_BLACK;
end architecture;
