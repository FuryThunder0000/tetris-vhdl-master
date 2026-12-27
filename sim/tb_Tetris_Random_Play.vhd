library ieee;
use ieee.std_logic_1164.all;
use ieee.math_real.all;
use std.env.all;
use work.tetris_package.all;
use work.tb_tetris_model.all;

-- Step 12: long random-play test of the whole game logic.
--
-- Real Tetris_Controller + Tetris_Datapath, time compressed (TIME_10MS every
-- TICK clocks). A "player" process places most pieces well (greedy search
-- on the model) and presses random buttons for the others (see below), so
-- rows are removed, games are lost and restarted many times. The checker shadows every command the Controller
-- issues with the reference model (tb_tetris_model) and checks, at every
-- clock edge:
--   * every command is legal in the model: MOVE_DOWN / MOVE_LEFT /
--     MOVE_RIGHT / ROTATE only when the piece can go there, MERGE only when
--     it cannot fall (and always with NEW_PIECE), REMOVE_ROW only on a
--     complete row, at most one move per cycle;
--   * the row check has finished before the next fall: no complete row is
--     left when MOVE_DOWN or MERGE comes;
--   * GAME_OVER rises only on a blocked spawn (the new piece, not moved
--     yet, cannot fall or sits on filled cells), and a blocked spawn is
--     never missed: a piece is never locked with no command since it
--     spawned, and its first command is never a move or rotation out of a
--     blocked spawn position;
--   * nothing happens during game over; CLEAR comes only on the cycle that
--     ends it and is followed by NEW_PIECE on the next cycle;
--   * Step 14: every NEW_PIECE spawns the piece NEXT_PIECE_TYPE showed
--     until then; SCORE equals the model's score (100 / 300 / 500 / 800
--     per lock for 1 / 2 / 3 / 4 rows), checked at every lock and when a
--     game ends, and is 0 again after each restart;
--   * Step 13, with GAMEPAD = true: a NEW_PIECE with neither MERGE nor
--     restart is a hold: at most one per piece, it spawns the held piece
--     (preview unchanged) or, the first time, the previewed one; HOLD_PIECE
--     and HOLD_VALID follow the model; no command comes during a pause;
-- and, between clock edges:
--   * the four CAN_* flags and PIECE_OVERLAPS match the model on every
--     cycle;
--   * all 200 cells (CELL_CONTENT through QUERY_CELL) match the model after
--     every MERGE, REMOVE_ROW and CLEAR, and when a game ends: a blocked
--     piece that overlaps the stack is not shown, the stack stays visible.
-- Coverage (games, pieces, rows, multi-row clears, rotations, every shape)
-- is reported and checked at the end.
--
-- The regression runs it twice: with the KEY buttons, and with
-- GAMEPAD = true (moves through Auto_Repeat, plus hold, drop and pause).
--
-- A spawn that overlaps the stack but could still fall is game over too
-- (PIECE_OVERLAPS, read only in the spawn check). Such spawns are counted
-- and reported; the checks above make sure each one ends the game.

entity tb_Tetris_Random_Play is
	generic
	(
		GAMES_TO_PLAY : positive := 100;  -- games to finish (game over) before stopping
		GAMEPAD       : boolean  := false;
		SEED1 : positive := 7;
		SEED2 : positive := 1234
	);
end entity;

architecture Sim of tb_Tetris_Random_Play is
	constant CLK_PERIOD : time    := 20 ns;
	constant TICK       : natural := 8;      -- clocks per TIME_10MS

	signal clock           : std_logic := '0';
	signal reset_n         : std_logic := '0';
	signal time_10ms       : std_logic := '0';
	signal button_left     : std_logic := '0';
	signal button_right    : std_logic := '0';
	signal button_down     : std_logic := '0';
	signal button_rotate   : std_logic := '0';
	signal button_drop     : std_logic := '0';
	signal button_hold     : std_logic := '0';
	signal button_start    : std_logic := '0';
	signal gamepad_on      : std_logic := '0';
	signal repeat_left     : std_logic := '0';
	signal repeat_right    : std_logic := '0';
	signal paused          : std_logic;
	signal hold_piece      : piece_type;
	signal hold_valid      : std_logic;
	signal can_move_left   : std_logic;
	signal can_move_right  : std_logic;
	signal can_move_down   : std_logic;
	signal can_rotate      : std_logic;
	signal piece_overlaps  : std_logic;
	signal row_is_complete : std_logic;
	signal clear           : std_logic;
	signal move_down       : std_logic;
	signal move_left       : std_logic;
	signal move_right      : std_logic;
	signal rotate          : std_logic;
	signal merge           : std_logic;
	signal remove_row      : std_logic;
	signal row_index       : integer range 0 to BOARD_ROWS-1;
	signal new_piece       : std_logic;
	signal new_piece_type  : piece_type;
	signal game_over       : std_logic;
	signal next_piece_type : piece_type;
	signal score_digits    : score_type;
	signal query_cell      : block_pos_type := (col => 0, row => 0);
	signal cell_content    : board_cell_type;
	signal running         : boolean := true;

	-- The checker's model, published for the player's planning
	signal model_board_s   : model_board_type := Empty_board;
	signal model_piece_s   : piece_type       := Spawn_position(PIECE_SQUARE);
begin

	clock <= not clock after CLK_PERIOD/2 when running;

	ticks : process(clock)
		variable n : natural := 0;
	begin
		if rising_edge(clock) then
			if n = TICK - 1 then
				n := 0;
				time_10ms <= '1';
			else
				n := n + 1;
				time_10ms <= '0';
			end if;
		end if;
	end process;

	pad : if GAMEPAD generate
		signal held_right : std_logic;
	begin
		gamepad_on <= '1';
		held_right <= button_right and not button_left;     -- as in Input_Unit
		left_repeat : entity work.Auto_Repeat
			port map (CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms,
			          HELD => button_left, PULSE => repeat_left);
		right_repeat : entity work.Auto_Repeat
			port map (CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms,
			          HELD => held_right, PULSE => repeat_right);
	end generate;

	controller : entity work.Tetris_Controller
		port map (
			CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms,
			BUTTON_LEFT => button_left, BUTTON_RIGHT => button_right,
			BUTTON_DOWN => button_down, BUTTON_ROTATE => button_rotate,
			GAMEPAD_ON => gamepad_on, REPEAT_LEFT => repeat_left, REPEAT_RIGHT => repeat_right,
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


	-- The player. After each spawn (once the spawn check is done), one of:
	--   * 2 times in 3, "greedy": from the checker's model, try every
	--     rotation (0 to 3) and shift (-5 to +5), drop the piece and score
	--     the board (rows completed, total height, holes, bumpiness, the
	--     usual Tetris heuristic); then hold rotate, then left or right,
	--     counting the ROTATE / MOVE_* pulses, and hold down until the
	--     piece locks. Rows fill up and get removed, often several at once;
	--   * 1 time in 3, "chaos": three random combinations of the four
	--     buttons, each held 1 to 30 ticks. This makes holes, so games end.
	-- After a game over: release everything, wait, press rotate to restart.
	player : process
		variable s1 : positive := SEED1;
		variable s2 : positive := SEED2;
		variable r  : real;
		variable best_k, best_dx, count : integer;

		impure function Chance(p : real) return std_logic is
		begin
			uniform(s1, s2, r);
			if r < p then return '1'; else return '0'; end if;
		end function;

		impure function Random(n : positive) return natural is
		begin
			uniform(s1, s2, r);
			return integer(trunc(r * real(n)));
		end function;

		procedure Release_all is
		begin
			button_left <= '0'; button_right <= '0'; button_down <= '0'; button_rotate <= '0';
			button_drop <= '0'; button_hold <= '0'; button_start <= '0';
		end procedure;

		procedure Hold_ticks(n : natural) is
		begin
			if n > 0 then
				wait for n * TICK * CLK_PERIOD;
			end if;
		end procedure;

		-- Score of the board after dropping piece p (higher is better).
		function Score(b : model_board_type; p : piece_type) return integer is
			variable q          : piece_type := p;
			variable landed     : model_board_type;
			variable lines      : natural := 0;
			variable row        : integer;
			variable h, prev_h  : natural;
			variable agg, holes, bump : natural := 0;
			variable top_found  : boolean;
		begin
			while Can_move(b, q, 0, 1) loop
				q := To_piece(q.shape, Moved(q, 0, 1));
			end loop;
			landed := Merged(b, q);
			row := BOARD_ROWS - 1;
			while row >= 0 loop
				if Row_complete(landed, row) then
					landed := Removed(landed, row);
					lines := lines + 1;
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
				if c > 0 then bump := bump + abs(h - prev_h); end if;
				prev_h := h;
			end loop;
			return 760 * lines - 510 * agg - 360 * holes - 180 * bump;
		end function;

		-- Best rotation count and shift for piece p on board b.
		procedure Plan(b : model_board_type; p : piece_type; k_out, dx_out : out integer) is
			variable q, t  : piece_type;
			variable ok    : boolean;
			variable sc, best : integer := integer'low;
		begin
			k_out := 0; dx_out := 0;
			q := p;
			for k in 0 to 3 loop
				if k > 0 then
					exit when not Rotation_allowed(b, q);
					q := To_piece(q.shape, Rotated(q));
				end if;
				for dx in -5 to 5 loop
					t := q; ok := true;
					for i in 1 to abs(dx) loop
						if dx < 0 and Can_move(b, t, -1, 0) then
							t := To_piece(t.shape, Moved(t, -1, 0));
						elsif dx > 0 and Can_move(b, t, 1, 0) then
							t := To_piece(t.shape, Moved(t, 1, 0));
						else
							ok := false;
						end if;
						exit when not ok;
					end loop;
					if ok then
						sc := Score(b, t);
						if sc > best then
							best := sc; k_out := k; dx_out := dx;
						end if;
					end if;
				end loop;
			end loop;
		end procedure;

		-- Hold a button until n pulses of the matching command (or the piece
		-- locks, or the game ends, or nothing happens for 30 ticks).
		procedure Press_for(signal btn : out std_logic; signal cmd : in std_logic; n : natural) is
			variable seen : natural := 0;
		begin
			if n = 0 then return; end if;
			btn <= '1';
			while seen < n loop
				wait until rising_edge(clock) and (cmd = '1' or new_piece = '1' or game_over = '1')
					for 30 * TICK * CLK_PERIOD;
				exit when cmd /= '1';    -- lock, game over or time-out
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
	begin
		wait until reset_n = '1';
		while running loop
			if game_over = '1' then
				Release_all;
				Hold_ticks(20);
				button_rotate <= '1';
				Hold_ticks(5);
				button_rotate <= '0';
			end if;
			Hold_ticks(6);          -- spawn check and row check done
			if game_over = '1' then
				next;
			end if;

			if Random(3) = 0 then
				for i in 1 to 3 loop
					button_left   <= Chance(0.25);
					button_right  <= Chance(0.25);
					button_down   <= Chance(0.40);
					button_rotate <= Chance(0.30);
					if GAMEPAD then
						button_drop  <= Chance(0.10);
						button_hold  <= Chance(0.30);
						button_start <= Chance(0.15);
					end if;
					Hold_ticks(1 + Random(30));
				end loop;
				Release_all;
				Hold_ticks(1);
				if paused = '1' then
					button_start <= '1'; Hold_ticks(2); button_start <= '0';
				end if;
			else
				if GAMEPAD and Random(4) = 0 then
					button_hold <= '1'; Hold_ticks(2); button_hold <= '0';
					Hold_ticks(4);
					next when game_over = '1';
				end if;
				Plan(model_board_s, model_piece_s, best_k, best_dx);
				Press_rotate(best_k);
				if best_dx < 0 then
					Press_for(button_left, move_left, -best_dx);
				else
					Press_for(button_right, move_right, best_dx);
				end if;
				if new_piece = '0' and game_over = '0' then
					if GAMEPAD and Random(2) = 0 then
						button_drop <= '1';
					else
						button_down <= '1';
					end if;
					wait until (rising_edge(clock) and (new_piece = '1' or game_over = '1')) or not running
						for 2000 * TICK * CLK_PERIOD;
					button_down <= '0';
					button_drop <= '0';
				end if;
			end if;
		end loop;
		wait;
	end process;


	checker : process
		variable m_board         : model_board_type := Empty_board;
		variable m_piece         : piece_type       := Spawn_position(PIECE_SQUARE);
		variable m_spawned       : piece_type       := Spawn_position(PIECE_SQUARE);  -- as spawned
		variable first_cmd_cycle : natural := 0;    -- cycles from the spawn to its first command
		variable spawn_cycle     : natural := 0;
		variable errors          : natural := 0;

		-- command values seen by the Datapath at this edge
		variable c_clear, c_md, c_ml, c_mr, c_rot, c_merge, c_rr, c_np, c_go : std_logic;
		variable c_type          : piece_type;
		variable c_row           : natural;
		variable last_next       : piece_type := PIECE_T;   -- NEXT_PIECE_TYPE at the previous edge
		variable c_paused        : std_logic;
		variable is_hold         : boolean;
		variable m_current       : piece_type := PIECE_SQUARE;   -- the falling piece's constant
		variable m_held          : piece_type := PIECE_SQUARE;
		variable m_held_valid    : boolean := false;
		variable m_hold_used     : boolean := false;
		variable holds, swaps, pauses, drops : natural := 0;
		variable last_paused     : std_logic := '0';
		variable last_md, md2    : std_logic := '0';   -- MOVE_DOWN 1 and 2 cycles ago
		variable m_score         : natural := 0;           -- model score, locks before the current one
		variable max_score       : natural := 0;
		variable score_checks    : natural := 0;

		variable prev_clear      : std_logic := '0';
		variable prev_go         : std_logic := '0';   -- GAME_OVER at the previous falling edge
		variable last_c_go       : std_logic := '0';   -- GAME_OVER at the previous rising edge
		variable cmds_since_spawn : natural := 1;   -- the reset piece is not checked
		variable board_changed   : boolean := true;
		variable n_moves         : natural;

		-- coverage
		variable games, pieces, rows, max_rows_one_lock, rows_this_lock : natural := 0;
		variable n_down, n_left, n_right, n_rot, n_board_checks, n_flag_checks : natural := 0;
		variable overlap_spawns  : natural := 0;
		variable overlap_games   : natural := 0;   -- games ended by a piece that overlaps the stack
		variable cycles          : natural := 0;
		type shape_count_type is array(shape_type) of natural;
		variable shapes          : shape_count_type := (others => 0);

		procedure Fail(msg : string) is
		begin
			errors := errors + 1;
			report msg severity error;
			if errors >= 10 then
				report "tb_Tetris_Random_Play: FAIL, stopping after 10 errors" severity failure;
				finish;
			end if;
		end procedure;

		impure function Any_row_complete return boolean is
		begin
			for r in 0 to BOARD_ROWS-1 loop
				if Row_complete(m_board, r) then
					return true;
				end if;
			end loop;
			return false;
		end function;

		function Bit_of(b : boolean) return std_logic is
		begin
			if b then return '1'; else return '0'; end if;
		end function;

		-- Compare all 200 cells with the model. Runs between clock edges in
		-- delta cycles only (the Datapath answers combinationally), so the
		-- state cannot change during the comparison.
		procedure Check_board(tag : string) is
			variable expected : board_cell_type;
		begin
			for c in 0 to BOARD_COLUMNS-1 loop
				for r in 0 to BOARD_ROWS-1 loop
					query_cell <= (col => c, row => r);
					wait for 0 ns; wait for 0 ns; wait for 0 ns;
					expected := Cell_at(m_board, m_piece, c, r);
					if cell_content.filled /= expected.filled
						or (expected.filled = '1' and cell_content.shape /= expected.shape) then
						Fail(tag & ": cell (" & integer'image(c) & "," & integer'image(r)
							& ") differs from the model (game " & integer'image(games + 1) & ")");
						return;
					end if;
				end loop;
			end loop;
			n_board_checks := n_board_checks + 1;
		end procedure;
	begin
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';

		while games < GAMES_TO_PLAY and cycles < 400_000_000 loop
			-- ======== rising edge: the commands the Datapath sees now ========
			wait until rising_edge(clock);
			cycles  := cycles + 1;
			c_clear := clear;  c_md := move_down;  c_ml := move_left;  c_mr := move_right;
			c_rot   := rotate; c_merge := merge;   c_rr := remove_row; c_np := new_piece;
			c_type  := new_piece_type; c_row := row_index; c_go := game_over;

			c_paused := paused;
			is_hold  := c_np = '1' and c_merge = '0' and prev_clear = '0';

			-- Step 13: holds and pauses.
			if is_hold then
				if m_hold_used then Fail("second hold of the same piece"); end if;
				holds := holds + 1;
				if m_held_valid then
					swaps := swaps + 1;
					if c_type /= m_held then
						Fail("hold spawned " & shape_type'image(c_type.shape) & ", the held piece is "
							& shape_type'image(m_held.shape));
					end if;
					if next_piece_type /= last_next then Fail("a swap changed the preview"); end if;
				end if;
			end if;
			if c_paused = '1' then
				if last_paused = '0' then pauses := pauses + 1; end if;
				if (c_md or c_ml or c_mr or c_rot or c_merge or c_np or c_clear) = '1' then
					Fail("command issued during a pause");
				end if;
			end if;
			last_paused := c_paused;
			if c_md = '1' and md2 = '1' and last_md = '0' then drops := drops + 1; end if;  -- two rows in 2 cycles
			md2 := last_md;  last_md := c_md;

			-- Step 14: the spawned piece is the one the preview showed.
			if c_np = '1' and cycles > 1 and not (is_hold and m_held_valid) and c_type /= last_next then
				Fail("NEW_PIECE spawned " & shape_type'image(c_type.shape) & " but the preview showed "
					& shape_type'image(last_next.shape));
			end if;
			last_next := next_piece_type;

			n_moves := 0;
			if c_md  = '1' then n_moves := n_moves + 1; end if;
			if c_ml  = '1' then n_moves := n_moves + 1; end if;
			if c_mr  = '1' then n_moves := n_moves + 1; end if;
			if c_rot = '1' then n_moves := n_moves + 1; end if;
			if n_moves > 1 then
				Fail("more than one move command in the same cycle");
			end if;

			if c_go = '1' and (n_moves /= 0 or c_merge = '1' or c_np = '1' or c_rr = '1') then
				Fail("command issued during game over");
			end if;
			-- CLEAR leaves ST_GAME_OVER on the same edge it is registered, so
			-- the Datapath sees it on the cycle right after game over.
			if c_clear = '1' and last_c_go = '0' then
				Fail("CLEAR outside game over");
			end if;
			if prev_clear = '1' and c_np = '0' then
				Fail("no NEW_PIECE on the cycle after CLEAR");
			end if;
			if is_hold and not GAMEPAD then
				Fail("NEW_PIECE without MERGE or restart");
			end if;

			if c_md = '1' then
				if not Can_move(m_board, m_piece, 0, 1) then Fail("MOVE_DOWN where the piece cannot fall"); end if;
				if Any_row_complete then Fail("MOVE_DOWN while a row is still complete"); end if;
			end if;
			if c_ml = '1' and not Can_move(m_board, m_piece, -1, 0) then Fail("illegal MOVE_LEFT"); end if;
			if c_mr = '1' and not Can_move(m_board, m_piece, 1, 0) then Fail("illegal MOVE_RIGHT"); end if;
			if c_rot = '1' and not Rotation_allowed(m_board, m_piece) then Fail("illegal ROTATE"); end if;
			if c_merge = '1' then
				if Can_move(m_board, m_piece, 0, 1) then Fail("MERGE of a piece that could still fall"); end if;
				if c_np = '0' then Fail("MERGE without NEW_PIECE"); end if;
				if Any_row_complete then Fail("MERGE while a row is still complete"); end if;
				if cmds_since_spawn = 0 then
					Fail("blocked spawn locked without game over (missed game over)");
				end if;
			end if;
			-- First command of a new piece: it comes after the spawn check, on
			-- the same board, so the piece must be able to fall and must not
			-- overlap the stack (otherwise the check missed a blocked spawn and
			-- the piece escapes sideways or falls through the stack).
			if cmds_since_spawn = 0 and (c_ml = '1' or c_mr = '1' or c_rot = '1' or c_md = '1')
				and (not Can_move(m_board, m_piece, 0, 1) or not Fits(m_board, Blocks_of(m_piece))) then
				Fail("blocked spawn moved instead of game over (missed game over)");
			end if;
			if c_rr = '1' and not Row_complete(m_board, c_row) then
				Fail("REMOVE_ROW on incomplete row " & integer'image(c_row));
			end if;
			if errors > 0 then
				-- the model can no longer follow the design
				report "tb_Tetris_Random_Play: FAIL" severity failure;
				finish;
			end if;

			-- ======== apply the commands to the model (Datapath priorities) ========
			if c_clear = '1' then
				m_board := Empty_board;
				board_changed := true;
			elsif c_rr = '1' then
				m_board := Removed(m_board, c_row);
				board_changed := true;
				rows := rows + 1;
				rows_this_lock := rows_this_lock + 1;
				if rows_this_lock > max_rows_one_lock then max_rows_one_lock := rows_this_lock; end if;
			elsif c_merge = '1' then
				m_board := Merged(m_board, m_piece);
				board_changed := true;
			end if;

			if c_np = '1' then
				-- Step 14: score. A lock's rows are all removed before the next
				-- NEW_PIECE, so the design's score must include them now.
				if prev_clear = '1' then
					m_score := 0;          -- restart: the score resets on this same edge
				elsif not is_hold then
					m_score := m_score + Lock_points(rows_this_lock);
					if Score_value(score_digits) /= m_score then
						Fail("score " & integer'image(Score_value(score_digits)) & ", model "
							& integer'image(m_score) & " (game " & integer'image(games + 1) & ")");
					end if;
					score_checks := score_checks + 1;
					if m_score > max_score then max_score := m_score; end if;
				end if;
				if is_hold then
					m_held := m_current;  m_held_valid := true;  m_hold_used := true;
				else
					m_hold_used := false;
					if prev_clear = '1' then m_held_valid := false; end if;
				end if;
				m_current := c_type;
				m_piece := Spawn_position(c_type);
				m_spawned := m_piece;
				spawn_cycle := cycles;
				cmds_since_spawn := 0;
				if not is_hold then rows_this_lock := 0; end if;
				pieces := pieces + 1;
				shapes(c_type.shape) := shapes(c_type.shape) + 1;
				-- c_merge applied above: the spawn is checked against the new board
				if not Fits(m_board, Blocks_of(m_piece)) and Can_move(m_board, m_piece, 0, 1) then
					overlap_spawns := overlap_spawns + 1;
				end if;
			elsif c_md = '1' then
				m_piece := To_piece(m_piece.shape, Moved(m_piece, 0, 1));
				cmds_since_spawn := cmds_since_spawn + 1;  n_down := n_down + 1;
			elsif c_rot = '1' then
				m_piece := To_piece(m_piece.shape, Rotated(m_piece));
				cmds_since_spawn := cmds_since_spawn + 1;  n_rot := n_rot + 1;
			elsif c_ml = '1' then
				m_piece := To_piece(m_piece.shape, Moved(m_piece, -1, 0));
				cmds_since_spawn := cmds_since_spawn + 1;  n_left := n_left + 1;
			elsif c_mr = '1' then
				m_piece := To_piece(m_piece.shape, Moved(m_piece, 1, 0));
				cmds_since_spawn := cmds_since_spawn + 1;  n_right := n_right + 1;
			end if;
			-- The Controller updates its held piece with NEW_PIECE, so both agree here.
			if c_np = '1' and ((hold_valid = '1') /= m_held_valid or (m_held_valid and hold_piece /= m_held)) then
				Fail("HOLD_PIECE / HOLD_VALID differ from the model");
			end if;
			prev_clear := c_clear;
			last_c_go  := c_go;
			if c_np = '1' or n_moves /= 0 or board_changed then
				model_board_s <= m_board;
				model_piece_s <= m_piece;
			end if;

			-- ======== falling edge: state settled, compare with the model ========
			wait until falling_edge(clock);

			if can_move_left /= Bit_of(Can_move(m_board, m_piece, -1, 0))
				or can_move_right /= Bit_of(Can_move(m_board, m_piece, 1, 0))
				or can_move_down /= Bit_of(Can_move(m_board, m_piece, 0, 1))
				or can_rotate /= Bit_of(Rotation_allowed(m_board, m_piece))
				or piece_overlaps /= Bit_of(not Fits(m_board, Blocks_of(m_piece))) then
				Fail("CAN_* / PIECE_OVERLAPS flags differ from the model (game " & integer'image(games + 1) & ")");
			end if;
			n_flag_checks := n_flag_checks + 1;

			if game_over = '1' and prev_go = '0' then
				-- the last lock's rows were removed before the spawn check
				if Score_value(score_digits) /= m_score + Lock_points(rows_this_lock) then
					Fail("score " & integer'image(Score_value(score_digits)) & " at game over, model "
						& integer'image(m_score + Lock_points(rows_this_lock)));
				end if;
				score_checks := score_checks + 1;
				games := games + 1;
				if Can_move(m_board, m_piece, 0, 1) and Fits(m_board, Blocks_of(m_piece)) then
					Fail("GAME_OVER although the new piece can fall and does not overlap");
				end if;
				if cmds_since_spawn /= 0 then
					Fail("GAME_OVER for a piece that already moved (" & integer'image(cmds_since_spawn)
						& " commands since the spawn " & integer'image(cycles - spawn_cycle)
						& " cycles ago; the spawn position could fall: "
						& boolean'image(Can_move(m_board, m_spawned, 0, 1)) & ")");
				end if;
			end if;
			if game_over = '1' and prev_go = '0' then
				-- what the player sees: a piece that overlaps the stack must
				-- not cover it
				Check_board("at game over");
				if Overlaps(m_board, m_piece) then
					overlap_games := overlap_games + 1;
				end if;
			end if;
			prev_go := game_over;

			if board_changed then
				Check_board("after MERGE / REMOVE_ROW / CLEAR");
				board_changed := false;
			end if;
		end loop;

		running <= false;
		report "games " & integer'image(games) & ", pieces " & integer'image(pieces)
			& ", rows removed " & integer'image(rows) & " (max " & integer'image(max_rows_one_lock)
			& " in one lock), moves down/left/right/rotate " & integer'image(n_down) & "/"
			& integer'image(n_left) & "/" & integer'image(n_right) & "/" & integer'image(n_rot) severity note;
		report integer'image(n_board_checks) & " full-board comparisons, " & integer'image(n_flag_checks)
			& " flag comparisons, " & integer'image(cycles) & " cycles" severity note;
		for s in shape_type loop
			report "  " & shape_type'image(s) & ": " & integer'image(shapes(s)) & " spawns" severity note;
			if shapes(s) = 0 then
				Fail("shape " & shape_type'image(s) & " never spawned");
			end if;
		end loop;
		report integer'image(score_checks) & " score comparisons, best game " & integer'image(max_score)
			& " points" severity note;
		if GAMEPAD then
			report "gamepad: " & integer'image(holds) & " holds (" & integer'image(swaps) & " swaps), "
				& integer'image(pauses) & " pauses, " & integer'image(drops) & " rows of hard drop" severity note;
			if swaps = 0 or pauses = 0 or drops = 0 then Fail("hold, pause or drop never exercised"); end if;
		end if;
		if max_score = 0 then Fail("the score never moved"); end if;
		report "spawns overlapping the stack that could still fall (game over): "
			& integer'image(overlap_spawns) severity note;
		report "games ended by a piece overlapping the stack (checked: not shown): "
			& integer'image(overlap_games) severity note;
		if overlap_games = 0 then Fail("no game ended with an overlapping piece"); end if;

		if games < GAMES_TO_PLAY then Fail("only " & integer'image(games) & " games finished"); end if;
		if rows = 0 then Fail("no row was ever removed"); end if;
		if max_rows_one_lock < 2 then Fail("never more than one row removed by one lock"); end if;
		if n_rot = 0 or n_left = 0 or n_right = 0 then Fail("a move type was never exercised"); end if;

		if errors = 0 then
			report "tb_Tetris_Random_Play: PASS (" & integer'image(games) & " games)" severity note;
		else
			report "tb_Tetris_Random_Play: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
