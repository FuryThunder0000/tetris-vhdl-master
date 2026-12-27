library ieee;
use ieee.std_logic_1164.all;
use std.env.all;
use work.tetris_package.all;
use work.tb_tetris_model.all;

-- Step 8: row-check FSM of Tetris_Controller.
--
-- The Datapath is replaced by a row model: each row has an identity and a
-- "complete" flag; ROW_IS_COMPLETE answers for ROW_INDEX, and REMOVE_ROW
-- shifts rows 1..ROW_INDEX down and inserts an empty row 0, exactly like the
-- Datapath. CAN_MOVE_DOWN is '0' until a fall tick locks a piece and starts
-- a row check, then '1' (the new piece is free, no game over) until the
-- next case.
--
-- Pass criterion for each case (the real specification, not a replay of the
-- algorithm): after the check, no row is complete, the incomplete rows are
-- still there in their original order packed at the bottom, the number of
-- REMOVE_ROW pulses equals the number of complete rows, and REMOVE_ROW is
-- never issued for an incomplete row.
-- Step 14: after each case SCORE has grown by the points of that lock
-- (100 / 300 / 500 / 800 for 1 / 2 / 3 / 4 or more rows; a real lock
-- completes 4 rows at most).

entity tb_Tetris_Controller_rows is
end entity;

architecture Sim of tb_Tetris_Controller_rows is
	constant CLK_PERIOD : time    := 20 ns;
	constant TICK       : natural := 40;     -- slow ticks: one row check per fall
	constant EMPTY_ROW  : integer := -1;

	type row_ids_type   is array(0 to BOARD_ROWS-1) of integer;
	type row_flags_type is array(0 to BOARD_ROWS-1) of boolean;

	signal clock           : std_logic := '0';
	signal reset_n         : std_logic := '0';
	signal time_10ms       : std_logic := '0';
	signal can_move_down   : std_logic := '0';
	signal row_is_complete : std_logic := '0';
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

	dut : entity work.Tetris_Controller
		port map (
			CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms,
			BUTTON_LEFT => '0', BUTTON_RIGHT => '0', BUTTON_DOWN => '0', BUTTON_ROTATE => '0',
			CAN_MOVE_LEFT => '0', CAN_MOVE_RIGHT => '0',
			CAN_MOVE_DOWN => can_move_down, CAN_ROTATE => '0', PIECE_OVERLAPS => '0',
			ROW_IS_COMPLETE => row_is_complete,
			CLEAR => clear, MOVE_DOWN => move_down, MOVE_LEFT => move_left,
			MOVE_RIGHT => move_right, ROTATE => rotate, MERGE => merge,
			REMOVE_ROW => remove_row, ROW_INDEX => row_index,
			NEW_PIECE => new_piece, NEW_PIECE_TYPE => new_piece_type,
			GAME_OVER => game_over, NEXT_PIECE_TYPE => next_piece_type, SCORE => score
		);

	stimulus : process
		variable ids      : row_ids_type;
		variable complete : row_flags_type;
		variable errors   : natural := 0;
		variable cases    : natural := 0;
		variable expected_score : natural := 0;

		procedure Fail(msg : string) is
		begin
			errors := errors + 1;
			report msg severity error;
		end procedure;

		function Flags_text(f : row_flags_type) return string is
			variable s : string(1 to BOARD_ROWS);
		begin
			for r in f'range loop
				if f(r) then s(r + 1) := '#'; else s(r + 1) := '.'; end if;
			end loop;
			return s;
		end function;

		-- Run one case: rows flagged in f are complete (row 0 first).
		procedure Run_case(name : string; f : row_flags_type) is
			variable expected  : row_ids_type;
			variable k         : integer;
			variable n_full    : natural := 0;
			variable removals  : natural := 0;
		begin
			for r in 0 to BOARD_ROWS-1 loop
				ids(r) := r;
				complete(r) := f(r);
				if f(r) then n_full := n_full + 1; end if;
			end loop;
			-- Expected result: incomplete rows packed at the bottom, in order.
			expected := (others => EMPTY_ROW);
			k := BOARD_ROWS - 1;
			for r in BOARD_ROWS-1 downto 0 loop
				if not f(r) then
					expected(k) := r;
					k := k - 1;
				end if;
			end loop;

			-- Wait for the lock that starts the row check.
			loop
				wait until rising_edge(clock);
				wait for 1 ns;
				row_is_complete <= '1' when complete(row_index) else '0';
				exit when merge = '1';
			end loop;
			can_move_down <= '1';

			-- Play the Datapath's part for 400 cycles.
			for i in 1 to 400 loop
				wait until rising_edge(clock);
				-- REMOVE_ROW and ROW_INDEX as seen by the Datapath at this edge
				if remove_row = '1' then
					removals := removals + 1;
					if not complete(row_index) then
						Fail(name & ": REMOVE_ROW on incomplete row " & integer'image(row_index));
					end if;
					for r in row_index downto 1 loop
						ids(r) := ids(r - 1);
						complete(r) := complete(r - 1);
					end loop;
					ids(0) := EMPTY_ROW;
					complete(0) := false;
				end if;
				wait for 1 ns;
				row_is_complete <= '1' when complete(row_index) else '0';
			end loop;

			can_move_down <= '0';
			if game_over /= '0' then
				Fail(name & ": unexpected game over");
			end if;
			for r in 0 to BOARD_ROWS-1 loop
				if complete(r) then
					Fail(name & ": row " & integer'image(r) & " still complete");
				end if;
				if ids(r) /= expected(r) then
					Fail(name & ": row " & integer'image(r) & " holds original row "
						& integer'image(ids(r)) & ", expected " & integer'image(expected(r)));
				end if;
			end loop;
			if removals /= n_full then
				Fail(name & ": " & integer'image(removals) & " REMOVE_ROW pulses for "
					& integer'image(n_full) & " complete rows");
			end if;
			expected_score := expected_score + Lock_points(n_full);
			if Score_value(score) /= expected_score then
				Fail(name & ": score " & integer'image(Score_value(score)) & ", expected "
					& integer'image(expected_score));
			end if;
			cases := cases + 1;
			report name & " [" & Flags_text(f) & "]: " & integer'image(removals) & " rows removed" severity note;
		end procedure;

		variable f : row_flags_type;
	begin
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';

		f := (others => false);                                   Run_case("no complete row", f);
		f := (others => false); f(19) := true;                    Run_case("1 row", f);
		f := (others => false); f(18 to 19) := (others => true);  Run_case("2 stacked rows", f);
		f := (others => false); f(17 to 19) := (others => true);  Run_case("3 stacked rows", f);
		f := (others => false); f(16 to 19) := (others => true);  Run_case("4 stacked rows", f);
		f := (others => false); f(19) := true; f(17) := true; f(10) := true;
		                                                          Run_case("non-adjacent 19, 17, 10", f);
		f := (others => false); f(18 to 19) := (others => true); f(15 to 16) := (others => true);
		                                                          Run_case("two pairs around a gap", f);
		f := (others => false); f(12 to 15) := (others => true);  Run_case("4 rows in the middle", f);
		f := (others => false); f(0) := true;                     Run_case("top row", f);
		f := (others => false); f(0) := true; f(19) := true;      Run_case("top and bottom rows", f);
		f := (others => true);                                    Run_case("every row", f);

		running <= false;
		if errors = 0 then
			report "tb_Tetris_Controller_rows: PASS (" & integer'image(cases) & " cases, score "
				& integer'image(Score_value(score)) & ")" severity note;
		else
			report "tb_Tetris_Controller_rows: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
