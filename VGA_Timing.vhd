library ieee;
use ieee.std_logic_1164.all;

-- VGA sync generator, 640x480 @ 60 Hz by default.
--
-- Runs on the system clock and advances one pixel on each clock where
-- PIXEL_TICK = '1' (25 MHz enable derived from 50 MHz). All outputs are
-- registered and change together, on the clock edge where PIXEL_TICK = '1'.
--
-- Counters run visible area first, then front porch, sync, back porch,
-- so PIXEL_X / PIXEL_Y are the pixel coordinates while ACTIVE = '1'.
-- Outside the visible area they keep counting (X up to H_TOTAL-1,
-- Y up to V_TOTAL-1); consumers must look at ACTIVE.

entity VGA_Timing is
	generic
	(
		H_VISIBLE     : positive  := 640;
		H_FRONT_PORCH : positive  := 16;
		H_SYNC_LEN    : positive  := 96;
		H_BACK_PORCH  : positive  := 48;
		V_VISIBLE     : positive  := 480;
		V_FRONT_PORCH : positive  := 10;
		V_SYNC_LEN    : positive  := 2;
		V_BACK_PORCH  : positive  := 33;
		H_SYNC_ACTIVE : std_logic := '0';  -- 640x480@60: negative sync
		V_SYNC_ACTIVE : std_logic := '0'
	);
	port
	(
		CLOCK         : in  std_logic;
		RESET_N       : in  std_logic;
		PIXEL_TICK    : in  std_logic;
		H_SYNC        : out std_logic;
		V_SYNC        : out std_logic;
		ACTIVE        : out std_logic;  -- '1' inside the visible area
		PIXEL_X       : out integer range 0 to H_VISIBLE + H_FRONT_PORCH + H_SYNC_LEN + H_BACK_PORCH - 1;
		PIXEL_Y       : out integer range 0 to V_VISIBLE + V_FRONT_PORCH + V_SYNC_LEN + V_BACK_PORCH - 1
	);
end entity;


architecture RTL of VGA_Timing is
	constant H_TOTAL      : positive := H_VISIBLE + H_FRONT_PORCH + H_SYNC_LEN + H_BACK_PORCH;
	constant V_TOTAL      : positive := V_VISIBLE + V_FRONT_PORCH + V_SYNC_LEN + V_BACK_PORCH;
	constant H_SYNC_START : natural  := H_VISIBLE + H_FRONT_PORCH;
	constant H_SYNC_END   : natural  := H_SYNC_START + H_SYNC_LEN;
	constant V_SYNC_START : natural  := V_VISIBLE + V_FRONT_PORCH;
	constant V_SYNC_END   : natural  := V_SYNC_START + V_SYNC_LEN;

	signal   h_count      : integer range 0 to H_TOTAL - 1;
	signal   v_count      : integer range 0 to V_TOTAL - 1;
begin

	PIXEL_X <= h_count;
	PIXEL_Y <= v_count;

	Counters : process(CLOCK, RESET_N)
		variable h_next : integer range 0 to H_TOTAL - 1;
		variable v_next : integer range 0 to V_TOTAL - 1;
	begin
		if (RESET_N = '0') then
			h_count <= 0;
			v_count <= 0;
			H_SYNC  <= not H_SYNC_ACTIVE;
			V_SYNC  <= not V_SYNC_ACTIVE;
			ACTIVE  <= '1';
		elsif rising_edge(CLOCK) then
			if (PIXEL_TICK = '1') then
				h_next := h_count;
				v_next := v_count;

				if (h_count = H_TOTAL - 1) then
					h_next := 0;
					if (v_count = V_TOTAL - 1) then
						v_next := 0;
					else
						v_next := v_count + 1;
					end if;
				else
					h_next := h_count + 1;
				end if;

				h_count <= h_next;
				v_count <= v_next;

				-- Decode from the next counter values so that every output
				-- describes the same pixel as PIXEL_X / PIXEL_Y.
				if (h_next >= H_SYNC_START and h_next < H_SYNC_END) then
					H_SYNC <= H_SYNC_ACTIVE;
				else
					H_SYNC <= not H_SYNC_ACTIVE;
				end if;

				if (v_next >= V_SYNC_START and v_next < V_SYNC_END) then
					V_SYNC <= V_SYNC_ACTIVE;
				else
					V_SYNC <= not V_SYNC_ACTIVE;
				end if;

				if (h_next < H_VISIBLE and v_next < V_VISIBLE) then
					ACTIVE <= '1';
				else
					ACTIVE <= '0';
				end if;
			end if;
		end if;
	end process;

end architecture;
