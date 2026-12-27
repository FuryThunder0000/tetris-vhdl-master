# legacy/

Files retired by the DE2-70 migration. They are kept here so the history stays readable,
but they are not in the Quartus file list and are not compiled or simulated.

| File | Retired in | Reason |
|---|---|---|
| `VGA_FrameBuffer.vhd` | Step 1 | SRAM framebuffer replaced by pixel-scan rendering |
| `VGA_RAMDAC.vhd` | Step 1 | SRAM interface of the framebuffer |
| `Tetris_View_framebuffer.vhd` | Step 1 | Old `Tetris_View` (FSM issuing framebuffer draw commands); replaced by the pixel-scan View |
| `PLL.vhd`, `PLL.qip`, `PLL.ppf` | Step 1 | Generated ALTPLL (100 MHz + 50 MHz); the design now runs on `CLOCK_50` with a 25 MHz clock enable |
| `ram.qip` | Step 1 | Empty file, never referenced |
| `Tetris_DE1.qpf`, `Tetris_DE1.qsf`, `Tetris_DE1.sdc`, `Tetris_DE1.srf` | Step 1 | DE1 project files; replaced by `Tetris_DE2_70.*` |
| `INTERFACE_DE1.md` | Step 12 | Interface reference of the original DE1 design (was `docs/INTERFACE.md`); the discrepancies in `docs/MIGRATION.md` refer to it |

`Tetris_DE1.vhd` was renamed to `Tetris_DE2_70.vhd` (git keeps its history under the new name).
