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
-- Side panel (Step 14), left edge x = 240:
--   "NEXT"  label, y = 8;
--   next-piece box: 4 x 4 cells of 20 px, outline from (240, 32) to
--   (320, 112), same colours as the board outline, the piece drawn like the
--   board blocks (stick moved right one cell, square right and down one,
--   the others down one, so they sit near the middle);
--   "SCORE" label, y = 136;
--   6 score digits, y = 160;
--   "HOLD"  label, y = 200, and the held-piece box, (240, 224) to
--   (320, 304), drawn like the next-piece box, empty while HOLD_VALID = '0'
--   (Step 13);
--   "PAUSE" label, y = 328, only while PAUSED = '1' (Step 13).
--   Text: 5 x 7 font from tetris_package drawn at 2x, one character every
--   12 px; labels white, digits yellow.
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
		PAUSED         : in  std_logic := '0';
		NEXT_PIECE     : in  piece_type;   -- block coordinates before the spawn offset
		SCORE          : in  score_type;
		HOLD_PIECE     : in  piece_type := PIECE_SQUARE;
		HOLD_VALID     : in  std_logic  := '0';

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

	-- Side panel (Step 14)
	constant PANEL_LEFT     : integer := 240;
	constant PREVIEW_CELLS  : integer := 4;                    -- 4 x 4 cells
	constant PREVIEW_TOP    : integer := 32;
	constant HOLD_TOP       : integer := 224;
	constant P_OUTSIDE      : integer := PREVIEW_CELLS + 1;
	constant FONT_SCALE     : integer := 2;
	constant CHAR_WIDTH     : integer := 12;                   -- 10 px glyph + 2 px gap
	constant CHAR_HEIGHT    : integer := 16;                   -- 14 px glyph + 2 px gap
	constant TEXT_CHARS     : integer := SCORE_DIGITS;         -- longest line
	constant LINE_NEXT_Y    : integer := 8;
	constant LINE_SCORE_Y   : integer := 136;
	constant LINE_DIGITS_Y  : integer := 160;
	constant LINE_HOLD_Y    : integer := 200;
	constant LINE_PAUSE_Y   : integer := 328;
	constant LINE_NONE      : integer := 0;
	constant LINE_NEXT      : integer := 1;
	constant LINE_SCORE     : integer := 2;
	constant LINE_DIGITS    : integer := 3;
	constant LINE_HOLD      : integer := 4;
	constant LINE_PAUSE     : integer := 5;

	signal   p_hcell        : integer range 0 to P_OUTSIDE;    -- preview: like h_cell / v_cell
	signal   p_hsub         : integer range 0 to BLOCK_SIZE-1;
	signal   p_vcell        : integer range 0 to P_OUTSIDE;
	signal   p_vsub         : integer range 0 to BLOCK_SIZE-1;
	signal   p_is_hold      : std_logic;                       -- '0' = next box, '1' = hold box
	signal   t_char         : integer range 0 to TEXT_CHARS;   -- TEXT_CHARS = past the text
	signal   t_hsub         : integer range 0 to CHAR_WIDTH-1;
	signal   t_line         : integer range LINE_NONE to LINE_PAUSE;
	signal   t_vsub         : integer range 0 to CHAR_HEIGHT-1;

	-- Character at position index of a text line.
	function Char_at(line : integer; index : integer; digits : score_type) return char_code_type is
	begin
		case line is
			when LINE_NEXT =>
				case index is
					when 0 => return CHAR_N;
					when 1 => return CHAR_E;
					when 2 => return CHAR_X;
					when 3 => return CHAR_T;
					when others => return CHAR_SPACE;
				end case;
			when LINE_SCORE =>
				case index is
					when 0 => return CHAR_S;
					when 1 => return CHAR_C;
					when 2 => return CHAR_O;
					when 3 => return CHAR_R;
					when 4 => return CHAR_E;
					when others => return CHAR_SPACE;
				end case;
			when LINE_DIGITS =>
				if (index < SCORE_DIGITS) then
					return digits(SCORE_DIGITS-1 - index);   -- most significant first
				else
					return CHAR_SPACE;
				end if;
			when LINE_HOLD =>
				case index is
					when 0 => return CHAR_H;
					when 1 => return CHAR_O;
					when 2 => return CHAR_L;
					when 3 => return CHAR_D;
					when others => return CHAR_SPACE;
				end case;
			when LINE_PAUSE =>
				case index is
					when 0 => return CHAR_P;
					when 1 => return CHAR_A;
					when 2 => return CHAR_U;
					when 3 => return CHAR_S;
					when 4 => return CHAR_E;
					when others => return CHAR_SPACE;
				end case;
			when others =>
				return CHAR_SPACE;
		end case;
	end function;

	-- Where a piece sits in the 4 x 4 preview box.
	function Preview_col_offset(shape : shape_type) return integer is
	begin
		if (shape = SHAPE_STICK or shape = SHAPE_SQUARE) then return 1; else return 0; end if;
	end function;

	function Preview_row_offset(shape : shape_type) return integer is
	begin
		if (shape = SHAPE_STICK) then return 0; else return 1; end if;
	end function;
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
			p_hcell <= P_OUTSIDE;
			p_hsub  <= 0;
			p_vcell <= P_OUTSIDE;
			p_vsub  <= 0;
			p_is_hold <= '0';
			t_char  <= TEXT_CHARS;
			t_hsub  <= 0;
			t_line  <= LINE_NONE;
			t_vsub  <= 0;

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

				-- Side panel, horizontal: preview cells and text characters
				if (PIXEL_X = PANEL_LEFT - 1) then
					p_hcell <= 0;
					p_hsub  <= 0;
					t_char  <= 0;
					t_hsub  <= 0;
				else
					if (p_hcell /= P_OUTSIDE) then
						if (p_hsub = BLOCK_SIZE-1) then
							p_hsub  <= 0;
							p_hcell <= p_hcell + 1;
						else
							p_hsub  <= p_hsub + 1;
						end if;
					end if;
					if (t_char /= TEXT_CHARS) then
						if (t_hsub = CHAR_WIDTH-1) then
							t_hsub <= 0;
							t_char <= t_char + 1;
						else
							t_hsub <= t_hsub + 1;
						end if;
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

					if (PIXEL_Y = PREVIEW_TOP - 1) then
						p_vcell   <= 0;
						p_vsub    <= 0;
						p_is_hold <= '0';
					elsif (PIXEL_Y = HOLD_TOP - 1) then
						p_vcell   <= 0;
						p_vsub    <= 0;
						p_is_hold <= '1';
					elsif (p_vcell /= P_OUTSIDE) then
						if (p_vsub = BLOCK_SIZE-1) then
							p_vsub  <= 0;
							p_vcell <= p_vcell + 1;
						else
							p_vsub  <= p_vsub + 1;
						end if;
					end if;

					if (PIXEL_Y = LINE_NEXT_Y - 1) then
						t_line <= LINE_NEXT;
						t_vsub <= 0;
					elsif (PIXEL_Y = LINE_SCORE_Y - 1) then
						t_line <= LINE_SCORE;
						t_vsub <= 0;
					elsif (PIXEL_Y = LINE_DIGITS_Y - 1) then
						t_line <= LINE_DIGITS;
						t_vsub <= 0;
					elsif (PIXEL_Y = LINE_HOLD_Y - 1) then
						t_line <= LINE_HOLD;
						t_vsub <= 0;
					elsif (PIXEL_Y = LINE_PAUSE_Y - 1) then
						t_line <= LINE_PAUSE;
						t_vsub <= 0;
					elsif (t_line /= LINE_NONE) then
						if (t_vsub = CHAR_HEIGHT-1) then
							t_line <= LINE_NONE;
							t_vsub <= 0;
						else
							t_vsub <= t_vsub + 1;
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
		variable p_border    : boolean;   -- on the preview outline
		variable box_piece   : piece_type; -- the piece of the box on this line
		variable box_filled  : boolean;
		variable p_block     : boolean;   -- inside a block of that piece
		variable text_on     : boolean;   -- on a lit font pixel
		variable glyph       : glyph_type;
		variable font_row    : integer range 0 to FONT_ROWS-1;
		variable font_col    : integer range 0 to FONT_COLUMNS-1;
		variable border_col  : color_type;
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

				-- Next and hold boxes (never on the same line): same outline and block rules on a 4 x 4 grid
				p_border := (p_hsub = 0 and (p_hcell = 0 or p_hcell = PREVIEW_CELLS)
				             and (p_vcell < PREVIEW_CELLS or (p_vcell = PREVIEW_CELLS and p_vsub = 0)))
				         or (p_vsub = 0 and (p_vcell = 0 or p_vcell = PREVIEW_CELLS)
				             and (p_hcell < PREVIEW_CELLS or (p_hcell = PREVIEW_CELLS and p_hsub = 0)));
				if (p_is_hold = '1') then
					box_piece  := HOLD_PIECE;
					box_filled := HOLD_VALID = '1';
				else
					box_piece  := NEXT_PIECE;
					box_filled := true;
				end if;
				p_block := false;
				if (box_filled and p_hcell < PREVIEW_CELLS and p_vcell < PREVIEW_CELLS
				    and p_hsub >= BLOCK_SPACING and p_vsub >= BLOCK_SPACING) then
					for i in 0 to BLOCKS_PER_PIECE-1 loop
						if (box_piece.blocks(i).col + Preview_col_offset(box_piece.shape) = p_hcell
						    and box_piece.blocks(i).row + Preview_row_offset(box_piece.shape) = p_vcell) then
							p_block := true;
						end if;
					end loop;
				end if;

				-- Text: glyph pixel (t_hsub / 2, t_vsub / 2) of the character
				text_on := false;
				if (t_line /= LINE_NONE and (t_line /= LINE_PAUSE or PAUSED = '1') and t_char < TEXT_CHARS
				    and t_hsub < FONT_COLUMNS * FONT_SCALE and t_vsub < FONT_ROWS * FONT_SCALE) then
					glyph    := FONT(Char_at(t_line, t_char, SCORE));
					font_row := t_vsub / FONT_SCALE;
					font_col := t_hsub / FONT_SCALE;
					text_on  := glyph(font_row)(FONT_COLUMNS-1 - font_col) = '1';
				end if;

				if (GAME_OVER = '1') then
					border_col := COLOR_WHITE;
				else
					border_col := COLOR_RED;
				end if;

				if (ACTIVE = '0') then
					COLOR <= COLOR_BLACK;
				elsif ((h_on_border and v_in_span) or (v_on_border and h_in_span) or p_border) then
					COLOR <= border_col;
				elsif (in_block and CELL_CONTENT.filled = '1') then
					COLOR <= Lookup_color(CELL_CONTENT.shape);
				elsif (p_block) then
					COLOR <= Lookup_color(box_piece.shape);
				elsif (text_on) then
					if (t_line = LINE_DIGITS) then
						COLOR <= COLOR_YELLOW;
					else
						COLOR <= COLOR_WHITE;
					end if;
				else
					COLOR <= COLOR_BLACK;
				end if;
			end if;
		end if;
	end process;

end architecture;
