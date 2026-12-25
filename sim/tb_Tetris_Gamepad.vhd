library ieee;
use ieee.std_logic_1164.all;
use std.env.all;
use work.tetris_package.all;
use work.tb_tetris_model.all;

-- Self-checking testbench for the gamepad side of the game (Step 13):
-- Auto_Repeat + Tetris_Controller (GAMEPAD_ON = '1') + Tetris_Datapath.
-- Time is compressed: TIME_10MS every TICK clocks. The reading of the
-- 74HC165 itself is tested in tb_Input_Unit.
--
-- The model of the falling piece follows the commands the Datapath sees.
--   1. Moves: a tap moves one column within 2 ticks; held, the piece moves
--      at once, after 20 ticks, then every 5, up to the wall; a refused move
--      is dropped; rotate acts within 2 ticks; rotate and left pressed
--      together both happen.
--   2. Hard drop: the piece falls to its landing place and locks within 8
--      ticks of the press (at most 40 clocks of fall: 5 of these compressed
--      ticks, 0.8 us on the board), exactly where the model says; holding
--      drop does not drop the next piece; a drop on the ground locks at once.
--   3. Pause: no command for 200 ticks, presses during it are forgotten, the
--      piece then falls on from the same place; also right after a lock
--      (spawn check pending); GAMEPAD_ON = '0' resumes.
--      The fall countdown stops during the pause.
--   4. Hold: the first hold stores the falling piece and spawns the next
--      one, the second hold is refused until a lock, then the pieces are
--      swapped (the preview does not change); a held piece comes back in its
--      spawn orientation.
--   5. Game over by hard drops only, with a pause right after every lock
--      (the blocked spawn must still be seen after the pause); start
--      restarts and does not pause, and empties the hold box.

entity tb_Tetris_Gamepad is
end entity;

architecture Sim of tb_Tetris_Gamepad is
	constant CLK_PERIOD : time    := 20 ns;
	constant TICK       : natural := 8;

	signal clock           : std_logic := '0';
	signal reset_n         : std_logic := '0';
	signal time_10ms       : std_logic := '0';
	signal b_left, b_right, b_down, b_rotate : std_logic := '0';
	signal b_drop, b_start, b_hold : std_logic := '0';
	signal gamepad_on          : std_logic := '1';
	signal rep_left, rep_right : std_logic;
	signal can_move_left, can_move_right, can_move_down, can_rotate, piece_overlaps : std_logic;
	signal row_is_complete : std_logic;
	signal clear, move_down, move_left, move_right, rotate, merge, remove_row, new_piece : std_logic;
	signal row_index       : integer range 0 to BOARD_ROWS-1;
	signal new_piece_type  : piece_type;
	signal next_piece_type : piece_type;
	signal game_over       : std_logic;
	signal paused          : std_logic;
	signal hold_piece      : piece_type;
	signal hold_valid      : std_logic;
	signal score_digits    : score_type;
	signal cell_content    : board_cell_type;
	signal running         : boolean := true;

	-- Seen by the Datapath so far
	signal tick_count : natural := 0;
	signal pause_errors, lock_errors : natural := 0;
	signal n_down, n_left, n_right, n_rot, n_merge, n_spawn : natural := 0;
	signal board_s    : model_board_type := Empty_board;
	signal piece_s    : piece_type       := Spawn_position(PIECE_SQUARE);
begin

	clock <= not clock after CLK_PERIOD/2 when running;

	ticks : process(clock)
		variable n : natural := 0;
	begin
		if rising_edge(clock) then
			time_10ms <= '0';
			if n = TICK - 1 then
				n := 0;
				time_10ms  <= '1';
				tick_count <= tick_count + 1;
			else
				n := n + 1;
			end if;
		end if;
	end process;

	left_repeat : entity work.Auto_Repeat
		port map (CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms, HELD => b_left, PULSE => rep_left);
	right_repeat : entity work.Auto_Repeat
		port map (CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms, HELD => b_right, PULSE => rep_right);

	controller : entity work.Tetris_Controller
		port map (
			CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms,
			BUTTON_LEFT => b_left, BUTTON_RIGHT => b_right,
			BUTTON_DOWN => b_down, BUTTON_ROTATE => b_rotate,
			GAMEPAD_ON => gamepad_on, REPEAT_LEFT => rep_left, REPEAT_RIGHT => rep_right,
			BUTTON_DROP => b_drop, BUTTON_START => b_start, BUTTON_HOLD => b_hold,
			CAN_MOVE_LEFT => can_move_left, CAN_MOVE_RIGHT => can_move_right,
			CAN_MOVE_DOWN => can_move_down, CAN_ROTATE => can_rotate, PIECE_OVERLAPS => piece_overlaps,
			ROW_IS_COMPLETE => row_is_complete,
			CLEAR => clear, MOVE_DOWN => move_down, MOVE_LEFT => move_left,
			MOVE_RIGHT => move_right, ROTATE => rotate, MERGE => merge,
			REMOVE_ROW => remove_row, ROW_INDEX => row_index,
			NEW_PIECE => new_piece, NEW_PIECE_TYPE => new_piece_type,
			GAME_OVER => game_over, PAUSED => paused, NEXT_PIECE_TYPE => next_piece_type, SCORE => score_digits,
			HOLD_PIECE => hold_piece, HOLD_VALID => hold_valid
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
			QUERY_CELL => (col => 0, row => 0), CELL_CONTENT => cell_content
		);

	-- During a pause nothing may reach the Datapath (a row check already
	-- running may finish).
	pause_check : process(clock)
	begin
		if rising_edge(clock) and paused = '1' then
			assert (move_down or move_left or move_right or rotate or merge or new_piece or clear) = '0'
				report "command issued during a pause" severity error;
			if (move_down or move_left or move_right or rotate or merge or new_piece or clear) = '1' then
				pause_errors <= pause_errors + 1;
			end if;
		end if;
	end process;

	shadow : process(clock)
		variable b : model_board_type := Empty_board;
		variable p : piece_type       := Spawn_position(PIECE_SQUARE);
	begin
		if rising_edge(clock) and reset_n = '1' then
			if clear = '1' then
				b := Empty_board;
			elsif remove_row = '1' then
				b := Removed(b, row_index);
			elsif merge = '1' then
				if not Fits(b, Blocks_of(p)) then
					report "a piece that overlaps the stack was locked (missed game over)" severity error;
					lock_errors <= lock_errors + 1;
				end if;
				b := Merged(b, p);
				n_merge <= n_merge + 1;
			end if;
			if new_piece = '1' then
				p := Spawn_position(new_piece_type);
				n_spawn <= n_spawn + 1;
			elsif move_down = '1' then
				p := To_piece(p.shape, Moved(p, 0, 1));  n_down <= n_down + 1;
			elsif rotate = '1' then
				p := To_piece(p.shape, Rotated(p));      n_rot <= n_rot + 1;
			elsif move_left = '1' then
				p := To_piece(p.shape, Moved(p, -1, 0)); n_left <= n_left + 1;
			elsif move_right = '1' then
				p := To_piece(p.shape, Moved(p, 1, 0));  n_right <= n_right + 1;
			end if;
			board_s <= b;
			piece_s <= p;
		end if;
	end process;

	stimulus : process
		variable errors : natural := 0;
		variable n, t0  : natural;
		variable expected_board : model_board_type;
		variable before : piece_type;
		variable first_shape, second_shape, preview : shape_type;
		variable merges : natural;

		function Dropped(b : model_board_type; p : piece_type) return piece_type is
			variable q : piece_type := p;
		begin
			while Can_move(b, q, 0, 1) loop
				q := To_piece(q.shape, Moved(q, 0, 1));
			end loop;
			return q;
		end function;

		function Same_cells(a, b : model_board_type) return boolean is
		begin
			for c in a'range(1) loop
				for r in a'range(2) loop
					if a(c, r).filled /= b(c, r).filled
						or (a(c, r).filled = '1' and a(c, r).shape /= b(c, r).shape) then
						return false;
					end if;
				end loop;
			end loop;
			return true;
		end function;

		procedure Fail(msg : string) is
		begin
			errors := errors + 1;
			report msg severity error;
		end procedure;

		procedure Hold_ticks(k : natural) is
		begin
			wait for k * TICK * CLK_PERIOD;
		end procedure;

		procedure Expect(what : string; got, expected : integer) is
		begin
			if got /= expected then
				Fail(what & ": " & integer'image(got) & ", expected " & integer'image(expected));
			end if;
		end procedure;

		-- Press a button for a few ticks, then wait for its action.
		procedure Tap(signal b : out std_logic) is
		begin
			b <= '1'; Hold_ticks(2);
			b <= '0'; Hold_ticks(1);
		end procedure;

		-- Wait until counter c changes; check the number of ticks since t0.
		procedure Next_move(signal c : in natural; what : string; low, high : natural) is
		begin
			wait on c for 40 * TICK * CLK_PERIOD;
			if not c'event then
				Fail(what & ": nothing happened");
			elsif tick_count - t0 < low or tick_count - t0 > high then
				Fail(what & " after " & integer'image(tick_count - t0) & " ticks, expected "
					& integer'image(low) & " to " & integer'image(high));
			end if;
			t0 := tick_count;
		end procedure;
	begin
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';
		Hold_ticks(3);

		-- ===== 1. Moves (reset square, columns 3 and 4) =====
		Tap(b_left);
		Expect("columns moved by a tap on left", n_left, 1);
		Hold_ticks(30);
		Expect("columns moved after the tap was released", n_left, 1);
		t0 := tick_count;
		b_left <= '1';                              -- column 2 -> 0
		Next_move(n_left, "held left, first move", 0, 2);
		Next_move(n_left, "held left, first repeat", 19, 21);
		Hold_ticks(30);
		Expect("left moves up to the wall", n_left, 3);
		Expect("column at the left wall", piece_s.blocks(0).col, 0);
		b_left <= '0';
		Hold_ticks(1);
		t0 := tick_count;
		b_right <= '1';                             -- column 0 -> 8
		Next_move(n_right, "held right, first move", 0, 2);
		Next_move(n_right, "held right, first repeat", 19, 21);
		for k in 3 to 8 loop
			Next_move(n_right, "held right, repeat", 5, 5);
		end loop;
		Hold_ticks(20);
		Expect("right moves up to the wall", n_right, 8);
		b_right <= '0';
		Tap(b_right);                               -- refused at the wall ...
		Tap(b_left);
		Hold_ticks(10);
		Expect("right moves after a refused press", n_right, 8);  -- ... and not done later
		Expect("left moves", n_left, 4);

		-- Lock the square, then rotate the T (first preview after reset)
		b_down <= '1';
		wait until n_merge = 1 for 400 * TICK * CLK_PERIOD;
		b_down <= '0';
		Expect("locks", n_merge, 1);
		n := n_down;                                -- on the top row the T has no room
		wait until n_down = n + 2 for 200 * TICK * CLK_PERIOD;   -- to rotate
		Tap(b_rotate);
		Expect("rotations for one press", n_rot, 1);
		n := n_left;
		wait until falling_edge(clock);
		b_rotate <= '1'; b_left <= '1';             -- same clock: both must happen
		Hold_ticks(4);
		b_rotate <= '0'; b_left <= '0';
		Expect("rotations (rotate + left)", n_rot, 2);
		Expect("left moves (rotate + left)", n_left, n + 1);

		-- ===== 2. Hard drop =====
		n := n_merge;
		expected_board := Merged(board_s, Dropped(board_s, piece_s));
		b_drop <= '1';
		Hold_ticks(8);
		Expect("locks 8 ticks after a drop press", n_merge, n + 1);
		if not Same_cells(board_s, expected_board) then Fail("hard drop: wrong landing place"); end if;
		Hold_ticks(40);                              -- drop still held
		Expect("locks while drop stays held", n_merge, n + 1);
		b_drop <= '0';
		-- on the ground: no MOVE_DOWN, locks at once
		b_down <= '1';
		wait until can_move_down = '0' for 400 * TICK * CLK_PERIOD;
		b_down <= '0';
		n := n_merge; t0 := n_down;
		expected_board := Merged(board_s, piece_s);
		Tap(b_drop);
		Expect("locks (drop on the ground)", n_merge, n + 1);
		Expect("falls (drop on the ground)", n_down, t0);
		if not Same_cells(board_s, expected_board) then Fail("drop on the ground: wrong board"); end if;

		-- ===== 3. Pause =====
		Hold_ticks(10);
		before := piece_s;
		b_start <= '1'; Hold_ticks(1);
		if paused /= '1' then Fail("start does not pause"); end if;
		Hold_ticks(30);                              -- start still held: stays paused
		b_start <= '0';
		Tap(b_left); Tap(b_rotate); Tap(b_drop);     -- forgotten
		b_down <= '1'; Hold_ticks(150); b_down <= '0';
		if paused /= '1' then Fail("pause ended by itself"); end if;
		if piece_s /= before then Fail("the piece moved during the pause"); end if;
		n := n_merge; t0 := n_down;
		Tap(b_start);
		if paused /= '0' then Fail("start does not resume"); end if;
		Hold_ticks(8);
		if piece_s.blocks(0).col /= before.blocks(0).col or n_merge /= n then
			Fail("a press made during the pause acted after it");
		end if;
		wait until n_down = t0 + 2 for 110 * TICK * CLK_PERIOD;
		Expect("falls after the pause", n_down, t0 + 2);
		-- the fall countdown stops: 20 ticks before + 30 after = one period
		wait on n_down for 60 * TICK * CLK_PERIOD;
		Hold_ticks(20);
		b_start <= '1'; Hold_ticks(2); b_start <= '0';
		Hold_ticks(45);
		b_start <= '1';
		wait until paused = '0' for 5 * CLK_PERIOD;
		b_start <= '0';
		t0 := tick_count;
		Next_move(n_down, "fall after a pause 20 ticks into the countdown", 29, 31);
		-- pause on the clock after a lock: the spawn check must still happen
		b_drop <= '1';
		wait until rising_edge(clock) and merge = '1' for 8 * TICK * CLK_PERIOD;
		b_start <= '1'; b_drop <= '0';
		Hold_ticks(20);
		b_start <= '0';
		if paused /= '1' then Fail("start right after a lock does not pause"); end if;
		t0 := n_down;
		Hold_ticks(80);
		Expect("falls while paused after a lock", n_down, t0);
		wait until falling_edge(clock);
		gamepad_on <= '0';                           -- back to the KEY buttons: resumes
		wait for 3 * CLK_PERIOD;
		if paused /= '0' then Fail("still paused with GAMEPAD_ON = '0'"); end if;
		gamepad_on <= '1';
		wait until n_down = t0 + 1 for 60 * TICK * CLK_PERIOD;
		Expect("falls after resuming", n_down, t0 + 1);

		if game_over = '1' then Fail("unexpected game over"); end if;

		-- ===== 4. Hold =====
		if hold_valid /= '0' then Fail("a piece is held before any hold"); end if;
		n := n_down;
		wait until n_down = n + 2 for 200 * TICK * CLK_PERIOD;
		Tap(b_rotate); Tap(b_left);                  -- the held copy must not keep this
		first_shape  := piece_s.shape;
		second_shape := next_piece_type.shape;
		merges := n_merge;
		b_hold <= '1'; Hold_ticks(3);                -- first hold: next piece spawns
		if piece_s /= Spawn_position(Constant_of(second_shape)) then Fail("first hold: wrong piece spawned"); end if;
		if hold_valid /= '1' or hold_piece /= Constant_of(first_shape) then Fail("first hold: wrong piece held"); end if;
		n := n_spawn;
		Hold_ticks(10); b_hold <= '0'; Hold_ticks(2);
		Tap(b_hold); Tap(b_hold);                    -- refused: already used
		Expect("spawns by a second hold of the same piece", n_spawn, n);
		if hold_piece /= Constant_of(first_shape) then Fail("refused hold changed the held piece"); end if;
		Expect("locks caused by hold", n_merge, merges);
		Tap(b_drop); Hold_ticks(8);
		Expect("locks after hold and drop", n_merge, merges + 1);
		Expect("spawns after hold and drop", n_spawn, n + 1);   -- refused holds are forgotten
		second_shape := piece_s.shape;               -- now swap
		preview      := next_piece_type.shape;
		Tap(b_hold);
		Expect("spawns by a swap", n_spawn, n + 2);
		if piece_s.shape /= first_shape or piece_s /= Spawn_position(Constant_of(first_shape)) then
			Fail("swap: the held piece did not come back in its spawn position");
		end if;
		if hold_piece /= Constant_of(second_shape) then Fail("swap: wrong piece held"); end if;
		if next_piece_type.shape /= preview then Fail("swap: the preview changed"); end if;

		-- ===== 5. Game over by hard drops, restart with start =====
		for k in 1 to 40 loop
			exit when game_over = '1';
			b_drop <= '1';
			wait until rising_edge(clock) and merge = '1' for 8 * TICK * CLK_PERIOD;
			b_drop <= '0';
			b_start <= '1'; Hold_ticks(1); b_start <= '0'; Hold_ticks(2);
			if paused /= '1' then Fail("no pause right after a lock"); end if;
			Tap(b_start);
			Hold_ticks(4);
		end loop;
		if game_over /= '1' then Fail("no game over after 40 hard drops"); end if;
		if Can_move(board_s, piece_s, 0, 1) and Fits(board_s, Blocks_of(piece_s)) then
			Fail("game over although the new piece can fall");
		end if;
		n := n_spawn;
		b_start <= '1'; Hold_ticks(20); b_start <= '0';
		if game_over /= '0' or paused /= '0' then Fail("start does not restart cleanly"); end if;
		Expect("spawns at the restart", n_spawn, n + 1);
		if hold_valid /= '0' then Fail("a piece is still held after the restart"); end if;
		if not Same_cells(board_s, Empty_board) then Fail("board not empty after the restart"); end if;
		t0 := n_down;
		Hold_ticks(110);
		if n_down < t0 + 2 then Fail("the piece does not fall after the restart"); end if;

		errors := errors + pause_errors + lock_errors;

		running <= false;
		if errors = 0 then
			report "tb_Tetris_Gamepad: PASS" severity note;
		else
			report "tb_Tetris_Gamepad: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
