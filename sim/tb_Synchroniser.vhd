library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use ieee.math_real.all;
use std.env.all;

-- Self-checking testbench for Synchroniser: inputs change at random times,
-- never aligned with the clock; after every edge k the output must equal the
-- input sampled at edge k-1 (two flip-flops, two cycles of latency).

entity tb_Synchroniser is
end entity;

architecture Sim of tb_Synchroniser is
	constant CLK_PERIOD : time := 20 ns;
	constant WIDTH      : positive := 4;

	signal clock   : std_logic := '0';
	signal d       : std_logic_vector(WIDTH-1 downto 0) := (others => '0');
	signal q       : std_logic_vector(WIDTH-1 downto 0);
	signal running : boolean := true;
begin

	clock <= not clock after CLK_PERIOD/2 when running;

	dut : entity work.Synchroniser
		generic map (WIDTH => WIDTH)
		port map (CLOCK => clock, D => d, Q => q);

	-- Asynchronous input changes: random values at random delays.
	inputs : process
		variable s1, s2 : positive := 7;
		variable r      : real;
	begin
		while running loop
			uniform(s1, s2, r);
			wait for 3 ns + r * 47 ns;
			uniform(s1, s2, r);
			d <= std_logic_vector(to_unsigned(integer(trunc(r * 16.0)) mod 16, WIDTH));
		end loop;
		wait;
	end process;

	-- At edge k stage 1 takes D(k) and stage 2 takes D(k-1), so right after
	-- edge k the output must equal the input sampled at edge k-1.
	check : process
		variable d_prev_edge : std_logic_vector(WIDTH-1 downto 0);
		variable d_this_edge : std_logic_vector(WIDTH-1 downto 0);
		variable errors      : natural := 0;
		variable edges       : natural := 0;
	begin
		wait until rising_edge(clock);
		d_prev_edge := d;
		for i in 1 to 2000 loop
			wait until rising_edge(clock);
			d_this_edge := d;
			wait for 1 ns;
			if i > 1 and q /= d_prev_edge then
				errors := errors + 1;
				report "Q = " & to_string(q) & " after an edge, expected the input of the previous edge "
					& to_string(d_prev_edge) severity error;
			end if;
			d_prev_edge := d_this_edge;
			edges := edges + 1;
		end loop;

		running <= false;
		if errors = 0 then
			report "tb_Synchroniser: PASS (" & integer'image(edges) & " edges)" severity note;
		else
			report "tb_Synchroniser: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
