library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use ieee.math_real.all;
use std.env.all;

-- Self-checking testbench for Input_Unit (Shift_Reader, Auto_Repeat, KEY
-- fallback) with the 74HC165 model hc165_model (which also checks the pulse
-- widths the FPGA drives).
--
-- Two instances:
--   dut    scans every 20 us instead of 1 ms, TIME_10MS every 60 us, so the
--          whole test is short; the bit timing (1 us steps) is the real one;
--   dut_rt default generics, only to measure the real scan: LOAD every
--          1 ms, low for 1 us, 8 clock pulses per scan.
--
-- Checks on dut:
--   1. each button alone gives its own output and no other (spare: none);
--   2. 300 random button patterns are decoded;
--   3. buttons that change during a scan never give a mixed pattern;
--   4. REPEAT_LEFT / REPEAT_RIGHT: one pulse for a tap; held: 20 ticks, then
--      every 5 ticks; right ignored while left is held;
--   5. KEY mode: the 4 keys (active low, 2-clock latency), the gamepad
--      ignored, no REPEAT pulses; gamepad mode: the keys ignored.

entity tb_Input_Unit is
end entity;

architecture Sim of tb_Input_Unit is
	constant CLK_PERIOD : time    := 20 ns;
	constant SCAN_TIME  : time    := 20 us;
	constant TICK       : natural := 3000;    -- clocks per TIME_10MS

	signal clock      : std_logic := '0';
	signal reset_n    : std_logic := '0';
	signal time_10ms  : std_logic := '0';
	signal gamepad_on : std_logic := '1';
	signal key        : std_logic_vector(3 downto 0) := "1111";
	signal d          : std_logic_vector(7 downto 0) := (others => '0');   -- 74HC165 inputs
	signal data, sclk, load_n             : std_logic;
	signal rt_data, rt_sclk, rt_load_n    : std_logic;
	signal b_left, b_right, b_down, b_rotate, b_drop, b_hold, b_start : std_logic;
	signal rep_left, rep_right            : std_logic;
	signal outs       : std_logic_vector(6 downto 0);
	signal tick_count : natural := 0;
	signal n_left, n_right : natural := 0;      -- REPEAT pulses so far
	signal rt_done    : boolean := false;
	signal rt_errors  : natural := 0;
	signal watch_mix  : boolean := false;
	signal mix_errors : natural := 0;
	signal running    : boolean := true;

	-- 74HC165 inputs for a "buttons" vector (bit 0 = left on D7 ... bit 7 = spare on D0)
	function To_pins(buttons : std_logic_vector(7 downto 0)) return std_logic_vector is
		variable pins : std_logic_vector(7 downto 0);
	begin
		for i in 0 to 7 loop
			pins(7 - i) := buttons(i);
		end loop;
		return pins;
	end function;
begin

	clock <= not clock after CLK_PERIOD/2 when running;

	ticks : process(clock)
		variable n : natural := 0;
	begin
		if rising_edge(clock) then
			time_10ms <= '0';
			if n = TICK - 1 then
				n := 0;
				time_10ms  <= '1';
				tick_count <= tick_count + 1;
			else
				n := n + 1;
			end if;
			if rep_left  = '1' then n_left  <= n_left + 1;  end if;
			if rep_right = '1' then n_right <= n_right + 1; end if;
		end if;
	end process;

	dut : entity work.Input_Unit
		generic map (SCAN_STEPS => 20)
		port map (
			CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms, GAMEPAD_ON => gamepad_on,
			KEY => key, GAMEPAD_DATA => data, GAMEPAD_CLK => sclk, GAMEPAD_LOAD_N => load_n,
			BUTTON_LEFT => b_left, BUTTON_RIGHT => b_right, BUTTON_DOWN => b_down,
			BUTTON_ROTATE => b_rotate, BUTTON_DROP => b_drop, BUTTON_HOLD => b_hold,
			BUTTON_START => b_start, REPEAT_LEFT => rep_left, REPEAT_RIGHT => rep_right
		);

	chip : entity work.hc165_model
		port map (D => d, SH_LD => load_n, CP => sclk, Q7 => data);

	outs <= b_start & b_hold & b_rotate & b_drop & b_down & b_right & b_left;

	dut_rt : entity work.Input_Unit
		port map (
			CLOCK => clock, RESET_N => reset_n, TIME_10MS => time_10ms, GAMEPAD_ON => '1',
			KEY => "1111", GAMEPAD_DATA => rt_data, GAMEPAD_CLK => rt_sclk, GAMEPAD_LOAD_N => rt_load_n
		);

	chip_rt : entity work.hc165_model
		port map (D => x"00", SH_LD => rt_load_n, CP => rt_sclk, Q7 => rt_data);

	-- Real scan timing: three LOAD pulses.
	real_time : process
		variable t0     : time;
		variable clocks : natural;
	begin
		wait until falling_edge(rt_load_n);
		for scan in 1 to 2 loop
			t0 := now;
			wait until rising_edge(rt_load_n);
			if now - t0 /= 1 us then
				rt_errors <= rt_errors + 1;
				report "LOAD low for " & time'image(now - t0) & ", expected 1 us" severity error;
			end if;
			clocks := 0;
			loop
				wait until rising_edge(rt_sclk) or falling_edge(rt_load_n);
				exit when rt_load_n = '0';
				clocks := clocks + 1;
			end loop;
			if clocks /= 8 or now - t0 /= 1 ms then
				rt_errors <= rt_errors + 1;
				report "scan of " & time'image(now - t0) & " with " & integer'image(clocks)
					& " clock pulses, expected 1 ms and 8" severity error;
			end if;
		end loop;
		rt_done <= true;
		wait;
	end process;

	-- 3. While the pins alternate between "all" and "none", so must the outputs.
	mix_check : process(clock)
	begin
		if rising_edge(clock) and watch_mix then
			if outs /= "1010101" and outs /= "0101010" then
				mix_errors <= mix_errors + 1;
			end if;
		end if;
	end process;

	stimulus : process
		variable errors  : natural := 0;
		variable s1, s2  : positive := 77;
		variable r       : real;
		variable pattern : std_logic_vector(7 downto 0);
		variable t0, n0, m0 : natural;

		procedure Fail(msg : string) is
		begin
			errors := errors + 1;
			report msg severity error;
		end procedure;

		procedure Press(buttons : std_logic_vector(7 downto 0)) is
		begin
			d <= To_pins(buttons);
			wait for 2 * SCAN_TIME + 2 us;     -- at least one complete scan
		end procedure;

		-- Ticks from now to the next pulse on REPEAT_LEFT / REPEAT_RIGHT.
		procedure Ticks_to_pulse(signal p : in std_logic; name : string; low, high : natural) is
			variable start : natural := tick_count;
		begin
			wait until rising_edge(clock) and p = '1' for 40 * TICK * CLK_PERIOD;
			if p /= '1' then
				Fail(name & ": no pulse");
			elsif tick_count - start < low or tick_count - start > high then
				Fail(name & " after " & integer'image(tick_count - start) & " ticks, expected "
					& integer'image(low) & " to " & integer'image(high));
			end if;
		end procedure;
	begin
		wait for 5 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';
		Press(x"00");
		if outs /= "0000000" then Fail("a button is on after reset"); end if;

		-- 1. One button at a time
		for i in 0 to 7 loop
			pattern := (others => '0');
			pattern(i) := '1';
			Press(pattern);
			if outs /= pattern(6 downto 0) then
				Fail("button " & integer'image(i) & " alone gives " & to_string(outs));
			end if;
		end loop;

		-- 2. Random patterns, applied at any moment of a scan
		for n in 1 to 300 loop
			uniform(s1, s2, r);
			pattern := std_logic_vector(to_unsigned(integer(trunc(r * 256.0)), 8));
			wait for (n mod 37) * 531 ns;
			Press(pattern);
			if outs /= pattern(6 downto 0) then
				Fail("pattern " & to_string(pattern) & " read as " & to_string(outs));
			end if;
		end loop;

		-- 3. Pins changing during the scans
		Press("01010101");
		watch_mix <= true;
		for n in 1 to 200 loop
			uniform(s1, s2, r);
			wait for 1 us + r * 30 us;
			d <= not d;
		end loop;
		watch_mix <= false;
		if mix_errors /= 0 then
			Fail("mixed pattern on " & integer'image(mix_errors) & " cycles");
		end if;

		-- 4. Auto-repeat
		Press(x"00");
		wait for 2 * TICK * CLK_PERIOD;
		n0 := n_left; m0 := n_right;
		Press("00000001");                       -- tap
		Press(x"00");
		wait for 30 * TICK * CLK_PERIOD;
		if n_left - n0 /= 1 or n_right /= m0 then
			Fail("a tap on left gives " & integer'image(n_left - n0) & " left pulses");
		end if;
		d <= To_pins("00000001");                -- hold left
		Ticks_to_pulse(rep_left, "first pulse (left)", 0, 1);
		Ticks_to_pulse(rep_left, "first repeat (left)", 20, 20);
		for k in 1 to 6 loop
			Ticks_to_pulse(rep_left, "repeat (left)", 5, 5);
		end loop;
		m0 := n_right;
		d <= To_pins("00000011");                -- right too: ignored
		for k in 1 to 6 loop
			Ticks_to_pulse(rep_left, "repeat (left, right pressed too)", 5, 5);
		end loop;
		if n_right /= m0 then Fail("REPEAT_RIGHT while left is held"); end if;
		wait for 2 * CLK_PERIOD;                 -- let the last pulse be counted
		n0 := n_left;
		d <= To_pins("00000010");                -- left released, right still held
		Ticks_to_pulse(rep_right, "first pulse (right)", 0, 1);
		Ticks_to_pulse(rep_right, "first repeat (right)", 20, 20);
		Ticks_to_pulse(rep_right, "repeat (right)", 5, 5);
		if n_left /= n0 then Fail("REPEAT_LEFT after left was released"); end if;
		Press(x"00");

		-- 5. Gamepad mode ignores the keys ...
		key <= "0000";
		wait for 10 * CLK_PERIOD;
		if outs /= "0000000" then Fail("KEY acts in gamepad mode"); end if;
		key <= "1111";
		-- ... and KEY mode ignores the gamepad.
		Press(x"FF");
		gamepad_on <= '0';
		wait for 10 * CLK_PERIOD;
		n0 := n_left; m0 := n_right;
		if outs /= "0000000" then Fail("gamepad acts in KEY mode: " & to_string(outs)); end if;
		for k in 0 to 3 loop
			wait until falling_edge(clock);
			key <= (others => '1');
			key(k) <= '0';
			wait until rising_edge(clock); wait for 1 ns;
			if outs /= "0000000" and k = 0 then Fail("KEY not synchronised (1 clock)"); end if;
			wait until rising_edge(clock); wait for 1 ns;
			case k is
				when 3      => pattern := "00000001";   -- left
				when 1      => pattern := "00000010";   -- right
				when 2      => pattern := "00000100";   -- down
				when others => pattern := "00010000";   -- rotate
			end case;
			if outs /= pattern(6 downto 0) then
				Fail("KEY" & integer'image(k) & " gives " & to_string(outs));
			end if;
		end loop;
		key <= "0101";                           -- left and right held
		wait for 40 * TICK * CLK_PERIOD;
		if n_left /= n0 or n_right /= m0 then Fail("REPEAT pulses in KEY mode"); end if;

		if not rt_done then wait until rt_done; end if;
		errors := errors + rt_errors;
		running <= false;
		if errors = 0 then
			report "tb_Input_Unit: PASS (8 single buttons, 300 patterns, 200 changes during scans, auto-repeat, KEY mode, 1 ms scan)" severity note;
		else
			report "tb_Input_Unit: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
