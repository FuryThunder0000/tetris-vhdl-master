library ieee;
use ieee.std_logic_1164.all;
use ieee.math_real.all;
use std.env.all;
use work.tetris_package.all;
use work.tb_tetris_model.all;

-- Model-based random test of the Datapath movement logic.
--
-- Hundreds of pieces are spawned with random shapes and moved at random
-- (left, right, down and, with CHECK_ROTATION, rotate), then dropped and
-- merged; complete rows are removed so the game goes on. Before every
-- action the four CAN_* flags are compared with the reference model
-- (tb_tetris_model), and only actions the model allows are issued, as the
-- Controller would. After every lock all 200 cells are compared too.
--
-- Coverage counters prove that every reason for a refusal was exercised:
-- left/right wall, left/right neighbour cell, floor, cell below, and for
-- rotation: outside the board, onto a filled cell, square piece.
--
-- Step 7 (collisions): CHECK_ROTATION = false.
-- Step 9 (rotation):   CHECK_ROTATION = true (default). Every rotating shape
-- must also be seen rotating, refused at a board edge and refused by a
-- filled cell; all 200 cells are compared after every rotation.

entity tb_Tetris_Datapath_moves is
	generic
	(
		CHECK_ROTATION : boolean  := true;
		PIECES_TO_PLAY : positive := 400
	);
end entity;

architecture Sim of tb_Tetris_Datapath_moves is
	constant CLK_PERIOD : time := 20 ns;

	type piece_list_type is array(0 to 6) of piece_type;
	constant PIECES : piece_list_type :=
		(PIECE_T, PIECE_SQUARE, PIECE_STICK, PIECE_L, PIECE_LR, PIECE_DOG_L, PIECE_DOG_R);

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
		port map (CLOCK => clock, RESET_N => reset_n,
		          CLEAR => clear, MOVE_DOWN => move_down, MOVE_LEFT => move_left,
		          MOVE_RIGHT => move_right, ROTATE => rotate, MERGE => merge,
		          REMOVE_ROW => remove_row, NEW_PIECE => new_piece,
		          NEW_PIECE_TYPE => new_piece_type, ROW_INDEX => row_index,
		          CAN_MOVE_LEFT => can_move_left, CAN_MOVE_RIGHT => can_move_right,
		          CAN_MOVE_DOWN => can_move_down, CAN_ROTATE => can_rotate, PIECE_OVERLAPS => piece_overlaps,
		          ROW_IS_COMPLETE => row_is_complete,
		          QUERY_CELL => query_cell, CELL_CONTENT => cell_content);

	stimulus : process
		variable m_board  : model_board_type := Empty_board;
		variable m_piece  : piece_type;
		variable s1, s2   : positive := 42;
		variable rnd      : real;
		variable errors   : natural := 0;
		variable checks   : natural := 0;
		variable actions  : natural := 0;
		variable rows_cleared, game_overs : natural := 0;
		-- coverage: why a move was refused
		variable cov_left_wall, cov_left_cell, cov_right_wall, cov_right_cell : natural := 0;
		variable cov_floor, cov_below, cov_rot_out, cov_rot_cell, cov_rot_square : natural := 0;
		variable cov_rot_ok : natural := 0;
		variable cov_rot_wall, cov_rot_floor, cov_rot_top : natural := 0;
		type shape_count_type is array(shape_type) of natural;
		variable shape_rot_ok, shape_rot_out, shape_rot_cell : shape_count_type := (others => 0);

		procedure Fail(msg : string) is
		begin
			errors := errors + 1;
			if errors <= 20 then
				report msg severity error;
			end if;
		end procedure;

		impure function Random(n : positive) return natural is
		begin
			uniform(s1, s2, rnd);
			return integer(trunc(rnd * real(n))) mod n;
		end function;

		procedure Pulse(signal s : out std_logic) is
		begin
			s <= '1';
			wait until rising_edge(clock);
			s <= '0';
			wait for 1 ns;
		end procedure;

		function Outside(w : wide_blocks_type) return boolean is
		begin
			for i in w'range loop
				if w(i).col < 0 or w(i).col > BOARD_COLUMNS-1 or w(i).row < 0 or w(i).row > BOARD_ROWS-1 then
					return true;
				end if;
			end loop;
			return false;
		end function;

		impure function Piece_text return string is
		begin
			return shape_type'image(m_piece.shape) & " at (" & integer'image(m_piece.blocks(0).col)
				& "," & integer'image(m_piece.blocks(0).row) & ")";
		end function;

		-- Compare the four flags with the model and record coverage.
		procedure Check_flags is
			variable exp : boolean;
		begin
			exp := Can_move(m_board, m_piece, -1, 0);
			if (can_move_left = '1') /= exp then Fail("CAN_MOVE_LEFT wrong for " & Piece_text); end if;
			if not exp then
				if Outside(Moved(m_piece, -1, 0)) then cov_left_wall := cov_left_wall + 1;
				else cov_left_cell := cov_left_cell + 1; end if;
			end if;

			exp := Can_move(m_board, m_piece, 1, 0);
			if (can_move_right = '1') /= exp then Fail("CAN_MOVE_RIGHT wrong for " & Piece_text); end if;
			if not exp then
				if Outside(Moved(m_piece, 1, 0)) then cov_right_wall := cov_right_wall + 1;
				else cov_right_cell := cov_right_cell + 1; end if;
			end if;

			exp := Can_move(m_board, m_piece, 0, 1);
			if (can_move_down = '1') /= exp then Fail("CAN_MOVE_DOWN wrong for " & Piece_text); end if;
			if not exp then
				if Outside(Moved(m_piece, 0, 1)) then cov_floor := cov_floor + 1;
				else cov_below := cov_below + 1; end if;
			end if;

			if CHECK_ROTATION then
				exp := Rotation_allowed(m_board, m_piece);
				if (can_rotate = '1') /= exp then Fail("CAN_ROTATE wrong for " & Piece_text); end if;
				if m_piece.shape = SHAPE_SQUARE then cov_rot_square := cov_rot_square + 1;
				elsif not exp then
					if Outside(Rotated(m_piece)) then
						cov_rot_out := cov_rot_out + 1;
						shape_rot_out(m_piece.shape) := shape_rot_out(m_piece.shape) + 1;
						for i in 0 to BLOCKS_PER_PIECE-1 loop
							if Rotated(m_piece)(i).col < 0 or Rotated(m_piece)(i).col > BOARD_COLUMNS-1 then
								cov_rot_wall := cov_rot_wall + 1; exit;
							elsif Rotated(m_piece)(i).row > BOARD_ROWS-1 then
								cov_rot_floor := cov_rot_floor + 1; exit;
							elsif Rotated(m_piece)(i).row < 0 then
								cov_rot_top := cov_rot_top + 1; exit;
							end if;
						end loop;
					else
						cov_rot_cell := cov_rot_cell + 1;
						shape_rot_cell(m_piece.shape) := shape_rot_cell(m_piece.shape) + 1;
					end if;
				else
					cov_rot_ok := cov_rot_ok + 1;
					shape_rot_ok(m_piece.shape) := shape_rot_ok(m_piece.shape) + 1;
				end if;
			end if;
			checks := checks + 1;
		end procedure;

		procedure Check_cells is
			variable exp : board_cell_type;
		begin
			for c in 0 to BOARD_COLUMNS-1 loop
				for r in 0 to BOARD_ROWS-1 loop
					query_cell <= (col => c, row => r);
					wait for 1 ns;
					exp := Cell_at(m_board, m_piece, c, r);
					if cell_content.filled /= exp.filled
						or (exp.filled = '1' and cell_content.shape /= exp.shape) then
						Fail("cell (" & integer'image(c) & "," & integer'image(r) & ") differs from the model");
					end if;
				end loop;
			end loop;
		end procedure;

		-- One random action, issued only if the model allows it.
		procedure Random_action is
			variable a : natural;
		begin
			Check_flags;
			if CHECK_ROTATION then a := Random(4); else a := Random(3); end if;
			case a is
				when 0 =>
					if Can_move(m_board, m_piece, -1, 0) then
						Pulse(move_left);
						m_piece := To_piece(m_piece.shape, Moved(m_piece, -1, 0));
						actions := actions + 1;
					end if;
				when 1 =>
					if Can_move(m_board, m_piece, 1, 0) then
						Pulse(move_right);
						m_piece := To_piece(m_piece.shape, Moved(m_piece, 1, 0));
						actions := actions + 1;
					end if;
				when 2 =>
					if Can_move(m_board, m_piece, 0, 1) then
						Pulse(move_down);
						m_piece := To_piece(m_piece.shape, Moved(m_piece, 0, 1));
						actions := actions + 1;
					end if;
				when others =>
					if Rotation_allowed(m_board, m_piece) then
						Pulse(rotate);
						m_piece := To_piece(m_piece.shape, Rotated(m_piece));
						actions := actions + 1;
						Check_cells;   -- the rotated position itself, not only the flag
					end if;
			end case;
		end procedure;

		-- Rows the piece would fall if shifted by dx at its current height (-1 if it cannot be there).
		function Drop_depth(b : model_board_type; pc : piece_type; dx : integer) return integer is
			variable w : wide_blocks_type := Moved(pc, dx, 0);
			variable d : natural := 0;
		begin
			if not Fits(b, w) then
				return -1;
			end if;
			loop
				for i in w'range loop
					w(i).row := w(i).row + 1;
				end loop;
				exit when not Fits(b, w);
				d := d + 1;
			end loop;
			return d;
		end function;

		-- Shift towards the column where the piece lands lowest (fills rows like a player).
		procedure Go_lowest is
			variable best_dx, best_d, d : integer;
		begin
			best_dx := 0;
			best_d  := Drop_depth(m_board, m_piece, 0);
			for dx in -BOARD_COLUMNS to BOARD_COLUMNS loop
				d := Drop_depth(m_board, m_piece, dx);
				if d > best_d then
					best_d  := d;
					best_dx := dx;
				end if;
			end loop;
			while best_dx /= 0 loop
				Check_flags;
				if best_dx < 0 then
					exit when not Can_move(m_board, m_piece, -1, 0);
					Pulse(move_left);
					m_piece := To_piece(m_piece.shape, Moved(m_piece, -1, 0));
					best_dx := best_dx + 1;
				else
					exit when not Can_move(m_board, m_piece, 1, 0);
					Pulse(move_right);
					m_piece := To_piece(m_piece.shape, Moved(m_piece, 1, 0));
					best_dx := best_dx - 1;
				end if;
				actions := actions + 1;
			end loop;
		end procedure;

		variable p : piece_type;
	begin
		m_piece := Spawn_position(PIECE_SQUARE);
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';
		wait until rising_edge(clock);
		wait for 1 ns;

		for n in 1 to PIECES_TO_PLAY loop
			p := PIECES(Random(7));
			-- Spawn blocked: start a new game (CLEAR) as the Controller will.
			if not Fits(m_board, Blocks_of(Spawn_position(p))) then
				Pulse(clear);
				m_board := Empty_board;
				game_overs := game_overs + 1;
			end if;
			new_piece_type <= p;
			Pulse(new_piece);
			m_piece := Spawn_position(p);

			if Random(2) = 0 then
				-- a few random moves, then play it where it lands lowest
				for k in 1 to Random(6) loop
					Random_action;
				end loop;
				Go_lowest;
			else
				for k in 1 to 15 + Random(40) loop
					Random_action;
				end loop;
			end if;
			-- Drop to the bottom, checking the flags on the way.
			while Can_move(m_board, m_piece, 0, 1) loop
				Check_flags;
				Pulse(move_down);
				m_piece := To_piece(m_piece.shape, Moved(m_piece, 0, 1));
			end loop;
			Check_flags;
			Pulse(merge);
			m_board := Merged(m_board, m_piece);

			-- Remove complete rows, bottom-up, re-checking the same row.
			for r in BOARD_ROWS-1 downto 0 loop
				while Row_complete(m_board, r) loop
					row_index <= r;
					Pulse(remove_row);
					m_board := Removed(m_board, r);
					rows_cleared := rows_cleared + 1;
				end loop;
			end loop;
			Check_cells;
		end loop;

		-- Every reason for a refused move must have been exercised.
		if cov_left_wall = 0 or cov_left_cell = 0 or cov_right_wall = 0 or cov_right_cell = 0
			or cov_floor = 0 or cov_below = 0 then
			Fail("coverage hole: left wall/cell " & integer'image(cov_left_wall) & "/" & integer'image(cov_left_cell)
				& ", right wall/cell " & integer'image(cov_right_wall) & "/" & integer'image(cov_right_cell)
				& ", floor/below " & integer'image(cov_floor) & "/" & integer'image(cov_below));
		end if;
		if CHECK_ROTATION then
			if cov_rot_wall = 0 or cov_rot_floor = 0 or cov_rot_cell = 0 or cov_rot_square = 0 or cov_rot_ok = 0 then
				Fail("rotation coverage hole: wall/floor/cell/square/ok " & integer'image(cov_rot_wall) & "/"
					& integer'image(cov_rot_floor) & "/" & integer'image(cov_rot_cell) & "/"
					& integer'image(cov_rot_square) & "/" & integer'image(cov_rot_ok));
			end if;
			for sh in shape_type loop
				if sh /= SHAPE_SQUARE and (shape_rot_ok(sh) = 0 or shape_rot_out(sh) = 0 or shape_rot_cell(sh) = 0) then
					Fail("rotation coverage hole for " & shape_type'image(sh) & ": ok/edge/cell "
						& integer'image(shape_rot_ok(sh)) & "/" & integer'image(shape_rot_out(sh)) & "/"
						& integer'image(shape_rot_cell(sh)));
				end if;
			end loop;
		end if;

		running <= false;
		if errors = 0 then
			report "tb_Tetris_Datapath_moves: PASS (" & integer'image(PIECES_TO_PLAY) & " pieces, "
				& integer'image(actions) & " moves, " & integer'image(checks) & " flag checks, "
				& integer'image(rows_cleared) & " rows cleared, " & integer'image(game_overs) & " restarts)" & LF
				& "  refusals: left wall " & integer'image(cov_left_wall) & ", left cell " & integer'image(cov_left_cell)
				& ", right wall " & integer'image(cov_right_wall) & ", right cell " & integer'image(cov_right_cell)
				& ", floor " & integer'image(cov_floor) & ", cell below " & integer'image(cov_below) & LF
				& "  rotation refused: wall " & integer'image(cov_rot_wall) & ", floor " & integer'image(cov_rot_floor)
				& ", top " & integer'image(cov_rot_top) & ", onto cell " & integer'image(cov_rot_cell)
				& ", square " & integer'image(cov_rot_square) & ", allowed " & integer'image(cov_rot_ok) severity note;
		else
			report "tb_Tetris_Datapath_moves: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
