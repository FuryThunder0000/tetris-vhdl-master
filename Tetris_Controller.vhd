library ieee;
use ieee.numeric_std.all;
use ieee.std_logic_1164.all;
use work.tetris_package.all;

entity Tetris_Controller is
	port
	(
		CLOCK           : in  std_logic;
		RESET_N         : in  std_logic;
		TIME_10MS       : in  std_logic;
		
		BUTTON_LEFT     : in  std_logic;
		BUTTON_RIGHT    : in  std_logic;
		BUTTON_DOWN     : in  std_logic;
		BUTTON_ROTATE   : in  std_logic;
		-- Gamepad (Step 13): '0' = left and right act on move_time while
		-- held (KEY buttons); '1' = they act on the REPEAT_* pulses.
		GAMEPAD_ON      : in  std_logic := '0';
		REPEAT_LEFT     : in  std_logic := '0';
		REPEAT_RIGHT    : in  std_logic := '0';
		BUTTON_DROP     : in  std_logic := '0';
		BUTTON_HOLD     : in  std_logic := '0';
		BUTTON_START    : in  std_logic := '0';   -- pause / resume
		-- Connections with Tetris_Datapath
		CAN_MOVE_LEFT   : in  std_logic;
		CAN_MOVE_RIGHT  : in  std_logic;
		CAN_MOVE_DOWN   : in  std_logic;
		CAN_ROTATE      : in  std_logic;
		PIECE_OVERLAPS  : in  std_logic;  -- read only in the spawn check
		ROW_IS_COMPLETE : in  std_logic;
		CLEAR           : out std_logic;
		MOVE_DOWN       : out std_logic;
		MOVE_LEFT       : out std_logic;
		MOVE_RIGHT      : out std_logic;
		ROTATE          : out std_logic;
		MERGE           : out std_logic;
		REMOVE_ROW  	: out std_logic;
		ROW_INDEX       : out integer range 0 to (BOARD_ROWS-1);
		NEW_PIECE       : out std_logic;
		NEW_PIECE_TYPE  : out piece_type;
		-- Connections with the View
		GAME_OVER       : out std_logic;
		PAUSED          : out std_logic;
		NEXT_PIECE_TYPE : out piece_type;   -- the piece the next NEW_PIECE will spawn
		SCORE           : out score_type;   -- 6 BCD digits, digit 0 = units
		HOLD_PIECE      : out piece_type;   -- the held piece ...
		HOLD_VALID      : out std_logic     -- ... '0' = none yet
	);

end entity;


architecture RTL of Tetris_Controller is
	-- All speeds in TIME_10MS ticks
	constant STANDARD_FALL_SPEED  : integer := 50;   -- 500 ms per row
	constant FAST_FALL_SPEED      : integer := 10;   -- 100 ms per row while BUTTON_DOWN
	constant MOVEMENT_SPEED       : integer := 10;   -- 100 ms between moves/rotations

	subtype  fall_speed_type      is integer range 1 to 100;

	signal   normal_fall_speed    : fall_speed_type;  -- signal so that levels can change it later
	signal   fall_speed           : fall_speed_type;
	signal   time_to_next_fall    : integer range 0 to (fall_speed_type'high-1);
	signal   move_piece_down      : std_logic;

	signal   time_to_next_move    : integer range 0 to MOVEMENT_SPEED-1;
	signal   move_tick            : std_logic;
	signal   move_tick_d          : std_logic;
	signal   move_time            : std_logic;
	signal   pad_tick             : std_logic;
	signal   pad_tick_d           : std_logic;
	signal   pad_time             : std_logic;   -- like move_time, but on every tick
	signal   action_time          : std_logic;   -- the one in use: moves happen only here

	type     row_check_state_type is (IDLE, CHECKING_ROW, WAIT_ROW_REMOVAL);
	signal   row_check_req        : std_logic;
	signal   row_check_counter    : integer range 0 to BOARD_ROWS-1;
	signal   row_check_state      : row_check_state_type;
	
	signal   random_piece         : piece_type;
	signal   random_shape         : integer range 0 to 6;

	-- Game state. ST_RESTART lasts one cycle, between CLEAR and NEW_PIECE.
	-- ST_DROP / ST_DROP_WAIT: hard drop, 2 cycles per row.
	type     game_state_type      is (ST_PLAYING, ST_GAME_OVER, ST_RESTART,
	                                  ST_DROP, ST_DROP_WAIT, ST_PAUSED);
	signal   game_state           : game_state_type;
	signal   spawn_check          : std_logic;   -- a piece was spawned, not checked yet
	signal   any_button           : std_logic;
	signal   any_button_prev      : std_logic;
	signal   rotate_prev          : std_logic;   -- BUTTON_ROTATE one cycle ago
	signal   rotate_pending       : std_logic;   -- a rotate press waiting for action_time
	signal   left_pending         : std_logic;   -- a REPEAT_LEFT pulse waiting for action_time
	signal   right_pending        : std_logic;
	signal   drop_prev            : std_logic;   -- BUTTON_DROP one cycle ago
	signal   drop_pending         : std_logic;
	signal   hold_prev            : std_logic;   -- BUTTON_HOLD one cycle ago
	signal   hold_pending         : std_logic;
	signal   start_prev           : std_logic;   -- BUTTON_START one cycle ago

	-- Step 14: next piece and score
	signal   next_piece           : piece_type;  -- drawn one spawn in advance

	-- Hold (Step 13). Pieces are kept as their constants (spawn orientation).
	signal   current_piece        : piece_type;  -- the falling piece, as it spawned
	signal   held_piece           : piece_type;
	signal   held_valid           : std_logic;
	signal   hold_used            : std_logic;   -- one hold per piece

	signal   rows_this_check      : integer range 0 to 4;   -- REMOVE_ROW pulses in this row check
	signal   check_done           : std_logic;   -- one-cycle pulse: the row check just ended
	signal   check_rows           : integer range 0 to 4;   -- rows removed by that check
	signal   score_r              : score_type;
begin

	NEXT_PIECE_TYPE <= next_piece;
	SCORE           <= score_r;
	HOLD_PIECE      <= held_piece;
	HOLD_VALID      <= held_valid;

	ROW_INDEX <= row_check_counter;
	GAME_OVER <= '1' when (game_state = ST_GAME_OVER) else '0';
	PAUSED    <= '1' when (game_state = ST_PAUSED) else '0';
	any_button <= BUTTON_LEFT or BUTTON_RIGHT or BUTTON_DOWN or BUTTON_ROTATE
	              or BUTTON_DROP or BUTTON_HOLD or BUTTON_START;
	
	normal_fall_speed <= STANDARD_FALL_SPEED;
	fall_speed        <= FAST_FALL_SPEED when (BUTTON_DOWN = '1')
	                     else normal_fall_speed;
				   
				   
	-- move_piece_down: one-cycle pulse every fall_speed ticks, one cycle
	-- after the TIME_10MS tick. The countdown stops during a pause.
	TimedFall : process(CLOCK, RESET_N)
	begin
		if (RESET_N = '0') then
			time_to_next_fall <= 0;
			move_piece_down   <= '0';
		elsif rising_edge(CLOCK) then
			move_piece_down <= '0';
			
			if (TIME_10MS = '1' and game_state /= ST_PAUSED) then
				if (time_to_next_fall = 0) then
					time_to_next_fall <= fall_speed - 1;
					move_piece_down   <= '1';
				elsif (time_to_next_fall >= fall_speed) then
					-- fall_speed just became shorter (BUTTON_DOWN pressed):
					-- do not wait for the rest of the slow countdown
					time_to_next_fall <= fall_speed - 1;
				else
					time_to_next_fall <= time_to_next_fall - 1;
				end if;
			end if;
		end if;
	end process;
			
			
	-- move_time: one-cycle pulse every MOVEMENT_SPEED ticks, THREE cycles
	-- after the TIME_10MS tick (two cycles after move_piece_down).
	-- Both timers count the same ticks from reset and 50 and 10 are
	-- multiples of 10, so without the delay every fall would coincide with a
	-- move and the move would be lost (always, while BUTTON_DOWN is held).
	-- Two cycles also let the Datapath apply a MOVE_DOWN / MERGE / NEW_PIECE
	-- before the CAN_* flags are used for the move decision.
	--
	-- pad_time: the same position after the tick, but on EVERY tick (10 ms).
	-- With the gamepad, moves wait for this one: Auto_Repeat already sets the
	-- pace, so a press acts within 10 ms instead of up to 100 ms.
	TimedMove : process(CLOCK, RESET_N)
	begin
		if (RESET_N = '0') then
			time_to_next_move  <= 0;
			move_tick          <= '0';
			move_tick_d        <= '0';
			move_time          <= '0';
			pad_tick           <= '0';
			pad_tick_d         <= '0';
			pad_time           <= '0';
		elsif rising_edge(CLOCK) then
			move_tick   <= '0';
			move_tick_d <= move_tick;
			move_time   <= move_tick_d;
			pad_tick    <= TIME_10MS;
			pad_tick_d  <= pad_tick;
			pad_time    <= pad_tick_d;
			
			if (TIME_10MS = '1') then
				if (time_to_next_move = 0) then
					time_to_next_move  <= MOVEMENT_SPEED - 1;
					move_tick          <= '1';
				else
					time_to_next_move  <= time_to_next_move - 1;
				end if;
			end if;
		end if;
	end process;
	
	
	action_time <= pad_time when (GAMEPAD_ON = '1') else move_time;


	-- Main game logic.
	--   ST_PLAYING:   on move_piece_down, MOVE_DOWN if possible, else lock
	--                 (MERGE + NEW_PIECE + row check). On action_time: rotate,
	--                 left or right, each only if the CAN_* flag allows it.
	--                 KEY buttons: left and right act on every action_time
	--                 while held. Gamepad: once per REPEAT_* pulse, kept in
	--                 left_pending / right_pending until action_time and
	--                 dropped if the move is refused.
	--                 Rotate acts once per press: a press (rising edge of
	--                 BUTTON_ROTATE) sets rotate_pending, and the next
	--                 action_time rotates if CAN_ROTATE = '1' and clears it
	--                 either way (a refused rotation is dropped, not delayed).
	--                 A press still pending when the piece locks is dropped.
	--                 A hold press puts the falling piece aside and
	--                 spawns the held one, or the next piece if none is
	--                 held; like any spawn it goes through the spawn check.
	--                 It works once per piece: after a hold, the next one is
	--                 refused (and forgotten) until a piece locks.
	--                 A drop press waits for an action_time with no other
	--                 move to do, then goes to ST_DROP. A start press goes
	--                 to ST_PAUSED at once.
	--                 On the first tick after a spawn (once the row check is
	--                 idle), the spawn is blocked if the new piece cannot
	--                 fall (CAN_MOVE_DOWN = '0') or sits on filled cells
	--                 (PIECE_OVERLAPS = '1'): game over. The new piece
	--                 neither falls nor moves before that check (at most one
	--                 tick, 10 ms). PIECE_OVERLAPS is read only here: a fall,
	--                 move or rotation never ends the game.
	--   ST_GAME_OVER: no gravity, no moves; the board stays on screen. A new
	--                 press of any button (rising edge, so a button still held
	--                 from the game does not count) issues CLEAR.
	--   ST_RESTART:   NEW_PIECE on the cleared board, back to ST_PLAYING.
	--   ST_DROP:      MOVE_DOWN if possible, then ST_DROP_WAIT for one cycle
	--                 (the Datapath updates the CAN_* flags) and back here;
	--                 if not, lock at once and go to ST_PLAYING. At most 40
	--                 cycles (0.8 us), so the fall looks instantaneous.
	--   ST_PAUSED:    no gravity, no moves, no spawn check; only a new press
	--                 of start resumes, or GAMEPAD_ON = '0' (the KEY buttons
	--                 have no start). Other presses are forgotten.
	Controller_RTL : process (CLOCK, RESET_N)
		variable rotate_press : std_logic;   -- BUTTON_ROTATE went from 0 to 1
		variable want_left    : std_logic;
		variable want_right   : std_logic;
		variable drop_press   : std_logic;
		variable start_press  : std_logic;
		variable hold_press   : std_logic;

		procedure Spawn(piece : piece_type) is
		begin
			NEW_PIECE       <= '1';
			NEW_PIECE_TYPE  <= piece;
			current_piece   <= piece;
			spawn_check     <= '1';
			rotate_pending  <= '0';   -- the presses were for the previous piece
			left_pending    <= '0';
			right_pending   <= '0';
			drop_pending    <= '0';
			hold_pending    <= '0';
		end procedure;

		procedure Spawn_next is
		begin
			Spawn(next_piece);
			next_piece      <= random_piece;
		end procedure;

		-- The falling piece joins the board and the next one spawns.
		procedure Lock_piece is
		begin
			MERGE           <= '1';
			row_check_req   <= '1';
			hold_used       <= '0';
			Spawn_next;
		end procedure;
	begin
		if (RESET_N = '0') then
			CLEAR           <= '0';
			MERGE           <= '0';
			NEW_PIECE       <= '0';
			MOVE_DOWN       <= '0';
			MOVE_LEFT       <= '0';
			MOVE_RIGHT      <= '0';
			ROTATE          <= '0';
			row_check_req   <= '0';
			NEW_PIECE_TYPE  <= PIECE_T;
			next_piece      <= PIECE_T;   -- first preview; the LFSR takes over at the first lock
			game_state      <= ST_PLAYING;
			spawn_check     <= '0';
			any_button_prev <= '1';
			rotate_prev     <= '1';    -- a key held through reset is not a press
			rotate_pending  <= '0';
			left_pending    <= '0';
			right_pending   <= '0';
			drop_prev       <= '1';
			drop_pending    <= '0';
			start_prev      <= '1';
			hold_prev       <= '1';
			hold_pending    <= '0';
			current_piece   <= PIECE_SQUARE;   -- the Datapath's piece at reset
			held_piece      <= PIECE_SQUARE;
			held_valid      <= '0';
			hold_used       <= '0';
		elsif rising_edge(CLOCK) then
			CLEAR           <= '0';
			MERGE           <= '0';
			NEW_PIECE       <= '0';
			MOVE_DOWN       <= '0';
			MOVE_LEFT       <= '0';
			MOVE_RIGHT      <= '0';
			ROTATE          <= '0';
			row_check_req   <= '0';
			any_button_prev <= any_button;
			rotate_prev     <= BUTTON_ROTATE;
			rotate_press    := BUTTON_ROTATE and not rotate_prev;
			drop_prev       <= BUTTON_DROP;
			drop_press      := BUTTON_DROP and not drop_prev;
			start_prev      <= BUTTON_START;
			start_press     := BUTTON_START and not start_prev;
			hold_prev       <= BUTTON_HOLD;
			hold_press      := BUTTON_HOLD and not hold_prev;

			if (GAMEPAD_ON = '1') then
				want_left   := left_pending;
				want_right  := right_pending;
			else
				want_left   := BUTTON_LEFT;
				want_right  := BUTTON_RIGHT;
			end if;

			case game_state is

				when ST_PLAYING =>
					-- Remember presses until the next action_time (the
					-- branches below may override this).
					if (rotate_press = '1') then
						rotate_pending <= '1';
					end if;
					if (REPEAT_LEFT = '1') then
						left_pending   <= '1';
					end if;
					if (REPEAT_RIGHT = '1') then
						right_pending  <= '1';
					end if;
					if (drop_press = '1') then
						drop_pending   <= '1';
					end if;
					if (hold_press = '1') then
						hold_pending   <= '1';
					end if;

					-- Blocked-spawn check, on the tick itself (the fall and move
					-- pulses come 1 and 3 cycles after the tick). Until it is done
					-- the new piece does not move: the move pulse that follows a
					-- lock comes 1 cycle after the spawn, and a move or rotation
					-- applied before the check could hide a blocked spawn or make
					-- a free spawn look blocked (found by tb_Tetris_Random_Play).
					if (start_press = '1') then
						-- A fall due in this very cycle is skipped; the piece
						-- falls again one period after the pause.
						game_state <= ST_PAUSED;

					elsif (spawn_check = '1') then
						if (TIME_10MS = '1' and row_check_state = IDLE) then
							spawn_check <= '0';
							if (CAN_MOVE_DOWN = '0' or PIECE_OVERLAPS = '1') then
								game_state <= ST_GAME_OVER;
							end if;
						end if;

					elsif (move_piece_down = '1') then
						if (CAN_MOVE_DOWN = '1') then
							MOVE_DOWN       <= '1';
						else
							Lock_piece;
						end if;
					elsif (action_time = '1') then
						-- The pending press is used now, rotated or refused; a
						-- press in this very cycle waits for the next action_time.
						rotate_pending <= rotate_press;
						hold_pending   <= hold_press;
						if (hold_pending = '1' and hold_used = '0') then
							held_piece     <= current_piece;
							held_valid     <= '1';
							hold_used      <= '1';
							if (held_valid = '1') then
								Spawn(held_piece);
							else
								Spawn_next;
							end if;
						elsif (rotate_pending = '1' and CAN_ROTATE = '1') then
							ROTATE     <= '1';
						else
							-- A REPEAT_* pulse is used now, moved or refused
							left_pending   <= REPEAT_LEFT;
							right_pending  <= REPEAT_RIGHT;
							if (want_left = '1' and CAN_MOVE_LEFT = '1') then
								MOVE_LEFT  <= '1';
							elsif (want_right = '1' and CAN_MOVE_RIGHT = '1') then
								MOVE_RIGHT <= '1';
							elsif (drop_pending = '1') then
								drop_pending <= '0';
								game_state   <= ST_DROP;
							end if;
						end if;
					end if;

				when ST_GAME_OVER =>
					rotate_pending <= '0';   -- a restart press does not move the new piece
					left_pending   <= '0';
					right_pending  <= '0';
					drop_pending   <= '0';
					hold_pending   <= '0';
					if (any_button = '1' and any_button_prev = '0') then
						CLEAR      <= '1';
						game_state <= ST_RESTART;
					end if;

				when ST_RESTART =>
					Spawn_next;
					held_valid     <= '0';
					hold_used      <= '0';
					game_state     <= ST_PLAYING;

				when ST_DROP =>
					if (CAN_MOVE_DOWN = '1') then
						MOVE_DOWN  <= '1';
						game_state <= ST_DROP_WAIT;
					else
						Lock_piece;
						game_state <= ST_PLAYING;
					end if;

				when ST_DROP_WAIT =>
					game_state     <= ST_DROP;

				when ST_PAUSED =>
					rotate_pending <= '0';
					left_pending   <= '0';
					right_pending  <= '0';
					drop_pending   <= '0';
					hold_pending   <= '0';
					if (start_press = '1' or GAMEPAD_ON = '0') then
						game_state <= ST_PLAYING;
					end if;

			end case;
		end if;
	end process;
	
	
	-- Row check, started after every lock: scan from row 19 up to row 0.
	-- On a complete row: pulse REMOVE_ROW (the rows above move down one)
	-- and check the SAME row again, since the row that moved into it may be
	-- complete too. Move up only when the current row is not complete.
	-- Step 14: it also counts the rows it removes and pulses check_done with
	-- that count (check_rows) when it returns to IDLE.
	Row_check : process(CLOCK, RESET_N)
	begin
	
		if (RESET_N = '0') then
			REMOVE_ROW            <= '0';
			row_check_state       <= IDLE;
			row_check_counter     <= BOARD_ROWS - 1;
			rows_this_check       <= 0;
			check_done            <= '0';
			check_rows            <= 0;
			
		elsif rising_edge(CLOCK) then
			REMOVE_ROW        <= '0';
			check_done        <= '0';
			
			case (row_check_state) is
			
				when IDLE =>
					if (row_check_req = '1') then
						row_check_state   <= CHECKING_ROW;
						row_check_counter <= BOARD_ROWS - 1;
						rows_this_check   <= 0;
					end if;
					
				when CHECKING_ROW =>
					if (ROW_IS_COMPLETE = '1') then
						REMOVE_ROW        <= '1';
						row_check_state   <= WAIT_ROW_REMOVAL;
						if (rows_this_check /= 4) then   -- one lock completes 4 rows at most
							rows_this_check <= rows_this_check + 1;
						end if;
					elsif (row_check_counter /= 0) then
						row_check_counter <= row_check_counter - 1;
					else
						row_check_state   <= IDLE;
						check_done        <= '1';
						check_rows        <= rows_this_check;
					end if;
				
				when WAIT_ROW_REMOVAL =>
					row_check_state   <= CHECKING_ROW;
				
			end case;
		end if;
	end process;
	
	-- Score (Step 14): when a row check ends, add 100, 300, 500 or 800 points
	-- for 1, 2, 3 or 4 rows (LOCK_HUNDREDS added to the hundreds digit, BCD
	-- carry upwards). Stops at 999900. Back to 0 on restart (ST_RESTART, the
	-- cycle after CLEAR) and on reset.
	Score_counter : process(CLOCK, RESET_N)
		variable digits : score_type;
		variable carry  : integer range 0 to 9;
		variable sum    : integer range 0 to 18;
	begin
		if (RESET_N = '0') then
			score_r <= SCORE_ZERO;
		elsif rising_edge(CLOCK) then
			if (game_state = ST_RESTART) then
				score_r <= SCORE_ZERO;
			elsif (check_done = '1' and check_rows /= 0) then
				digits := score_r;
				carry  := LOCK_HUNDREDS(check_rows);
				for i in 2 to SCORE_DIGITS-1 loop
					sum := digits(i) + carry;
					if (sum > 9) then
						digits(i) := sum - 10;
						carry     := 1;
					else
						digits(i) := sum;
						carry     := 0;
					end if;
				end loop;
				if (carry = 0) then
					score_r <= digits;
				else
					score_r <= (0 => 0, 1 => 0, others => 9);   -- saturate at 999900
				end if;
			end if;
		end if;
	end process;


	-- Random piece: free-running LFSR, sampled when NEW_PIECE is issued
	-- into next_piece (shown by the View); the piece that spawns is the
	-- previous next_piece (Spawn_next in Controller_RTL).
	random_generator : entity work.Random_Shape
		port map (
			CLOCK   => CLOCK,
			RESET_N => RESET_N,
			SHAPE   => random_shape,
			STATE   => open
		);

	with random_shape select random_piece <=
		PIECE_T      when 0,
		PIECE_SQUARE when 1,
		PIECE_STICK  when 2,
		PIECE_L      when 3,
		PIECE_LR     when 4,
		PIECE_DOG_L  when 5,
		PIECE_DOG_R  when 6;
		
end architecture;
