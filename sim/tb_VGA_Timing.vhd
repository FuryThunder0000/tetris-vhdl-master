library ieee;
use ieee.std_logic_1164.all;
use std.env.all;

-- Self-checking testbench for VGA_Timing (640x480 @ 60 Hz).
-- 50 MHz clock with a 25 MHz pixel_tick toggle, exactly as in the top level.
-- Runs two full frames and checks:
--   * HSYNC period 800 pixels = 32 us, low for 96 pixels, falls at x = 656
--   * VSYNC period 525 lines = 16.8 ms, low for 2 lines, falls at y = 490, x = 0
--   * 640 active pixels per visible line, 480 visible lines per frame
--   * PIXEL_X runs 0..639 and PIXEL_Y 0..479 while ACTIVE = '1'

entity tb_VGA_Timing is
end entity;

architecture Sim of tb_VGA_Timing is
	constant CLK_PERIOD : time := 20 ns;

	signal clock      : std_logic := '0';
	signal reset_n    : std_logic := '0';
	signal pixel_tick : std_logic := '0';
	signal hs, vs     : std_logic;
	signal active     : std_logic;
	signal x          : integer range 0 to 799;
	signal y          : integer range 0 to 524;
	signal running    : boolean := true;
begin

	clock <= not clock after CLK_PERIOD/2 when running;

	tick : process(clock)
	begin
		if rising_edge(clock) then
			if reset_n = '0' then
				pixel_tick <= '0';
			else
				pixel_tick <= not pixel_tick;
			end if;
		end if;
	end process;

	dut : entity work.VGA_Timing
		port map (
			CLOCK => clock, RESET_N => reset_n, PIXEL_TICK => pixel_tick,
			H_SYNC => hs, V_SYNC => vs, ACTIVE => active, PIXEL_X => x, PIXEL_Y => y
		);

	check : process
		variable errors        : natural := 0;
		variable prev_hs       : std_logic := '1';
		variable prev_vs       : std_logic := '1';
		variable hs_fall_time  : time := 0 ns;
		variable vs_fall_time  : time := 0 ns;
		variable hs_falls      : natural := 0;
		variable vs_falls      : natural := 0;
		variable hs_low_len    : natural := 0;
		variable vs_low_len    : natural := 0;
		variable line_active   : natural := 0;
		variable frame_lines   : natural := 0;
		variable prev_x        : integer := -1;
		variable max_x, max_y  : integer := 0;
		variable frames_done   : natural := 0;

		procedure Fail(msg : string) is
		begin
			report msg severity error;
			errors := errors + 1;
		end procedure;
	begin
		wait for 5 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';

		-- Synchronise to the last pixel of a frame, so the checks below start
		-- exactly at pixel (0, 0) of a fresh frame.
		loop
			wait until rising_edge(clock);
			next when pixel_tick /= '1';
			wait for 1 ns;
			exit when x = 799 and y = 524;
		end loop;
		prev_hs := hs;
		prev_vs := vs;

		while frames_done < 2 loop
			-- An update edge is a rising edge where pixel_tick was '1'.
			wait until rising_edge(clock);
			next when pixel_tick /= '1';
			wait for 1 ns;

			-- Active area
			if active = '1' then
				if x > 639 or y > 479 then
					Fail("ACTIVE with x=" & integer'image(x) & " y=" & integer'image(y));
				end if;
				if line_active = 0 and x /= 0 then
					Fail("first active pixel of a line at x=" & integer'image(x));
				end if;
				if line_active > 0 and x /= prev_x + 1 then
					Fail("x jumped from " & integer'image(prev_x) & " to " & integer'image(x));
				end if;
				line_active := line_active + 1;
				prev_x := x;
				if x > max_x then max_x := x; end if;
				if y > max_y then max_y := y; end if;
			elsif x < 640 and y < 480 then
				Fail("inactive inside the visible area at x=" & integer'image(x) & " y=" & integer'image(y));
			end if;

			-- End of line: x wraps to 0 on the next pixel; count at x = 799
			if x = 799 then
				if line_active /= 0 then
					if line_active /= 640 then
						Fail("line " & integer'image(y) & " has " & integer'image(line_active) & " active pixels");
					end if;
					frame_lines := frame_lines + 1;
				end if;
				line_active := 0;
				if y = 524 then
					if frame_lines /= 480 then
						Fail("frame has " & integer'image(frame_lines) & " visible lines");
					end if;
					frame_lines := 0;
					frames_done := frames_done + 1;
				end if;
			end if;

			-- HSYNC
			if hs = '0' then
				hs_low_len := hs_low_len + 1;
			end if;
			if prev_hs = '1' and hs = '0' then
				if x /= 656 then
					Fail("HSYNC falls at x=" & integer'image(x));
				end if;
				if hs_falls > 0 and now - hs_fall_time /= 32 us then
					Fail("HSYNC period " & time'image(now - hs_fall_time));
				end if;
				hs_fall_time := now;
				hs_falls := hs_falls + 1;
			elsif prev_hs = '0' and hs = '1' then
				if hs_low_len /= 96 then
					Fail("HSYNC low for " & integer'image(hs_low_len) & " pixels");
				end if;
				hs_low_len := 0;
			end if;
			prev_hs := hs;

			-- VSYNC
			if vs = '0' then
				vs_low_len := vs_low_len + 1;
			end if;
			if prev_vs = '1' and vs = '0' then
				if y /= 490 or x /= 0 then
					Fail("VSYNC falls at x=" & integer'image(x) & " y=" & integer'image(y));
				end if;
				if vs_falls > 0 and now - vs_fall_time /= 16800 us then
					Fail("VSYNC period " & time'image(now - vs_fall_time));
				end if;
				vs_fall_time := now;
				vs_falls := vs_falls + 1;
			elsif prev_vs = '0' and vs = '1' then
				if vs_low_len /= 2 * 800 then
					Fail("VSYNC low for " & integer'image(vs_low_len) & " pixels");
				end if;
				vs_low_len := 0;
			end if;
			prev_vs := vs;
		end loop;

		if max_x /= 639 or max_y /= 479 then
			Fail("active range x 0.." & integer'image(max_x) & ", y 0.." & integer'image(max_y));
		end if;
		if hs_falls < 1049 or vs_falls /= 2 then
			Fail("saw " & integer'image(hs_falls) & " HSYNC and " & integer'image(vs_falls) & " VSYNC pulses");
		end if;

		running <= false;
		if errors = 0 then
			report "tb_VGA_Timing: PASS (2 frames, "
				& integer'image(hs_falls) & " lines, " & integer'image(vs_falls) & " vsyncs)" severity note;
		else
			report "tb_VGA_Timing: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
