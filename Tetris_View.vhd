library ieee;
use ieee.std_logic_1164.all;
use work.tetris_package.all;
use work.vga_package.all;

-- Pixel-scan View: computes the colour of each pixel as the beam passes.
-- No framebuffer and no redraw request: every frame is drawn from the
-- current board state.
--
-- Geometry (same as the old framebuffer View):
--   black background,
--   red 1-pixel outline from (8, 8) to (208, 408) inclusive (white while
--   GAME_OVER = '1'; the final board stays visible),
--   cell (c, r) drawn as a 19 x 19 block from (8 + 20c + 1, 8 + 20r + 1)
--   to (8 + 20c + 19, 8 + 20r + 19) in Lookup_color(shape) when filled.
--
-- No divider: a cell counter and a sub-pixel counter (0..19) per axis
-- advance with the beam. On each pixel tick they are loaded with the values
-- of the NEXT pixel, so they always describe the pixel that VGA_Timing is
-- presenting on PIXEL_X / PIXEL_Y.
--
-- Latency: QUERY_CELL comes from those registers; the Datapath answers
-- combinationally within the same pixel (2 clock cycles at 50 MHz), and
-- COLOR is registered on the next pixel tick. COLOR is therefore exactly
-- ONE PIXEL late with respect to PIXEL_X / PIXEL_Y / ACTIVE; the top level
-- delays HSYNC, VSYNC and ACTIVE by one pixel to match.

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

		-- From Tetris_Controller
		GAME_OVER      : in  std_logic;

		-- Pixel colour, one pixel after PIXEL_X / PIXEL_Y; black outside the visible area
		COLOR          : out color_type
	);
end entity;


architecture RTL of Tetris_View is
	constant LEFT_MARGIN    : integer := 8;
	constant TOP_MARGIN     : integer := 8;
	constant BLOCK_SIZE     : integer := 20;
	constant BLOCK_SPACING  : integer := 1;
	constant LINE_LAST_X    : integer := 799;   -- last pixel of a line (VGA_Timing default)

	-- Cell index BOARD_COLUMNS (resp. BOARD_ROWS) is the right (bottom) border
	-- line; BOARD_COLUMNS+1 (BOARD_ROWS+1) means "past the board" and holds
	-- until the counter is reloaded at the next margin.
	constant H_OUTSIDE      : integer := BOARD_COLUMNS + 1;
	constant V_OUTSIDE      : integer := BOARD_ROWS + 1;

	signal   h_cell         : integer range 0 to H_OUTSIDE;
	signal   h_sub          : integer range 0 to BLOCK_SIZE-1;
	signal   v_cell         : integer range 0 to V_OUTSIDE;
	signal   v_sub          : integer range 0 to BLOCK_SIZE-1;
begin

	-- Cell under the beam; any in-range value outside the board (the
	-- colour logic ignores CELL_CONTENT there).
	QUERY_CELL.col <= h_cell when h_cell < BOARD_COLUMNS else 0;
	QUERY_CELL.row <= v_cell when v_cell < BOARD_ROWS    else 0;


	BeamCounters : process(CLOCK, RESET_N)
	begin
		if (RESET_N = '0') then
			h_cell <= H_OUTSIDE;
			h_sub  <= 0;
			v_cell <= V_OUTSIDE;
			v_sub  <= 0;

		elsif rising_edge(CLOCK) then
			if (PIXEL_TICK = '1') then

				-- Horizontal: values for pixel PIXEL_X + 1
				if (PIXEL_X = LEFT_MARGIN - 1) then
					h_cell <= 0;
					h_sub  <= 0;
				elsif (h_cell /= H_OUTSIDE) then
					if (h_sub = BLOCK_SIZE-1) then
						h_sub  <= 0;
						h_cell <= h_cell + 1;
					else
						h_sub  <= h_sub + 1;
					end if;
				end if;

				-- Vertical: at the end of a line, values for line PIXEL_Y + 1
				if (PIXEL_X = LINE_LAST_X) then
					if (PIXEL_Y = TOP_MARGIN - 1) then
						v_cell <= 0;
						v_sub  <= 0;
					elsif (v_cell /= V_OUTSIDE) then
						if (v_sub = BLOCK_SIZE-1) then
							v_sub  <= 0;
							v_cell <= v_cell + 1;
						else
							v_sub  <= v_sub + 1;
						end if;
					end if;
				end if;

			end if;
		end if;
	end process;


	PixelColor : process(CLOCK, RESET_N)
		variable h_on_border : boolean;   -- on x = 8 or x = 208
		variable v_on_border : boolean;   -- on y = 8 or y = 408
		variable h_in_span   : boolean;   -- 8 <= x <= 208
		variable v_in_span   : boolean;   -- 8 <= y <= 408
		variable in_block    : boolean;   -- inside the 19 x 19 block of a cell
	begin
		if (RESET_N = '0') then
			COLOR <= COLOR_BLACK;

		elsif rising_edge(CLOCK) then
			if (PIXEL_TICK = '1') then
				h_on_border := h_sub = 0 and (h_cell = 0 or h_cell = BOARD_COLUMNS);
				v_on_border := v_sub = 0 and (v_cell = 0 or v_cell = BOARD_ROWS);
				h_in_span   := h_cell < BOARD_COLUMNS or (h_cell = BOARD_COLUMNS and h_sub = 0);
				v_in_span   := v_cell < BOARD_ROWS    or (v_cell = BOARD_ROWS    and v_sub = 0);
				in_block    := h_cell < BOARD_COLUMNS and v_cell < BOARD_ROWS
				               and h_sub >= BLOCK_SPACING and v_sub >= BLOCK_SPACING;

				if (ACTIVE = '0') then
					COLOR <= COLOR_BLACK;
				elsif ((h_on_border and v_in_span) or (v_on_border and h_in_span)) then
					if (GAME_OVER = '1') then
						COLOR <= COLOR_WHITE;
					else
						COLOR <= COLOR_RED;
					end if;
				elsif (in_block and CELL_CONTENT.filled = '1') then
					COLOR <= Lookup_color(CELL_CONTENT.shape);
				else
					COLOR <= COLOR_BLACK;
				end if;
			end if;
		end if;
	end process;

end architecture;
