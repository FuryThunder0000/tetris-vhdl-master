"""Figures du rapport et de la présentation (PNG).

Usage: python figures.py <dossier_sortie>
Les diagrammes d'états et le schéma des blocs viennent de docs/pdf_src/ (voir build.sh).
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle
from PIL import Image, ImageFilter

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
ASSETS = os.path.join(HERE, "assets")
plt.rcParams["font.family"] = "DejaVu Sans"

INK, MUTED, GRID = "#1E2233", "#5B6072", "#D9DCE5"
ACC, FILL = "#3B2F9E", "#ECEBFB"
GEDGE, GFILL = "#6B6457", "#F0EEE8"
VEDGE, VFILL = "#17603F", "#E3F3EC"
RED = "#9C2A1C"
BAR = "#4A3FC0"
K = 0.60      # les figures sont produites à leur taille imprimée : une police de 8 fait 8 points


def fig(w, h):
    f, ax = plt.subplots(figsize=(w * K, h * K))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return f, ax


def save(f, name):
    f.savefig(os.path.join(OUT, name), dpi=300, bbox_inches="tight", pad_inches=0.05, facecolor="white")
    plt.close(f)


def box(ax, x, y, w, h, title, sub=None, edge=ACC, fill=FILL, fs=9, sfs=7.4):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.1", facecolor=fill,
                                edgecolor=edge, linewidth=1.3, zorder=3))
    dy = 0.17 if sub else 0
    ax.text(x + w / 2, y + h / 2 + dy, title, fontsize=fs, fontweight="bold", color=edge, ha="center",
            va="center", zorder=4)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.2, sub, fontsize=sfs, color=MUTED, ha="center", va="center", zorder=4)


def arrow(ax, a, b, color=INK, lw=1.3, style="-|>"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=11, linewidth=lw, color=color,
                                 shrinkA=0, shrinkB=0, zorder=2))


# ================================================================ 1. les 7 pièces
PIECES = [("T", "#D9C400", [(1, 0), (0, 0), (2, 0), (1, 1)]), ("SQUARE", "#C400C4", [(0, 0), (1, 0), (0, 1), (1, 1)]),
          ("STICK", "#F08000", [(0, 1), (0, 0), (0, 2), (0, 3)]), ("L_L", "#00AFC4", [(1, 0), (0, 0), (2, 0), (0, 1)]),
          ("L_R", "#00AFC4", [(1, 0), (0, 0), (2, 0), (2, 1)]), ("DOG_L", "#00A83A", [(1, 0), (1, 1), (2, 0), (0, 1)]),
          ("DOG_R", "#00A83A", [(1, 0), (1, 1), (0, 0), (2, 1)])]
f, ax = fig(10.4, 2.15)
x = 0.15
for name, col, blocks in PIECES:
    wcols = max(c for c, _ in blocks) + 1
    slot = 1.46
    s = 0.36
    x0 = x + (slot - wcols * s) / 2
    for i, (c, r) in enumerate(blocks):
        ax.add_patch(Rectangle((x0 + c * s, 1.98 - (r + 1) * s), s * 0.95, s * 0.95, facecolor=col, edgecolor="none"))
        if i == 0:
            ax.add_patch(Circle((x0 + (c + 0.475) * s, 1.98 - (r + 0.525) * s), 0.075, facecolor="white",
                                edgecolor=INK, linewidth=1.0, zorder=5))
    ax.text(x + slot / 2, 0.2, name, fontsize=6.6, color=INK, ha="center", family="DejaVu Sans Mono")
    x += slot
save(f, "pieces.png")

# ================================================================ 2. rotation autour du pivot
f, ax = fig(9.6, 2.6)


def grid(x0, cells, pivot, title, ghost=None):
    s = 0.44
    for c in range(4):
        for r in range(4):
            ax.add_patch(Rectangle((x0 + c * s, 2.1 - (r + 1) * s), s, s, facecolor="white", edgecolor=GRID, lw=0.8))
    for c, r in cells:
        ax.add_patch(Rectangle((x0 + c * s + 0.02, 2.1 - (r + 1) * s + 0.02), s - 0.04, s - 0.04,
                               facecolor="#00AFC4", edgecolor="none", zorder=2))
    c, r = pivot
    ax.add_patch(Circle((x0 + (c + 0.5) * s, 2.1 - (r + 0.5) * s), 0.09, facecolor="white", edgecolor=INK, zorder=5))
    ax.text(x0 + 2 * s, 2.28, title, fontsize=8.6, color=INK, ha="center", fontweight="bold")


grid(0.3, [(1, 1), (0, 1), (2, 1), (2, 2)], (1, 1), "position actuelle")
arrow(ax, (2.35, 1.25), (3.05, 1.25), ACC, 1.8)
ax.text(2.7, 1.45, "90°", fontsize=8.6, ha="center", color=ACC)
grid(3.35, [(1, 1), (1, 0), (1, 2), (0, 2)], (1, 1), "blocs tournés")
ax.text(5.5, 1.75, "CAN_ROTATE = 1 si les 4 blocs", fontsize=8.4, color=INK)
ax.text(5.5, 1.48, "tournés sont tous :", fontsize=8.4, color=INK)
ax.text(5.62, 1.16, "•  dans le terrain (10 × 20)", fontsize=8.4, color=INK)
ax.text(5.62, 0.88, "•  sur une case vide", fontsize=8.4, color=INK)
ax.text(5.5, 0.5, "○  bloc 0 = pivot, immobile", fontsize=8, color=MUTED)
save(f, "rotation.png")

# ================================================================ 3. écran annoté
im = Image.open(os.path.join(ROOT, "docs", "img", "screens", "6_pause.png")).convert("RGB").resize((640, 480), Image.NEAREST)
f, ax = plt.subplots(figsize=(10.2 * K, 5.4 * K))
ax.imshow(im, extent=(0, 640, 480, 0), interpolation="nearest")
ax.set_xlim(-10, 985)
ax.set_ylim(500, -28)
ax.axis("off")
ax.add_patch(Rectangle((0, 0), 640, 480, fill=False, edgecolor="#777777", lw=0.8))


def note(y, px, py, title, text):
    ax.plot([px, 650], [py, y], color="#F47230", lw=1.0)
    ax.add_patch(Circle((px, py), 3.5, color="#F47230"))
    ax.text(656, y - 9, title, fontsize=8, fontweight="bold", color=INK, va="center")
    ax.text(656, y + 13, text, fontsize=6.8, color=MUTED, va="center")


note(40, 322, 70, "Pièce suivante", "boîte (240, 32) à (320, 112)")
note(125, 322, 167, "Score", "6 chiffres décimaux, y = 160")
note(205, 322, 262, "Pièce gardée", "boîte (240, 224) à (320, 304)")
note(285, 304, 335, "PAUSE", "affiché pendant une pause")
note(375, 208, 385, "Terrain 10 × 20", "bordure (8, 8) à (208, 408)")
note(445, 178, 398, "Case", "19 × 19 pixels, pas de 20")
ax.text(0, -12, "(0, 0)", fontsize=7.4, color=MUTED, va="center")
ax.text(640, 491, "(639, 479)", fontsize=7.4, color=MUTED, va="center", ha="right")
save(f, "ecran.png")

# ================================================================ 4. chronogramme VGA
f, ax = plt.subplots(figsize=(10.4 * K, 4.2 * K))
ax.axis("off")
ax.set_xlim(-2.1, 10.7)
ax.set_ylim(0, 4.3)


def vga(y, name, parts, unit, total):
    # largeurs schématiques, valeurs réelles écrites
    ws = [4.2, 1.45, 1.75, 1.7]
    x = 0.0
    ax.text(-2.0, y + 0.92, name, fontsize=8, fontweight="bold", color=VEDGE, va="center")
    for (lab, val, act), w in zip(parts, ws):
        ax.add_patch(Rectangle((x, y + 0.62), w, 0.6, facecolor=VFILL if act == "v" else ("#F6D9D3" if act == "s" else GFILL),
                               edgecolor="white", lw=1.5))
        ax.text(x + w / 2, y + 1.02, lab, fontsize=6.3, ha="center", va="center", color=INK)
        ax.text(x + w / 2, y + 0.79, val, fontsize=7, ha="center", va="center", color=INK, fontweight="bold")
        x += w
    ax.text(x + 0.12, y + 0.92, total, fontsize=7.6, va="center", color=MUTED)
    ax.text(-2.0, y + 0.2, "ACTIVE", fontsize=7.2, family="DejaVu Sans Mono", va="center", color=MUTED)
    ax.plot([0, 4.2, 4.2, 9.1], [y + 0.36, y + 0.36, y + 0.1, y + 0.1], color=INK, lw=1.2)
    ax.text(-2.0, y - 0.16, unit, fontsize=7.2, family="DejaVu Sans Mono", va="center", color=MUTED)
    ax.plot([0, 5.65, 5.65, 7.4, 7.4, 9.1], [y - 0.02, y - 0.02, y - 0.28, y - 0.28, y - 0.02, y - 0.02], color=RED, lw=1.2)


vga(2.75, "Une ligne\n(pixels)", [("zone visible", "640", "v"), ("palier avant", "16", ""), ("synchro", "96", "s"), ("palier arrière", "48", "")],
    "H_SYNC", "= 800\n32 µs")
vga(0.45, "Une image\n(lignes)", [("zone visible", "480", "v"), ("palier avant", "10", ""), ("synchro", "2", "s"), ("palier arrière", "33", "")],
    "V_SYNC", "= 525\n16,8 ms")
save(f, "vga.png")

# ================================================================ 5. avant / après : chaîne vidéo
f, ax = fig(10.4, 3.7)
ax.text(0.1, 3.5, "Projet d'origine (DE1) : mémoire d'image", fontsize=9.4, fontweight="bold", color=GEDGE)
xs = [0.1, 2.35, 4.6, 6.85, 9.1]
for x, (t, s_), w in zip(xs, [("Tetris_View", "dessine"), ("FrameBuffer", "100 MHz"), ("SRAM", "2 images"),
                              ("RAMDAC", "relecture"), ("VGA", "512 × 480")], [1.75, 1.75, 1.75, 1.75, 1.25]):
    box(ax, x, 2.3, w, 0.9, t, s_, GEDGE, GFILL, 7.6, 6.6)
for x in (1.85, 4.1, 6.35, 8.6):
    arrow(ax, (x, 2.75), (x + 0.5, 2.75), GEDGE)
ax.text(0.1, 1.75, "Notre version (DE2-70) : balayage pixel par pixel", fontsize=9.4, fontweight="bold", color=ACC)
box(ax, 0.1, 0.5, 1.75, 0.9, "VGA_Timing", "x, y à 25 MHz", VEDGE, VFILL, 7.6, 6.6)
box(ax, 2.9, 0.5, 1.75, 0.9, "Tetris_View", "case → couleur", ACC, FILL, 7.6, 6.6)
box(ax, 5.7, 0.5, 2.1, 0.9, "Tetris_Datapath", "200 cases", ACC, FILL, 7.6, 6.6)
box(ax, 9.0, 0.5, 1.35, 0.9, "VGA", "640 × 480", VEDGE, VFILL, 7.6, 6.6)
arrow(ax, (1.85, 0.95), (2.9, 0.95))
arrow(ax, (4.65, 1.1), (5.7, 1.1))
arrow(ax, (5.7, 0.8), (4.65, 0.8))
ax.text(5.17, 1.24, "case ?", fontsize=6, ha="center", color=MUTED)
ax.text(5.17, 0.56, "contenu", fontsize=6, ha="center", color=MUTED)
ax.plot([3.78, 3.78, 9.7], [0.55, 0.15, 0.15], color=INK, lw=1.3)
arrow(ax, (9.7, 0.14), (9.7, 0.55))
ax.text(6.7, 0.25, "couleur du pixel, un pixel plus tard", fontsize=7.2, ha="center", color=MUTED)
save(f, "avant_apres.png")


# ================================================================ 6. circuits de la manette
def res_v(ax, x, y0, y1, w=0.16):
    m, h = (y0 + y1) / 2, 0.5 if y1 - y0 > 0.9 else (y1 - y0) * 0.5
    ax.plot([x, x], [y0, m - h / 2], color=INK, lw=1.2)
    ax.plot([x, x], [m + h / 2, y1], color=INK, lw=1.2)
    ax.add_patch(Rectangle((x - w / 2, m - h / 2), w, h, facecolor="white", edgecolor=INK, lw=1.2, zorder=3))


def cap_v(ax, x, y0, y1, w=0.3):
    m = (y0 + y1) / 2
    ax.plot([x, x], [y0, m - 0.05], color=INK, lw=1.2)
    ax.plot([x, x], [m + 0.05, y1], color=INK, lw=1.2)
    for d in (-0.05, 0.05):
        ax.plot([x - w / 2, x + w / 2], [m + d, m + d], color=INK, lw=1.5)


def switch_v(ax, x, y0, y1):
    a, b = y0 + 0.12, y1 - 0.12
    ax.plot([x, x], [y0, a], color=INK, lw=1.2)
    ax.plot([x, x], [b, y1], color=INK, lw=1.2)
    ax.plot([x, x + 0.16], [a, b - 0.02], color=INK, lw=1.2)
    for y in (a, b):
        ax.add_patch(Circle((x, y), 0.035, facecolor="white", edgecolor=INK, lw=1.1, zorder=4))


def gnd(ax, x, y):
    for k, w in enumerate((0.22, 0.14, 0.06)):
        ax.plot([x - w / 2, x + w / 2], [y - k * 0.05, y - k * 0.05], color=INK, lw=1.2)


def dot(ax, x, y):
    ax.add_patch(Circle((x, y), 0.035, color=INK, zorder=5))


f, ax = fig(9.4, 3.7)
ax.plot([0.4, 7.2], [3.35, 3.35], color=INK, lw=1.3)
ax.plot([0.4, 7.2], [0.3, 0.3], color=INK, lw=1.3)
ax.text(0.4, 3.47, "3,3 V", fontsize=8.6)
ax.text(0.4, 0.06, "GND", fontsize=8.6)
cap_v(ax, 0.95, 0.3, 3.35)
ax.text(1.12, 1.6, "C2\n100 nF\npar circuit", fontsize=7.4, va="center")
res_v(ax, 2.2, 1.85, 3.35)
ax.text(2.38, 2.6, "R1  100 kΩ", fontsize=8, va="center")
ax.plot([2.2, 5.0], [1.85, 1.85], color=INK, lw=1.2)
ax.text(2.25, 1.95, "nœud RC", fontsize=8, color=ACC)
cap_v(ax, 2.95, 0.3, 1.85)
ax.text(2.7, 1.07, "C\n100 nF", fontsize=8, va="center", ha="right")
res_v(ax, 4.0, 1.05, 1.85)
ax.text(4.18, 1.4, "R2\n1 kΩ", fontsize=8, va="center")
switch_v(ax, 4.0, 0.3, 1.05)
ax.text(4.3, 0.68, "bouton", fontsize=8, va="center")
ax.add_patch(Polygon([(5.0, 2.15), (5.0, 1.55), (5.6, 1.85)], closed=True, facecolor="white", edgecolor=INK, lw=1.3, zorder=3))
ax.plot([5.1, 5.2, 5.2, 5.3], [1.77, 1.77, 1.93, 1.93], color=INK, lw=1.0, zorder=4)
ax.add_patch(Circle((5.67, 1.85), 0.07, facecolor="white", edgecolor=INK, lw=1.3, zorder=3))
ax.text(5.3, 2.3, "74HC14", fontsize=8, ha="center")
ax.plot([5.74, 7.55], [1.85, 1.85], color=INK, lw=1.2)
ax.text(6.6, 1.95, "appuyé = 1", fontsize=8, ha="center", color=ACC)
box(ax, 7.55, 1.5, 1.45, 0.7, "74HC165", "entrée Dn")
for x, y in ((0.95, 3.35), (0.95, 0.3), (2.2, 3.35), (2.2, 1.85), (2.95, 1.85), (2.95, 0.3), (4.0, 1.85), (4.0, 0.3)):
    dot(ax, x, y)
save(f, "canal.png")

f, ax = fig(11.1, 6.3)
names = ["Gauche", "Droite", "Bas", "Drop", "Rotation", "Hold", "Start", "Réserve"]
ax.plot([0.35, 10.1], [6.05, 6.05], color=INK, lw=1.3)
ax.text(5.2, 6.13, "3,3 V", fontsize=8.4, ha="center")
for k, n in enumerate(names):
    x = 1.25 + k * 1.13
    res_v(ax, x, 5.15, 6.05)
    dot(ax, x, 6.05)
    dot(ax, x, 5.15)
    ax.plot([x - 0.34, x + 0.36], [5.15, 5.15], color=INK, lw=1.2)
    cap_v(ax, x - 0.34, 4.65, 5.15, 0.22)
    gnd(ax, x - 0.34, 4.65)
    res_v(ax, x + 0.36, 4.62, 5.15, 0.13)
    switch_v(ax, x + 0.36, 4.12, 4.62)
    gnd(ax, x + 0.36, 4.12)
    ax.plot([x, x], [3.62, 5.15], color=INK, lw=1.2)
    ax.add_patch(Polygon([(x - 0.2, 3.62), (x + 0.2, 3.62), (x, 3.26)], closed=True, facecolor="white", edgecolor=INK, lw=1.2, zorder=3))
    ax.add_patch(Circle((x, 3.2), 0.055, facecolor="white", edgecolor=INK, lw=1.2, zorder=3))
    ax.plot([x, x], [2.45, 3.145], color=INK, lw=1.2)
    ax.text(x, 2.27, f"D{7 - k}", fontsize=8.6, ha="center", va="center", zorder=5)
    ax.text(x, 1.98, n, fontsize=6.4, ha="center", va="center", color=MUTED, zorder=5)
for x0, x1, t in ((0.8, 7.35, "U1  74HC14"), (7.6, 9.65, "U2  74HC14")):
    ax.add_patch(Rectangle((x0, 3.06), x1 - x0, 0.72, fill=False, edgecolor=MUTED, lw=1.0, ls="--"))
    ax.text(1.33 if x0 < 5 else 8.11, 3.85, t, fontsize=6.2, color=MUTED)
ax.add_patch(FancyBboxPatch((0.75, 1.35), 8.95, 1.1, boxstyle="round,pad=0,rounding_size=0.08", facecolor=FILL, edgecolor=ACC, lw=1.3))
ax.text(2.4, 1.62, "U3  74HC165", fontsize=9, fontweight="bold", color=ACC, ha="center", va="center")
for x, p, n in ((6.2, "Q7 (9)", "DATA"), (7.5, "CP (2)", "CLK"), (8.8, "SH/LD (1)", "LOAD")):
    ax.text(x, 1.55, p, fontsize=7.6, ha="center", va="center", zorder=5)
    res_v(ax, x, 0.55, 1.35, 0.15)
    ax.add_patch(Circle((x, 0.5), 0.05, facecolor="white", edgecolor=INK, lw=1.2, zorder=4))
    ax.text(x, 0.12, n, fontsize=8.6, ha="center", fontweight="bold")
ax.add_patch(Rectangle((0.15, 0.33), 9.55, 0.34, fill=False, edgecolor=INK, lw=1.3))
ax.plot([0.35, 0.35], [0.5, 6.05], color=INK, lw=1.3)
for x, n in ((0.35, "3V3"), (1.25, "GND")):
    ax.add_patch(Circle((x, 0.5), 0.05, facecolor="white", edgecolor=INK, lw=1.2, zorder=4))
    ax.text(x, 0.12, n, fontsize=8.6, ha="center", fontweight="bold")
ax.text(3.3, 1.02, "broches 8, 10, 15 à la masse ; 16 à 3,3 V ; 100 nF par circuit", fontsize=5.6, color=RED, ha="center")
ax.text(3.75, 0.5, "J1, vers le connecteur GPIO_0", fontsize=7, color=MUTED, ha="center", va="center")
ax.text(9.05, 0.95, "R3 220 Ω", fontsize=6.8, color=MUTED, va="center")
ax.text(9.85, 5.3, "R1 100 kΩ\nR2 1 kΩ\nC 100 nF", fontsize=6.8, color=MUTED, va="center")
save(f, "manette.png")

# ================================================================ 7. filtre RC (théorique)
f, (a1, a2) = plt.subplots(1, 2, figsize=(10.4 * K, 4.0 * K))
V, R1, R2, C = 3.3, 100e3, 1e3, 100e-9
t = np.linspace(0, 25, 400)
a1.plot(t, V * (1 - np.exp(-t * 1e-3 / (R1 * C))), color=BAR, lw=2)
tr = R1 * C * np.log(V / (V - 2.0)) * 1e3
a1.axhline(2.0, color=RED, lw=1, ls="--")
a1.plot([tr, tr], [0, 2.0], color=MUTED, lw=1, ls=":")
a1.plot([tr], [2.0], "o", color=BAR, ms=7, mec="white", mew=1.5)
a1.text(24.5, 2.08, "VT+ ≈ 2,0 V", fontsize=7, color=RED, ha="right")
a1.text(tr + 0.6, 0.25, f"{tr:.1f} ms".replace(".", ","), fontsize=8.6, fontweight="bold", color=INK)
a1.set_title("Relâchement : C se charge (R1)", fontsize=8, loc="left", color=INK)
a1.set_xlabel("temps (ms)", fontsize=7)
t = np.linspace(0, 0.5, 400)
a2.plot(t, V * np.exp(-t * 1e-3 / (R2 * C)), color=BAR, lw=2)
tp = R2 * C * np.log(V / 1.0) * 1e3
a2.axhline(1.0, color=RED, lw=1, ls="--")
a2.plot([tp, tp], [0, 1.0], color=MUTED, lw=1, ls=":")
a2.plot([tp], [1.0], "o", color=BAR, ms=7, mec="white", mew=1.5)
a2.text(0.49, 1.08, "VT− ≈ 1,0 V", fontsize=7, color=RED, ha="right")
a2.text(tp + 0.03, 1.4, f"{tp:.2f} ms".replace(".", ","), fontsize=8.6, fontweight="bold", color=INK)
a2.set_title("Appui : C se décharge (R2)", fontsize=8, loc="left", color=INK)
a2.set_xlabel("temps (ms)", fontsize=7)
for a in (a1, a2):
    a.set_ylim(0, 3.5)
    a.set_xlim(left=0)
    a.set_ylabel("nœud RC (V)", fontsize=7)
    a.grid(color=GRID, lw=0.6)
    a.tick_params(labelsize=6.8, colors=MUTED, length=0)
    a.xaxis.set_major_formatter(lambda v, _: f"{v:g}".replace(".", ","))
    a.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        a.spines[s].set_color(GRID)
f.tight_layout(w_pad=2.5)
save(f, "filtre_rc.png")

# ================================================================ 8. chronogramme de lecture
for sortie, appui in (("chrono_165.png", 3),):      # rang du bouton appuyé
    f, ax = plt.subplots(figsize=(10.5 * K, 4.4 * K))
    ax.axis("off")
    ax.set_xlim(-3.6, 19.8)
    ax.set_ylim(-0.75, 4.6)
    btn = ["Gauche", "Droite", "Bas", "Drop", "Rotation", "Hold", "Start", "Réserve"]
    for k in range(8):
        ax.add_patch(Rectangle((2 * k, -0.1), 2, 4.05, facecolor="#F6F6FC" if k % 2 == 0 else "white", edgecolor="none"))
        ax.text(2 * k + 1, 4.28, f"D{7 - k}", fontsize=8, ha="center", fontweight="bold", color=ACC)
        ax.text(2 * k + 1, 4.02, btn[k], fontsize=6.3, ha="center", color=MUTED)
    xl, yl = [-1, 0, 0, 1, 1, 18], [1, 1, 0, 0, 1, 1]
    ax.plot(xl, [3.0 + 0.7 * v for v in yl], color=INK, lw=1.5)
    xc, yc = [-1], [0]
    for k in range(8):
        xc += [2 * k + 2, 2 * k + 2, 2 * k + 3, 2 * k + 3]
        yc += [0, 1, 1, 0]
    xc.append(18)
    yc.append(0)
    ax.plot(xc, [1.75 + 0.7 * v for v in yc], color=INK, lw=1.5)
    ax.plot([-1, 2 * appui, 2 * appui, 2 * appui + 2, 2 * appui + 2, 18], [0.45 + 0.7 * v for v in (0, 0, 1, 1, 0, 0)], color=RED, lw=1.8)
    for k in range(8):
        ax.plot([2 * k + 1.96] * 2, [0.28, 1.35], color=ACC, lw=0.9, ls=":")
        ax.text(2 * k + 1.96, 0.1, "↑", fontsize=8, ha="center", va="center", color=ACC)
    for y, n in ((3.35, "LOAD_N"), (2.1, "CLK"), (0.8, "DATA")):
        ax.text(-1.2, y, n, fontsize=7.4, ha="right", va="center", family="DejaVu Sans Mono", color=INK)
    ax.plot([0, 18], [-0.18, -0.18], color=MUTED, lw=0.8)
    for t in range(0, 19, 2):
        ax.plot([t, t], [-0.18, -0.25], color=MUTED, lw=0.8)
        ax.text(t, -0.45, str(t), fontsize=7.4, ha="center", color=MUTED)
    ax.text(18.75, -0.45, "µs", fontsize=7.4, color=MUTED)
    ax.text(-1.25, 0.1, "lecture", fontsize=6.8, ha="right", va="center", color=ACC)
    save(f, sortie)

# ================================================================ 9. captures d'oscilloscope
f, axs = plt.subplots(2, 2, figsize=(10.5 * K, 6.4 * K))
caps = [("scope_clk", "(a) CLK : 1 µs haut, 1 µs bas", "1 V/div, 1 µs/div"),
        ("scope_load", "(b) LOAD : une impulsion par ms", "1 V/div, 1 ms/div"),
        ("scope_data_avant", "(c) Panne : DATA (cyan) recopie D7", "1 V/div, 500 ms/div"),
        ("scope_data_d4", "(d) Réparé : seul D4 (Drop) est à 1", "0,5 V/div, 5 µs/div")]
for a, (n, t, sc) in zip(axs.flat, caps):
    a.imshow(Image.open(os.path.join(ASSETS, n + ".png")).convert("RGB").filter(ImageFilter.MaxFilter(3)), aspect="auto")
    a.axis("off")
    a.set_title(t, fontsize=7, loc="left", color=INK, fontweight="bold")
    a.text(1.0, -0.075, sc, fontsize=6.4, color=MUTED, ha="right", va="center", transform=a.transAxes)
f.tight_layout(h_pad=1.6, w_pad=1.6)
save(f, "oscillo.png")
# Pour le rapport : les trois signaux seulement.
f, axs = plt.subplots(1, 3, figsize=(10.5 * K, 2.7 * K))
for a, (n, t, sc) in zip(axs, (("scope_clk", "(a) CLK", "1 V/div, 1 µs/div"), ("scope_load", "(b) LOAD", "1 V/div, 1 ms/div"),
                               ("scope_data_d4", "(c) DATA, Drop appuyé", "0,5 V/div, 5 µs/div"))):
    a.imshow(Image.open(os.path.join(ASSETS, n + ".png")).convert("RGB").filter(ImageFilter.MaxFilter(3)), aspect="auto")
    a.axis("off")
    a.set_title(t, fontsize=7, loc="left", color=INK, fontweight="bold")
    a.text(1.0, -0.09, sc, fontsize=6.4, color=MUTED, ha="right", va="center", transform=a.transAxes)
f.tight_layout(w_pad=1.2)
save(f, "oscillo_rapport.png")

# ================================================================ 10. ressources
f, ax = plt.subplots(figsize=(9.6 * K, 3.4 * K))
mods = [("Tetris_Datapath", 5343), ("Tetris_View", 361), ("Tetris_Controller", 345), ("Input_Unit", 80),
        ("Top-level", 61), ("VGA_Timing", 44)]
ys = range(len(mods))[::-1]
ax.barh(list(ys), [v for _, v in mods], height=0.55, color=BAR)
for y, (n, v) in zip(ys, mods):
    ax.text(v + 70, y, f"{v:,}".replace(",", " ") + f" ({100 * v / 6234:.1f} %)".replace(".", ","), fontsize=8, va="center", color=INK)
ax.set_yticks(list(ys), [n for n, _ in mods], fontsize=7.6)
ax.set_xlim(0, 7300)
ax.set_xticks([])
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
save(f, "le_modules.png")

f, ax = plt.subplots(figsize=(10.4 * K, 4.4 * K))
steps = [("2", 4634), ("4", 4639), ("6", 4639), ("8", 4644), ("9", 5599), ("10", 5633), ("11", 5633), ("12", 5679), ("12c", 5734),
         ("14", 6043), ("13", 6304), ("13b", 6282)]
x = range(len(steps))
ax.bar(list(x), [v for _, v in steps], width=0.62, color=BAR)
for i, (n, v) in enumerate(steps):
    ax.text(i, v + 90, f"{v:,}".replace(",", " "), fontsize=6.6, ha="center", color=INK)
ax.set_xticks(list(x), [n for n, _ in steps], fontsize=8.4)
ax.set_ylim(0, 8000)
ax.set_yticks([])
ax.set_xlabel("étape du projet (ordre chronologique)", fontsize=8, color=MUTED)
ax.tick_params(length=0)
for i, y, t in ((4, 6500, "contrôle de\nla rotation"), (8.45, 6900, "score, pièce\nsuivante"), (10, 7400, "manette,\npause")):
    ax.text(i, y, t, fontsize=6.8, ha="center", va="center", color=RED)
for s in ax.spines.values():
    s.set_visible(False)
save(f, "le_etapes.png")
# ================================================================ 11. machines à états (version lisible)
def draw(w, h):
    f, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return f, ax


def st(ax, x, y, title, sub, w=1.25, h=0.5, edge=ACC, fill=FILL):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.14",
                                facecolor=fill, edgecolor=edge, linewidth=1.3, zorder=3))
    ax.text(x, y + 0.08, title, fontsize=7.8, fontweight="bold", color=edge, ha="center", va="center", zorder=4)
    ax.text(x, y - 0.115, sub, fontsize=6.4, color=MUTED, ha="center", va="center", zorder=4, family="DejaVu Sans Mono")


def go(ax, pts, text=None, at=None, ha="center", rad=None):
    if rad is not None:
        ax.add_patch(FancyArrowPatch(pts[0], pts[1], connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>", mutation_scale=9,
                                     lw=1.1, color=INK, shrinkA=0, shrinkB=0, zorder=2))
    else:
        xs, ys = zip(*pts)
        ax.plot(xs[:-1], ys[:-1], color=INK, lw=1.1, zorder=2)
        ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=9, lw=1.1, color=INK, shrinkA=0,
                                     shrinkB=0, zorder=2))
    if text:
        ax.text(at[0], at[1], text, fontsize=7.1, color=INK, ha=ha, va="center", zorder=6, linespacing=1.15,
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"))


def start(ax, x, y, x1, y1):
    ax.add_patch(Circle((x, y), 0.045, color=INK, zorder=4))
    go(ax, [(x, y), (x1, y1)])


f, ax = draw(6.2, 3.45)
st(ax, 4.5, 2.6, "Partie en cours", "ST_PLAYING", 1.5)
st(ax, 1.35, 2.6, "Test d'apparition", "spawn_check = 1", 1.4)
st(ax, 1.35, 1.45, "Fin de partie", "ST_GAME_OVER", 1.4)
st(ax, 1.35, 0.35, "Relance", "ST_RESTART", 1.4)
st(ax, 3.55, 0.75, "Chute directe", "ST_DROP(_WAIT)", 1.35)
st(ax, 5.4, 0.75, "Pause", "ST_PAUSED", 1.2)
start(ax, 5.75, 2.6, 5.25, 2.6)
ax.text(5.8, 2.75, "reset", fontsize=6.6, color=MUTED, ha="center")
go(ax, [(4.25, 2.85), (4.75, 2.85)], "descend, bouge, tourne", (4.5, 3.32), rad=-1.5)
go(ax, [(3.75, 2.7), (2.05, 2.7)], "pièce posée ou gardée", (2.9, 2.84))
go(ax, [(2.05, 2.48), (3.75, 2.48)], "place libre", (2.9, 2.34))
go(ax, [(1.35, 2.35), (1.35, 1.7)], "bloquée, ou\nsur la pile", (1.43, 2.02), "left")
go(ax, [(1.35, 1.2), (1.35, 0.6)], "nouvel appui", (1.43, 0.9), "left")
go(ax, [(0.65, 0.35), (0.25, 0.35), (0.25, 2.6), (0.65, 2.6)], "nouvelle\npièce", (0.32, 1.45))
go(ax, [(4.15, 2.35), (3.75, 1.0)], "drop", (4.05, 1.55), "left")
go(ax, [(3.3, 1.0), (1.95, 2.35)], "au fond :\npièce posée", (2.62, 1.62))
go(ax, [(4.85, 2.35), (5.25, 1.0)], "start", (5.0, 1.55), "right")
go(ax, [(5.55, 1.0), (5.15, 2.35)], "start", (5.5, 1.75), "left")
save(f, "r_fsm_jeu.png")

f, ax = draw(6.2, 1.75)
st(ax, 0.95, 0.85, "Repos", "IDLE", 1.1)
st(ax, 3.1, 0.85, "Teste la ligne n", "CHECKING_ROW", 1.4)
st(ax, 5.35, 0.85, "Attend 1 cycle", "WAIT_ROW_REMOVAL", 1.45)
start(ax, 0.95, 1.5, 0.95, 1.1)
go(ax, [(1.5, 0.93), (2.4, 0.93)], "pièce posée\nn = 19", (1.95, 1.17))
go(ax, [(2.9, 1.1), (3.3, 1.1)], "incomplète : n = n − 1", (3.1, 1.55), rad=-1.5)
go(ax, [(3.8, 0.93), (4.62, 0.93)], "pleine :\neffacer", (4.21, 1.18))
go(ax, [(4.62, 0.75), (3.8, 0.75)], "même ligne", (4.21, 0.58))
go(ax, [(3.1, 0.6), (3.1, 0.25), (0.95, 0.25), (0.95, 0.6)], "ligne 0 incomplète : fini", (2.0, 0.25))
save(f, "r_fsm_lignes.png")

f, ax = draw(6.2, 1.75)
g = dict(edge=GEDGE, fill=GFILL)
st(ax, 0.75, 0.95, "Attend", "IDLE", 1.05, **g)
st(ax, 2.4, 0.95, "Charge", "LOAD", 1.05, **g)
st(ax, 4.0, 0.95, "Lit un bit", "SAMPLE", 1.05, **g)
st(ax, 5.6, 0.95, "Décale", "SHIFT", 1.05, **g)
start(ax, 0.75, 1.6, 0.75, 1.2)
go(ax, [(1.275, 0.95), (1.875, 0.95)], "1 ms", (1.57, 1.09))
go(ax, [(2.925, 0.95), (3.475, 0.95)])
go(ax, [(4.525, 1.04), (5.075, 1.04)])
go(ax, [(5.075, 0.86), (4.525, 0.86)], "bit suivant", (4.8, 0.6))
go(ax, [(5.6, 0.7), (5.6, 0.25), (0.75, 0.25), (0.75, 0.7)], "8e bit lu : les huit boutons sont mis à jour ensemble", (3.1, 0.25))
ax.text(2.4, 1.36, "LOAD = 0", fontsize=6.6, color=RED, ha="center")
ax.text(5.6, 1.36, "CLK = 1", fontsize=6.6, color=RED, ha="center")
save(f, "r_fsm_lecture.png")

f, ax = draw(6.2, 1.75)
st(ax, 0.85, 0.95, "Relâché", "RELEASED", 1.1, **g)
st(ax, 3.1, 0.95, "Délai", "WAIT_DELAY", 1.1, **g)
st(ax, 5.35, 0.95, "Répète", "REPEATING", 1.1, **g)
start(ax, 0.85, 1.6, 0.85, 1.2)
go(ax, [(1.4, 0.95), (2.55, 0.95)], "appui", (1.97, 1.09))
go(ax, [(3.65, 0.95), (4.8, 0.95)], "200 ms", (4.22, 1.09))
go(ax, [(5.15, 1.2), (5.55, 1.2)], "50 ms", (5.35, 1.65), rad=-1.5)
go(ax, [(5.35, 0.7), (5.35, 0.25), (0.85, 0.25), (0.85, 0.7)], "bouton relâché", (1.97, 0.25))
ax.plot([3.1, 3.1], [0.7, 0.25], color=INK, lw=1.1)
ax.text(1.97, 0.8, "+ impulsion", fontsize=6.6, color=RED, ha="center")
ax.text(4.22, 0.8, "+ impulsion", fontsize=6.6, color=RED, ha="center")
ax.text(5.72, 1.42, "+ impulsion", fontsize=6.6, color=RED, ha="left")
ax.set_xlim(0, 6.45)
save(f, "r_fsm_repetition.png")

# ================================================================ 12. simulation
TB = dict(edge="#8A5200", fill="#FFF4E0")
f, ax = draw(6.2, 1.55)
for x, t, u, c in ((0.62, "Sources", "circuit + banc", dict(edge=GEDGE, fill="white")), (2.0, "Analyse", "ghdl -a", g), (3.2, "Élaboration", "ghdl -e", g),
                   (4.4, "Simulation", "ghdl -r", g), (5.6, "Verdict", "PASS / FAIL", dict(edge="#1E7B34", fill="#E6F4EA"))):
    st(ax, x, 1.2, t, u, 1.0 if x > 1 else 1.1, 0.5, **c)
for a, b in ((1.17, 1.5), (2.5, 2.7), (3.7, 3.9), (4.9, 5.1)):
    go(ax, [(a, 1.2), (b, 1.2)])
st(ax, 4.4, 0.3, "Image", ".ppm → .png", 1.0, 0.5, **TB)
go(ax, [(4.4, 0.95), (4.4, 0.55)])
ax.text(5.0, 0.3, "écran calculé\npar le circuit", fontsize=6.8, color=MUTED, va="center")
save(f, "r_simulation.png")

f, ax = draw(6.2, 2.7)
st(ax, 0.75, 2.2, "Joueur simulé", "choisit et appuie", 1.45, 0.55, **TB)
st(ax, 3.1, 2.2, "Contrôleur", "Tetris_Controller", 1.35, 0.55)
st(ax, 3.1, 0.75, "Chemin de données", "Tetris_Datapath", 1.66, 0.55)
st(ax, 5.4, 2.2, "Vérificateur", "à chaque cycle", 1.3, 0.55, **TB)
st(ax, 5.4, 0.75, "Modèle", "tb_tetris_model", 1.3, 0.55, **TB)
go(ax, [(1.475, 2.2), (2.425, 2.2)], "boutons", (1.95, 2.34))
go(ax, [(2.9, 1.925), (2.9, 1.025)], "ordres", (2.83, 1.47), "right")
go(ax, [(3.3, 1.025), (3.3, 1.925)], "drapeaux", (3.37, 1.47), "left")
go(ax, [(3.775, 2.2), (4.75, 2.2)], "ordres", (4.26, 2.34))
go(ax, [(3.93, 0.9), (4.88, 1.925)], "200 cases,\ndrapeaux", (4.5, 1.2), "left")
go(ax, [(5.5, 1.925), (5.5, 1.025)], "rejoue", (5.57, 1.6), "left")
go(ax, [(5.4, 0.475), (5.4, 0.15), (0.75, 0.15), (0.75, 1.925)], "terrain connu du joueur", (2.0, 0.15))
save(f, "r_parties.png")
# ================================================================ 12. LFSR (présentation)
f, ax = plt.subplots(figsize=(8.6, 2.2))
ax.set_xlim(0, 8.6)
ax.set_ylim(0, 2.2)
ax.set_aspect("equal")
ax.axis("off")
LW, LX, LY = 0.42, 1.05, 1.0                       # bit 15 à gauche ; décalage vers la gauche
bit_x = lambda n: LX + (15 - n) * LW + LW / 2
for n in range(16):
    tap, win = n in (15, 13, 12, 10), n in (10, 5, 0)
    ax.add_patch(Rectangle((LX + (15 - n) * LW, LY), LW, 0.42, facecolor="#F3D3F3" if tap else "white", edgecolor=INK, lw=1.1, zorder=3))
    ax.text(bit_x(n), LY + 0.21, str(n), fontsize=8.6, ha="center", va="center", color=INK, zorder=4, fontweight="bold" if tap or win else "normal")
ax.text(LX - 0.1, LY + 0.21, "lfsr", fontsize=9, ha="right", va="center", family="DejaVu Sans Mono", color=INK)
MAG = "#B513B5"
ax.plot([bit_x(15), bit_x(15)], [LY + 0.42, 1.88], color=MAG, lw=1.4)
for n in (13, 12, 10):
    ax.plot([bit_x(n), bit_x(n)], [LY + 0.42, 1.8], color=MAG, lw=1.4)
    ax.add_patch(Circle((bit_x(n), 1.88), 0.1, facecolor="white", edgecolor=MAG, lw=1.4, zorder=5))
    ax.plot([bit_x(n) - 0.1, bit_x(n) + 0.1], [1.88, 1.88], color=MAG, lw=1.2, zorder=6)
    ax.plot([bit_x(n)] * 2, [1.78, 1.98], color=MAG, lw=1.2, zorder=6)
ax.plot([bit_x(15), LX + 16 * LW + 0.3, LX + 16 * LW + 0.3], [1.88, 1.88, LY + 0.21], color=MAG, lw=1.4, zorder=2)
ax.add_patch(FancyArrowPatch((LX + 16 * LW + 0.3, LY + 0.21), (LX + 16 * LW, LY + 0.21), arrowstyle="-|>", mutation_scale=10, lw=1.4, color=MAG, shrinkA=0, shrinkB=0))
ax.text(5.6, 2.03, "OU exclusif des bits 15, 13, 12 et 10 : le nouveau bit 0", fontsize=8.2, color=MAG, ha="center", va="center")
for n in (10, 5, 0):
    ax.plot([bit_x(n), bit_x(n)], [LY, 0.62], color=ACC, lw=1.4)
ax.plot([bit_x(10), bit_x(0)], [0.62, 0.62], color=ACC, lw=1.4)
ax.add_patch(FancyArrowPatch((bit_x(5), 0.62), (bit_x(5), 0.4), arrowstyle="-|>", mutation_scale=10, lw=1.4, color=ACC, shrinkA=0, shrinkB=0))
ax.add_patch(FancyBboxPatch((bit_x(5) - 2.15, 0.04), 4.3, 0.36, boxstyle="round,pad=0,rounding_size=0.08", facecolor=FILL, edgecolor=ACC, lw=1.2))
ax.text(bit_x(5), 0.22, "0 à 6 : une des 7 pièces ; 7 : on recommence", fontsize=8.6, ha="center", va="center", color=ACC, fontweight="bold")
ax.text(0.95, 0.22, "décalage vers la gauche\nà chaque cycle de 20 ns", fontsize=7.6, color=MUTED, va="center")
save(f, "lfsr.png")
# ================================================================ 13. présentation : les deux voyages
# Couleurs communes aux diapositives : ordres, réponses, image, rythme.
C_ORDRE, C_REP, C_IMG, C_TOP = "#B513B5", "#4A3FC0", "#12963C", "#00808F"
with open(os.path.join(ASSETS, "ondes.json"), encoding="utf-8") as fh:
    ONDES = json.load(fh)          # signaux réels, voir le champ "source"


def onde(ax, y, vals, nom, col, x0=0, h=0.62, bus=False, bas=False):
    """Une ligne de chronogramme : signal binaire, ou bus avec ses valeurs."""
    ax.text(x0 - 0.25, y + h / 2, nom, fontsize=8, family="DejaVu Sans Mono", ha="right", va="center", color=col, fontweight="bold")
    n = len(vals)
    if not bus:
        xs, ys = [], []
        for t, v in enumerate(vals):
            xs += [x0 + t, x0 + t + 1]
            ys += [y + v * h] * 2
            if v:
                ax.add_patch(Rectangle((x0 + t, y), 1, h, facecolor=col, alpha=0.18, lw=0))
        ax.plot(xs, ys, color=col, lw=1.7, solid_joinstyle="miter")
        return
    t = 0
    while t < n:
        e = t
        while e < n and vals[e] == vals[t]:
            e += 1
        ax.add_patch(Polygon([(x0 + t, y + h / 2), (x0 + t + 0.12, y + h), (x0 + e - 0.12, y + h), (x0 + e, y + h / 2), (x0 + e - 0.12, y), (x0 + t + 0.12, y)],
                             facecolor="white", edgecolor=col, lw=1.3))
        ax.text(x0 + (t + e) / 2, y + h / 2, str(vals[t]), fontsize=7.6 if e - t > 1 or vals[t] < 10 else 6.4, ha="center", va="center", color=INK, fontweight="bold")
        t = e


# ---- a) demander avant de bouger : place libre, puis mur
f, axs = plt.subplots(1, 2, figsize=(8.0, 2.35), gridspec_kw=dict(wspace=0.05, width_ratios=[1.28, 1]))
for a, cle, titre, noms, verdict in ((axs[0], "gauche_oui", "Il y a la place", True, "ordre envoyé, la pièce bouge"),
                                    (axs[1], "gauche_non", "La pièce est contre le mur", False, "aucun ordre, rien ne bouge")):
    w = ONDES[cle]
    a.set_xlim(-5.4 if noms else -0.6, 12.4)
    a.set_ylim(-0.75, 4.75)
    a.axis("off")
    for t in range(13):
        a.plot([t, t], [-0.05, 3.85], color=GRID, lw=0.6, zorder=0)
    for y, k, nom, col in ((3.15, "tick", "TIME_10MS", C_TOP), (2.1, "cml", "CAN_MOVE_LEFT", C_REP), (1.05, "ml", "MOVE_LEFT", C_ORDRE)):
        onde(a, y, w[k], nom if noms else "", col)
    onde(a, 0, w["col"], "colonne" if noms else "", INK, bus=True)
    a.text(0, 4.35, titre, fontsize=9.2, fontweight="bold", color=INK, va="center")
    a.text(6, -0.48, verdict, fontsize=8, color=MUTED, ha="center", va="center")
a = axs[0]
a.annotate("", (8, 4.02), (3, 4.02), arrowprops=dict(arrowstyle="<->", color=MUTED, lw=1))
a.text(8.2, 4.02, "5 cycles = 100 ns", fontsize=7.6, color=MUTED, va="center")
save(f, "ondes_gauche.png")

# ---- b) pose, lignes, score
w = ONDES["lignes"]
n = len(w["tick"])
f, ax = plt.subplots(figsize=(8.4, 2.6))
ax.set_xlim(-5.0, n + 0.3)
ax.set_ylim(-0.1, 6.5)
ax.axis("off")
for t in range(n + 1):
    ax.plot([t, t], [0, 5.9], color=GRID, lw=0.5, zorder=0)
for y, k, nom, col in ((5.05, "tick", "TIME_10MS", C_TOP), (4.2, "cmd", "CAN_MOVE_DOWN", C_REP), (3.35, "mg", "MERGE", C_ORDRE), (1.65, "rr", "REMOVE_ROW", C_ORDRE)):
    onde(ax, y, w[k], nom, col)
onde(ax, 2.5, w["ri"], "ROW_INDEX", INK, bus=True)
onde(ax, 0.6, w["sc"], "SCORE", INK, bus=True)
save(f, "ondes_lignes.png")

# ---- c) deux calques : le terrain et la pièce
JAUNE, CY, VE, MA, OR = "#D9C400", "#00AFC4", "#00A83A", "#C400C4", "#F08000"
TERR = {(0, 5): CY, (0, 4): CY, (1, 5): CY, (2, 5): MA, (3, 5): MA, (2, 4): MA, (3, 4): MA, (4, 5): VE, (5, 5): VE, (5, 4): VE, (6, 4): VE, (7, 5): OR, (8, 5): OR}
PIE = {(3, 1): JAUNE, (4, 1): JAUNE, (5, 1): JAUNE, (4, 2): JAUNE}


def grille(ax, x, y, cols, rows, cells, s=0.2, vide="white"):
    for c in range(cols):
        for r in range(rows):
            ax.add_patch(Rectangle((x + c * s, y - (r + 1) * s), s * 0.94, s * 0.94, facecolor=cells.get((c, r), vide), edgecolor=GRID, lw=0.6))


f, ax = plt.subplots(figsize=(8.2, 1.95))
ax.set_xlim(0, 8.2)
ax.set_ylim(0, 1.95)
ax.set_aspect("equal")
ax.axis("off")
for x, cel, t, st_, col in ((0.1, TERR, "board", "200 cases : les pièces posées", C_REP), (3.1, PIE, "falling_piece", "1 forme et 4 positions", C_ORDRE), (6.1, {**TERR, **PIE}, "CELL_CONTENT", "ce que la vue reçoit", C_IMG)):
    ax.text(x + 1.0, 1.82, t, fontsize=9, fontweight="bold", color=col, ha="center", va="center", family="DejaVu Sans Mono")
    grille(ax, x, 1.62, 10, 6, cel)
    ax.text(x + 1.0, 0.24, st_, fontsize=8, color=MUTED, ha="center", va="center")
ax.text(2.6, 1.02, "+", fontsize=20, fontweight="bold", ha="center", va="center", color=INK)
ax.text(5.6, 1.02, "=", fontsize=20, fontweight="bold", ha="center", va="center", color=INK)
save(f, "calques.png")

# ---- d) balayage VGA
f, ax = plt.subplots(figsize=(6.0, 3.75))
ax.set_xlim(-0.35, 8.35)
ax.set_ylim(5.85, -0.35)
ax.set_aspect("equal")
ax.axis("off")
ax.add_patch(Rectangle((0, 0), 8.0, 5.25, facecolor="#ECEDF2", edgecolor=MUTED, lw=1, ls=(0, (4, 3)), zorder=0))
im = Image.open(os.path.join(ROOT, "docs", "img", "screens", "2_playing.png")).convert("RGB").resize((640, 480), Image.LANCZOS)
ax.add_patch(Rectangle((0, 0), 6.4, 4.8, facecolor="#0B0B14", lw=0, zorder=0.5))
ax.imshow(im, extent=(0, 6.4, 4.8, 0), alpha=0.45, zorder=1)
ax.add_patch(Rectangle((0, 0), 6.4, 4.8, fill=False, edgecolor=INK, lw=1.6, zorder=3))
JA = "#FFE14A"
ys = [0.3, 1.1, 1.9, 2.7, 3.5, 4.3]
for k, y in enumerate(ys):
    ax.add_patch(FancyArrowPatch((0.08, y), (6.36, y), arrowstyle="-|>", mutation_scale=12, lw=2.2, color=JA, shrinkA=0, shrinkB=0, zorder=5))
    if k < len(ys) - 1:
        ax.plot([6.4, 7.3, 0.08], [y, y + 0.06, ys[k + 1]], color=C_ORDRE, lw=1.1, ls=(0, (3, 2)), zorder=4)
ax.plot([6.4, 7.75, 7.75], [ys[-1], ys[-1] + 0.05, 0.12], color=C_TOP, lw=1.5, ls=(0, (3, 2)), zorder=4)
ax.add_patch(FancyArrowPatch((7.75, 0.3), (7.75, 0.05), arrowstyle="-|>", mutation_scale=11, lw=1.5, color=C_TOP, shrinkA=0, shrinkB=0, zorder=4))
ax.text(3.2, 5.03, "zone visible : 640 × 480", fontsize=8.6, ha="center", va="center", color=INK, fontweight="bold")
ax.text(4.0, 5.58, "avec les marges de retour : 800 × 525 pixels à 25 MHz, environ 60 images par seconde", fontsize=7.4, ha="center", va="center", color=MUTED)
ax.text(7.2, 2.55, "HSYNC\nligne\nsuivante", fontsize=7.6, ha="center", va="center", color=C_ORDRE, fontweight="bold", zorder=6, bbox=dict(facecolor="#ECEDF2", edgecolor="none", pad=1.5))
ax.text(7.2, 0.62, "VSYNC\nimage\nsuivante", fontsize=7.6, ha="center", va="center", color=C_TOP, fontweight="bold", zorder=6, bbox=dict(facecolor="#ECEDF2", edgecolor="none", pad=1.5))
save(f, "balayage.png")

# ---- e) du pixel à la case : pixel (75, 50)
f, ax = plt.subplots(figsize=(5.0, 3.55))
ax.set_xlim(-26, 132)
ax.set_ylim(102, -20)
ax.set_aspect("equal")
ax.axis("off")
ax.add_patch(Rectangle((0, 0), 124, 94, facecolor="black", zorder=0))
ax.plot([8, 8, 124], [94, 8, 8], color="#FF2A2A", lw=2)
T_ = {(3, 2), (4, 2), (5, 2), (4, 3)}
for c in range(6):
    for r in range(5):
        x, y = 8 + 20 * c, 8 + 20 * r
        if x + 20 > 130 or y + 20 > 110:
            continue
        w_, h_ = min(19, 124 - x - 1), min(19, 94 - y - 1)
        if w_ > 0 and h_ > 0:
            ax.add_patch(Rectangle((x + 1, y + 1), w_ - 0.6, h_ - 0.6, facecolor="#FFFF00" if (c, r) in T_ else "#1C1C26", edgecolor="#3A3A48", lw=0.5))
for c in range(6):
    ax.text(8 + 20 * c + 10, 3.2, str(c), fontsize=8, color="white", ha="center", va="center")
for r in range(4):
    ax.text(3.6, 8 + 20 * r + 10, str(r), fontsize=8, color="white", ha="center", va="center")
ax.text(66, -13, "colonne = 3", fontsize=9, color=C_IMG, fontweight="bold", ha="center", va="center")
ax.text(66, -5, "x = 75", fontsize=8.4, color=INK, ha="center", va="center")
ax.text(-3, 50, "y = 50", fontsize=8.4, color=INK, ha="right", va="center")
ax.text(-3, 59, "ligne = 2", fontsize=9, color=C_IMG, fontweight="bold", ha="right", va="center")
ax.plot([75, 75], [0, 50], color="#FF8A3C", lw=1.4, ls=(0, (3, 2)), zorder=6)
ax.plot([0, 75], [50, 50], color="#FF8A3C", lw=1.4, ls=(0, (3, 2)), zorder=6)
ax.add_patch(Circle((75, 50), 2.4, facecolor="#FF5A00", edgecolor="white", lw=1.2, zorder=7))
save(f, "pixel_case.png")

# ---- f) suppression d'une ligne
f, ax = plt.subplots(figsize=(4.6, 1.45))
ax.set_xlim(0, 4.6)
ax.set_ylim(0, 1.45)
ax.set_aspect("equal")
ax.axis("off")
haut = {(1, 1): CY, (0, 2): CY, (1, 2): CY, (2, 2): VE, (6, 2): OR, (7, 2): OR}
plein = {(c, 3): (MA if c < 4 else JAUNE if c < 7 else VE) for c in range(10)}
grille(ax, 0.05, 1.0, 10, 4, {**haut, **plein}, s=0.18)
ax.add_patch(Rectangle((0.03, 0.27), 1.83, 0.2, fill=False, edgecolor=C_ORDRE, lw=2, zorder=5))
grille(ax, 2.75, 1.0, 10, 4, {(c, r + 1): v for (c, r), v in haut.items()}, s=0.18)
ax.add_patch(FancyArrowPatch((2.0, 0.62), (2.62, 0.62), arrowstyle="-|>", mutation_scale=12, lw=1.6, color=C_ORDRE, shrinkA=0, shrinkB=0))
ax.text(0.95, 1.22, "ligne pleine", fontsize=8.4, ha="center", va="center", color=INK, fontweight="bold")
ax.text(3.65, 1.22, "un cycle plus tard", fontsize=8.4, ha="center", va="center", color=INK, fontweight="bold")
save(f, "ligne.png")

for n in ("2_playing", "5_game_over", "6_pause"):      # terrain et panneau seulement, pour les diapositives
    Image.open(os.path.join(ROOT, "docs", "img", "screens", n + ".png")).convert("RGB").crop((0, 0, 660, 832)).save(
        os.path.join(OUT, n + "_c.png"))

# ================================================================ 14. mesures sur la manette réelle
# mesures.json : fronts relevés sur les captures de l'analyseur logique et de l'oscilloscope (champ "source").
with open(os.path.join(ASSETS, "mesures.json"), encoding="utf-8") as fh:
    MES = json.load(fh)
PHOTOS = os.path.join(ROOT, "docs", "img", "board")
BOUTONS = ["Gauche", "Droite", "Bas", "Drop", "Rotation", "Hold", "Start", "Réserve"]


def trace(ax, fronts, avant, y, h, col, lw, t0=-1, t1=18):
    """Signal binaire tracé d'après ses fronts [instant en µs, niveau]."""
    xs, ys, v = [t0], [y + avant * h], avant
    for t, n in fronts:
        xs += [t, t]
        ys += [y + v * h, y + n * h]
        v = n
    ax.plot(xs + [t1], ys + [y + v * h], color=col, lw=lw, solid_joinstyle="miter", zorder=3)


def axe_us(ax, y, fs):
    ax.plot([0, 18], [y, y], color=MUTED, lw=0.8)
    for t in range(0, 19, 2):
        ax.plot([t, t], [y, y - 0.08], color=MUTED, lw=0.8)
        ax.text(t, y - 0.3, str(t), fontsize=fs, ha="center", va="center", color=MUTED)
    ax.text(18.8, y - 0.3, "µs", fontsize=fs, color=MUTED, va="center")


# ---- a) diapositive : Gauche appuyé, mesuré
f, ax = plt.subplots(figsize=(10.5 * K, 4.4 * K))
ax.axis("off")
ax.set_xlim(-3.6, 19.8)
ax.set_ylim(-0.75, 4.6)
for k in range(8):
    ax.add_patch(Rectangle((2 * k, -0.1), 2, 4.05, facecolor="#F6F6FC" if k % 2 == 0 else "white", edgecolor="none"))
    ax.text(2 * k + 1, 4.28, f"D{7 - k}", fontsize=8, ha="center", fontweight="bold", color=ACC)
    ax.text(2 * k + 1, 4.02, BOUTONS[k], fontsize=6.3, ha="center", color=MUTED)
m = MES["lectures"]["Gauche"]
trace(ax, m["load"], 1, 3.0, 0.7, INK, 1.5)
trace(ax, m["clk"], 0, 1.75, 0.7, INK, 1.5)
trace(ax, m["data"], 1, 0.45, 0.7, RED, 1.8)
ax.add_patch(Rectangle((16.25, 0.4), 1.9, 0.85, facecolor="white", alpha=0.72, edgecolor="none", zorder=4))
ax.text(17.2, 0.72, "non lu", fontsize=6.6, color=MUTED, ha="center", va="center", zorder=5)
for k in range(8):
    ax.plot([2 * k + 1.96] * 2, [0.28, 1.35], color=ACC, lw=0.9, ls=":")
    ax.text(2 * k + 1.96, 0.1, "↑", fontsize=8, ha="center", va="center", color=ACC)
for y, n in ((3.35, "LOAD_N"), (2.1, "CLK"), (0.8, "DATA")):
    ax.text(-1.2, y, n, fontsize=7.4, ha="right", va="center", family="DejaVu Sans Mono", color=INK)
axe_us(ax, -0.18, 7.4)
ax.text(-1.25, 0.1, "lecture", fontsize=6.8, ha="right", va="center", color=ACC)
save(f, "chrono_gauche.png")

# ---- b) les huit boutons, un par un
f, ax = plt.subplots(figsize=(10.5 * K, 7.0 * K))
ax.axis("off")
ax.set_xlim(-4.3, 19.6)
ax.set_ylim(-0.6, 11.3)
for k in range(8):
    ax.add_patch(Rectangle((2 * k, 0), 2, 10.75, facecolor="#F6F6FC" if k % 2 == 0 else "white", edgecolor="none", zorder=0))
    ax.text(2 * k + 1, 11.0, f"D{7 - k}", fontsize=7.6, ha="center", va="center", fontweight="bold", color=ACC)
m = MES["lectures"]["Gauche"]
trace(ax, m["load"], 1, 9.85, 0.68, INK, 1.2)
trace(ax, m["clk"], 0, 8.75, 0.68, INK, 1.2)
for y, n in ((10.19, "LOAD_N"), (9.09, "CLK")):
    ax.text(-1.2, y, n, fontsize=7, ha="right", va="center", family="DejaVu Sans Mono", color=INK)
for k, b in enumerate(BOUTONS):
    y = 7.45 - k
    ax.add_patch(Rectangle((2 * k, y), 2, 0.68, facecolor="#F3CFC9", edgecolor="none", zorder=1))
    trace(ax, MES["lectures"][b]["data"], 1, y, 0.68, RED, 1.4)
    ax.text(-1.2, y + 0.34, b, fontsize=7.2, ha="right", va="center", color=INK)
ax.add_patch(Rectangle((16.3, 0.3), 1.8, 8.0, facecolor="white", alpha=0.72, edgecolor="none", zorder=4))
ax.text(18.9, 4.3, "après 16 µs : non lu", fontsize=6.8, color=MUTED, ha="center", va="center", rotation=90, zorder=5)
ax.text(-4.25, 4.3, "DATA, bouton appuyé", fontsize=6.8, color=MUTED, ha="center", va="center", rotation=90)
axe_us(ax, 0.12, 6.8)
save(f, "releve_data.png")

# ---- c) filtre RC : mesure et calcul
rc = MES["rc"]
f, ax = plt.subplots(figsize=(10.4 * K, 4.4 * K))
t = np.linspace(0, 40, 300)
ax.plot(t, rc["v_repos"] * (1 - np.exp(-t / 10.0)), color=BAR, lw=2, label="calcul : R1 × C = 10 ms", zorder=2)
pts = [p for r in rc["relachements"] for p in r if -4 <= p[0] <= 40]
ax.plot([p[0] for p in pts], [p[1] for p in pts], "o", color="#F47230", ms=3.6, mec="white", mew=0.5, label="mesure : 9 relâchements", zorder=3)
d = rc["delai_ms"]
ax.axvspan(min(d), max(d), color="#00A3B8", alpha=0.16, lw=0, label="sortie du 74HC14 : bascule", zorder=1)
ax.set_ylim(-0.1, 3.6)
ax.set_xlim(-4, 40)
ax.set_xlabel("temps depuis le relâchement (ms)", fontsize=7)
ax.set_ylabel("nœud RC (V)", fontsize=7)
ax.grid(color=GRID, lw=0.6)
ax.tick_params(labelsize=6.8, colors=MUTED, length=0)
for s_ in ("top", "right"):
    ax.spines[s_].set_visible(False)
for s_ in ("left", "bottom"):
    ax.spines[s_].set_color(GRID)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.1f}".replace(".", ","))
ax.legend(fontsize=7, loc="lower right", frameon=False)
save(f, "rc_mesure.png")

# ---- d) captures brutes
f, ax = plt.subplots(figsize=(10.5 * K, 2.6 * K))
ax.imshow(Image.open(os.path.join(ASSETS, "analyseur_clk.png")).convert("RGB").filter(ImageFilter.MaxFilter(3)), aspect="auto")
for y, n in ((72, "CLK"), (195, "LOAD"), (319, "DATA")):
    ax.add_patch(Rectangle((14, y - 26), 112, 52, facecolor="#1B1B1B", edgecolor="none"))
    ax.text(70, y, n, color="white", fontsize=6.8, ha="center", va="center", fontweight="bold")
ax.axis("off")
save(f, "analyseur_brut.png")
f, ax = plt.subplots(figsize=(10.5 * K, 4.6 * K))
ax.imshow(Image.open(os.path.join(ASSETS, "scope_rc.png")).convert("RGB").filter(ImageFilter.MaxFilter(3)), aspect="auto")
for y, n, c in ((120, "nœud RC", "#FFFF40"), (455, "sortie du 74HC14", "#40FFFF")):
    ax.text(20, y, n, color=c, fontsize=7, va="center", fontweight="bold", bbox=dict(facecolor="black", edgecolor="none", pad=1.5))
ax.axis("off")
save(f, "scope_rc_brut.png")

# ---- e) photos annotées
def photo(nom, sortie, w, notes):
    im = Image.open(os.path.join(PHOTOS, nom)).convert("RGB")
    f, ax = plt.subplots(figsize=(w * K, w * K * im.height / im.width))
    f.subplots_adjust(0, 0, 1, 1)
    ax.imshow(im)
    ax.axis("off")
    for txt, (x, y), cible in notes:
        if cible:
            ax.annotate("", cible, (x, y), arrowprops=dict(arrowstyle="-|>", color="#F47230", lw=1.6, shrinkA=6, shrinkB=0))
        ax.text(x, y, txt, fontsize=7.8, fontweight="bold", color=INK, ha="center", va="center", bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#F47230", lw=1))
    f.savefig(os.path.join(OUT, sortie), dpi=300, facecolor="white")
    plt.close(f)


photo("manette_boutons.jpg", "photo_boutons.png", 10.5,
      [(b, (x, 322), None) for b, x in zip(BOUTONS, (147, 241, 337, 427, 523, 614, 706, 800))] + [("SW15 en haut", (330, 430), (178, 512))])
photo("manette_arriere.jpg", "photo_arriere.png", 10.5,
      [("3 × 100 nF", (700, 430), (745, 325)), ("3 × 220 Ω", (560, 345), (478, 270)), ("vers GPIO_0", (150, 60), (60, 110)), ("VGA", (480, 515), (420, 500)),
       ("2 × 74HC14, 1 × 74HC165", (760, 190), None)])
for nom in ("ecran_partie", "ecran_game_over", "ecran_mire", "analyseur_logique", "manette_ensemble"):
    Image.open(os.path.join(PHOTOS, nom + ".jpg")).convert("RGB").save(os.path.join(OUT, nom + ".png"))
print("figures ok")
