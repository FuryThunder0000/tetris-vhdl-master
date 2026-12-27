library ieee;
use ieee.numeric_std.all;
use ieee.std_logic_1164.all;
use work.tetris_package.all;
use work.vga_package.all;

-- Top level for the Terasic DE2-70 (Cyclone II EP2C70F896C6).
--
-- One clock domain: CLOCK_50. Video runs on CLOCK_50 with a 25 MHz
-- pixel_tick clock enable (toggle flip-flop). VGA_CLK for the ADV7123 DAC
-- is a registered divide-by-2 output: it rises halfway through each pixel,
-- one 50 MHz period after the RGB/BLANK registers change.
--
-- ADV7123 (datasheet Rev. D): RGB, BLANK and SYNC are latched on the rising
-- edge of CLOCK (setup 0.2 ns, hold 1.5 ns at 3.3 V; we give 20 ns each);
-- BLANK = 0 forces the blanking level; SYNC tied to 0 = no sync on green;
-- pipeline delay 1 clock. RGB and BLANK therefore reach the connector
-- 1.5 pixels (60 ns) after they leave the FPGA, while HSYNC and VSYNC go
-- straight to the connector: they are delayed by the same 60 ns here.
--
-- Inputs, through Input_Unit (Step 13). SW15 selects them:
--   SW15 down = the KEY buttons, SW15 up = the gamepad (74HC165 on the
--   GPIO_0 header: GAMEPAD_DATA, GAMEPAD_CLK, GAMEPAD_LOAD_N).
--   KEY buttons: KEY3 = left, KEY2 = down (faster fall), KEY1 = right, KEY0 = rotate,
--   all active low, through a 2-flop synchroniser. The Controller acts on
--   them only on its move_time pulse (every 100 ms): left, right and down
--   act while held; rotate acts once per press (edge detected in the
--   Controller).
--   Gamepad: left and right move once per press, then repeat every 50 ms
--   after 200 ms; down and rotate as above; a press acts within 10 ms.
--   Drop: the piece falls to the bottom and locks at once. Hold: swap the
--   falling piece with the held one, once per piece. Start: pause / resume.
--   Drop, hold and start exist only on the gamepad.
--   SW17 = global reset (up = reset).
--   SW16 = video test pattern (up = colour bars instead of the game; the
--          game keeps running underneath). For checking the monitor and
--          the DAC on the board.

entity Tetris_DE2_70 is
	port
	(
		CLOCK_50            : in  std_logic;
		KEY                 : in  std_logic_vector(3 downto 0);
		SW                  : in  std_logic_vector(17 downto 0);

		GAMEPAD_DATA        : in  std_logic;   -- 74HC165 Q7
		GAMEPAD_CLK         : out std_logic;   -- 74HC165 CP
		GAMEPAD_LOAD_N      : out std_logic;   -- 74HC165 SH/LD

		VGA_R               : out std_logic_vector(9 downto 0);
		VGA_G               : out std_logic_vector(9 downto 0);
		VGA_B               : out std_logic_vector(9 downto 0);
		VGA_HS              : out std_logic;
		VGA_VS              : out std_logic;
		VGA_CLK             : out std_logic;
		VGA_BLANK_N         : out std_logic;
		VGA_SYNC_N          : out std_logic
	);
end entity;


architecture RTL of Tetris_DE2_70 is
	constant TIME_10MS_CYCLES : positive := 500000;  -- 10 ms at 50 MHz

	signal clock              : std_logic;
	signal RESET_N            : std_logic;
	signal reset_sync_reg     : std_logic;

	-- Video
	signal pixel_tick         : std_logic;
	signal vga_clk_r          : std_logic;
	signal timing_hs          : std_logic;
	signal timing_vs          : std_logic;
	signal timing_active      : std_logic;
	signal pixel_x            : integer range 0 to 799;
	signal pixel_y            : integer range 0 to 524;
	signal view_color         : color_type;
	signal pattern_color_r    : color_type;
	signal pixel_color        : color_type;
	signal sw_sync            : std_logic_vector(1 downto 0);   -- SW16 & SW15, synchronised
	signal test_pattern_on    : std_logic;
	signal gamepad_on         : std_logic;
	signal hs_d               : std_logic;
	signal vs_d               : std_logic;
	signal active_d           : std_logic;
	signal rgb_r              : color_type;
	signal hs_r               : std_logic;
	signal vs_r               : std_logic;
	signal hs_dly             : std_logic;
	signal vs_dly             : std_logic;
	signal hs_pin             : std_logic;
	signal vs_pin             : std_logic;
	signal active_r           : std_logic;

	-- Game
	signal time_10ms          : std_logic;
	signal button_left        : std_logic;
	signal button_right       : std_logic;
	signal button_down        : std_logic;
	signal button_rotate      : std_logic;
	signal button_drop        : std_logic;
	signal button_hold        : std_logic;
	signal button_start       : std_logic;
	signal repeat_left        : std_logic;
	signal repeat_right       : std_logic;
	signal rotate             : std_logic;
	signal can_move_left      : std_logic;
	signal can_move_right     : std_logic;
	signal can_move_down      : std_logic;
	signal can_rotate         : std_logic;
	signal piece_overlaps     : std_logic;
	signal row_index          : integer range 0 to (BOARD_ROWS-1);
	signal row_is_complete    : std_logic;
	signal clear              : std_logic;
	signal move_left          : std_logic;
	signal move_right         : std_logic;
	signal move_down          : std_logic;
	signal merge              : std_logic;
	signal remove_row         : std_logic;
	signal new_piece          : std_logic;
	signal new_piece_type     : piece_type;
	signal query_cell         : block_pos_type;
	signal query_cell_content : board_cell_type;
	signal game_over          : std_logic;
	signal paused             : std_logic;
	signal next_piece_type    : piece_type;
	signal score              : score_type;
	signal hold_piece         : piece_type;
	signal hold_valid         : std_logic;


	-- 4-bit to 10-bit channel expansion by bit replication (0 -> 0, F -> 3FF)
	function Expand_channel(c : std_logic_vector(3 downto 0)) return std_logic_vector is
	begin
		return c & c & c(3 downto 2);
	end function;


	-- Step 1 test pattern: white frame on the edge of the visible area,
	-- ten 64-pixel colour bars on the top half, 32-pixel checkerboard below.
	function Test_pattern_color(x : natural; y : natural) return color_type is
		variable xu : unsigned(9 downto 0);
		variable yu : unsigned(9 downto 0);
	begin
		xu := to_unsigned(x, 10);
		yu := to_unsigned(y, 10);

		if (x = 0 or x = 639 or y = 0 or y = 479) then
			return COLOR_WHITE;
		elsif (y < 240) then
			case to_integer(xu(9 downto 6)) is
				when 0      => return COLOR_WHITE;
				when 1      => return COLOR_YELLOW;
				when 2      => return COLOR_CYAN;
				when 3      => return COLOR_GREEN;
				when 4      => return COLOR_MAGENTA;
				when 5      => return COLOR_RED;
				when 6      => return COLOR_BLUE;
				when 7      => return COLOR_ORANGE;
				when 8      => return X"888";
				when others => return COLOR_BLACK;
			end case;
		elsif ((xu(5) xor yu(5)) = '1') then
			return COLOR_WHITE;
		else
			return COLOR_BLACK;
		end if;
	end function;

begin

	clock <= CLOCK_50;

	-- KEY buttons or gamepad -> BUTTON_* and REPEAT_* for the Controller.
	inputs : entity work.Input_Unit
		port map (
			CLOCK          => clock,
			RESET_N        => RESET_N,
			TIME_10MS      => time_10ms,
			GAMEPAD_ON     => gamepad_on,
			KEY            => KEY,
			GAMEPAD_DATA   => GAMEPAD_DATA,
			GAMEPAD_CLK    => GAMEPAD_CLK,
			GAMEPAD_LOAD_N => GAMEPAD_LOAD_N,
			BUTTON_LEFT    => button_left,
			BUTTON_RIGHT   => button_right,
			BUTTON_DOWN    => button_down,
			BUTTON_ROTATE  => button_rotate,
			BUTTON_DROP    => button_drop,
			BUTTON_HOLD    => button_hold,
			BUTTON_START   => button_start,
			REPEAT_LEFT    => repeat_left,
			REPEAT_RIGHT   => repeat_right
		);

	-- SW16: test pattern select, SW15: gamepad select (slide switches, so no
	-- debounce is needed; SW16 takes effect on the next pixel, possibly
	-- mid-frame).
	switch_synchroniser : entity work.Synchroniser
		generic map (WIDTH => 2)
		port map (CLOCK => clock, D => SW(16 downto 15), Q => sw_sync);

	test_pattern_on <= sw_sync(1);
	gamepad_on      <= sw_sync(0);


	reset_sync : process(clock)
	begin
		if rising_edge(clock) then
			reset_sync_reg <= not SW(17);
			RESET_N        <= reset_sync_reg;
		end if;
	end process;


	timegen : process(clock, RESET_N)
		variable counter : integer range 0 to (TIME_10MS_CYCLES-1);
	begin
		if (RESET_N = '0') then
			counter   := 0;
			time_10ms <= '0';
		elsif rising_edge(clock) then
			if (counter = TIME_10MS_CYCLES-1) then
				counter   := 0;
				time_10ms <= '1';
			else
				counter   := counter + 1;
				time_10ms <= '0';
			end if;
		end if;
	end process;


	-- 25 MHz pixel enable and the matching DAC clock. Both toggle every
	-- 50 MHz cycle; vga_clk_r is a separate register so it can sit in the
	-- output pin's I/O register.
	pixel_clock : process(clock, RESET_N)
	begin
		if (RESET_N = '0') then
			pixel_tick <= '0';
			vga_clk_r  <= '0';
		elsif rising_edge(clock) then
			pixel_tick <= not pixel_tick;
			vga_clk_r  <= not vga_clk_r;
		end if;
	end process;


	vga_timing : entity work.VGA_Timing
		port map (
			CLOCK      => clock,
			RESET_N    => RESET_N,
			PIXEL_TICK => pixel_tick,
			H_SYNC     => timing_hs,
			V_SYNC     => timing_vs,
			ACTIVE     => timing_active,
			PIXEL_X    => pixel_x,
			PIXEL_Y    => pixel_y
		);


	-- Video pipeline, all stages on the pixel tick:
	--   timing (x, y, syncs) -> View / test pattern (COLOR, 1 pixel late)
	--   -> output registers (1 more pixel).
	-- HSYNC, VSYNC and ACTIVE go through the same two stages, so colour,
	-- syncs and blanking leave the FPGA aligned.
	video_align : process(clock, RESET_N)
	begin
		if (RESET_N = '0') then
			pattern_color_r <= COLOR_BLACK;
			hs_d            <= '1';
			vs_d            <= '1';
			active_d        <= '0';
		elsif rising_edge(clock) then
			if (pixel_tick = '1') then
				pattern_color_r <= Test_pattern_color(pixel_x, pixel_y);
				hs_d            <= timing_hs;
				vs_d            <= timing_vs;
				active_d        <= timing_active;
			end if;
		end if;
	end process;

	pixel_color <= pattern_color_r when (test_pattern_on = '1') else view_color;


	-- Output stage. RGB is forced to black outside the visible area.
	video_out : process(clock, RESET_N)
	begin
		if (RESET_N = '0') then
			rgb_r    <= COLOR_BLACK;
			hs_r     <= '1';
			vs_r     <= '1';
			active_r <= '0';
		elsif rising_edge(clock) then
			if (pixel_tick = '1') then
				hs_r     <= hs_d;
				vs_r     <= vs_d;
				active_r <= active_d;
				if (active_d = '1') then
					rgb_r <= pixel_color;
				else
					rgb_r <= COLOR_BLACK;
				end if;
			end if;
		end if;
	end process;

	VGA_R       <= Expand_channel(rgb_r(11 downto 8));
	VGA_G       <= Expand_channel(rgb_r(7 downto 4));
	VGA_B       <= Expand_channel(rgb_r(3 downto 0));
	-- Match the DAC: half a pixel to the latching edge plus one clock of
	-- pipeline = 60 ns = one pixel stage (40 ns) + one 50 MHz register (20 ns).
	dac_sync_delay : process(clock, RESET_N)
	begin
		if (RESET_N = '0') then
			hs_dly <= '1';
			vs_dly <= '1';
			hs_pin <= '1';
			vs_pin <= '1';
		elsif rising_edge(clock) then
			if (pixel_tick = '1') then
				hs_dly <= hs_r;
				vs_dly <= vs_r;
			end if;
			hs_pin <= hs_dly;
			vs_pin <= vs_dly;
		end if;
	end process;

	VGA_HS      <= hs_pin;
	VGA_VS      <= vs_pin;
	VGA_BLANK_N <= active_r;   -- ADV7123 BLANK is active low
	VGA_SYNC_N  <= '0';        -- ADV7123: tie SYNC to 0 when no sync on green is needed
	VGA_CLK     <= vga_clk_r;


	controller : entity work.Tetris_Controller
		port map (
			CLOCK           => clock,
			RESET_N         => RESET_N,
			TIME_10MS       => time_10ms,
			BUTTON_LEFT     => button_left,
			BUTTON_RIGHT    => button_right,
			BUTTON_DOWN     => button_down,
			BUTTON_ROTATE   => button_rotate,
			GAMEPAD_ON      => gamepad_on,
			REPEAT_LEFT     => repeat_left,
			REPEAT_RIGHT    => repeat_right,
			BUTTON_DROP     => button_drop,
			BUTTON_HOLD     => button_hold,
			BUTTON_START    => button_start,
			CAN_MOVE_LEFT   => can_move_left,
			CAN_MOVE_RIGHT  => can_move_right,
			CAN_MOVE_DOWN   => can_move_down,
			CAN_ROTATE      => can_rotate,
			PIECE_OVERLAPS  => piece_overlaps,
			ROW_INDEX       => row_index,
			ROW_IS_COMPLETE => row_is_complete,
			CLEAR           => clear,
			ROTATE          => rotate,
			MOVE_DOWN       => move_down,
			MOVE_LEFT       => move_left,
			MOVE_RIGHT      => move_right,
			MERGE           => merge,
			NEW_PIECE       => new_piece,
			REMOVE_ROW      => remove_row,
			NEW_PIECE_TYPE  => new_piece_type,
			GAME_OVER       => game_over,
			PAUSED          => paused,
			NEXT_PIECE_TYPE => next_piece_type,
			SCORE           => score,
			HOLD_PIECE      => hold_piece,
			HOLD_VALID      => hold_valid
		);


	datapath : entity work.Tetris_Datapath
		port map (
			CLOCK           => clock,
			RESET_N         => RESET_N,
			CLEAR           => clear,
			MOVE_DOWN       => move_down,
			MOVE_LEFT       => move_left,
			MOVE_RIGHT      => move_right,
			ROTATE          => rotate,
			MERGE           => merge,
			NEW_PIECE       => new_piece,
			REMOVE_ROW      => remove_row,
			NEW_PIECE_TYPE  => new_piece_type,
			CAN_MOVE_LEFT   => can_move_left,
			CAN_MOVE_RIGHT  => can_move_right,
			CAN_MOVE_DOWN   => can_move_down,
			CAN_ROTATE      => can_rotate,
			PIECE_OVERLAPS  => piece_overlaps,
			ROW_INDEX       => row_index,
			ROW_IS_COMPLETE => row_is_complete,
			QUERY_CELL      => query_cell,
			CELL_CONTENT    => query_cell_content
		);


	view : entity work.Tetris_View
		port map (
			CLOCK           => clock,
			RESET_N         => RESET_N,
			PIXEL_TICK      => pixel_tick,
			PIXEL_X         => pixel_x,
			PIXEL_Y         => pixel_y,
			ACTIVE          => timing_active,
			QUERY_CELL      => query_cell,
			CELL_CONTENT    => query_cell_content,
			GAME_OVER       => game_over,
			PAUSED          => paused,
			NEXT_PIECE      => next_piece_type,
			SCORE           => score,
			HOLD_PIECE      => hold_piece,
			HOLD_VALID      => hold_valid,
			COLOR           => view_color
		);

end architecture;
