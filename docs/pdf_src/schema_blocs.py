"""Schéma des blocs avec les responsables (PNG), couverture du PDF « le code, bloc par bloc ».

Même présentation que le schéma de l'équipe, avec l'entrée manette (Step 13).
Usage: python schema_blocs.py <sortie.png> [--sans-noms]   (sans les responsables, pour le rapport)
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

plt.rcParams["font.family"] = "DejaVu Sans"
FAM = {"ext": ("#FFFFFF", "#8A8A8A", "#2B2B2B"), "infra": ("#F0EEE8", "#8A8578", "#5C574C"),
       "mvc": ("#ECEBFB", "#6A5FD0", "#3B2F9E"), "video": ("#E3F3EC", "#2E9B6E", "#0F5A3C")}
NOMS = "--sans-noms" not in sys.argv[2:]
GREY, VIOLET, GREEN = "#5F5F5F", "#7F75DB", "#2E9B6E"

fig, ax = plt.subplots(figsize=(8.9, 7.0))
ax.set_xlim(0, 890)
ax.set_ylim(700, 0)
ax.axis("off")


def box(x, y, w, h, title, sub, fam, owner=None):
    fill, edge, txt = FAM[fam]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=10",
                                facecolor=fill, edgecolor=edge, linewidth=1.1, zorder=3))
    ax.text(x + w / 2, y + h * 0.36, title, fontsize=11, fontweight="bold", color=txt,
            ha="center", va="center", zorder=5)
    ax.text(x + w / 2, y + h * 0.70, sub, fontsize=8.6, color=GREY if fam != "mvc" else VIOLET,
            ha="center", va="center", zorder=5)
    if owner and NOMS:
        ax.text(x + w - 8, y + 9, owner, fontsize=7.8, fontweight="bold", color=txt, ha="right",
                va="center", zorder=6)


def line(pts, color=GREY):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1], ys[:-1], color=color, lw=1.5, zorder=2)
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="->", mutation_scale=13, lw=1.5,
                                 color=color, shrinkA=0, shrinkB=1, zorder=2))


ax.add_patch(FancyBboxPatch((25, 115), 840, 460, boxstyle="round,pad=0,rounding_size=22",
                            facecolor="white", edgecolor="#9A9A9A", linewidth=1.1, zorder=1))
if NOMS:
    ax.text(853, 130, "Kabirou", fontsize=7.8, fontweight="bold", color="#555555", ha="right", va="center")

box(45, 20, 180, 62, "Manette", "8 boutons, 74HC165", "ext")
box(245, 20, 160, 62, "KEY[3:0]", "4 boutons-poussoirs", "ext")
box(425, 20, 200, 62, "CLOCK_50, SW17", "50 MHz, reset", "ext")
box(645, 20, 200, 62, "SW16, SW15", "mire, choix des entrées", "ext")

box(45, 190, 360, 72, "Input_Unit", "synchroniseurs, lecture 74HC165, répétition", "infra", "Kabirou")
box(425, 190, 200, 72, "timegen", "impulsion 10 ms", "infra", "Sarah")
box(645, 190, 190, 72, "Synchroniseur", "SW16, SW15, 2 bascules", "infra", "Kabirou")

box(45, 312, 230, 80, "Tetris_Controller", "règles, minuteries, score", "mvc", "Sarah")
box(330, 312, 230, 80, "Tetris_Datapath", "terrain, pièce, collisions", "mvc", "Anir")
box(615, 312, 215, 80, "Tetris_View", "rendu pixel par pixel", "mvc", "Anir")

box(330, 450, 230, 80, "VGA_Timing", "640x480, pixel 25 MHz", "video", "Anir")
box(615, 450, 215, 80, "Sortie vidéo", "alignement, mire, délai DAC", "video", "Anir")
box(330, 612, 500, 72, "ADV7123 (DAC), connecteur VGA", "RGB 10 bits, synchros, horloge 25 MHz",
    "ext", "Anir")

line([(120, 82), (120, 190)])
line([(160, 190), (160, 82)])
ax.text(114, 101, "DATA", fontsize=7.4, color=GREY, ha="right", va="center")
ax.text(166, 101, "CLK, LOAD", fontsize=7.4, color=GREY, ha="left", va="center")
line([(325, 82), (325, 190)])
line([(525, 82), (525, 190)])
line([(745, 82), (745, 190)])
line([(645, 226), (635, 226), (635, 172), (380, 172), (380, 190)])
ax.text(505, 163, "SW15 : KEY ou manette", fontsize=7.6, color=GREY, ha="center", va="center")
line([(120, 262), (120, 312)])
line([(525, 262), (525, 287), (215, 287), (215, 312)])
line([(835, 226), (852, 226), (852, 490), (830, 490)])
line([(275, 337), (330, 337)], VIOLET)
line([(330, 368), (275, 368)], VIOLET)
line([(615, 337), (560, 337)], VIOLET)
line([(560, 368), (615, 368)], VIOLET)
line([(160, 392), (160, 420), (650, 420), (650, 392)], VIOLET)
ax.text(405, 411, "pièce suivante et gardée, score, pause, fin de partie", fontsize=7.6, color="#3B2F9E",
        ha="center", va="center")
line([(530, 450), (530, 435), (700, 435), (700, 392)], GREEN)
line([(560, 490), (615, 490)], GREEN)
line([(790, 392), (790, 450)], VIOLET)
line([(790, 530), (790, 612)], GREEN)

for k, t in enumerate(["Chaque bloc utilise CLOCK_50", "et RESET_N (issu de SW17).", "Pas de PLL, pas de SRAM."]):
    ax.text(45, 455 + 21 * k, t, fontsize=8.6, color="#444444", va="center")
ax.text(45, 532, "Tetris_DE2_70 (top-level)", fontsize=11, fontweight="bold", color="#2B2B2B", va="center")
ax.text(45, 555, "Une horloge 50 MHz, validations d'horloge, pas de PLL", fontsize=8.6, color=GREY, va="center")

fig.savefig(sys.argv[1], dpi=260, bbox_inches="tight", pad_inches=0.05)
print("ok", sys.argv[1])
