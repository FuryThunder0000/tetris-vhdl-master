library ieee;
use ieee.numeric_std.all;
use ieee.std_logic_1164.all;
use work.tetris_package.all;


entity Tetris_Datapath is
	port
	(
		CLOCK           : in  std_logic;
		RESET_N         : in  std_logic;
		
		-- Connections for the Controller
		CLEAR           : in  std_logic;
		MOVE_DOWN       : in  std_logic;
		MOVE_LEFT       : in  std_logic;
		MOVE_RIGHT      : in  std_logic;
		ROTATE          : in  std_logic;
		MERGE           : in  std_logic;
		REMOVE_ROW      : in  std_logic;
		NEW_PIECE       : in  std_logic;
		NEW_PIECE_TYPE  : in  piece_type;
		ROW_INDEX       : in  integer range 0 to (BOARD_ROWS-1);
		CAN_MOVE_LEFT   : out std_logic;
		CAN_MOVE_RIGHT  : out std_logic;
		CAN_MOVE_DOWN   : out std_logic;
		CAN_ROTATE      : out std_logic;
		PIECE_OVERLAPS  : out std_logic;  -- '1' when a block of the falling piece is on a filled cell
		ROW_IS_COMPLETE : out std_logic;
		-- Connections for the View
		QUERY_CELL      : in  block_pos_type;
		CELL_CONTENT    : out board_cell_type
	);

end entity;


architecture RTL of Tetris_Datapath is
	signal board                   : board_type;
	signal falling_piece           : piece_type;
	signal next_falling_piece      : piece_type;
	type   affected_by_merge_type  is array(natural range <>, natural range <>) of std_logic;
	signal cell_affected_by_merge  : affected_by_merge_type(0 to BOARD_COLUMNS-1, 0 to BOARD_ROWS-1);

	-- Block positions that may fall outside the board after a move or a
	-- rotation (rotation moves a block at most 3 cells from the pivot).
	type   wide_pos_type           is record
		col : integer range -4 to BOARD_COLUMNS + 3;
		row : integer range -4 to BOARD_ROWS + 3;
	end record;
	type   wide_blocks_type        is array(0 to BLOCKS_PER_PIECE-1) of wide_pos_type;
	signal rotated_blocks          : wide_blocks_type;
	signal overlaps                : std_logic;  -- drives PIECE_OVERLAPS, also read by CellQuery

	function Inside_board(p : wide_pos_type) return boolean is
	begin
		return p.col >= 0 and p.col <= BOARD_COLUMNS-1 and p.row >= 0 and p.row <= BOARD_ROWS-1;
	end function;

	function Inside_board(w : wide_blocks_type) return boolean is
	begin
		for i in w'range loop
			if not Inside_board(w(i)) then
				return false;
			end if;
		end loop;
		return true;
	end function;

	-- In-range index for a position already known (or assumed) to be inside.
	function Clamp_col(c : integer) return integer is
	begin
		if c < 0 then return 0; elsif c > BOARD_COLUMNS-1 then return BOARD_COLUMNS-1; else return c; end if;
	end function;

	function Clamp_row(r : integer) return integer is
	begin
		if r < 0 then return 0; elsif r > BOARD_ROWS-1 then return BOARD_ROWS-1; else return r; end if;
	end function;
	
begin

	-- The falling piece is held here, never in the board: CellQuery overlays
	-- it on the board and MERGE copies it into the board.
	FallingPiece_RTL : process(CLOCK, RESET_N)
		constant PIECE_AT_RESET   : piece_type := PIECE_SQUARE;
	begin
		if (RESET_N = '0') then
			
			-- Same place as any spawned piece (columns 3..5, top rows)
			falling_piece <= Spawn_position(PIECE_AT_RESET);
			
		elsif (rising_edge(CLOCK)) then
						
			if (NEW_PIECE = '1') then
			
				falling_piece <= Spawn_position(NEW_PIECE_TYPE);
			
			else
			
				falling_piece <= next_falling_piece;
				
			end if;
		end if;
	end process;
	
	
	-- Next position of the falling piece for the command of this cycle.
	-- Every move is computed in the wider wide_pos_type range and applied
	-- only if the WHOLE piece stays inside the board; otherwise the piece
	-- stays where it is. The Controller only issues a command when the
	-- matching CAN_* flag is set, so the guards never trigger in normal
	-- play, but they keep the logic (and the simulator) in range whatever
	-- the inputs are. The square never rotates.
	NextFallingPiece : process(falling_piece, MOVE_DOWN, MOVE_LEFT, MOVE_RIGHT, ROTATE, rotated_blocks)
		variable moved : wide_blocks_type;
	begin
		next_falling_piece <= falling_piece;

		for i in 0 to BLOCKS_PER_PIECE-1 loop
			moved(i).col := falling_piece.blocks(i).col;
			moved(i).row := falling_piece.blocks(i).row;
			if (MOVE_DOWN = '1') then
				moved(i).row := falling_piece.blocks(i).row + 1;
			elsif (ROTATE = '1') then
				moved(i) := rotated_blocks(i);
			elsif (MOVE_LEFT = '1') then
				moved(i).col := falling_piece.blocks(i).col - 1;
			elsif (MOVE_RIGHT = '1') then
				moved(i).col := falling_piece.blocks(i).col + 1;
			end if;
		end loop;

		if (Inside_board(moved)
		    and not (ROTATE = '1' and MOVE_DOWN = '0' and falling_piece.shape = SHAPE_SQUARE)) then
			for i in 0 to BLOCKS_PER_PIECE-1 loop
				next_falling_piece.blocks(i).col <= Clamp_col(moved(i).col);
				next_falling_piece.blocks(i).row <= Clamp_row(moved(i).row);
			end loop;
		end if;
	end process;


	-- Clockwise rotation around block 0 (screen coordinates, rows grow
	-- downwards): col' = pc - (row - pr), row' = pr + (col - pc).
	RotatedBlocks : process(falling_piece)
		variable pivot : block_pos_type;
	begin
		pivot := falling_piece.blocks(0);
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			rotated_blocks(i).col <= pivot.col - (falling_piece.blocks(i).row - pivot.row);
			rotated_blocks(i).row <= pivot.row + (falling_piece.blocks(i).col - pivot.col);
		end loop;
	end process;
	
	
	-- CAN_* flags: '0' when one of the 4 blocks would leave the board or
	-- land on a filled cell.
	-- PIECE_OVERLAPS: '1' when one of the 4 blocks is already on a filled
	-- cell. Moves never cause this (the CAN_* flags forbid it); only a new
	-- piece spawned onto the stack does. The Controller reads it only in
	-- its spawn check, and CellQuery hides such a piece.
	PIECE_OVERLAPS <= overlaps;

	CanMove_Signals : process(falling_piece, board, rotated_blocks)
		variable cur_block          : block_pos_type;
		variable left_cell_filled   : std_logic;
		variable right_cell_filled  : std_logic;
		variable bottom_cell_filled : std_logic;
	begin
		CAN_MOVE_LEFT  <= '1';
		CAN_MOVE_RIGHT <= '1';
		CAN_MOVE_DOWN  <= '1';
		CAN_ROTATE     <= '1';
		overlaps       <= '0';

		for i in 0 to BLOCKS_PER_PIECE-1 loop
			cur_block := falling_piece.blocks(i);

			if (board.cells(cur_block.col, cur_block.row).filled = '1') then
				overlaps <= '1';
			end if;

			if (cur_block.col = 0) then
				CAN_MOVE_LEFT <= '0';
			else
				left_cell_filled := board.cells((cur_block.col-1),cur_block.row).filled;
				if (left_cell_filled = '1') then
					CAN_MOVE_LEFT <= '0';
				end if;
			end if;

			if (cur_block.col = (BOARD_COLUMNS-1)) then
				CAN_MOVE_RIGHT <= '0';
			else
				right_cell_filled := board.cells((cur_block.col+1),cur_block.row).filled;
				if (right_cell_filled = '1') then
					CAN_MOVE_RIGHT <= '0';
				end if;
			end if;
			
			if (cur_block.row = (BOARD_ROWS-1)) then
				CAN_MOVE_DOWN <= '0';
			else
				bottom_cell_filled := board.cells(cur_block.col,(cur_block.row+1)).filled;
				if (bottom_cell_filled = '1') then
					CAN_MOVE_DOWN <= '0';
				end if;
			end if;

			-- Rotation: the rotated block must be inside and on an empty cell
			if (not Inside_board(rotated_blocks(i))) then
				CAN_ROTATE <= '0';
			elsif (board.cells(Clamp_col(rotated_blocks(i).col), Clamp_row(rotated_blocks(i).row)).filled = '1') then
				CAN_ROTATE <= '0';
			end if;
		end loop;

		-- Project decision: the square does not rotate (its pivot is a corner,
		-- so rotating would only shift it by one cell).
		if (falling_piece.shape = SHAPE_SQUARE) then
			CAN_ROTATE <= '0';
		end if;
	end process;
	
	
	Board_rtl : process(CLOCK, RESET_N)
	begin
		if (RESET_N = '0') then
			
			for col in 0 to BOARD_COLUMNS-1 loop
				for row in 0 to BOARD_ROWS-1 loop
					board.cells(col,row).filled <= '0';
				end loop;
			end loop;
			
		elsif (rising_edge(CLOCK)) then
		
			for col in 0 to BOARD_COLUMNS-1 loop
				for row in 0 to BOARD_ROWS-1 loop

					if (CLEAR = '1') then
						board.cells(col,row).filled <= '0';
					
					elsif (REMOVE_ROW = '1') then
						if (row = 0) then
							board.cells(col, row).filled <= '0';
						elsif (row <= ROW_INDEX) then
							board.cells(col, row) <= board.cells(col, row-1);
						end if;
					
					elsif (MERGE = '1') then
						if(cell_affected_by_merge(col, row) = '1') then
							board.cells(col, row).filled <= '1';
							board.cells(col, row).shape  <= falling_piece.shape;
						end if;
					
					end if;			
				
				end loop;
			end loop;
			
		end if;
	end process;
	
	
	AffectedByMerge : process(falling_piece)
	begin
		cell_affected_by_merge <= (others => (others => '0'));
		
		for i in 0 to BLOCKS_PER_PIECE-1 loop	
			cell_affected_by_merge(
				falling_piece.blocks(i).col,
				falling_piece.blocks(i).row
			) <= '1';
		end loop;

	end process;
		
	
	RowCheck : process(board, ROW_INDEX)
	begin
		ROW_IS_COMPLETE <= '1';
		for i in 0 to (BOARD_COLUMNS-1) loop
			if(board.cells(i,ROW_INDEX).filled = '0') then
				ROW_IS_COMPLETE <= '0';
			end if;
		end loop;
	end process;
	
	
	-- Combinational, read by the View at pixel rate: one 200:1 mux on the
	-- 8-bit cell plus four position comparators. The View gives it a full
	-- pixel (2 clock cycles at 50 MHz).
	-- A piece that overlaps the board (blocked spawn: the game ends) is not
	-- drawn, so it never covers the blocks of the stack.
	CellQuery : process(QUERY_CELL, board, falling_piece, overlaps)
	begin
		-- At first attempt output the selected board cell
		CELL_CONTENT <= board.cells(QUERY_CELL.col, QUERY_CELL.row);
		
		-- Override the output if one of the blocks of
		-- the falling_piece occupy the selected cell
		for i in 0 to BLOCKS_PER_PIECE-1 loop
			if(falling_piece.blocks(i) = QUERY_CELL and overlaps = '0') then
				CELL_CONTENT.filled <= '1';
				CELL_CONTENT.shape  <= falling_piece.shape;
			end if;
		end loop;		
	end process;
	
end architecture;