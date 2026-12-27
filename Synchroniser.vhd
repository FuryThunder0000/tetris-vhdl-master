library ieee;
use ieee.std_logic_1164.all;

-- Two flip-flops per external input, to bring asynchronous signals (push
-- buttons, switches, later the gamepad) into the CLOCK domain and keep
-- metastability out of the game logic. Latency: two clock cycles.

entity Synchroniser is
	generic
	(
		WIDTH : positive := 1
	);
	port
	(
		CLOCK : in  std_logic;
		D     : in  std_logic_vector(WIDTH-1 downto 0);  -- asynchronous inputs
		Q     : out std_logic_vector(WIDTH-1 downto 0)   -- synchronised outputs
	);
end entity;


architecture RTL of Synchroniser is
	signal stage1 : std_logic_vector(WIDTH-1 downto 0);
	signal stage2 : std_logic_vector(WIDTH-1 downto 0);

	-- Keep the two stages as plain registers next to each other.
	attribute altera_attribute : string;
	attribute altera_attribute of stage1 : signal is "-name SYNCHRONIZER_IDENTIFICATION FORCED_IF_ASYNCHRONOUS";
begin

	process(CLOCK)
	begin
		if rising_edge(CLOCK) then
			stage1 <= D;
			stage2 <= stage1;
		end if;
	end process;

	Q <= stage2;

end architecture;
