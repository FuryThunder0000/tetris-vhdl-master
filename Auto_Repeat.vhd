library ieee;
use ieee.std_logic_1164.all;

-- Auto-repeat for one gamepad direction (Step 13).
--
-- One PULSE as soon as HELD rises, a second one after DELAY_TICKS ticks of
-- 10 ms if it is still held, then one every PERIOD_TICKS ticks. Releasing
-- stops at once and the next press starts again with the long delay, so a
-- tap moves exactly one column. (The first tick after the press may come at
-- any moment within 10 ms, so the delay is 190 to 200 ms.)

entity Auto_Repeat is
	generic
	(
		DELAY_TICKS  : positive := 20;    -- 200 ms before the first repeat
		PERIOD_TICKS : positive := 5      -- then one every 50 ms
	);
	port
	(
		CLOCK     : in  std_logic;
		RESET_N   : in  std_logic;
		TIME_10MS : in  std_logic;
		HELD      : in  std_logic;
		PULSE     : out std_logic         -- one clock cycle
	);
end entity;


architecture RTL of Auto_Repeat is
	type     repeat_state_type is (RELEASED, WAIT_DELAY, REPEATING);
	signal   state : repeat_state_type;

	function Larger(a : integer; b : integer) return integer is
	begin
		if (a > b) then return a; else return b; end if;
	end function;

	signal   ticks_left : integer range 0 to Larger(DELAY_TICKS, PERIOD_TICKS) - 1;
begin

	process(CLOCK, RESET_N)
	begin
		if (RESET_N = '0') then
			state      <= RELEASED;
			ticks_left <= 0;
			PULSE      <= '0';
		elsif rising_edge(CLOCK) then
			PULSE <= '0';

			case state is
				when RELEASED =>
					if (HELD = '1') then
						PULSE      <= '1';
						ticks_left <= DELAY_TICKS - 1;
						state      <= WAIT_DELAY;
					end if;

				when WAIT_DELAY | REPEATING =>
					if (HELD = '0') then
						state <= RELEASED;
					elsif (TIME_10MS = '1') then
						if (ticks_left = 0) then
							PULSE      <= '1';
							ticks_left <= PERIOD_TICKS - 1;
							state      <= REPEATING;
						else
							ticks_left <= ticks_left - 1;
						end if;
					end if;
			end case;
		end if;
	end process;

end architecture;
