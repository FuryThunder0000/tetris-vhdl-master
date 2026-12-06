library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

-- Pseudo-random piece index 0..6 for NEW_PIECE_TYPE.
--
-- 16-bit Fibonacci LFSR, polynomial x^16 + x^14 + x^13 + x^11 + 1 (maximal
-- length: 65,535 states, every non-zero value once). It runs freely on
-- the 50 MHz clock and is loaded with a non-zero SEED at reset; the
-- all-zero state cannot be reached from a non-zero state.
--
-- Mapping to 0..6 without a divider: three bits spaced five apart
-- (10, 5, 0) form a value 0..7. A 7 is rejected: SHAPE keeps its previous
-- value and the next cycle tries again. The LFSR shifts one bit per cycle,
-- so two consecutive windows share no bit and a rejected cycle is followed
-- by a fresh, independent draw. Over a full period each window value
-- occurs 8,192 times except 0, which occurs 8,191 times (the all-zero
-- state is excluded), so the remaining bias is 1 in 8,192 against SHAPE_T.

entity Random_Shape is
	generic
	(
		SEED  : std_logic_vector(15 downto 0) := X"ACE1"   -- must not be zero
	);
	port
	(
		CLOCK : in  std_logic;
		RESET_N : in std_logic;
		SHAPE : out integer range 0 to 6;                   -- index into the 7 pieces
		STATE : out std_logic_vector(15 downto 0)           -- LFSR state (for testbenches)
	);
end entity;


architecture RTL of Random_Shape is
	signal lfsr    : std_logic_vector(15 downto 0);
	signal shape_r : integer range 0 to 6;
begin

	assert SEED /= X"0000" report "Random_Shape: SEED must not be zero" severity failure;

	process(CLOCK, RESET_N)
		variable window : unsigned(2 downto 0);
	begin
		if (RESET_N = '0') then
			lfsr    <= SEED;
			shape_r <= 0;
		elsif rising_edge(CLOCK) then
			-- Shift left, feedback from taps 16, 14, 13, 11 (bits 15, 13, 12, 10)
			lfsr <= lfsr(14 downto 0) & (lfsr(15) xor lfsr(13) xor lfsr(12) xor lfsr(10));

			window := lfsr(10) & lfsr(5) & lfsr(0);
			if (window /= "111") then
				shape_r <= to_integer(window);
			end if;
		end if;
	end process;

	SHAPE <= shape_r;
	STATE <= lfsr;

end architecture;
