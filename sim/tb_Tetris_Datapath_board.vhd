library ieee;
use ieee.std_logic_1164.all;
use std.env.all;
use work.tetris_package.all;

-- Self-checking testbench for the board registers of Tetris_Datapath
-- (Step 3 / task 6): CLEAR, MERGE, REMOVE_ROW, RowCheck (ROW_IS_COMPLETE)
-- and CellQuery (QUERY_CELL -> CELL_CONTENT), plus PIECE_OVERLAPS (a block
-- of the falling piece on a filled board cell).
--
-- The testbench drives the Datapath's command inputs directly, like the
-- Controller does, and keeps its own model of the board and of the falling
-- piece. After every command it queries ALL 200 cells and all 20 rows and
-- compares them with the model:
--   * CELL_CONTENT = board cell, overridden by the falling piece, unless
--     the piece overlaps the board: then only the board is shown;
--   * ROW_IS_COMPLETE counts the board only, never the falling piece;
--   * PIECE_OVERLAPS = '1' exactly when a block of the falling piece is on
--     a filled board cell.
--
-- Scenario:
--   1. reset state;
--   2. five squares dropped side by side fill rows 18 and 19 (the last one
--      is checked before its MERGE: visible in CELL_CONTENT, row not complete);
--      MERGE is issued together with NEW_PIECE, as the Controller does;
--   3. a T and an L stacked on top (rows 16-17);
--   4. REMOVE_ROW(19) twice (stack shifts down), REMOVE_ROW(17) in the
--      middle of the stack (rows below 17 must not move);
--   5. CLEAR;
--   6. PIECE_OVERLAPS: the falling piece merged but left in place (all
--      blocks on filled cells), moved down one row (some blocks still on
--      filled cells), then one more row (none);
--   7. blocked spawn: a square locked in the spawn area, then every shape
--      spawned over it. The square must stay visible, with its own colour,
--      and no block of the new piece may show.

entity tb_Tetris_Datapath_board is
end entity;

architecture Sim of tb_Tetris_Datapath_board is
	constant CLK_PERIOD       : time    := 20 ns;

	signal clock           : std_logic := '0';
	signal reset_n         : std_logic := '0';
	signal clear           : std_logic := '0';
	signal move_down       : std_logic := '0';
	signal move_left       : std_logic := '0';
	signal move_right      : std_logic := '0';
	signal rotate          : std_logic := '0';
	signal merge           : std_logic := '0';
	signal remove_row      : std_logic := '0';
	signal new_piece       : std_logic := '0';
	signal new_piece_type  : piece_type := PIECE_T;
	signal row_index       : integer range 0 to BOARD_ROWS-1 := 0;
	signal can_move_left   : std_logic;
	signal can_move_right  : std_logic;
	signal can_move_down   : std_logic;
	signal can_rotate      : std_logic;
	signal piece_overlaps  : std_logic;
	signal row_is_complete : std_logic;
	signal query_cell      : block_pos_type := (col => 0, row => 0);
	signal cell_content    : board_cell_type;
	signal running         : boolean := true;
begin

	clock <= not clock after CLK_PERIOD/2 when running;

	dut : entity work.Tetris_Datapath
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
		type piece_list_type is array(natural range <>) of piece_type;
		constant PIECES  : piece_list_type := (PIECE_T, PIECE_SQUARE, PIECE_STICK,
			PIECE_L, PIECE_LR, PIECE_DOG_L, PIECE_DOG_R);
		variable m_board : board_cell_array(0 to BOARD_COLUMNS-1, 0 to BOARD_ROWS-1);
		variable m_piece : piece_type;
		variable errors  : natural := 0;
		variable checks  : natural := 0;
		variable overlaps_seen : natural := 0;   -- checks with PIECE_OVERLAPS expected '1'

		procedure Fail(msg : string) is
		begin
			errors := errors + 1;
			if errors <= 20 then
				report msg severity error;
			end if;
		end procedure;

		-- ---- Model ------------------------------------------------------
		procedure Model_clear is
		begin
			for c in 0 to BOARD_COLUMNS-1 loop
				for r in 0 to BOARD_ROWS-1 loop
					m_board(c, r).filled := '0';
				end loop;
			end loop;
		end procedure;

		function Piece_on(p : piece_type; c : natural; r : natural) return boolean is
		begin
			for i in 0 to BLOCKS_PER_PIECE-1 loop
				if p.blocks(i).col = c and p.blocks(i).row = r then
					return true;
				end if;
			end loop;
			return false;
		end function;

		impure function Model_overlaps return boolean is
		begin
			for i in 0 to BLOCKS_PER_PIECE-1 loop
				if m_board(m_piece.blocks(i).col, m_piece.blocks(i).row).filled = '1' then
					return true;
				end if;
			end loop;
			return false;
		end function;

		-- ---- Checks -------------------------------------------------------
		procedure Check_board(tag : string) is
			variable exp : board_cell_type;
		begin
			for c in 0 to BOARD_COLUMNS-1 loop
				for r in 0 to BOARD_ROWS-1 loop
					query_cell <= (col => c, row => r);
					wait for 1 ns;
					exp := m_board(c, r);
					if Piece_on(m_piece, c, r) and not Model_overlaps then
						exp := (filled => '1', shape => m_piece.shape);
					end if;
					checks := checks + 1;
					if cell_content.filled /= exp.filled then
						Fail(tag & ": cell (" & integer'image(c) & "," & integer'image(r)
							& ") filled=" & std_logic'image(cell_content.filled)
							& ", expected " & std_logic'image(exp.filled));
					elsif exp.filled = '1' and cell_content.shape /= exp.shape then
						Fail(tag & ": cell (" & integer'image(c) & "," & integer'image(r)
							& ") shape " & shape_type'image(cell_content.shape)
							& ", expected " & shape_type'image(exp.shape));
					end if;
				end loop;
			end loop;

			for r in 0 to BOARD_ROWS-1 loop
				row_index <= r;
				wait for 1 ns;
				exp.filled := '1';
				for c in 0 to BOARD_COLUMNS-1 loop
					if m_board(c, r).filled = '0' then
						exp.filled := '0';
					end if;
				end loop;
				checks := checks + 1;
				if row_is_complete /= exp.filled then
					Fail(tag & ": ROW_IS_COMPLETE(" & integer'image(r) & ")="
						& std_logic'image(row_is_complete) & ", expected " & std_logic'image(exp.filled));
				end if;
			end loop;

			exp.filled := '0';
			if Model_overlaps then
				exp.filled := '1';
			end if;
			checks := checks + 1;
			if exp.filled = '1' then
				overlaps_seen := overlaps_seen + 1;
			end if;
			if piece_overlaps /= exp.filled then
				Fail(tag & ": PIECE_OVERLAPS=" & std_logic'image(piece_overlaps)
					& ", expected " & std_logic'image(exp.filled));
			end if;
		end procedure;

		-- ---- Commands (one-cycle pulses) ------------------------------------
		-- A command is raised between edges and released right at the edge
		-- that samples it, exactly like the Controller's registered pulses.
		-- (Holding it longer would make the combinational NextFallingPiece
		-- evaluate the move again on the already-moved piece.)
		procedure Next_cycle is
		begin
			wait until rising_edge(clock);
		end procedure;

		procedure Spawn(p : piece_type; with_merge : boolean := false) is
		begin
			if with_merge then
				for c in 0 to BOARD_COLUMNS-1 loop
					for r in 0 to BOARD_ROWS-1 loop
						if Piece_on(m_piece, c, r) then
							m_board(c, r) := (filled => '1', shape => m_piece.shape);
						end if;
					end loop;
				end loop;
				merge <= '1';
			end if;
			new_piece_type <= p;
			new_piece      <= '1';
			Next_cycle;
			new_piece      <= '0';
			merge          <= '0';
			m_piece := p;
			for i in 0 to BLOCKS_PER_PIECE-1 loop
				m_piece.blocks(i).col := p.blocks(i).col + NEW_PIECE_OFFSET;
			end loop;
		end procedure;

		procedure Merge_only is
		begin
			for c in 0 to BOARD_COLUMNS-1 loop
				for r in 0 to BOARD_ROWS-1 loop
					if Piece_on(m_piece, c, r) then
						m_board(c, r) := (filled => '1', shape => m_piece.shape);
					end if;
				end loop;
			end loop;
			merge <= '1';
			Next_cycle;
			merge <= '0';
		end procedure;

		procedure Shift(dx : integer) is
		begin
			for n in 1 to abs(dx) loop
				if dx < 0 then
					move_left <= '1';
				else
					move_right <= '1';
				end if;
				Next_cycle;
				move_left  <= '0';
				move_right <= '0';
				for i in 0 to BLOCKS_PER_PIECE-1 loop
					if dx < 0 then
						m_piece.blocks(i).col := m_piece.blocks(i).col - 1;
					else
						m_piece.blocks(i).col := m_piece.blocks(i).col + 1;
					end if;
				end loop;
			end loop;
		end procedure;

		-- Drop the piece as far as the model allows, checking CAN_MOVE_DOWN on the way.
		procedure Drop is
			variable can : boolean;
		begin
			loop
				wait for 1 ns;  -- let the combinational CAN_* outputs settle after the last edge
				can := true;
				for i in 0 to BLOCKS_PER_PIECE-1 loop
					if m_piece.blocks(i).row = BOARD_ROWS-1 then
						can := false;
					elsif m_board(m_piece.blocks(i).col, m_piece.blocks(i).row + 1).filled = '1' then
						can := false;
					end if;
				end loop;
				if (can_move_down = '1') /= can then
					Fail("CAN_MOVE_DOWN=" & std_logic'image(can_move_down) & " at piece row "
						& integer'image(m_piece.blocks(0).row));
				end if;
				exit when not can;
				move_down <= '1';
				Next_cycle;
				move_down <= '0';
				for i in 0 to BLOCKS_PER_PIECE-1 loop
					m_piece.blocks(i).row := m_piece.blocks(i).row + 1;
				end loop;
			end loop;
		end procedure;

		-- One MOVE_DOWN with no check (the Datapath only refuses moves that
		-- leave the board).
		procedure Down_once is
		begin
			move_down <= '1';
			Next_cycle;
			move_down <= '0';
			for i in 0 to BLOCKS_PER_PIECE-1 loop
				m_piece.blocks(i).row := m_piece.blocks(i).row + 1;
			end loop;
		end procedure;

		procedure Remove(r : natural) is
		begin
			for c in 0 to BOARD_COLUMNS-1 loop
				for rr in r downto 1 loop
					m_board(c, rr) := m_board(c, rr - 1);
				end loop;
				m_board(c, 0).filled := '0';
			end loop;
			row_index  <= r;
			remove_row <= '1';
			Next_cycle;
			remove_row <= '0';
		end procedure;

		procedure Clear_board is
		begin
			Model_clear;
			clear <= '1';
			Next_cycle;
			clear <= '0';
		end procedure;

	begin
		-- 1. Reset. The Datapath loads PIECE_SQUARE at the spawn position.
		Model_clear;
		m_piece := Spawn_position(PIECE_SQUARE);
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';
		Next_cycle;
		Check_board("reset");

		-- 2. Five squares side by side fill rows 18 and 19.
		Spawn(PIECE_SQUARE);                       -- cols 3-4
		Shift(-3); Drop;                           -- cols 0-1
		Check_board("square 1 landed, not merged");
		Spawn(PIECE_SQUARE, with_merge => true);
		Shift(-1); Drop;                           -- cols 2-3
		Spawn(PIECE_SQUARE, with_merge => true);
		Shift(+1); Drop;                           -- cols 4-5
		Spawn(PIECE_SQUARE, with_merge => true);
		Shift(+3); Drop;                           -- cols 6-7
		Spawn(PIECE_SQUARE, with_merge => true);
		Shift(+5); Drop;                           -- cols 8-9
		Check_board("rows 18-19 full except the falling square");
		Merge_only;
		Check_board("rows 18-19 complete after MERGE");

		-- 3. Stack above: a T in the middle, an L on the left (rows 16-17).
		Spawn(PIECE_T);                            -- cols 3-5
		Drop;
		Spawn(PIECE_L, with_merge => true);        -- cols 3-5
		Shift(-3); Drop;                           -- cols 0-2
		Spawn(PIECE_STICK, with_merge => true);    -- stays at the top, falling
		Check_board("stack of 4 rows");

		-- 4. Row removal.
		Remove(19);
		Check_board("REMOVE_ROW(19) #1");
		Remove(19);
		Check_board("REMOVE_ROW(19) #2");
		Spawn(PIECE_DOG_L);
		Drop;
		Spawn(PIECE_DOG_R, with_merge => true);
		Check_board("before REMOVE_ROW(17)");
		Remove(17);
		Check_board("REMOVE_ROW(17), rows 18-19 untouched");

		-- 5. Clear.
		Clear_board;
		Check_board("CLEAR");

		-- 6. PIECE_OVERLAPS.
		Merge_only;
		Check_board("piece merged, still in place (overlaps)");
		Down_once;
		Check_board("piece one row down (still overlaps)");
		Down_once;
		Check_board("piece two rows down (free)");
		if overlaps_seen < 3 then
			Fail("PIECE_OVERLAPS = '1' expected in at least 3 checks, got " & integer'image(overlaps_seen));
		end if;

		-- 7. Blocked spawn: the board stays visible, the new piece does not.
		Clear_board;
		Spawn(PIECE_SQUARE);
		Merge_only;
		for i in PIECES'range loop
			Spawn(PIECES(i));
			Check_board("blocked spawn of " & shape_type'image(PIECES(i).shape));
			if piece_overlaps /= '1' then
				Fail("spawn of " & shape_type'image(PIECES(i).shape) & " does not overlap: test is wrong");
			end if;
		end loop;
		Clear_board;
		Check_board("CLEAR after a blocked spawn (piece visible again)");

		running <= false;
		if errors = 0 then
			report "tb_Tetris_Datapath_board: PASS (" & integer'image(checks) & " checks)" severity note;
		else
			report "tb_Tetris_Datapath_board: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
