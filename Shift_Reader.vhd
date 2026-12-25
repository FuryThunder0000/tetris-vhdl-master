library ieee;
use ieee.std_logic_1164.all;

-- Reads the 8 gamepad buttons through one 74HC165 shift register (Step 13).
--
-- Wiring (Gamepad_Circuit_Design_74HC165.pdf): SH/LD = LOAD_N, CP = SHIFT_CLK,
-- Q7 = DATA; CE and DS tied to GND. A pressed button is a 1.
--
-- One scan every SCAN_STEPS steps of STEP_CYCLES clocks (1 ms, 1 us):
--   LOAD    1 step:  LOAD_N = 0, the 74HC165 copies D7..D0;
--   SAMPLE  1 step:  SHIFT_CLK = 0, DATA is read at the END of the step;
--   SHIFT   1 step:  SHIFT_CLK = 1, its rising edge brings the next bit;
--   SAMPLE and SHIFT 8 times, then IDLE until the next scan.
-- DATA has had 1 us (first bit) or 2 us (the others) to settle, far more
-- than the 74HC165, the cable and the 2-flop synchroniser need.
--
-- D7 comes out first and each new bit enters from the left, so D7 (Left)
-- ends in BUTTONS(0) and D0 (Spare) in BUTTONS(7). BUTTONS changes once per
-- scan, all 8 bits together, never in the middle of a scan.
--
-- SHIFT_CLK and LOAD_N are registered (no decoding glitch can clock the
-- external chip). SHIFT_CLK is an output only: no logic here is clocked by it.

entity Shift_Reader is
	generic
	(
		STEP_CYCLES : positive := 50;     -- 1 us at 50 MHz (SHIFT_CLK = 500 kHz)
		SCAN_STEPS  : positive := 1000    -- 1 ms per scan; at least 18
	);
	port
	(
		CLOCK     : in  std_logic;
		RESET_N   : in  std_logic;
		DATA      : in  std_logic;        -- already synchronised to CLOCK
		LOAD_N    : out std_logic;
		SHIFT_CLK : out std_logic;
		BUTTONS   : out std_logic_vector(7 downto 0)
	);
end entity;


architecture RTL of Shift_Reader is
	type   reader_state_type is (IDLE, LOAD, SAMPLE, SHIFT);
	signal state        : reader_state_type;
	signal step_counter : integer range 0 to STEP_CYCLES-1;
	signal scan_counter : integer range 0 to SCAN_STEPS-1;
	signal step         : std_logic;                      -- clock enable, one per STEP_CYCLES
	signal bit_index    : integer range 0 to 7;
	signal bits         : std_logic_vector(7 downto 0);   -- the scan in progress
begin

	StepTimer : process(CLOCK, RESET_N)
	begin
		if (RESET_N = '0') then
			step_counter <= 0;
			step         <= '0';
		elsif rising_edge(CLOCK) then
			if (step_counter = STEP_CYCLES-1) then
				step_counter <= 0;
				step         <= '1';
			else
				step_counter <= step_counter + 1;
				step         <= '0';
			end if;
		end if;
	end process;


	Reader : process(CLOCK, RESET_N)
	begin
		if (RESET_N = '0') then
			state        <= IDLE;
			scan_counter <= 0;
			bit_index    <= 0;
			bits         <= (others => '0');
			BUTTONS      <= (others => '0');
		elsif rising_edge(CLOCK) then
			if (step = '1') then
				if (scan_counter = SCAN_STEPS-1) then
					scan_counter <= 0;
				else
					scan_counter <= scan_counter + 1;
				end if;

				case state is
					when IDLE =>
						bit_index <= 0;
						if (scan_counter = 0) then
							state <= LOAD;
						end if;

					when LOAD =>
						state <= SAMPLE;

					when SAMPLE =>
						bits  <= DATA & bits(7 downto 1);
						state <= SHIFT;

					when SHIFT =>
						if (bit_index = 7) then
							BUTTONS   <= bits;
							state     <= IDLE;
						else
							bit_index <= bit_index + 1;
							state     <= SAMPLE;
						end if;
				end case;
			end if;
		end if;
	end process;


	-- Moore outputs, one clock after the state.
	Outputs : process(CLOCK, RESET_N)
	begin
		if (RESET_N = '0') then
			LOAD_N    <= '1';
			SHIFT_CLK <= '0';
		elsif rising_edge(CLOCK) then
			LOAD_N    <= '1';
			SHIFT_CLK <= '0';
			if (state = LOAD) then
				LOAD_N <= '0';
			end if;
			if (state = SHIFT) then
				SHIFT_CLK <= '1';
			end if;
		end if;
	end process;

end architecture;
