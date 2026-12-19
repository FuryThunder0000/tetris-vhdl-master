library ieee;
use ieee.std_logic_1164.all;
use std.env.all;
use work.tetris_package.all;
use work.tb_tetris_model.all;

-- Integration testbench: real Tetris_Controller + Tetris_Datapath, no View.
-- Time is compressed (TIME_10MS every TICK clocks); no button is pressed.
--
-- Step 5:  the reset piece (a square in columns 3-4) falls 18 rows, locks on
--          the floor (MERGE + NEW_PIECE in the same cycle), and the next piece
--          falls and locks on top of it.
-- Step 6:  buttons held move the piece to both walls; down held falls faster.
-- Step 11: with down held, pieces stack in the middle until a spawn is
--          blocked: GAME_OVER, nothing moves (even with down still held),
--          then a new button press restarts: CLEAR, NEW_PIECE one cycle
--          later, empty board, play resumes.

entity tb_Tetris_Game is
end entity;

architecture Sim of tb_Tetris_Game is
	constant CLK_PERIOD : time    := 20 ns;
	constant TICK       : natural := 4;

	signal clock           : std_logic := '0';
	signal reset_n         : std_logic := '0';
	signal time_10ms       : std_logic := '0';
	signal button_left     : std_logic := '0';
	signal button_right    : std_logic := '0';
	signal button_down     : std_logic := '0';
	signal button_rotate   : std_logic := '0';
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
	signal score           : score_type;
	signal query_cell      : block_pos_type := (col => 0, row => 0);
	signal cell_content    : board_cell_type;
	signal running         : boolean := true;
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

	controller : entity work.Tetris_Controller
		port map (
			CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms,
			BUTTON_LEFT => button_left, BUTTON_RIGHT => button_right,
			BUTTON_DOWN => button_down, BUTTON_ROTATE => button_rotate,
			CAN_MOVE_LEFT => can_move_left, CAN_MOVE_RIGHT => can_move_right,
			CAN_MOVE_DOWN => can_move_down, CAN_ROTATE => can_rotate, PIECE_OVERLAPS => piece_overlaps,
			ROW_IS_COMPLETE => row_is_complete,
			CLEAR => clear, MOVE_DOWN => move_down, MOVE_LEFT => move_left,
			MOVE_RIGHT => move_right, ROTATE => rotate, MERGE => merge,
			REMOVE_ROW => remove_row, ROW_INDEX => row_index,
			NEW_PIECE => new_piece, NEW_PIECE_TYPE => new_piece_type,
			GAME_OVER => game_over, NEXT_PIECE_TYPE => next_piece_type, SCORE => score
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

	stimulus : process
		variable errors : natural := 0;
		variable falls  : natural;
		variable n      : natural;

		procedure Fail(msg : string) is
		begin
			errors := errors + 1;
			report msg severity error;
		end procedure;

		procedure Step is
		begin
			wait until rising_edge(clock);
			wait for 1 ns;
		end procedure;

		-- Run until the next MERGE; count the MOVE_DOWN pulses on the way.
		procedure Until_merge(max_cycles : natural; falls_seen : out natural) is
			variable k : natural := 0;
		begin
			for i in 1 to max_cycles loop
				Step;
				if move_down = '1' then
					k := k + 1;
				end if;
				if merge = '1' then
					if new_piece /= '1' then
						Fail("MERGE without NEW_PIECE");
					end if;
					falls_seen := k;
					return;
				end if;
			end loop;
			Fail("no MERGE within " & integer'image(max_cycles) & " cycles");
			falls_seen := k;
		end procedure;

		-- Query a cell between clock edges (the Datapath answers combinationally).
		procedure Query(c : natural; r : natural; result : out board_cell_type) is
		begin
			query_cell <= (col => c, row => r);
			wait for 1 ns;
			result := cell_content;
		end procedure;

		procedure Count_filled(result : out natural) is
			variable cell : board_cell_type;
			variable k    : natural := 0;
		begin
			for c in 0 to BOARD_COLUMNS-1 loop
				for r in 0 to BOARD_ROWS-1 loop
					Query(c, r, cell);
					if cell.filled = '1' then
						k := k + 1;
					end if;
				end loop;
			end loop;
			result := k;
		end procedure;

		variable cell    : board_cell_type;
		variable t_spawn : natural;
	begin
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';

		-- 1. The reset square falls from rows 0-1 to rows 18-19 (18 moves) and locks.
		Until_merge(30 * 50 * TICK, falls);
		if falls /= 18 then
			Fail("square locked after " & integer'image(falls) & " falls, expected 18");
		end if;
		Step;  -- MERGE / NEW_PIECE applied on this edge
		for c in 3 to 4 loop
			for r in 18 to 19 loop
				Query(c, r, cell);
				if cell.filled /= '1' or cell.shape /= SHAPE_SQUARE then
					Fail("square not on the board at (" & integer'image(c) & "," & integer'image(r) & ")");
				end if;
			end loop;
		end loop;

		-- 2. The next piece falls and locks on top of the square.
		Until_merge(30 * 50 * TICK, falls);
		Step;
		Count_filled(n);
		-- two locked pieces + the newly spawned one (all disjoint)
		if n /= 3 * BLOCKS_PER_PIECE then
			Fail(integer'image(n) & " filled cells after the second lock, expected 12");
		end if;

		-- 3. Step 6: buttons held (no edge detection). Left until the wall:
		--    moves stop by themselves when CAN_MOVE_LEFT drops.
		button_left <= '1';
		n := 0;
		for i in 1 to 150 * TICK loop
			Step;
			if move_left = '1' then n := n + 1; end if;
		end loop;
		if can_move_left /= '0' or n = 0 or n > 5 then
			Fail("left: " & integer'image(n) & " moves, CAN_MOVE_LEFT = " & std_logic'image(can_move_left));
		end if;
		n := 0;
		for r in 0 to 12 loop
			Query(0, r, cell);
			if cell.filled = '1' then n := n + 1; end if;
		end loop;
		if n = 0 then
			Fail("left: the piece did not reach column 0");
		end if;
		button_left <= '0';

		--    Right until the other wall.
		button_right <= '1';
		n := 0;
		for i in 1 to 150 * TICK loop
			Step;
			if move_right = '1' then n := n + 1; end if;
		end loop;
		if can_move_right /= '0' or n < 5 then
			Fail("right: " & integer'image(n) & " moves, CAN_MOVE_RIGHT = " & std_logic'image(can_move_right));
		end if;
		n := 0;
		for r in 0 to 12 loop
			Query(BOARD_COLUMNS-1, r, cell);
			if cell.filled = '1' then n := n + 1; end if;
		end loop;
		if n = 0 then
			Fail("right: the piece did not reach column 9");
		end if;
		button_right <= '0';

		--    Down held: one row every 10 ticks.
		button_down <= '1';
		Step;
		falls := 0;
		for i in 1 to 50 * TICK loop
			Step;
			if move_down = '1' then falls := falls + 1; end if;
		end loop;
		if falls < 4 or falls > 6 then
			Fail("down held: " & integer'image(falls) & " falls in 50 ticks, expected 5");
		end if;
		button_down <= '0';

		-- 4. Step 11: stack pieces in the middle (down held) until game over.
		button_down <= '1';
		falls := 0;   -- locks
		t_spawn := 0;
		for i in 1 to 2000 * 50 * TICK loop
			Step;
			if new_piece = '1' then
				falls := falls + 1;
				t_spawn := i;
			end if;
			exit when game_over = '1';
		end loop;
		if game_over /= '1' then
			Fail("no game over after " & integer'image(falls) & " locks");
		else
			report "game over after " & integer'image(falls) & " locks" severity note;
		end if;
		n := 0;
		for c in 3 to 5 loop
			for r in 0 to 2 loop
				Query(c, r, cell);
				if cell.filled = '1' then n := n + 1; end if;
			end loop;
		end loop;
		if n = 0 then
			Fail("game over but the spawn area is empty");
		end if;

		--    Frozen while game over, even with down still held.
		n := 0;
		for i in 1 to 100 * TICK loop
			Step;
			if (move_down or move_left or move_right or rotate or merge or new_piece or clear) = '1' then
				n := n + 1;
			end if;
			if game_over /= '1' then
				Fail("left game over without a new button press");
				exit;
			end if;
		end loop;
		if n /= 0 then
			Fail(integer'image(n) & " commands issued during game over");
		end if;
		button_down <= '0';
		for i in 1 to 20 * TICK loop
			Step;
			if clear = '1' then Fail("CLEAR on button release"); end if;
		end loop;

		--    New press: CLEAR, then NEW_PIECE on the next cycle.
		button_rotate <= '1';
		Until_clear : for i in 1 to 10 loop
			Step;
			exit Until_clear when clear = '1';
		end loop;
		if clear /= '1' then
			Fail("no CLEAR after the restart press");
		end if;
		Step;
		if new_piece /= '1' or clear /= '0' then
			Fail("NEW_PIECE not issued on the cycle after CLEAR");
		end if;
		Step;
		if game_over /= '0' then
			Fail("still game over after the restart");
		end if;
		button_rotate <= '0';
		Count_filled(n);
		if n /= BLOCKS_PER_PIECE then
			Fail(integer'image(n) & " filled cells after restart, expected only the new piece (4)");
		end if;
		if Score_value(score) /= 0 then
			Fail("score " & integer'image(Score_value(score)) & " after restart, expected 0");
		end if;
		falls := 0;
		for i in 1 to 120 * TICK loop
			Step;
			if move_down = '1' then falls := falls + 1; end if;
			if game_over = '1' then
				Fail("game over again right after the restart");
				exit;
			end if;
		end loop;
		if falls < 2 then
			Fail("the new piece does not fall after the restart");
		end if;

		running <= false;
		if errors = 0 then
			report "tb_Tetris_Game: PASS" severity note;
		else
			report "tb_Tetris_Game: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
