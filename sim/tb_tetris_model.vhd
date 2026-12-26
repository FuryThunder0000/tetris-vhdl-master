library ieee;
use ieee.std_logic_1164.all;
use work.tetris_package.all;

-- Reference model of the Tetris board and falling piece, for testbenches.
-- Written independently of the RTL (plain integers, no range tricks) so that
-- testbenches can predict CELL_CONTENT, ROW_IS_COMPLETE and the CAN_* flags.

package tb_tetris_model is

	subtype model_board_type is board_cell_array(0 to BOARD_COLUMNS-1, 0 to BOARD_ROWS-1);

	-- Block positions that may lie outside the board (after a move or rotation)
	type wide_pos_type    is record
		col : integer;
		row : integer;
	end record;
	type wide_blocks_type is array(0 to BLOCKS_PER_PIECE-1) of wide_pos_type;

	function Empty_board return model_board_type;
	-- The piece constant of a shape
	function Constant_of(sh : shape_type) return piece_type;
	function Piece_on(p : piece_type; c : natural; r : natural) return boolean;
	-- True when a block of the piece is on a filled cell (blocked spawn)
	function Overlaps(b : model_board_type; p : piece_type) return boolean;
	-- Board cell with the falling piece overlaid (what CELL_CONTENT must show).
	-- A piece that overlaps the board is not shown at all.
	function Cell_at(b : model_board_type; p : piece_type; c : natural; r : natural) return board_cell_type;
	function Merged(b : model_board_type; p : piece_type) return model_board_type;
	function Removed(b : model_board_type; r : natural) return model_board_type;
	function Row_complete(b : model_board_type; r : natural) return boolean;

	function Blocks_of(p : piece_type) return wide_blocks_type;
	function Moved(p : piece_type; dc : integer; dr : integer) return wide_blocks_type;
	-- Clockwise rotation around block 0, screen coordinates (row grows downwards):
	-- col' = pc - (row - pr), row' = pr + (col - pc)
	function Rotated(p : piece_type) return wide_blocks_type;
	-- True when every block is inside the board and on an empty cell
	function Fits(b : model_board_type; w : wide_blocks_type) return boolean;
	function Can_move(b : model_board_type; p : piece_type; dc : integer; dr : integer) return boolean;
	-- The square never rotates (project decision)
	function Rotation_allowed(b : model_board_type; p : piece_type) return boolean;
	function To_piece(shape : shape_type; w : wide_blocks_type) return piece_type;

	-- Score (Step 14): value of the 6 BCD digits, and the points one lock
	-- earns for the rows it removes (one lock completes 4 rows at most).
	function Score_value(s : score_type) return natural;
	function Lock_points(rows : natural) return natural;

end package;


package body tb_tetris_model is

	function Empty_board return model_board_type is
		variable b : model_board_type;
	begin
		for c in 0 to BOARD_COLUMNS-1 loop
			for r in 0 to BOARD_ROWS-1 loop
				b(c, r) := (filled => '0', shape => SHAPE_T);
			end loop;
		end loop;
		return b;
	end function;

	function Piece_on(p : piece_type; c : natural; r : natural) return boolean is
	begin
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			if p.blocks(i).col = c and p.blocks(i).row = r then
				return true;
			end if;
		end loop;
		return false;
	end function;

	function Overlaps(b : model_board_type; p : piece_type) return boolean is
	begin
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			if b(p.blocks(i).col, p.blocks(i).row).filled = '1' then
				return true;
			end if;
		end loop;
		return false;
	end function;

	function Cell_at(b : model_board_type; p : piece_type; c : natural; r : natural) return board_cell_type is
	begin
		if Piece_on(p, c, r) and not Overlaps(b, p) then
			return (filled => '1', shape => p.shape);
		end if;
		return b(c, r);
	end function;

	function Merged(b : model_board_type; p : piece_type) return model_board_type is
		variable nb : model_board_type := b;
	begin
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			nb(p.blocks(i).col, p.blocks(i).row) := (filled => '1', shape => p.shape);
		end loop;
		return nb;
	end function;

	function Removed(b : model_board_type; r : natural) return model_board_type is
		variable nb : model_board_type := b;
	begin
		for c in 0 to BOARD_COLUMNS-1 loop
			for rr in r downto 1 loop
				nb(c, rr) := b(c, rr - 1);
			end loop;
			nb(c, 0).filled := '0';
		end loop;
		return nb;
	end function;

	function Row_complete(b : model_board_type; r : natural) return boolean is
	begin
		for c in 0 to BOARD_COLUMNS-1 loop
			if b(c, r).filled = '0' then
				return false;
			end if;
		end loop;
		return true;
	end function;

	function Constant_of(sh : shape_type) return piece_type is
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

	function Blocks_of(p : piece_type) return wide_blocks_type is
		variable w : wide_blocks_type;
	begin
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			w(i) := (col => p.blocks(i).col, row => p.blocks(i).row);
		end loop;
		return w;
	end function;

	function Moved(p : piece_type; dc : integer; dr : integer) return wide_blocks_type is
		variable w : wide_blocks_type := Blocks_of(p);
	begin
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			w(i).col := w(i).col + dc;
			w(i).row := w(i).row + dr;
		end loop;
		return w;
	end function;

	function Rotated(p : piece_type) return wide_blocks_type is
		variable w  : wide_blocks_type := Blocks_of(p);
		variable pc : integer := p.blocks(0).col;
		variable pr : integer := p.blocks(0).row;
	begin
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			w(i).col := pc - (p.blocks(i).row - pr);
			w(i).row := pr + (p.blocks(i).col - pc);
		end loop;
		return w;
	end function;

	function Fits(b : model_board_type; w : wide_blocks_type) return boolean is
	begin
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			if w(i).col < 0 or w(i).col > BOARD_COLUMNS-1
				or w(i).row < 0 or w(i).row > BOARD_ROWS-1 then
				return false;
			end if;
			if b(w(i).col, w(i).row).filled = '1' then
				return false;
			end if;
		end loop;
		return true;
	end function;

	function Can_move(b : model_board_type; p : piece_type; dc : integer; dr : integer) return boolean is
	begin
		return Fits(b, Moved(p, dc, dr));
	end function;

	function Rotation_allowed(b : model_board_type; p : piece_type) return boolean is
	begin
		return p.shape /= SHAPE_SQUARE and Fits(b, Rotated(p));
	end function;

	function To_piece(shape : shape_type; w : wide_blocks_type) return piece_type is
		variable p : piece_type;
	begin
		p.shape := shape;
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			p.blocks(i) := (col => w(i).col, row => w(i).row);
		end loop;
		return p;
	end function;

	function Score_value(s : score_type) return natural is
		variable v : natural := 0;
	begin
		for i in SCORE_DIGITS-1 downto 0 loop
			v := v * 10 + s(i);
		end loop;
		return v;
	end function;

	function Lock_points(rows : natural) return natural is
	begin
		case rows is
			when 0      => return 0;
			when 1      => return 100;
			when 2      => return 300;
			when 3      => return 500;
			when others => return 800;
		end case;
	end function;

end package body;
