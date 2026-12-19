library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;
use std.textio.all;
use std.env.all;
use work.tetris_package.all;
use work.vga_package.all;
use work.tb_tetris_model.all;

-- Step 4 acceptance: a piece spawned by NEW_PIECE appears on screen in the
-- right place, and pieces join the board on MERGE.
--
-- Real Tetris_Datapath + VGA_Timing + Tetris_View. Each of the 7 pieces is
-- spawned, a frame is rendered and the colour at the centre of all 200
-- cells is compared with the model (board + falling-piece overlay). The
-- piece is then shifted, dropped and merged, so the last frame shows all
-- seven pieces stacked; that frame goes to sim/out/tb_Tetris_Datapath_View.ppm.

entity tb_Tetris_Datapath_View is
end entity;

architecture Sim of tb_Tetris_Datapath_View is
	constant CLK_PERIOD : time := 20 ns;
	constant PPM_FILE   : string := "sim/out/tb_Tetris_Datapath_View.ppm";

	type piece_list_type is array(0 to 6) of piece_type;
	constant PIECES : piece_list_type :=
		(PIECE_T, PIECE_SQUARE, PIECE_STICK, PIECE_L, PIECE_LR, PIECE_DOG_L, PIECE_DOG_R);
	type shift_list_type is array(0 to 6) of integer;
	constant SHIFTS : shift_list_type := (-3, 3, 6, 0, -3, 2, 4);

	signal clock           : std_logic := '0';
	signal reset_n         : std_logic := '0';
	signal pixel_tick      : std_logic := '0';
	signal hs, vs, active  : std_logic;
	signal x               : integer range 0 to 799;
	signal y               : integer range 0 to 524;
	signal color           : color_type;

	signal clear           : std_logic := '0';
	signal move_down       : std_logic := '0';
	signal move_left       : std_logic := '0';
	signal move_right      : std_logic := '0';
	signal rotate          : std_logic := '0';
	signal merge           : std_logic := '0';
	signal remove_row      : std_logic := '0';
	signal new_piece       : std_logic := '0';
	signal new_piece_type  : piece_type := PIECE_T;
	signal row_index       : integer range 0 to BOARD_ROWS-1 := 0;
	signal can_move_left   : std_logic;
	signal can_move_right  : std_logic;
	signal can_move_down   : std_logic;
	signal can_rotate      : std_logic;
	signal piece_overlaps  : std_logic;
	signal row_is_complete : std_logic;
	signal query_cell      : block_pos_type;
	signal cell_content    : board_cell_type;
	signal running         : boolean := true;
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

	timing : entity work.VGA_Timing
		port map (CLOCK => clock, RESET_N => reset_n, PIXEL_TICK => pixel_tick,
		          H_SYNC => hs, V_SYNC => vs, ACTIVE => active, PIXEL_X => x, PIXEL_Y => y);

	view : entity work.Tetris_View
		port map (CLOCK => clock, RESET_N => reset_n, PIXEL_TICK => pixel_tick,
		          PIXEL_X => x, PIXEL_Y => y, ACTIVE => active,
		          QUERY_CELL => query_cell, CELL_CONTENT => cell_content,
		          GAME_OVER => '0', NEXT_PIECE => PIECE_T, SCORE => SCORE_ZERO, COLOR => color);

	datapath : entity work.Tetris_Datapath
		port map (CLOCK => clock, RESET_N => reset_n,
		          CLEAR => clear, MOVE_DOWN => move_down, MOVE_LEFT => move_left,
		          MOVE_RIGHT => move_right, ROTATE => rotate, MERGE => merge,
		          REMOVE_ROW => remove_row, NEW_PIECE => new_piece,
		          NEW_PIECE_TYPE => new_piece_type, ROW_INDEX => row_index,
		          CAN_MOVE_LEFT => can_move_left, CAN_MOVE_RIGHT => can_move_right,
		          CAN_MOVE_DOWN => can_move_down, CAN_ROTATE => can_rotate, PIECE_OVERLAPS => piece_overlaps,
		          ROW_IS_COMPLETE => row_is_complete,
		          QUERY_CELL => query_cell, CELL_CONTENT => cell_content);

	stimulus : process
		variable m_board : model_board_type := Empty_board;
		variable m_piece : piece_type;
		variable errors  : natural := 0;
		variable checks  : natural := 0;
		file     ppm     : text;
		variable l       : line;

		procedure Fail(msg : string) is
		begin
			errors := errors + 1;
			if errors <= 20 then
				report msg severity error;
			end if;
		end procedure;

		-- Render one full frame; check the colour at the centre of every cell.
		procedure Render_and_check(tag : string; dump : boolean := false) is
			variable px, py   : natural;
			variable pa       : std_logic;
			variable c, r     : natural;
			variable exp_cell : board_cell_type;
			variable exp      : color_type;
		begin
			if dump then
				file_open(ppm, PPM_FILE, write_mode);
				write(l, string'("P3")); writeline(ppm, l);
				write(l, string'("640 480")); writeline(ppm, l);
				write(l, string'("15")); writeline(ppm, l);
			end if;
			loop
				wait until rising_edge(clock);
				next when pixel_tick /= '1';
				wait for 1 ns;
				exit when x = 799 and y = 524;
			end loop;
			px := x; py := y; pa := active;
			for t in 1 to 800 * 525 loop
				loop
					wait until rising_edge(clock);
					exit when pixel_tick = '1';
				end loop;
				wait for 1 ns;
				-- COLOR belongs to the pixel presented on the previous tick
				if pa = '1' then
					if dump then
						write(l, integer'image(to_integer(unsigned(color(11 downto 8)))) & " "
							& integer'image(to_integer(unsigned(color(7 downto 4)))) & " "
							& integer'image(to_integer(unsigned(color(3 downto 0)))));
						writeline(ppm, l);
					end if;
					if px > 8 and px < 208 and py > 8 and py < 408
						and (px - 8) mod 20 = 10 and (py - 8) mod 20 = 10 then
						c := (px - 8) / 20;
						r := (py - 8) / 20;
						exp_cell := Cell_at(m_board, m_piece, c, r);
						if exp_cell.filled = '1' then
							exp := Lookup_color(exp_cell.shape);
						else
							exp := COLOR_BLACK;
						end if;
						checks := checks + 1;
						if color /= exp then
							Fail(tag & ": cell (" & integer'image(c) & "," & integer'image(r)
								& ") shows the wrong colour on screen");
						end if;
					end if;
				end if;
				px := x; py := y; pa := active;
			end loop;
			if dump then
				file_close(ppm);
			end if;
		end procedure;

		procedure Pulse(signal s : out std_logic) is
		begin
			s <= '1';
			wait until rising_edge(clock);
			s <= '0';
			wait for 1 ns;
		end procedure;

		procedure Spawn(p : piece_type) is
		begin
			new_piece_type <= p;
			Pulse(new_piece);
			m_piece := Spawn_position(p);
		end procedure;

		procedure Shift(dx : integer) is
		begin
			for n in 1 to abs(dx) loop
				if dx < 0 then
					exit when not Can_move(m_board, m_piece, -1, 0);
					Pulse(move_left);
					m_piece := To_piece(m_piece.shape, Moved(m_piece, -1, 0));
				else
					exit when not Can_move(m_board, m_piece, 1, 0);
					Pulse(move_right);
					m_piece := To_piece(m_piece.shape, Moved(m_piece, 1, 0));
				end if;
			end loop;
		end procedure;

		procedure Drop is
		begin
			while Can_move(m_board, m_piece, 0, 1) loop
				Pulse(move_down);
				m_piece := To_piece(m_piece.shape, Moved(m_piece, 0, 1));
			end loop;
		end procedure;

	begin
		m_piece := Spawn_position(PIECE_SQUARE);   -- piece loaded at reset
		wait for 3 * CLK_PERIOD;
		wait until falling_edge(clock);
		reset_n <= '1';
		Render_and_check("after reset");

		for i in PIECES'range loop
			Spawn(PIECES(i));
			Render_and_check("spawned " & shape_type'image(PIECES(i).shape));
			Shift(SHIFTS(i));
			Drop;
			Pulse(merge);
			m_board := Merged(m_board, m_piece);
		end loop;
		Spawn(PIECE_T);
		Render_and_check("seven pieces merged", dump => true);

		running <= false;
		if errors = 0 then
			report "tb_Tetris_Datapath_View: PASS (" & integer'image(checks)
				& " cell checks on screen, image in " & PPM_FILE & ")" severity note;
		else
			report "tb_Tetris_Datapath_View: FAIL with " & integer'image(errors) & " errors" severity failure;
		end if;
		finish;
	end process;

end architecture;
