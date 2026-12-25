library ieee;
use ieee.std_logic_1164.all;

-- All player inputs (Step 13): the board's KEY buttons or the gamepad,
-- chosen by GAMEPAD_ON.
--
--   GAMEPAD_ON = '0': KEY3 = left, KEY2 = down, KEY1 = right, KEY0 = rotate
--     (active low). Drop, hold and start stay '0', and so do the REPEAT_*
--     pulses: the Controller moves on its own move_time pulse.
--   GAMEPAD_ON = '1': the 8 gamepad buttons, read by Shift_Reader. Left and
--     right also go through Auto_Repeat, which gives the REPEAT_* pulses the
--     Controller moves on. Right is ignored while left is held (left has
--     priority, as with the KEY buttons).
--
-- Bits of the gamepad vector (Gamepad_Circuit_Design_74HC165.pdf):
--   0 left, 1 right, 2 down, 3 drop, 4 rotate, 5 hold, 6 start, 7 spare.
-- The spare button is read but not used.
--
-- KEY and GAMEPAD_DATA are asynchronous: both go through a Synchroniser.
-- The gamepad buttons are debounced on the gamepad board (RC + 74HC14).

entity Input_Unit is
	generic
	(
		STEP_CYCLES  : positive := 50;     -- see Shift_Reader
		SCAN_STEPS   : positive := 1000;
		DELAY_TICKS  : positive := 20;     -- see Auto_Repeat
		PERIOD_TICKS : positive := 5
	);
	port
	(
		CLOCK          : in  std_logic;
		RESET_N        : in  std_logic;
		TIME_10MS      : in  std_logic;
		GAMEPAD_ON     : in  std_logic;    -- already synchronised to CLOCK

		-- Pins
		KEY            : in  std_logic_vector(3 downto 0);
		GAMEPAD_DATA   : in  std_logic;    -- 74HC165 Q7
		GAMEPAD_CLK    : out std_logic;    -- 74HC165 CP
		GAMEPAD_LOAD_N : out std_logic;    -- 74HC165 SH/LD

		-- To Tetris_Controller: levels, '1' while pressed
		BUTTON_LEFT    : out std_logic;
		BUTTON_RIGHT   : out std_logic;
		BUTTON_DOWN    : out std_logic;
		BUTTON_ROTATE  : out std_logic;
		BUTTON_DROP    : out std_logic;
		BUTTON_HOLD    : out std_logic;
		BUTTON_START   : out std_logic;
		-- To Tetris_Controller: one-cycle pulses, gamepad only
		REPEAT_LEFT    : out std_logic;
		REPEAT_RIGHT   : out std_logic
	);
end entity;


architecture RTL of Input_Unit is
	signal key_sync   : std_logic_vector(3 downto 0);
	signal data_sync  : std_logic_vector(0 downto 0);
	signal pad        : std_logic_vector(7 downto 0);
	signal buttons    : std_logic_vector(7 downto 0);   -- selected source, '1' = pressed
	signal held_left  : std_logic;
	signal held_right : std_logic;
begin

	key_synchroniser : entity work.Synchroniser
		generic map (WIDTH => 4)
		port map (CLOCK => CLOCK, D => KEY, Q => key_sync);

	data_synchroniser : entity work.Synchroniser
		generic map (WIDTH => 1)
		port map (CLOCK => CLOCK, D(0) => GAMEPAD_DATA, Q => data_sync);

	reader : entity work.Shift_Reader
		generic map (STEP_CYCLES => STEP_CYCLES, SCAN_STEPS => SCAN_STEPS)
		port map (
			CLOCK     => CLOCK,
			RESET_N   => RESET_N,
			DATA      => data_sync(0),
			LOAD_N    => GAMEPAD_LOAD_N,
			SHIFT_CLK => GAMEPAD_CLK,
			BUTTONS   => pad
		);

	-- One 8-bit vector whatever the source.
	SourceSelect : process(GAMEPAD_ON, pad, key_sync)
	begin
		if (GAMEPAD_ON = '1') then
			buttons <= pad;
		else
			buttons    <= (others => '0');
			buttons(0) <= not key_sync(3);
			buttons(1) <= not key_sync(1);
			buttons(2) <= not key_sync(2);
			buttons(4) <= not key_sync(0);
		end if;
	end process;

	BUTTON_LEFT   <= buttons(0);
	BUTTON_RIGHT  <= buttons(1);
	BUTTON_DOWN   <= buttons(2);
	BUTTON_DROP   <= buttons(3);
	BUTTON_ROTATE <= buttons(4);
	BUTTON_HOLD   <= buttons(5);
	BUTTON_START  <= buttons(6);

	held_left  <= GAMEPAD_ON and pad(0);
	held_right <= GAMEPAD_ON and pad(1) and not pad(0);

	repeat_left_timer : entity work.Auto_Repeat
		generic map (DELAY_TICKS => DELAY_TICKS, PERIOD_TICKS => PERIOD_TICKS)
		port map (CLOCK => CLOCK, RESET_N => RESET_N, TIME_10MS => TIME_10MS,
		          HELD => held_left, PULSE => REPEAT_LEFT);

	repeat_right_timer : entity work.Auto_Repeat
		generic map (DELAY_TICKS => DELAY_TICKS, PERIOD_TICKS => PERIOD_TICKS)
		port map (CLOCK => CLOCK, RESET_N => RESET_N, TIME_10MS => TIME_10MS,
		          HELD => held_right, PULSE => REPEAT_RIGHT);

end architecture;
