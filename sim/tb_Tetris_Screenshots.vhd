library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use ieee.math_real.all;
use std.textio.all;
use std.env.all;
use work.tetris_package.all;
use work.vga_package.all;
use work.tb_tetris_model.all;

-- Screenshots of the game, rendered by the real design.
--
-- Real Tetris_Controller + Tetris_Datapath + VGA_Timing + Tetris_View. A
-- player (greedy placement, as in tb_Tetris_Random_Play) plays a game in
-- compressed time (TIME_10MS every TICK clocks). At six moments the game is
-- paused (TIME_10MS stopped, so nothing moves) and one full 640 x 480 frame
-- of the View's COLOR output is written to sim/out/screen_<n>_<name>.ppm:
--   1 start        the reset square falling
--   2 playing      a mid-game board with a piece on its way down
--   3 before_clear a stick about to drop into the well and complete
--                  several rows (from the mid-game shot on, the player keeps
--                  the last column open for it)
--   4 after_clear  the same board after the rows were removed
--   5 game_over    blocked spawn, white outline
--   6 pause        next game: a held piece, a few hard drops, then paused
--                  from the gamepad (Step 13)
-- Not part of the regression (sim/run_all.sh); run with sim/screenshots.sh.

entity tb_Tetris_Screenshots is
	generic
	(
		SEED1 : positive := 11;
		SEED2 : positive := 2024
	);
end entity;

architecture Sim of tb_Tetris_Screenshots is
	constant CLK_PERIOD : time    := 20 ns;
	constant TICK       : natural := 8;

	signal clock           : std_logic := '0';
	signal reset_n         : std_logic := '0';
	signal freeze          : boolean := false;
	signal time_10ms       : std_logic := '0';
	signal pixel_tick      : std_logic := '0';
	signal button_left     : std_logic := '0';
	signal button_right    : std_logic := '0';
	signal button_down     : std_logic := '0';
	signal button_rotate   : std_logic := '0';
	signal button_drop, button_hold, button_start, gamepad_on : std_logic := '0';
	signal paused, hold_valid : std_logic;
	signal hold_piece      : piece_type;
	signal can_move_left, can_move_right, can_move_down, can_rotate, piece_overlaps : std_logic;
	signal row_is_complete : std_logic;
	signal clear, move_down, move_left, move_right, rotate, merge, remove_row, new_piece : std_logic;
	signal row_index       : integer range 0 to BOARD_ROWS-1;
	signal new_piece_type  : piece_type;
	signal game_over       : std_logic;
	signal next_piece_type : piece_type;
	signal score_digits    : score_type;
	signal query_cell      : block_pos_type;
	signal cell_content    : board_cell_type;
	signal hs, vs, active  : std_logic;
	signal x               : integer range 0 to 799;
	signal y               : integer range 0 to 524;
	signal color           : color_type;
	signal running         : boolean := true;

	signal model_board_s   : model_board_type := Empty_board;
	signal model_piece_s   : piece_type       := Spawn_position(PIECE_SQUARE);
	signal pieces_s        : natural := 0;
begin

	clock <= not clock after CLK_PERIOD/2 when running;

	ticks : process(clock)
		variable n : natural := 0;
	begin
		if rising_edge(clock) then
			time_10ms <= '0';
			if not freeze then
				if n = TICK - 1 then
					n := 0;
					time_10ms <= '1';
				else
					n := n + 1;
				end if;
			end if;
		end if;
	end process;

	pixel : process(clock)
	begin
		if rising_edge(clock) then
			if reset_n = '0' then
				pixel_tick <= '0';
			else
				pixel_tick <= not pixel_tick;
			end if;
		end if;
	end process;

	controller : entity work.Tetris_Controller
		port map (
			CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms,
			BUTTON_LEFT => button_left, BUTTON_RIGHT => button_right,
			BUTTON_DOWN => button_down, BUTTON_ROTATE => button_rotate,
			GAMEPAD_ON => gamepad_on, REPEAT_LEFT => '0', REPEAT_RIGHT => '0',
			BUTTON_DROP => button_drop, BUTTON_HOLD => button_hold, BUTTON_START => button_start,
			PAUSED => paused, HOLD_PIECE => hold_piece, HOLD_VALID => hold_valid,
			CAN_MOVE_LEFT => can_move_left, CAN_MOVE_RIGHT => can_move_right,
			CAN_MOVE_DOWN => can_move_down, CAN_ROTATE => can_rotate, PIECE_OVERLAPS => piece_overlaps,
			ROW_IS_COMPLETE => row_is_complete,
			CLEAR => clear, MOVE_DOWN => move_down, MOVE_LEFT => move_left,
			MOVE_RIGHT => move_right, ROTATE => rotate, MERGE => merge,
			REMOVE_ROW => remove_row, ROW_INDEX => row_index,
			NEW_PIECE => new_piece, NEW_PIECE_TYPE => new_piece_type,
			GAME_OVER => game_over, NEXT_PIECE_TYPE => next_piece_type, SCORE => score_digits
		);

	datapath : entity work.Tetris_Datapath
		port map (
			CLOCK => clock, RESET_N => reset_n,
			CLEAR => clear, MOVE_DOWN => move_down, MOVE_LEFT => move_left,
			MOVE_RIGHT => move_right, ROTATE => rotate, MERGE => merge,
			REMOVE_ROW => remove_row, NEW_PIECE => new_piece,
			NEW_PIECE_TYPE => new_piece_type, ROW_INDEX => row_index,
			CAN_MOVE_LEFT => can_move_left, CAN_MOVE_RIGHT => can_move_right,
			CAN_MOVE_DOWN => can_move_down, CAN_ROTATE => can_rotate, PIECE_OVERLAPS => piece_overlaps,
			ROW_IS_COMPLETE => row_is_complete,
			QUERY_CELL => query_cell, CELL_CONTENT => cell_content
		);

	timing : entity work.VGA_Timing
		port map (CLOCK => clock, RESET_N => reset_n, PIXEL_TICK => pixel_tick,
		          H_SYNC => hs, V_SYNC => vs, ACTIVE => active, PIXEL_X => x, PIXEL_Y => y);

	view : entity work.Tetris_View
		port map (CLOCK => clock, RESET_N => reset_n, PIXEL_TICK => pixel_tick,
		          PIXEL_X => x, PIXEL_Y => y, ACTIVE => active,
		          QUERY_CELL => query_cell, CELL_CONTENT => cell_content,
		          GAME_OVER => game_over, NEXT_PIECE => next_piece_type, SCORE => score_digits,
		          PAUSED => paused, HOLD_PIECE => hold_piece, HOLD_VALID => hold_valid, COLOR => color);


	-- Model of the board, updated from the commands the Datapath sees
	-- (the player plans its moves on it).
	shadow : process
		variable b : model_board_type := Empty_board;
		variable p : piece_type       := Spawn_position(PIECE_SQUARE);
		variable n : natural := 0;
	begin
		loop
			wait until rising_edge(clock);
			if clear = '1' then
				b := Empty_board;
			elsif remove_row = '1' then
				b := Removed(b, row_index);
			elsif merge = '1' then
				b := Merged(b, p);
			end if;
			if new_piece = '1' then
				p := Spawn_position(new_piece_type);
				n := n + 1;
			elsif move_down = '1' then
				p := To_piece(p.shape, Moved(p, 0, 1));
			elsif rotate = '1' then
				p := To_piece(p.shape, Rotated(p));
			elsif move_left = '1' then
				p := To_piece(p.shape, Moved(p, -1, 0));
			elsif move_right = '1' then
				p := To_piece(p.shape, Moved(p, 1, 0));
			end if;
			model_board_s <= b;
			model_piece_s <= p;
			pieces_s      <= n;
		end loop;
	end process;


	player : process
		variable s1 : positive := SEED1;
		variable s2 : positive := SEED2;
		variable r  : real;
		variable k, dx, lines : integer;
		variable landing      : piece_type;
		variable phase        : natural := 0;   -- 0 build, 1 look for a multi-row clear, 2 end the game
		variable phase1_start : natural := 0;   -- piece count when phase 1 began
		file     ppm          : text;
		variable l            : line;

		impure function Random(n : positive) return natural is
		begin
			uniform(s1, s2, r);
			return integer(trunc(r * real(n)));
		end function;

		procedure Release_all is
		begin
			button_left <= '0'; button_right <= '0'; button_down <= '0'; button_rotate <= '0';
		end procedure;

		procedure Hold_ticks(n : natural) is
		begin
			if n > 0 then
				wait for n * TICK * CLK_PERIOD;
			end if;
		end procedure;

		function Dropped(b : model_board_type; p : piece_type) return piece_type is
			variable q : piece_type := p;
		begin
			while Can_move(b, q, 0, 1) loop
				q := To_piece(q.shape, Moved(q, 0, 1));
			end loop;
			return q;
		end function;

		function Bottom(p : piece_type) return natural is
			variable m : natural := 0;
		begin
			for i in p.blocks'range loop
				if p.blocks(i).row > m then m := p.blocks(i).row; end if;
			end loop;
			return m;
		end function;

		-- Score after dropping p: same heuristic as tb_Tetris_Random_Play.
		procedure Evaluate(b : model_board_type; p : piece_type; well : boolean; score : out integer; n_lines : out natural) is
			variable landed : model_board_type := Merged(b, Dropped(b, p));
			variable lines_v, agg, holes, bump, h, prev_h : natural := 0;
			variable row : integer := BOARD_ROWS - 1;
			variable top_found : boolean;
		begin
			while row >= 0 loop
				if Row_complete(landed, row) then
					landed := Removed(landed, row);
					lines_v := lines_v + 1;
				else
					row := row - 1;
				end if;
			end loop;
			for c in 0 to BOARD_COLUMNS-1 loop
				h := 0; top_found := false;
				for rr in 0 to BOARD_ROWS-1 loop
					if landed(c, rr).filled = '1' then
						if not top_found then h := BOARD_ROWS - rr; top_found := true; end if;
					elsif top_found then
						holes := holes + 1;
					end if;
				end loop;
				agg := agg + h;
				-- in well mode the empty last column is not "bumpy"
				if c > 0 and not (well and c = BOARD_COLUMNS-1) then bump := bump + abs(h - prev_h); end if;
				prev_h := h;
			end loop;
			score := 760 * lines_v - 510 * agg - 360 * holes - 180 * bump;
			n_lines := lines_v;
		end procedure;

		-- Best placement. With well = true the last column is kept empty
		-- unless a piece placed there removes at least two rows (a stick
		-- dropped into the well), so several rows fill up and are removed
		-- together.
		function In_well(p : piece_type) return boolean is
		begin
			for i in p.blocks'range loop
				if p.blocks(i).col = BOARD_COLUMNS-1 then return true; end if;
			end loop;
			return false;
		end function;

		procedure Plan(b : model_board_type; p : piece_type; well : boolean;
		               k_out, dx_out, lines_out : out integer; land_out : out piece_type) is
			variable q, t  : piece_type;
			variable ok    : boolean;
			variable sc, best : integer := integer'low;
			variable nl    : natural;
		begin
			k_out := 0; dx_out := 0; lines_out := 0; land_out := Dropped(b, p);
			q := p;
			for kk in 0 to 3 loop
				if kk > 0 then
					exit when not Rotation_allowed(b, q);
					q := To_piece(q.shape, Rotated(q));
				end if;
				for d in -5 to 5 loop
					t := q; ok := true;
					for i in 1 to abs(d) loop
						if d < 0 and Can_move(b, t, -1, 0) then
							t := To_piece(t.shape, Moved(t, -1, 0));
						elsif d > 0 and Can_move(b, t, 1, 0) then
							t := To_piece(t.shape, Moved(t, 1, 0));
						else
							ok := false;
						end if;
						exit when not ok;
					end loop;
					if ok then
						Evaluate(b, t, well, sc, nl);
						if well and In_well(Dropped(b, t)) then
							if nl >= 2 then
								sc := sc + 100_000;        -- take the multi-row clear
							else
								sc := sc - 100_000;        -- keep the well open
							end if;
						end if;
						if sc > best then
							best := sc; k_out := kk; dx_out := d; lines_out := nl; land_out := Dropped(b, t);
						end if;
					end if;
				end loop;
			end loop;
		end procedure;

		procedure Press_for(signal btn : out std_logic; signal cmd : in std_logic; n : natural) is
			variable seen : natural := 0;
		begin
			if n = 0 then return; end if;
			btn <= '1';
			while seen < n loop
				wait until rising_edge(clock) and (cmd = '1' or new_piece = '1' or game_over = '1')
					for 30 * TICK * CLK_PERIOD;
				exit when cmd /= '1';
				seen := seen + 1;
			end loop;
			btn <= '0';
		end procedure;

		-- Rotate n times: one press per rotation (the Controller rotates once
		-- per press). Each press is held until the ROTATE pulse (or a lock,
		-- game over or 30 ticks without rotation), then released for a tick.
		procedure Press_rotate(n : natural) is
		begin
			for press in 1 to n loop
				button_rotate <= '1';
				wait until rising_edge(clock) and (rotate = '1' or new_piece = '1' or game_over = '1')
					for 30 * TICK * CLK_PERIOD;
				button_rotate <= '0';
				exit when rotate /= '1';
				Hold_ticks(1);
			end loop;
		end procedure;

		-- Pause the game, write one full frame of the View, resume.
		procedure Capture(name : string) is
			variable px, py : natural;
			variable pa     : std_logic;
		begin
			freeze <= true;
			wait for 200 * CLK_PERIOD;            -- pending pulses and the row check finish
			file_open(ppm, "sim/out/screen_" & name & ".ppm", write_mode);
			write(l, string'("P3")); writeline(ppm, l);
			write(l, string'("640 480")); writeline(ppm, l);
			write(l, string'("15")); writeline(ppm, l);
			loop
				wait until rising_edge(clock);
				next when pixel_tick /= '1';
				wait for 1 ns;
				exit when x = 799 and y = 524;
			end loop;
			px := x; py := y; pa := active;
			for t in 1 to 800 * 525 loop
				loop
					wait until rising_edge(clock);
					exit when pixel_tick = '1';
				end loop;
				wait for 1 ns;
				if pa = '1' then                  -- COLOR belongs to the previous pixel
					write(l, integer'image(to_integer(unsigned(color(11 downto 8)))) & " "
						& integer'image(to_integer(unsigned(color(7 downto 4)))) & " "
						& integer'image(to_integer(unsigned(color(3 downto 0)))));
					writeline(ppm, l);
				end if;
				px := x; py := y; pa := active;
			end loop;
			file_close(ppm);
			report "screenshot " & name & " (piece " & integer'image(pieces_s) & ")" severity note;
			freeze <= false;
		end procedure;

	begin
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';

		-- 1: the reset square, a few rows down
		Hold_ticks(5 * 50 + 20);
		Capture("1_start");

		while phase < 3 loop
			if game_over = '1' then
				if phase = 2 then
					Hold_ticks(3);
					Capture("5_game_over");
					phase := 3;
					exit;
				end if;
				Release_all;                      -- lost too early: restart
				Hold_ticks(20);
				button_rotate <= '1'; Hold_ticks(5); button_rotate <= '0';
			end if;
			Hold_ticks(6);
			next when game_over = '1';

			if phase = 2 then
				-- end the game: careless drops (random rotation and column)
				button_down <= '1';
				Press_rotate(Random(3));
				if Random(2) = 0 then
					Press_for(button_left, move_left, Random(5));
				else
					Press_for(button_right, move_right, Random(5));
				end if;
				wait until (rising_edge(clock) and (new_piece = '1' or game_over = '1'))
					for 2000 * TICK * CLK_PERIOD;
				button_down <= '0';

			elsif phase = 0 and Random(8) = 0 then
				-- a few careless pieces so the stack looks like a real game
				button_down <= '1';
				Press_rotate(Random(3));
				if Random(2) = 0 then
					Press_for(button_left, move_left, Random(5));
				else
					Press_for(button_right, move_right, Random(5));
				end if;
				wait until (rising_edge(clock) and (new_piece = '1' or game_over = '1'))
					for 2000 * TICK * CLK_PERIOD;
				button_down <= '0';

			else
				Plan(model_board_s, model_piece_s, phase = 1, k, dx, lines, landing);
				Press_rotate(k);
				if dx < 0 then
					Press_for(button_left, move_left, -dx);
				else
					Press_for(button_right, move_right, dx);
				end if;

				if phase = 0 and pieces_s >= 22 then
					-- 2: mid-game, the piece on its way down
					button_down <= '1';
					Hold_ticks(25);
					button_down <= '0';
					Capture("2_playing");
					phase := 1;
					phase1_start := pieces_s;
				elsif phase = 1 and (lines >= 3 or (lines = 2 and pieces_s > phase1_start + 150)
				                     or (lines = 1 and pieces_s > phase1_start + 400)) then
					-- 3: just above the rows it will complete
					button_down <= '1';
					while Bottom(model_piece_s) + 2 < Bottom(landing) and new_piece = '0' loop
						wait until rising_edge(clock);
					end loop;
					button_down <= '0';
					Capture("3_before_clear");
					-- 4: after the lock and the row removal
					button_down <= '1';
					wait until rising_edge(clock) and new_piece = '1' for 2000 * TICK * CLK_PERIOD;
					button_down <= '0';
					Capture("4_after_clear");
					phase := 2;
					next;
				end if;

				if new_piece = '0' and game_over = '0' then
					button_down <= '1';
					wait until (rising_edge(clock) and (new_piece = '1' or game_over = '1'))
						for 2000 * TICK * CLK_PERIOD;
					button_down <= '0';
				end if;
			end if;
		end loop;

		-- 6: a new game, KEY moves plus the gamepad's hold and drop, then pause
		Release_all;
		Hold_ticks(20);
		button_rotate <= '1'; Hold_ticks(5); button_rotate <= '0';
		Hold_ticks(6);
		button_hold <= '1'; Hold_ticks(12); button_hold <= '0';
		Hold_ticks(6);
		for i in 1 to 8 loop
			Plan(model_board_s, model_piece_s, false, k, dx, lines, landing);
			Press_rotate(k);
			if dx < 0 then
				Press_for(button_left, move_left, -dx);
			else
				Press_for(button_right, move_right, dx);
			end if;
			button_drop <= '1'; Hold_ticks(20); button_drop <= '0';
			Hold_ticks(4);
		end loop;
		Hold_ticks(150);
		gamepad_on <= '1';
		Hold_ticks(1);
		button_start <= '1'; Hold_ticks(1); button_start <= '0';
		Capture("6_pause");

		running <= false;
		report "tb_Tetris_Screenshots: done, " & integer'image(pieces_s) & " pieces" severity note;
		finish;
	end process;

end architecture;
