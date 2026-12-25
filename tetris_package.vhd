library ieee;
use ieee.numeric_std.all;
use ieee.std_logic_1164.all;
use work.vga_package.all;

package tetris_package is
	constant  BOARD_COLUMNS    : positive   := 10;
	constant  BOARD_ROWS       : positive   := 20;
	constant  BLOCKS_PER_PIECE : positive   := 4;

	type      shape_type     is (SHAPE_T, SHAPE_SQUARE, SHAPE_STICK, SHAPE_L_L, SHAPE_L_R, SHAPE_DOG_L, SHAPE_DOG_R);
	attribute enum_encoding  : string;
	attribute enum_encoding  of shape_type : type is "one-hot";
	
	-- Board declarations
	type board_cell_type is record
		filled       : std_logic;
		shape        : shape_type;
	end record;	

	type board_cell_array is array(natural range <>, natural range <>) of board_cell_type;
	
	type board_type is record
		cells        :  board_cell_array(0 to (BOARD_COLUMNS-1), 0 to (BOARD_ROWS-1));
	end record;

	-- Piece declarations
	type block_pos_type is record
		col         : integer range 0 to (BOARD_COLUMNS-1);
		row         : integer range 0 to (BOARD_ROWS-1);
	end record;
	
	type block_pos_array is array(natural range <>) of block_pos_type;
	
	type piece_type is record
		shape        : shape_type;
		blocks       : block_pos_array(0 to (BLOCKS_PER_PIECE-1));
	end record;

	-- Piece definitions.
	-- Every piece has BLOCKS_PER_PIECE = 4 blocks; block 0 is the rotation
	-- pivot. Coordinates are relative to the piece's top-left corner and are
	-- moved right by NEW_PIECE_OFFSET when the piece spawns.
	constant PIECE_T : piece_type :=
	(
		shape  => SHAPE_T,
		blocks =>
		(
			(col => 1, row => 0),
			(col => 0, row => 0),
			(col => 2, row => 0),
			(col => 1, row => 1)
		)
	);

	constant PIECE_SQUARE : piece_type :=
	(
		shape  => SHAPE_SQUARE,
		blocks =>
		(
			(col => 0, row => 0),
			(col => 1, row => 0),
			(col => 0, row => 1),
			(col => 1, row => 1)
		)
	);	
	
	constant PIECE_STICK : piece_type :=
	(
		shape  => SHAPE_STICK,
		blocks =>
		(
			(col => 0, row => 1),
			(col => 0, row => 0),
			(col => 0, row => 2),
			(col => 0, row => 3)
		)
	);	

	constant PIECE_L : piece_type :=
	(
		shape  => SHAPE_L_L,
		blocks =>
		(
			(col => 1, row => 0),
			(col => 0, row => 0),
			(col => 2, row => 0),
			(col => 0, row => 1)
		)
	);	
	
	constant PIECE_LR : piece_type :=
	(
		shape  => SHAPE_L_R,
		blocks =>
		(
			(col => 1, row => 0),
			(col => 0, row => 0),
			(col => 2, row => 0),
			(col => 2, row => 1)
		)
	);
	
	constant PIECE_DOG_L : piece_type :=
	(
		shape  => SHAPE_DOG_L,
		blocks =>
		(
			(col => 1, row => 0),
			(col => 1, row => 1),
			(col => 2, row => 0),
			(col => 0, row => 1)
		)
	);	
	
	constant PIECE_DOG_R : piece_type :=
	(
		shape  => SHAPE_DOG_R,
		blocks =>
		(
			(col => 1, row => 0),
			(col => 1, row => 1),
			(col => 0, row => 0),
			(col => 2, row => 1)
		)
	);	
	
	-- Columns added to a piece's definition when it spawns (columns 3..5).
	constant NEW_PIECE_OFFSET : integer := BOARD_COLUMNS/2 - 2;

	-- Score (Step 14): six decimal digits, digit 0 = units. Points per lock
	-- for 1, 2, 3, 4 rows: 100, 300, 500, 800, so digits 0 and 1 stay 0.
	constant SCORE_DIGITS     : positive := 6;
	subtype  bcd_digit_type   is integer range 0 to 9;
	type     score_type       is array(0 to SCORE_DIGITS-1) of bcd_digit_type;
	constant SCORE_ZERO       : score_type := (others => 0);
	type     lock_points_type is array(0 to 4) of bcd_digit_type;
	constant LOCK_HUNDREDS    : lock_points_type := (0, 1, 3, 5, 8);   -- index = rows removed

	-- 5 x 7 font for the screen text (Step 14). Bit 4 of a row is the
	-- leftmost pixel. Codes 0..9 are the digits.
	subtype  char_code_type   is integer range 0 to 24;
	constant CHAR_N           : char_code_type := 10;
	constant CHAR_E           : char_code_type := 11;
	constant CHAR_X           : char_code_type := 12;
	constant CHAR_T           : char_code_type := 13;
	constant CHAR_S           : char_code_type := 14;
	constant CHAR_C           : char_code_type := 15;
	constant CHAR_O           : char_code_type := 16;
	constant CHAR_R           : char_code_type := 17;
	constant CHAR_P           : char_code_type := 18;
	constant CHAR_A           : char_code_type := 19;
	constant CHAR_U           : char_code_type := 20;
	constant CHAR_H           : char_code_type := 21;
	constant CHAR_L           : char_code_type := 22;
	constant CHAR_D           : char_code_type := 23;
	constant CHAR_SPACE       : char_code_type := 24;
	constant FONT_COLUMNS     : positive := 5;
	constant FONT_ROWS        : positive := 7;
	subtype  font_row_type    is std_logic_vector(FONT_COLUMNS-1 downto 0);
	type     glyph_type       is array(0 to FONT_ROWS-1) of font_row_type;
	type     font_type        is array(char_code_type) of glyph_type;
	constant FONT : font_type :=
	(
		("01110", "10001", "10011", "10101", "11001", "10001", "01110"),   -- 0
		("00100", "01100", "00100", "00100", "00100", "00100", "01110"),   -- 1
		("01110", "10001", "00001", "00010", "00100", "01000", "11111"),   -- 2
		("11111", "00010", "00100", "00010", "00001", "10001", "01110"),   -- 3
		("00010", "00110", "01010", "10010", "11111", "00010", "00010"),   -- 4
		("11111", "10000", "11110", "00001", "00001", "10001", "01110"),   -- 5
		("00110", "01000", "10000", "11110", "10001", "10001", "01110"),   -- 6
		("11111", "00001", "00010", "00100", "01000", "01000", "01000"),   -- 7
		("01110", "10001", "10001", "01110", "10001", "10001", "01110"),   -- 8
		("01110", "10001", "10001", "01111", "00001", "00010", "01100"),   -- 9
		("10001", "11001", "10101", "10011", "10001", "10001", "10001"),   -- N
		("11111", "10000", "10000", "11110", "10000", "10000", "11111"),   -- E
		("10001", "10001", "01010", "00100", "01010", "10001", "10001"),   -- X
		("11111", "00100", "00100", "00100", "00100", "00100", "00100"),   -- T
		("01111", "10000", "10000", "01110", "00001", "00001", "11110"),   -- S
		("01110", "10001", "10000", "10000", "10000", "10001", "01110"),   -- C
		("01110", "10001", "10001", "10001", "10001", "10001", "01110"),   -- O
		("11110", "10001", "10001", "11110", "10100", "10010", "10001"),   -- R
		("11110", "10001", "10001", "11110", "10000", "10000", "10000"),   -- P
		("01110", "10001", "10001", "11111", "10001", "10001", "10001"),   -- A
		("10001", "10001", "10001", "10001", "10001", "10001", "01110"),   -- U
		("10001", "10001", "10001", "11111", "10001", "10001", "10001"),   -- H
		("10000", "10000", "10000", "10000", "10000", "10000", "11111"),   -- L
		("11110", "10001", "10001", "10001", "10001", "10001", "11110"),   -- D
		("00000", "00000", "00000", "00000", "00000", "00000", "00000")    -- space
	);

	function Lookup_color(shape : shape_type) return color_type;
	function Spawn_position(piece : piece_type) return piece_type;
end package;


package body tetris_package is
	
	function Lookup_color(shape : shape_type)
		return color_type is
		variable color : color_type;
	begin
		case (shape) is
			when SHAPE_T =>
				color := COLOR_YELLOW;
			when SHAPE_SQUARE =>
				color := COLOR_MAGENTA;
			when SHAPE_STICK =>
				color := COLOR_ORANGE;
			when SHAPE_L_L | SHAPE_L_R =>
				color := COLOR_CYAN;
			when SHAPE_DOG_L | SHAPE_DOG_R =>
				color := COLOR_GREEN;
		end case;
		return color;
	end function;

	-- Piece placed at the spawn position: same shape and rows, columns
	-- shifted by NEW_PIECE_OFFSET.
	function Spawn_position(piece : piece_type)
		return piece_type is
		variable spawned : piece_type;
	begin
		spawned := piece;
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			spawned.blocks(i).col := piece.blocks(i).col + NEW_PIECE_OFFSET;
		end loop;
		return spawned;
	end function;

end package body;

