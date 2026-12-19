library ieee;
use ieee.std_logic_1164.all;
use std.env.all;
use work.tetris_package.all;
use work.tb_tetris_model.all;

-- Self-checking testbench for Tetris_Controller alone.
--
-- Time is compressed: TIME_10MS pulses every TICK clock cycles. The CAN_*
-- flags and ROW_IS_COMPLETE are driven by the testbench (no Datapath).
--
-- A monitor process checks on every cycle that the Controller never issues
-- two piece commands in one cycle (MERGE + NEW_PIECE count as one and must
-- come together) and never issues piece commands in two consecutive cycles
-- (the Datapath needs one cycle to update the CAN_* flags).
--
-- Step 10: 700 locks spawn all 7 shapes with their matching block layouts.
-- Step 14: every spawned piece is the one NEXT_PIECE_TYPE showed just
--         before the spawn, and the preview changes at each spawn; the score
--         stays 0 (no row is ever complete here).
-- Step 5: fall period (50 ticks, 10 with BUTTON_DOWN, and a quick switch to
--         the fast speed), move period (10 ticks) also while BUTTON_DOWN is
--         held, CAN_* gating, rotate > left > right priority, lock sequence.
-- Rotate once per press: a held rotate button rotates once; each new press
--         rotates once at the next move pulse, even a press shorter than the
--         move period; several presses before one move pulse give one
--         rotation; a refused rotation is dropped, not done later; holding
--         rotate does not block left/right.
-- Spawn overlap: PIECE_OVERLAPS = '1' during play changes nothing (falls go
--         on, no game over); PIECE_OVERLAPS = '1' at the spawn check of a
--         new piece that could still fall ends the game, and nothing moves.

entity tb_Tetris_Controller is
end entity;

architecture Sim of tb_Tetris_Controller is
	constant CLK_PERIOD : time    := 20 ns;
	constant TICK       : natural := 4;      -- clock cycles per TIME_10MS tick

	signal clock           : std_logic := '0';
	signal reset_n         : std_logic := '0';
	signal time_10ms       : std_logic := '0';
	signal button_left     : std_logic := '0';
	signal button_right    : std_logic := '0';
	signal button_down     : std_logic := '0';
	signal button_rotate   : std_logic := '0';
	signal can_move_left   : std_logic := '0';
	signal can_move_right  : std_logic := '0';
	signal can_move_down   : std_logic := '1';
	signal can_rotate      : std_logic := '0';
	signal piece_overlaps  : std_logic := '0';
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
	signal cycle           : natural := 0;
	signal game_over_ok    : boolean := false;   -- set by the spawn-overlap test
	signal next_before     : piece_type;         -- NEXT_PIECE_TYPE one cycle earlier
begin

	clock <= not clock after CLK_PERIOD/2 when running;

	ticks : process(clock)
		variable n : natural := 0;
	begin
		if rising_edge(clock) then
			cycle <= cycle + 1;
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

	next_delay : process(clock)
	begin
		if rising_edge(clock) then
			next_before <= next_piece_type;
		end if;
	end process;

	monitor : process(clock)
		variable cmds     : natural;
		variable prev_cmd : boolean := false;
	begin
		if rising_edge(clock) and reset_n = '1' then
			-- Values sampled here are the outputs of the cycle that just ended.
			cmds := 0;
			if move_down  = '1' then cmds := cmds + 1; end if;
			if move_left  = '1' then cmds := cmds + 1; end if;
			if move_right = '1' then cmds := cmds + 1; end if;
			if rotate     = '1' then cmds := cmds + 1; end if;
			if merge = '1' or new_piece = '1' then cmds := cmds + 1; end if;
			assert merge = new_piece or clear = '1'
				report "MERGE and NEW_PIECE not issued together" severity error;
			assert cmds <= 1
				report "two piece commands in the same cycle" severity error;
			assert not (prev_cmd and cmds > 0)
				report "piece commands in two consecutive cycles" severity error;
			-- Every spawn in this testbench gets CAN_MOVE_DOWN = '1' in time,
			-- and PIECE_OVERLAPS = '0' except in the spawn-overlap test.
			assert game_over = '0' or game_over_ok
				report "unexpected game over" severity error;
			prev_cmd := cmds > 0;
		end if;
	end process;

	stimulus : process
		variable errors : natural := 0;
		variable t0, t1 : natural;
		variable n, n2  : natural;
		type shape_count_type is array(shape_type) of natural;
		variable shape_count : shape_count_type := (others => 0);

		function Piece_of(sh : shape_type) return piece_type is
		begin
			case sh is
				when SHAPE_T      => return PIECE_T;
				when SHAPE_SQUARE => return PIECE_SQUARE;
				when SHAPE_STICK  => return PIECE_STICK;
				when SHAPE_L_L    => return PIECE_L;
				when SHAPE_L_R    => return PIECE_LR;
				when SHAPE_DOG_L  => return PIECE_DOG_L;
				when SHAPE_DOG_R  => return PIECE_DOG_R;
			end case;
		end function;

		procedure Fail(msg : string) is
		begin
			errors := errors + 1;
			report msg severity error;
		end procedure;

		-- Advance one clock; outputs registered on that edge are then readable.
		procedure Step is
		begin
			wait until rising_edge(clock);
			wait for 1 ns;
		end procedure;

		-- Wait for the next pulse on s (at most max_cycles); return its cycle number.
		procedure Next_pulse(signal s : in std_logic; max_cycles : natural;
		                     name : string; at_cycle : out natural) is
		begin
			for i in 1 to max_cycles loop
				Step;
				if s = '1' then
					at_cycle := cycle;
					return;
				end if;
			end loop;
			Fail("no " & name & " pulse within " & integer'image(max_cycles) & " cycles");
			at_cycle := cycle;
		end procedure;

		-- Count pulses on s during a number of cycles.
		procedure Count(signal s : in std_logic; cycles : natural; result : out natural) is
			variable k : natural := 0;
		begin
			for i in 1 to cycles loop
				Step;
				if s = '1' then
					k := k + 1;
				end if;
			end loop;
			result := k;
		end procedure;

		-- Count pulses on two signals during the same cycles.
		procedure Count_two(signal a, b : in std_logic; cycles : natural;
		                    na, nb : out natural) is
			variable ka, kb : natural := 0;
		begin
			for i in 1 to cycles loop
				Step;
				if a = '1' then ka := ka + 1; end if;
				if b = '1' then kb := kb + 1; end if;
			end loop;
			na := ka;
			nb := kb;
		end procedure;

		procedure Check_period(signal s : in std_logic; name : string;
		                       period_ticks : natural; repeats : natural) is
			variable a, b : natural;
		begin
			Next_pulse(s, 2 * period_ticks * TICK + 10, name, a);
			for i in 1 to repeats loop
				Next_pulse(s, 2 * period_ticks * TICK + 10, name, b);
				if b - a /= period_ticks * TICK then
					Fail(name & " period " & integer'image(b - a) & " cycles, expected "
						& integer'image(period_ticks * TICK));
				end if;
				a := b;
			end loop;
		end procedure;

	begin
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';

		-- Fall period: 50 ticks.
		Check_period(move_down, "MOVE_DOWN", 50, 3);

		-- BUTTON_DOWN: switch to 10 ticks without finishing the slow countdown.
		Next_pulse(move_down, 60 * TICK, "MOVE_DOWN", t0);
		for i in 1 to 5 * TICK loop Step; end loop;       -- 5 ticks into a 50-tick wait
		button_down <= '1';
		Next_pulse(move_down, 60 * TICK, "MOVE_DOWN (fast)", t1);
		if t1 - t0 > 16 * TICK then
			Fail("fast fall started " & integer'image((t1 - t0) / TICK) & " ticks after the last fall");
		end if;
		Check_period(move_down, "MOVE_DOWN (fast)", 10, 3);

		-- Move period: 10 ticks, also while BUTTON_DOWN is held.
		can_move_left <= '1';
		button_left   <= '1';
		Check_period(move_left, "MOVE_LEFT (down held)", 10, 4);
		Count(move_left, 100 * TICK, n);
		if n /= 10 then
			Fail(integer'image(n) & " MOVE_LEFT in 100 ticks with BUTTON_DOWN held, expected 10");
		end if;
		button_down <= '0';
		Count(move_left, 100 * TICK, n);
		if n /= 10 then
			Fail(integer'image(n) & " MOVE_LEFT in 100 ticks, expected 10");
		end if;

		-- CAN_* gating.
		can_move_left <= '0';
		Count(move_left, 50 * TICK, n);
		if n /= 0 then
			Fail("MOVE_LEFT issued while CAN_MOVE_LEFT = '0'");
		end if;

		-- Rotate once per press; priority rotate > left > right, each gated
		-- by its flag. BUTTON_LEFT is still held from the tests above.
		can_move_left  <= '1';
		can_move_right <= '1';
		can_rotate     <= '1';
		button_rotate  <= '1';               -- press and hold
		button_right   <= '1';
		Count_two(rotate, move_left, 50 * TICK, n, n2);
		if n /= 1 or n2 /= 4 then
			Fail("rotate pressed and held 50 ticks: " & integer'image(n) & " ROTATE and "
				& integer'image(n2) & " MOVE_LEFT, expected 1 and 4 (one rotation per press)");
		end if;
		Count_two(rotate, move_left, 50 * TICK, n, n2);
		if n /= 0 or n2 /= 5 then
			Fail("rotate still held 50 more ticks: " & integer'image(n) & " ROTATE and "
				& integer'image(n2) & " MOVE_LEFT, expected 0 and 5");
		end if;
		button_left <= '0';
		-- Three separate presses, each held 20 ticks: three rotations.
		for k in 1 to 3 loop
			button_rotate <= '0';
			for i in 1 to TICK loop Step; end loop;
			button_rotate <= '1';
			Count(rotate, 20 * TICK, n);
			if n /= 1 then
				Fail("press " & integer'image(k) & ": " & integer'image(n) & " ROTATE, expected 1");
			end if;
		end loop;
		-- A tap of 1 tick (shorter than the 10-tick move period) still rotates.
		button_rotate <= '0';
		for i in 1 to 5 * TICK loop Step; end loop;
		button_rotate <= '1';
		for i in 1 to TICK loop Step; end loop;
		button_rotate <= '0';
		Count(rotate, 20 * TICK, n);
		if n /= 1 then
			Fail("short tap: " & integer'image(n) & " ROTATE, expected 1");
		end if;
		-- Two taps between two move pulses: one rotation.
		Next_pulse(move_right, 20 * TICK, "MOVE_RIGHT", t0);
		for k in 1 to 2 loop
			button_rotate <= '1'; Step; Step;
			button_rotate <= '0'; Step; Step;
		end loop;
		Count(rotate, 20 * TICK, n);
		if n /= 1 then
			Fail("two taps before one move pulse: " & integer'image(n) & " ROTATE, expected 1");
		end if;
		-- Refused rotation (CAN_ROTATE = '0') is dropped: it does not happen
		-- later when CAN_ROTATE comes back. The move slot goes to the right.
		can_rotate <= '0';
		button_rotate <= '1';
		Count_two(rotate, move_right, 10 * TICK, n, n2);
		if n /= 0 or n2 /= 1 then
			Fail("refused rotation: " & integer'image(n) & " ROTATE and " & integer'image(n2)
				& " MOVE_RIGHT in 10 ticks, expected 0 and 1");
		end if;
		can_rotate <= '1';                   -- button still held: no new press
		Count(rotate, 30 * TICK, n);
		if n /= 0 then
			Fail("refused rotation was done later (" & integer'image(n) & " ROTATE)");
		end if;
		Count(move_right, 50 * TICK, n);
		if n /= 5 then
			Fail(integer'image(n) & " MOVE_RIGHT while rotate is held, expected 5");
		end if;
		button_rotate <= '0';
		button_right  <= '0';

		-- Lock: the next fall with CAN_MOVE_DOWN = '0' merges and spawns.
		can_move_down <= '0';
		Next_pulse(merge, 60 * TICK, "MERGE", t0);
		can_move_down <= '1';   -- the new piece is free (no game over)
		if new_piece /= '1' then
			Fail("NEW_PIECE not issued with MERGE");
		end if;
		if move_down /= '0' then
			Fail("MOVE_DOWN issued with MERGE");
		end if;
		Count(remove_row, 100, n);
		if n /= 0 then
			Fail("REMOVE_ROW issued with no complete row");
		end if;
		can_move_down <= '1';
		Next_pulse(move_down, 60 * TICK, "MOVE_DOWN after lock", t1);

		-- Falls and moves aligned: both timers start together at reset and
		-- both periods are 10 ticks. Every move must still happen.
		wait until falling_edge(clock);
		reset_n       <= '0';
		button_down   <= '1';
		button_left   <= '1';
		can_move_left <= '1';
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';
		t0 := 0;
		t1 := 0;
		for i in 1 to 100 * TICK loop
			Step;
			if move_down = '1' then t0 := t0 + 1; end if;
			if move_left = '1' then t1 := t1 + 1; end if;
		end loop;
		if t0 /= 10 or t1 /= 10 then
			Fail("aligned timers: " & integer'image(t0) & " MOVE_DOWN and " & integer'image(t1)
				& " MOVE_LEFT in 100 ticks, expected 10 and 10");
		end if;

		-- Step 10: random pieces (BUTTON_DOWN still held: one lock every 10
		-- ticks). Lock 700 times and check that NEW_PIECE_TYPE
		-- takes all seven shapes, each at least 60 times, always with the
		-- blocks of the matching piece constant.
		button_left   <= '0';
		can_move_down <= '0';
		for i in 1 to 700 loop
			Next_pulse(new_piece, 20 * TICK, "NEW_PIECE", t0);
			-- free the new piece for the spawn check, then block it again
			can_move_down <= '1';
			shape_count(new_piece_type.shape) := shape_count(new_piece_type.shape) + 1;
			if new_piece_type /= Piece_of(new_piece_type.shape) then
				Fail("NEW_PIECE_TYPE blocks do not match " & shape_type'image(new_piece_type.shape));
			end if;
			-- Step 14: the spawned piece is the previewed one; the preview
			-- now shows a freshly drawn piece of a valid layout.
			if new_piece_type /= next_before then
				Fail("spawned " & shape_type'image(new_piece_type.shape) & " but the preview showed "
					& shape_type'image(next_before.shape));
			end if;
			if next_piece_type /= Piece_of(next_piece_type.shape) then
				Fail("NEXT_PIECE_TYPE blocks do not match " & shape_type'image(next_piece_type.shape));
			end if;
			if Score_value(score) /= 0 then
				Fail("score " & integer'image(Score_value(score)) & " with no row removed");
			end if;
			-- The spawn check waits for the row check (about 20 cycles), then
			-- for a tick: keep the piece free for 8 ticks (falls every 10).
			for k in 1 to 8 * TICK loop Step; end loop;
			can_move_down <= '0';
		end loop;
		for sh in shape_type loop
			report "  " & shape_type'image(sh) & ": " & integer'image(shape_count(sh)) & " spawns" severity note;
			if shape_count(sh) < 60 then
				Fail(shape_type'image(sh) & " spawned only " & integer'image(shape_count(sh)) & " times in 700");
			end if;
		end loop;

		-- Spawn overlap. From reset (no spawn check pending), BUTTON_DOWN
		-- held: a fall every 10 ticks.
		wait until falling_edge(clock);
		reset_n        <= '0';
		can_move_down  <= '1';
		piece_overlaps <= '0';
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';
		-- a) PIECE_OVERLAPS = '1' while the piece falls: ignored.
		piece_overlaps <= '1';
		Count(move_down, 100 * TICK, n);
		if n /= 10 then
			Fail(integer'image(n) & " MOVE_DOWN in 100 ticks with PIECE_OVERLAPS = '1' during play, expected 10");
		end if;
		-- b) Lock; the new piece could fall but overlaps: game over at its
		--    spawn check.
		piece_overlaps <= '0';
		can_move_down  <= '0';
		Next_pulse(merge, 20 * TICK, "MERGE (spawn overlap test)", t0);
		game_over_ok   <= true;
		can_move_down  <= '1';
		piece_overlaps <= '1';
		Next_pulse(game_over, 20 * TICK, "GAME_OVER for an overlapping spawn", t1);
		Count(move_down, 30 * TICK, n);
		if n /= 0 or game_over /= '1' then
			Fail("after an overlapping spawn: " & integer'image(n)
				& " MOVE_DOWN and GAME_OVER=" & std_logic'image(game_over) & ", expected 0 and '1'");
		end if;

		running <= false;
		if errors = 0 then
			report "tb_Tetris_Controller: PASS" severity note;
		else
			report "tb_Tetris_Controller: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
