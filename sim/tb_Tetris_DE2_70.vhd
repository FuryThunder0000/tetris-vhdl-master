library ieee;
use ieee.std_logic_1164.all;
use std.env.all;

-- Top-level testbench: Tetris_DE2_70 (test pattern on SW16) driving a model of
-- the ADV7123 video DAC, as described in its datasheet (Rev. D):
--   * R, G, B, BLANK and SYNC are latched on the rising edge of CLOCK;
--   * the analog outputs follow after a pipeline delay of one clock;
--   * BLANK = 0 drives the outputs to the blanking level.
-- HSYNC and VSYNC go straight to the VGA connector (no DAC).
--
-- Checks:
--   1. VGA_CLK is 25 MHz with 20 ns high / 20 ns low.
--   2. Setup and hold of every DAC input around every VGA_CLK rising edge
--      are at least 10 ns (datasheet minimum: 0.2 ns setup, 1.5 ns hold).
--   3. VGA_SYNC_N is always 0; RGB is 0 whenever VGA_BLANK_N is 0.
--   4. At the connector (DAC output vs HSYNC/VSYNC pins) the 640x480@60
--      timing is exact: front porch 16 px, sync 96 px, back porch 48 px,
--      640 visible px; vertical front porch 10 lines, sync 2, back porch 33,
--      480 visible lines.
--   5. With SW16 up, the test pattern comes out of the DAC: white frame on
--      the first and last visible pixels, yellow second colour bar.
--   6. After two frames SW16 goes down (during vertical blanking): the next
--      frame is the game screen (red outline at x = 8 from y = 8 to 408,
--      red preview outline at x = 240 from y = 32 to 112, black at x = 0
--      and x = 400).
--   7. Gamepad, end to end (Step 13): SW15 is up and a 74HC165 model hangs
--      on the GAMEPAD_* pins; its Start button (D1) is pressed during the
--      second frame, so the game screen shows PAUSE: the left stroke of the
--      P is white at x = 240, y = 328 to 341.

entity tb_Tetris_DE2_70 is
end entity;

architecture Sim of tb_Tetris_DE2_70 is
	constant CLK_PERIOD : time := 20 ns;
	constant PIXEL      : time := 40 ns;
	constant LINE_TIME  : time := 800 * PIXEL;
	constant TOL        : time := 1 ns;
	constant MARGIN     : time := 10 ns;

	signal clock_50    : std_logic := '0';
	signal key         : std_logic_vector(3 downto 0) := "1111";
	signal sw          : std_logic_vector(17 downto 0) := (17 => '1', 16 => '1', 15 => '1', others => '0');
	signal pad_pins    : std_logic_vector(7 downto 0) := (others => '0');   -- 74HC165 D7..D0
	signal pad_data    : std_logic;
	signal pad_clk     : std_logic;
	signal pad_load_n  : std_logic;
	signal pause_seen  : natural := 0;    -- white PAUSE pixels seen at the DAC output
	signal vga_r       : std_logic_vector(9 downto 0);
	signal vga_g       : std_logic_vector(9 downto 0);
	signal vga_b       : std_logic_vector(9 downto 0);
	signal vga_hs      : std_logic;
	signal vga_vs      : std_logic;
	signal vga_clk     : std_logic;
	signal vga_blank_n : std_logic;
	signal vga_sync_n  : std_logic;
	signal running     : boolean := true;
	signal checking    : boolean := false;
	signal pattern_seen : natural := 0;    -- pattern pixels checked at the DAC output
	signal game_seen    : natural := 0;    -- game-screen pixels checked at the DAC output

	-- DAC model
	signal dac_in      : std_logic_vector(30 downto 0);   -- R & G & B & BLANK_N, as latched
	signal dac_out     : std_logic_vector(30 downto 0);   -- one clock later
	signal dac_active  : std_logic := '0';                -- analog output not blanked

	type counter_type is protected
		procedure Add;
		impure function Value return natural;
	end protected;

	type counter_type is protected body
		variable n : natural := 0;
		procedure Add is begin n := n + 1; end procedure;
		impure function Value return natural is begin return n; end function;
	end protected body;

	shared variable errors : counter_type;

	procedure Fail(msg : string) is
	begin
		errors.Add;
		if errors.Value <= 20 then
			report msg severity error;
		end if;
	end procedure;
begin

	clock_50 <= not clock_50 after CLK_PERIOD/2 when running;

	dut : entity work.Tetris_DE2_70
		port map (
			CLOCK_50 => clock_50, KEY => key, SW => sw,
			GAMEPAD_DATA => pad_data, GAMEPAD_CLK => pad_clk, GAMEPAD_LOAD_N => pad_load_n,
			VGA_R => vga_r, VGA_G => vga_g, VGA_B => vga_b,
			VGA_HS => vga_hs, VGA_VS => vga_vs, VGA_CLK => vga_clk,
			VGA_BLANK_N => vga_blank_n, VGA_SYNC_N => vga_sync_n
		);

	gamepad : entity work.hc165_model
		port map (D => pad_pins, SH_LD => pad_load_n, CP => pad_clk, Q7 => pad_data);

	-- ADV7123: latch on the rising edge, output one clock later.
	dac : process(vga_clk)
	begin
		if rising_edge(vga_clk) then
			dac_out <= dac_in;
			dac_in  <= vga_r & vga_g & vga_b & vga_blank_n;
		end if;
	end process;
	dac_active <= dac_out(0);

	-- 1. Clock waveform, 2. setup at each rising edge.
	clock_check : process(vga_clk)
		variable last_rise, last_fall : time := 0 ns;
		variable min_setup            : time := 1 ms;
	begin
		if checking then
			if rising_edge(vga_clk) then
				if last_rise > 0 ns and now - last_rise /= PIXEL then
					Fail("VGA_CLK period " & time'image(now - last_rise));
				end if;
				if last_fall > 0 ns and now - last_fall /= PIXEL / 2 then
					Fail("VGA_CLK low for " & time'image(now - last_fall));
				end if;
				if vga_r'last_event < MARGIN or vga_g'last_event < MARGIN or vga_b'last_event < MARGIN then
					Fail("RGB setup to VGA_CLK below " & time'image(MARGIN));
				end if;
				if vga_blank_n'last_event < MARGIN or vga_sync_n'last_event < MARGIN then
					Fail("BLANK/SYNC setup to VGA_CLK below " & time'image(MARGIN));
				end if;
				last_rise := now;
			elsif falling_edge(vga_clk) then
				if last_rise > 0 ns and now - last_rise /= PIXEL / 2 then
					Fail("VGA_CLK high for " & time'image(now - last_rise));
				end if;
				last_fall := now;
			end if;
		end if;
	end process;

	-- 2. Hold after each rising edge, 3. SYNC and blanking levels.
	hold_check : process(vga_r, vga_g, vga_b, vga_blank_n, vga_sync_n)
	begin
		if checking then
			if vga_clk'last_event < MARGIN and vga_clk = '1' then
				Fail("DAC input changed " & time'image(vga_clk'last_event) & " after a VGA_CLK rising edge");
			end if;
			if vga_sync_n /= '0' then
				Fail("VGA_SYNC_N is not 0");
			end if;
		end if;
	end process;

	blank_check : process(vga_clk)
	begin
		if checking and rising_edge(vga_clk) then
			if vga_blank_n = '0' and (vga_r /= "0000000000" or vga_g /= "0000000000" or vga_b /= "0000000000") then
				Fail("RGB not zero while VGA_BLANK_N = 0");
			end if;
		end if;
	end process;

	-- 4. Timing at the connector, 5. pattern through the DAC.
	connector : process
		variable t_act_fall, t_act_rise, t_hs_fall, t_hs_rise, t_vs_fall, t_vs_rise : time := 0 ns;
		variable lines_checked : natural := 0;
		variable frames        : natural := 0;
		variable act_lines     : natural := 0;
		variable first_line     : boolean := false;
		variable v_back_checked : natural := 0;
	begin
		wait for 10 * CLK_PERIOD;
		sw(17) <= '0';                       -- release reset
		wait for 2 * LINE_TIME;
		checking <= true;

		while frames < 3 loop
			wait on dac_active, vga_hs, vga_vs;

			if dac_active'event and dac_active = '0' then
				if t_act_rise > 0 ns and now - t_act_rise /= 640 * PIXEL then
					Fail("visible line lasts " & time'image(now - t_act_rise));
				end if;
				t_act_fall := now;
			end if;

			if dac_active'event and dac_active = '1' then
				if t_hs_rise > 0 ns and now - t_hs_rise < LINE_TIME then
					if abs(now - t_hs_rise - 48 * PIXEL) > TOL then
						Fail("back porch " & time'image(now - t_hs_rise) & " at the connector, expected 1920 ns");
					end if;
				end if;
				if first_line then                -- first visible line after VSYNC
					if abs(now - t_vs_rise - 33 * LINE_TIME) > TOL then
						Fail("vertical back porch " & time'image(now - t_vs_rise) & ", expected 33 lines");
					end if;
					v_back_checked := v_back_checked + 1;
					first_line := false;
				end if;
				t_act_rise := now;
				act_lines  := act_lines + 1;
			end if;

			if vga_hs'event and vga_hs = '0' then
				if t_act_fall > 0 ns and now - t_act_fall < LINE_TIME then
					if abs(now - t_act_fall - 16 * PIXEL) > TOL then
						Fail("front porch " & time'image(now - t_act_fall) & " at the connector, expected 640 ns");
					end if;
					lines_checked := lines_checked + 1;
				end if;
				t_hs_fall := now;
			end if;

			if vga_hs'event and vga_hs = '1' then
				if t_hs_fall > 0 ns and now - t_hs_fall /= 96 * PIXEL then
					Fail("HSYNC low for " & time'image(now - t_hs_fall));
				end if;
				t_hs_rise := now;
			end if;

			if vga_vs'event and vga_vs = '0' then
				-- from the end of line 479 (pixel 639) to the start of line 490
				if t_act_fall > 0 ns and abs(now - t_act_fall - (160 + 10 * 800) * PIXEL) > TOL then
					Fail("vertical front porch " & time'image(now - t_act_fall) & ", expected 10 lines + 160 px");
				end if;
				if t_vs_rise > 0 ns then
					if act_lines /= 480 then
						Fail(integer'image(act_lines) & " visible lines in a frame");
					end if;
					frames := frames + 1;
					if frames = 1 then
						pad_pins(1) <= '1';   -- Start / Pause pressed (and kept)
					end if;
					if frames = 2 then
						sw(16) <= '0';   -- game screen from the next frame on
					end if;
				end if;
				act_lines := 0;
				t_vs_fall := now;
			end if;

			if vga_vs'event and vga_vs = '1' then
				if t_vs_fall > 0 ns and now - t_vs_fall /= 2 * LINE_TIME then
					Fail("VSYNC low for " & time'image(now - t_vs_fall));
				end if;
				t_vs_rise := now;
				first_line := true;
			end if;
		end loop;

		running <= false;
		if errors.Value = 0 and lines_checked >= 960 and v_back_checked >= 2 and pattern_seen > 2000 and game_seen > 1000 and pause_seen = 14 then
			report "tb_Tetris_DE2_70: PASS (" & integer'image(frames) & " frames, "
				& integer'image(lines_checked) & " lines measured at the connector, "
				& integer'image(pattern_seen) & " pattern pixels and " & integer'image(game_seen)
				& " game-screen pixels checked at the DAC output, PAUSE shown by the gamepad's Start)" severity note;
		else
			report "tb_Tetris_DE2_70: FAIL with " & integer'image(errors.Value) & " errors, "
				& integer'image(lines_checked) & " lines measured, "
				& integer'image(pattern_seen) & " pattern pixels, "
				& integer'image(pause_seen) & " PAUSE pixels (expected 14)" severity failure;
		end if;
		finish;
	end process;

	-- 5. Pattern through the DAC: sample the analog output after each VGA_CLK edge.
	pattern_check : process
		constant WHITE  : std_logic_vector(29 downto 0) := (others => '1');
		constant YELLOW : std_logic_vector(29 downto 0) := (29 downto 10 => '1', others => '0');
		constant RED    : std_logic_vector(29 downto 0) := (29 downto 20 => '1', others => '0');
		constant BLACK  : std_logic_vector(29 downto 0) := (others => '0');
		variable g_seen : natural := 0;
		variable x, y   : integer := -1;
		variable seen   : natural := 0;
	begin
		wait until checking;
		loop
			wait until rising_edge(vga_clk);
			wait for 1 ns;
			if dac_active = '1' and sw(16) = '0' then
				-- game screen (SW16 went down during the previous vertical blanking)
				if x < 0 then x := 0; else x := x + 1; end if;
				if x = 8 and y >= 8 and y <= 408 then
					if dac_out(30 downto 1) /= RED then
						Fail("game screen: outline pixel (8," & integer'image(y) & ") is not red at the DAC output");
					end if;
					g_seen := g_seen + 1;
				elsif x = 240 and y >= 32 and y <= 112 then
					if dac_out(30 downto 1) /= RED then
						Fail("game screen: preview outline pixel (240," & integer'image(y) & ") is not red at the DAC output");
					end if;
					g_seen := g_seen + 1;
				elsif x = 240 and y >= 328 and y <= 341 then
					if dac_out(30 downto 1) = WHITE then
						pause_seen <= pause_seen + 1;
					end if;
				elsif x = 0 or x = 400 then
					if dac_out(30 downto 1) /= BLACK then
						Fail("game screen: pixel (" & integer'image(x) & "," & integer'image(y) & ") is not black");
					end if;
					g_seen := g_seen + 1;
				end if;
				game_seen <= g_seen;
			elsif dac_active = '1' then
				if x < 0 then x := 0; else x := x + 1; end if;
				if x = 0 or x = 639 then
					if dac_out(30 downto 1) /= WHITE then
						Fail("pixel " & integer'image(x) & " of a line is not white at the DAC output");
					end if;
					seen := seen + 1;
					pattern_seen <= seen;
				elsif x = 100 and y > 10 and y < 230 then
					if dac_out(30 downto 1) /= YELLOW then
						Fail("pixel 100 (second colour bar) is not yellow at the DAC output");
					end if;
					seen := seen + 1;
					pattern_seen <= seen;
				end if;
			else
				if x >= 0 then
					if x /= 639 then
						Fail("visible line of " & integer'image(x + 1) & " pixels at the DAC output");
					end if;
					y := y + 1;
				end if;
				x := -1;
			end if;
			if vga_vs = '0' then
				y := 0;
			end if;
		end loop;
	end process;

end architecture;
