"""Figures du document de simulation (PNG 300 dpi).

Usage: python simu_fig.py <dossier_sortie>
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
plt.rcParams["font.family"] = "DejaVu Sans"

INK = "#222222"
MUTED = "#5F6368"
OUTC = "#8B1A1A"
C = {
    "mvc": ("#ECEBFB", "#3B2F9E"),
    "video": ("#E3F3EC", "#17603F"),
    "infra": ("#F0EEE8", "#6B6457"),
    "tb": ("#FFF4E0", "#9A5B00"),
    "ext": ("#FFFFFF", "#555555"),
    "ok": ("#E6F4EA", "#1E7B34"),
}


def fig(w, h):
    f, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return f, ax


def box(ax, x, y, w, h, title, sub=None, fam="mvc", fs=9.5, dashed=False):
    fill, edge = C[fam]
    b = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.14",
                       linewidth=1.4, edgecolor=edge, facecolor=fill, zorder=3,
                       linestyle="--" if dashed else "-")
    ax.add_patch(b)
    if sub:
        ax.text(x, y + 0.13, title, ha="center", va="center", fontsize=fs, fontweight="bold",
                color=edge, zorder=5)
        ax.text(x, y - 0.17, sub, ha="center", va="center", fontsize=7.2, color=MUTED, zorder=5)
    else:
        ax.text(x, y, title, ha="center", va="center", fontsize=fs, fontweight="bold", color=edge,
                zorder=5)
    b.center = (x, y)
    return b


def arrow(ax, a, b, label=None, lx=None, ly=None, rad=0.0, color=INK, fs=7.4, ha="center"):
    p = FancyArrowPatch(a.center if hasattr(a, "center") else a,
                        b.center if hasattr(b, "center") else b,
                        patchA=a if hasattr(a, "center") else None,
                        patchB=b if hasattr(b, "center") else None,
                        connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>", mutation_scale=12,
                        linewidth=1.2, color=color, shrinkA=1, shrinkB=1, zorder=2)
    ax.add_patch(p)
    if label:
        ax.text(lx, ly, label, fontsize=fs, color=color, ha=ha, va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.95))


def save(f, name):
    f.savefig(os.path.join(OUT, name), dpi=300, bbox_inches="tight", pad_inches=0.05)
    plt.close(f)


# ===================================================================== 1. chaîne d'outils
f, ax = fig(10.4, 3.3)
src = box(ax, 1.05, 2.3, 1.7, 0.95, "Sources VHDL", "design + testbench", fam="ext")
ana = box(ax, 3.05, 2.3, 1.5, 0.95, "ghdl -a", "analyse", fam="infra")
ela = box(ax, 4.95, 2.3, 1.5, 0.95, "ghdl -e", "élaboration", fam="infra")
run = box(ax, 6.85, 2.3, 1.5, 0.95, "ghdl -r", "simulation", fam="infra")
res = box(ax, 9.05, 2.3, 1.95, 0.95, "PASS / FAIL", "messages + code retour", fam="ok")
ppm = box(ax, 6.85, 0.65, 1.5, 0.8, "image .ppm", "sim/out/", fam="ext")
py = box(ax, 9.05, 0.65, 1.95, 0.8, "ppm2png.py", "→ image .png", fam="tb")
arrow(ax, src, ana)
arrow(ax, ana, ela)
arrow(ax, ela, run)
arrow(ax, run, res)
arrow(ax, run, ppm, "View / écran", 7.55, 1.48, ha="left")
arrow(ax, ppm, py)
ax.text(4.0, 3.15, "--std=08  --workdir=sim/work  (bibliothèque work)", fontsize=7.6, color=MUTED,
        ha="center", va="center")
ax.text(6.85, 3.15, "--assert-level=error", fontsize=7.6, color=MUTED, ha="center", va="center")
ax.text(1.05, 1.25, "sim/run_all.sh : 14 testbenches\nsim/screenshots.sh : captures", fontsize=7.4,
        color=MUTED, ha="center", va="center")
save(f, "sim_toolchain.png")

# ===================================================================== 2. random play
f, ax = fig(10.4, 5.3)
tk = box(ax, 4.6, 4.85, 2.4, 0.7, "ticks", "TIME_10MS tous les 8 cycles", fam="tb", fs=9)
pl = box(ax, 1.35, 3.4, 2.2, 1.05, "Joueur", "2/3 glouton, 1/3 au hasard", fam="tb")
ct = box(ax, 4.6, 3.4, 2.4, 1.05, "Tetris_Controller", "vrai RTL", fam="mvc")
ck = box(ax, 8.65, 3.4, 2.5, 1.05, "Vérificateur", "à chaque front d'horloge", fam="tb")
dp = box(ax, 4.6, 1.3, 2.4, 1.05, "Tetris_Datapath", "vrai RTL", fam="mvc")
md = box(ax, 8.65, 1.3, 2.5, 1.05, "Modèle de référence", "tb_tetris_model", fam="tb")
arrow(ax, tk, ct)
arrow(ax, pl, ct, "BUTTON_*,\nREPEAT_*", 2.95, 3.72)
arrow(ax, (4.25, 2.87), (4.25, 1.83), "MOVE_*, ROTATE, MERGE,\nNEW_PIECE, REMOVE_ROW,\nCLEAR", 4.1, 2.35, ha="right", fs=7.0)
arrow(ax, (4.95, 1.83), (4.95, 2.87), "CAN_*,\nROW_IS_COMPLETE", 5.1, 2.35, ha="left", fs=7.0)
arrow(ax, ct, ck, "commandes, score,\npause, pièce gardée", 6.6, 3.78)
arrow(ax, (5.8, 1.55), (7.4, 3.0), "CAN_*, 200 cases", 6.95, 2.0, ha="left", fs=7.0)
arrow(ax, ck, md, "applique chaque\ncommande", 8.8, 2.35, ha="left", fs=7.0)
ax.plot([8.65, 8.65, 1.35, 1.35], [0.775, 0.35, 0.35, 2.85], color=INK, lw=1.2, zorder=2)
ax.add_patch(FancyArrowPatch((1.35, 2.6), (1.35, 2.875), arrowstyle="-|>", mutation_scale=12,
                             linewidth=1.2, color=INK, shrinkA=0, shrinkB=0, zorder=2))
ax.text(4.9, 0.35, "modèle publié : le joueur choisit rotation et colonne "
        "(score = 760·lignes − 510·hauteur − 360·trous − 180·relief)", fontsize=7.2, color=MUTED,
        ha="center", va="center", zorder=6,
        bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none"))
save(f, "sim_random_play.png")

# ===================================================================== 3. top-level + DAC
f, ax = fig(10.4, 4.6)
top = box(ax, 1.7, 1.9, 2.6, 1.6, "Tetris_DE2_70", "top-level complet\nSW17, SW16, SW15", fam="mvc")
pad = box(ax, 1.7, 4.05, 2.6, 0.85, "Modèle 74HC165", "bouton Start appuyé", fam="tb")
arrow(ax, (1.35, 3.62), (1.35, 2.72), "DATA", 1.27, 3.17, ha="right", fs=7.0)
arrow(ax, (2.05, 2.72), (2.05, 3.62), "CLK, LOAD_N", 2.13, 3.17, ha="left", fs=7.0)
dac = box(ax, 5.55, 2.55, 2.1, 1.0, "Modèle ADV7123", "capture ↑VGA_CLK, +1 front", fam="tb")
con = box(ax, 8.9, 1.9, 2.4, 1.6, "Connecteur VGA", "porches mesurés\n16/96/48 px, 10/2/33 lignes", fam="ok")
ins = box(ax, 5.3, 0.75, 2.2, 0.8, "Contrôles d'entrée", "setup/hold ≥ 10 ns", fam="tb")
arrow(ax, top, dac, "VGA_R/G/B, BLANK_N,\nVGA_CLK", 3.62, 3.0, fs=6.6)
arrow(ax, dac, con, "RGB analogique", 7.3, 2.95, fs=7.0)
arrow(ax, (3.0, 1.45), (7.7, 1.45), "VGA_HS, VGA_VS (directement)", 6.6, 1.62, fs=7.0)
arrow(ax, (3.0, 1.15), ins, None)
ax.text(8.9, 0.6, "VGA_SYNC_N = 0 toujours\nRGB = 0 quand BLANK_N = 0", fontsize=7.4, color=MUTED,
        ha="center", va="center")
save(f, "sim_top_dac.png")
print("ok")
