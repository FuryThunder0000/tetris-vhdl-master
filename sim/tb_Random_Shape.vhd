library ieee;
use ieee.std_logic_1164.all;
use std.env.all;

-- Self-checking testbench for Random_Shape (Step 10 / task 16).
--   * The LFSR never reaches the all-zero state and first returns to its
--     seed after exactly 65,535 cycles (maximal length: every non-zero
--     state visited once).
--   * Over two full periods, sampled on every cycle, SHAPE takes all seven
--     values 0..6, each with a share within 1 % (absolute) of 1/7.

entity tb_Random_Shape is
end entity;

architecture Sim of tb_Random_Shape is
	constant CLK_PERIOD : time := 20 ns;
	constant SEED       : std_logic_vector(15 downto 0) := X"ACE1";
	constant PERIOD     : natural := 65535;

	signal clock   : std_logic := '0';
	signal reset_n : std_logic := '0';
	signal shape   : integer range 0 to 6;
	signal state   : std_logic_vector(15 downto 0);
	signal running : boolean := true;
begin

	clock <= not clock after CLK_PERIOD/2 when running;

	dut : entity work.Random_Shape
		generic map (SEED => SEED)
		port map (CLOCK => clock, RESET_N => reset_n, SHAPE => shape, STATE => state);

	check : process
		type counts_type is array(0 to 6) of natural;
		variable counts  : counts_type := (others => 0);
		variable errors  : natural := 0;
		variable back_at : natural := 0;
		variable share   : real;

		procedure Fail(msg : string) is
		begin
			errors := errors + 1;
			report msg severity error;
		end procedure;
	begin
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';
		if state /= SEED then
			Fail("state after reset is not the seed");
		end if;

		for n in 1 to 2 * PERIOD loop
			wait until rising_edge(clock);
			wait for 1 ns;
			if state = X"0000" then
				Fail("LFSR reached the all-zero state at cycle " & integer'image(n));
			end if;
			if state = SEED and back_at = 0 then
				back_at := n;
			end if;
			counts(shape) := counts(shape) + 1;
		end loop;

		if back_at /= PERIOD then
			Fail("LFSR returned to its seed after " & integer'image(back_at) & " cycles, expected 65535");
		end if;
		for v in counts'range loop
			share := real(counts(v)) / real(2 * PERIOD);
			report "shape " & integer'image(v) & ": " & integer'image(counts(v)) & " cycles ("
				& integer'image(integer(share * 1000.0)) & " per mille)" severity note;
			if counts(v) = 0 or abs(share - 1.0 / 7.0) > 0.01 then
				Fail("shape " & integer'image(v) & " share is off");
			end if;
		end loop;

		running <= false;
		if errors = 0 then
			report "tb_Random_Shape: PASS (period 65535, never zero, 7 values ~1/7 each)" severity note;
		else
			report "tb_Random_Shape: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
