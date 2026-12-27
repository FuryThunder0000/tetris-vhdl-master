library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use std.env.all;
use work.tetris_package.all;
use work.vga_package.all;

-- Self-checking testbench for the pixel-scan Tetris_View.
--
-- VGA_Timing + Tetris_View, with a behavioural board model that answers
-- QUERY_CELL combinationally from a fixed test pattern (bottom row full,
-- the two top corners, and a diagonal pattern in every shape).
--
-- Two full frames are rendered: one in normal play, one with GAME_OVER = '1'
-- (Step 11: the outline turns white). Every visible pixel is compared with a
-- reference model of the OLD framebuffer View geometry, written with plain
-- division and modulo (independent of the View's counters):
--   black background; red outline (8,8)-(208,408) inclusive;
--   cell (c,r) filled from (8+20c+1, 8+20r+1) to (8+20c+19, 8+20r+19).
-- Step 14 side panel, same reference style: "NEXT" at (240, 8), the
-- next-piece box with outline (240,32)-(320,112) and 19 x 19 blocks,
-- "SCORE" at (240, 136), six digits at (240, 160); 5 x 7 font at 2x, one
-- character every 12 px. Frame 0 shows an L and score 123456, frame 1 a
-- stick and 789000 (every digit drawn once).
-- Step 13: "HOLD" at (240, 200) and the held-piece box, outline
-- (240,224)-(320,304): an LR in frame 0, empty in frame 1; "PAUSE" at (240, 328), only while PAUSED = '1' (frame 0).
-- COLOR is expected exactly one pixel after PIXEL_X / PIXEL_Y.
-- The first frame is also written to sim/out/tb_Tetris_View.ppm.

entity tb_Tetris_View is
end entity;

architecture Sim of tb_Tetris_View is
	constant CLK_PERIOD : time := 20 ns;
	constant PPM_FILE   : string := "sim/out/tb_Tetris_View.ppm";

	signal clock        : std_logic := '0';
	signal reset_n      : std_logic := '0';
	signal pixel_tick   : std_logic := '0';
	signal hs, vs       : std_logic;
	signal active       : std_logic;
	signal x            : integer range 0 to 799;
	signal y            : integer range 0 to 524;
	signal query_cell   : block_pos_type;
	signal cell_content : board_cell_type;
	signal color        : color_type;
	signal game_over    : std_logic := '0';
	signal paused       : std_logic := '0';
	signal hold_valid   : std_logic := '0';
	signal next_piece   : piece_type := PIECE_L;
	signal score        : score_type := SCORE_ZERO;

	constant SCORE_A    : score_type := (6, 5, 4, 3, 2, 1);   -- shows 123456
	constant SCORE_B    : score_type := (0, 0, 0, 9, 8, 7);   -- shows 789000
	signal running      : boolean := true;

	function Test_filled(c : natural; r : natural) return boolean is
	begin
		return r = BOARD_ROWS-1                       -- full bottom row
			or (r = 0 and (c = 0 or c = BOARD_COLUMNS-1)) -- top corners
			or ((c + 2*r) mod 7) = 0;                     -- diagonal pattern
	end function;

	function Test_shape(c : natural; r : natural) return shape_type is
	begin
		return shape_type'val((c + r) mod 7);
	end function;

	-- Reference for the side panel (independent of the View's counters).
	function Char_code(c : character) return char_code_type is
	begin
		case c is
			when 'N' => return CHAR_N;  when 'E' => return CHAR_E;
			when 'X' => return CHAR_X;  when 'T' => return CHAR_T;
			when 'S' => return CHAR_S;  when 'C' => return CHAR_C;
			when 'O' => return CHAR_O;  when 'R' => return CHAR_R;
			when 'P' => return CHAR_P;  when 'A' => return CHAR_A;
			when 'U' => return CHAR_U;  when 'H' => return CHAR_H;
			when 'L' => return CHAR_L;  when 'D' => return CHAR_D;
			when '0' to '9' => return character'pos(c) - character'pos('0');
			when others => return CHAR_SPACE;
		end case;
	end function;

	function Score_text(sc : score_type) return string is
		variable t : string(1 to 6);
	begin
		for i in 0 to 5 loop
			t(i + 1) := character'val(character'pos('0') + sc(5 - i));
		end loop;
		return t;
	end function;

	-- Lit pixel of text t drawn from (240, y0)?
	function Text_lit(t : string; px : natural; py : natural; y0 : natural) return boolean is
		variable k, sx, sy : natural;
	begin
		if px < 240 or py < y0 or py >= y0 + 14 then return false; end if;
		k  := (px - 240) / 12;
		sx := (px - 240) mod 12;
		sy := py - y0;
		if k >= t'length or sx >= 10 then return false; end if;
		return FONT(Char_code(t(t'low + k)))(sy / 2)(4 - sx / 2) = '1';
	end function;

	-- 4 x 4 cell box with its top left corner at (240, y0)
	function In_box(px : natural; py : natural; y0 : natural) return boolean is
	begin
		return px >= 240 and px <= 320 and py >= y0 and py <= y0 + 80;
	end function;

	function Box_color(px : natural; py : natural; y0 : natural; border : color_type;
	                   p : piece_type; filled : boolean) return color_type is
		variable c, r, sx, sy, co, ro : integer;
	begin
		if px = 240 or px = 320 or py = y0 or py = y0 + 80 then
			return border;
		end if;
		c  := (px - 240) / 20;  r  := (py - y0) / 20;
		sx := (px - 240) mod 20; sy := (py - y0) mod 20;
		co := 0; ro := 1;
		if p.shape = SHAPE_STICK then co := 1; ro := 0; end if;
		if p.shape = SHAPE_SQUARE then co := 1; end if;
		if filled and sx >= 1 and sy >= 1 then
			for i in 0 to 3 loop
				if p.blocks(i).col + co = c and p.blocks(i).row + ro = r then
					return Lookup_color(p.shape);
				end if;
			end loop;
		end if;
		return COLOR_BLACK;
	end function;

	function Panel_color(px : natural; py : natural; border : color_type;
	                     np : piece_type; sc : score_type; pause : std_logic) return color_type is
	begin
		if In_box(px, py, 32) then
			return Box_color(px, py, 32, border, np, true);
		end if;
		if In_box(px, py, 224) then                  -- frame 0 (paused) holds an LR
			return Box_color(px, py, 224, border, PIECE_LR, pause = '1');
		end if;
		if Text_lit("HOLD", px, py, 200) then
			return COLOR_WHITE;
		end if;
		if Text_lit("NEXT", px, py, 8) or Text_lit("SCORE", px, py, 136) then
			return COLOR_WHITE;
		end if;
		if pause = '1' and Text_lit("PAUSE", px, py, 328) then
			return COLOR_WHITE;
		end if;
		if Text_lit(Score_text(sc), px, py, 160) then
			return COLOR_YELLOW;
		end if;
		return COLOR_BLACK;
	end function;

	-- Reference: colour of pixel (px, py) in the visible area.
	function Expected_color(px : natural; py : natural; border : color_type;
	                        np : piece_type; sc : score_type; pause : std_logic) return color_type is
		constant L : natural := 8;    -- LEFT_MARGIN
		constant T : natural := 8;    -- TOP_MARGIN
		constant S : natural := 20;   -- BLOCK_SIZE
		constant R : natural := L + BOARD_COLUMNS * S;  -- 208
		constant B : natural := T + BOARD_ROWS * S;     -- 408
		variable c, rr, sx, sy : natural;
	begin
		if ((px = L or px = R) and py >= T and py <= B)
			or ((py = T or py = B) and px >= L and px <= R) then
			return border;
		end if;
		if px > L and px < R and py > T and py < B then
			c  := (px - L) / S;
			rr := (py - T) / S;
			sx := (px - L) mod S;
			sy := (py - T) mod S;
			if sx >= 1 and sy >= 1 and Test_filled(c, rr) then
				return Lookup_color(Test_shape(c, rr));
			end if;
		end if;
		if px > R then
			return Panel_color(px, py, border, np, sc, pause);
		end if;
		return COLOR_BLACK;
	end function;

	function Hex(c : color_type) return string is
		constant digits : string(1 to 16) := "0123456789ABCDEF";
	begin
		return digits(to_integer(unsigned(c(11 downto 8))) + 1)
			& digits(to_integer(unsigned(c(7 downto 4))) + 1)
			& digits(to_integer(unsigned(c(3 downto 0))) + 1);
	end function;
begin

	clock <= not clock after CLK_PERIOD/2 when running;

	tick : process(clock)
	begin
		if rising_edge(clock) then
			if reset_n = '0' then
				pixel_tick <= '0';
			else
				pixel_tick <= not pixel_tick;
			end if;
		end if;
	end process;

	timing : entity work.VGA_Timing
		port map (
			CLOCK => clock, RESET_N => reset_n, PIXEL_TICK => pixel_tick,
			H_SYNC => hs, V_SYNC => vs, ACTIVE => active, PIXEL_X => x, PIXEL_Y => y
		);

	dut : entity work.Tetris_View
		port map (
			CLOCK => clock, RESET_N => reset_n, PIXEL_TICK => pixel_tick,
			PIXEL_X => x, PIXEL_Y => y, ACTIVE => active,
			QUERY_CELL => query_cell, CELL_CONTENT => cell_content,
			GAME_OVER => game_over, PAUSED => paused, NEXT_PIECE => next_piece, SCORE => score,
			HOLD_PIECE => PIECE_LR, HOLD_VALID => hold_valid, COLOR => color
		);

	-- Board model: combinational answer, like the Datapath's CellQuery.
	board_model : process(query_cell)
	begin
		if Test_filled(query_cell.col, query_cell.row) then
			cell_content.filled <= '1';
		else
			cell_content.filled <= '0';
		end if;
		cell_content.shape <= Test_shape(query_cell.col, query_cell.row);
	end process;

	check : process
		file     ppm          : text;
		variable l            : line;
		variable errors       : natural := 0;
		variable pixels       : natural := 0;
		variable border_pixels : natural := 0;
		variable border       : color_type;
		variable block_pixels : natural := 0;
		variable panel_border : natural := 0;   -- preview outline pixels
		variable panel_blocks : natural := 0;   -- next-piece block pixels
		variable text_pixels  : natural := 0;
		variable filled_cells : natural := 0;
		variable prev_x       : natural := 0;
		variable prev_y       : natural := 0;
		variable prev_active  : std_logic := '0';
		variable exp          : color_type;
		variable ticks        : natural := 0;
	begin
		file_open(ppm, PPM_FILE, write_mode);
		write(l, string'("P3")); writeline(ppm, l);
		write(l, string'("640 480")); writeline(ppm, l);
		write(l, string'("15")); writeline(ppm, l);

		wait for 5 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';

		-- Synchronise to the last pixel of a frame.
		loop
			wait until rising_edge(clock);
			next when pixel_tick /= '1';
			wait for 1 ns;
			exit when x = 799 and y = 524;
		end loop;
		prev_x := x; prev_y := y; prev_active := active;

		for frame in 0 to 1 loop
			-- Frame 0: normal play (red outline, dumped to the PPM file).
			-- Frame 1: GAME_OVER = '1' (white outline).
			if frame = 0 then
				game_over  <= '0';
				paused     <= '1';
				hold_valid <= '1';
				border     := COLOR_RED;
				next_piece <= PIECE_L;
				score      <= SCORE_A;
			else
				game_over  <= '1';
				paused     <= '0';
				hold_valid <= '0';
				border     := COLOR_WHITE;
				next_piece <= PIECE_STICK;
				score      <= SCORE_B;
			end if;
			pixels := 0; border_pixels := 0; block_pixels := 0; ticks := 0;
			panel_border := 0; panel_blocks := 0; text_pixels := 0;

			-- One full frame: 800 x 525 pixel ticks.
			while ticks < 800 * 525 loop
				wait until rising_edge(clock);
				next when pixel_tick /= '1';
				wait for 1 ns;
				ticks := ticks + 1;

				-- COLOR now belongs to the pixel presented on the previous tick.
				if prev_active = '1' then
					exp := Expected_color(prev_x, prev_y, border, next_piece, score, paused);
					if color /= exp then
						errors := errors + 1;
						if errors <= 10 then
							report "frame " & integer'image(frame) & " pixel (" & integer'image(prev_x) & ","
								& integer'image(prev_y) & "): got " & Hex(color) & ", expected " & Hex(exp) severity error;
						end if;
					end if;
					if prev_x <= 208 then             -- board
						if color = border then
							border_pixels := border_pixels + 1;
						elsif color /= COLOR_BLACK then
							block_pixels := block_pixels + 1;
						end if;
					elsif prev_y >= 32 and prev_y <= 112 then   -- preview box
						if color = border then
							panel_border := panel_border + 1;
						elsif color /= COLOR_BLACK then
							panel_blocks := panel_blocks + 1;
						end if;
					elsif color /= COLOR_BLACK then            -- text
						text_pixels := text_pixels + 1;
					end if;
					pixels := pixels + 1;
					if frame = 0 then
						write(l, integer'image(to_integer(unsigned(color(11 downto 8)))) & " "
							& integer'image(to_integer(unsigned(color(7 downto 4)))) & " "
							& integer'image(to_integer(unsigned(color(3 downto 0)))));
						writeline(ppm, l);
					end if;
				elsif color /= COLOR_BLACK then
					errors := errors + 1;
					if errors <= 10 then
						report "colour " & Hex(color) & " outside the visible area at ("
							& integer'image(prev_x) & "," & integer'image(prev_y) & ")" severity error;
					end if;
				end if;

				prev_x := x; prev_y := y; prev_active := active;
			end loop;
			if frame = 0 then
				file_close(ppm);
			end if;

			if pixels /= 640 * 480 then
				errors := errors + 1;
				report "rendered " & integer'image(pixels) & " visible pixels" severity error;
			end if;
			-- Outline: two columns of 401 px plus two rows of 201 px, minus 4 shared corners.
			if border_pixels /= 2*401 + 2*201 - 4 then
				errors := errors + 1;
				report "frame " & integer'image(frame) & ": outline has " & integer'image(border_pixels)
					& " pixels" severity error;
			end if;
			-- Preview outline: 4 sides of 81 px minus 4 corners; 4 blocks of 19 x 19.
			if panel_border /= 4*81 - 4 or panel_blocks /= 4 * 19 * 19 then
				errors := errors + 1;
				report "frame " & integer'image(frame) & ": preview outline " & integer'image(panel_border)
					& " px (expected 320), next-piece blocks " & integer'image(panel_blocks)
					& " px (expected 1444)" severity error;
			end if;
			if text_pixels = 0 then
				errors := errors + 1;
				report "frame " & integer'image(frame) & ": no text drawn" severity error;
			end if;
		end loop;

		for c in 0 to BOARD_COLUMNS-1 loop
			for r in 0 to BOARD_ROWS-1 loop
				if Test_filled(c, r) then
					filled_cells := filled_cells + 1;
				end if;
			end loop;
		end loop;

		if block_pixels /= filled_cells * 19 * 19 then
			errors := errors + 1;
			report integer'image(block_pixels) & " block pixels for " & integer'image(filled_cells)
				& " filled cells" severity error;
		end if;

		running <= false;
		if errors = 0 then
			report "tb_Tetris_View: PASS (2 frames, normal and game over, " & integer'image(pixels) & " pixels each, "
				& integer'image(filled_cells) & " filled cells, preview and score text, image in " & PPM_FILE & ")" severity note;
		else
			report "tb_Tetris_View: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
