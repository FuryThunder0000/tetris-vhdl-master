library ieee;
use ieee.std_logic_1164.all;

-- Behavioural 74HC165 as wired in the gamepad: CE = DS = GND.
--   SH/LD low: D7..D0 are copied into the register all the time (asynchronous);
--   SH/LD high: each rising edge of CP shifts, DS (0) enters at D0;
--   Q7 shows the last bit, T_PD after the event.
-- It also checks what the FPGA drives: pulse widths of at least T_MIN, and
-- no CP edge while SH/LD is low. The limits are looser than the datasheet
-- (tens of ns at 2 V to 4.5 V) and stand for the chip, R3 and the cable.

entity hc165_model is
	generic
	(
		T_PD  : time := 100 ns;
		T_MIN : time := 200 ns
	);
	port
	(
		D     : in  std_logic_vector(7 downto 0);   -- D(7) = pin D7
		SH_LD : in  std_logic;
		CP    : in  std_logic;
		Q7    : out std_logic
	);
end entity;

architecture Model of hc165_model is
	signal reg : std_logic_vector(7 downto 0) := (others => '0');
begin
	process(D, SH_LD, CP)
		variable cp_edge, ld_edge : time := 0 ns;
	begin
		if SH_LD = '0' then
			reg <= D;
		elsif rising_edge(CP) then
			reg <= reg(6 downto 0) & '0';
		end if;

		if CP'event and now > 0 ns then
			assert cp_edge = 0 ns or now - cp_edge >= T_MIN
				report "74HC165: CP pulse of " & time'image(now - cp_edge) severity error;
			assert SH_LD = '1'
				report "74HC165: CP edge while SH/LD is low" severity error;
			assert ld_edge = 0 ns or now - ld_edge >= T_MIN
				report "74HC165: CP edge " & time'image(now - ld_edge) & " after SH/LD" severity error;
			cp_edge := now;
		end if;
		if SH_LD'event and now > 0 ns then
			assert SH_LD = '0' or ld_edge = 0 ns or now - ld_edge >= T_MIN
				report "74HC165: SH/LD low for " & time'image(now - ld_edge) severity error;
			ld_edge := now;
		end if;
	end process;

	Q7 <= transport reg(7) after T_PD;
end architecture;
