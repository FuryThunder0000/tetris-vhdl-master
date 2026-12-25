"""Diagrammes d'états du projet Tetris_DE2_70 (PNG, 300 dpi).

Usage: python etats_fig.py <dossier_sortie>
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"

INK = "#222222"
MUTED = "#5F6368"
EDGE = "#3B2F9E"      # violet (Controller)
FILL = "#ECEBFB"
VEDGE = "#17603F"     # vert (vidéo)
VFILL = "#E3F3EC"
GEDGE = "#6B6457"     # gris (infra)
GFILL = "#F0EEE8"
OUTC = "#8B1A1A"      # sorties


def fig(w, h):
    f, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return f, ax


def state(ax, x, y, name, sub=None, w=2.0, h=0.82, edge=EDGE, fill=FILL, bold=True, fs=10.5,
          double=False):
    box = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.22",
                         linewidth=1.6, edgecolor=edge, facecolor=fill, zorder=3)
    ax.add_patch(box)
    if double:
        ax.add_patch(FancyBboxPatch((x - w / 2 + 0.06, y - h / 2 + 0.06), w - 0.12, h - 0.12,
                                    boxstyle="round,pad=0,rounding_size=0.18", linewidth=0.9,
                                    edgecolor=edge, facecolor="none", zorder=4))
    if sub:
        ax.text(x, y + 0.13, name, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color=edge, zorder=5)
        ax.text(x, y - 0.17, sub, ha="center", va="center", fontsize=7.6, color=MUTED, zorder=5)
    else:
        ax.text(x, y, name, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color=edge, zorder=5)
    box.center = (x, y)
    box.size = (w, h)
    return box


def arrow(ax, a, b, rad=0.0, color=INK, lw=1.3, style="-|>", ls="-"):
    p = FancyArrowPatch(a.center if hasattr(a, "center") else a,
                        b.center if hasattr(b, "center") else b,
                        patchA=a if hasattr(a, "center") else None,
                        patchB=b if hasattr(b, "center") else None,
                        connectionstyle=f"arc3,rad={rad}", arrowstyle=style, mutation_scale=13,
                        linewidth=lw, color=color, shrinkA=1, shrinkB=1, zorder=2, linestyle=ls)
    ax.add_patch(p)
    return p


def loop(ax, box, side="top", color=INK, span=0.32, rad=1.9):
    x, y = box.center
    w, h = box.size
    if side == "top":
        a, b = (x - span, y + h / 2), (x + span, y + h / 2)
        r = -rad
    elif side == "bottom":
        a, b = (x + span, y - h / 2), (x - span, y - h / 2)
        r = -rad
    elif side == "right":
        a, b = (x + w / 2, y + span * 0.6), (x + w / 2, y - span * 0.6)
        r = -rad
    else:  # left
        a, b = (x - w / 2, y - span * 0.6), (x - w / 2, y + span * 0.6)
        r = -rad
    ax.add_patch(FancyArrowPatch(a, b, connectionstyle=f"arc3,rad={r}", arrowstyle="-|>",
                                 mutation_scale=12, linewidth=1.2, color=color, zorder=2))


def label(ax, x, y, cond, out=None, ha="center", fs=8.2):
    """Condition (noir) et, en dessous, les sorties (rouge foncé)."""
    kw = dict(ha=ha, va="center", zorder=6,
              bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none", alpha=0.92))
    if out:
        ax.text(x, y + 0.11, cond, fontsize=fs, color=INK, **kw)
        ax.text(x, y - 0.13, out, fontsize=fs - 0.2, color=OUTC, **kw)
    else:
        ax.text(x, y, cond, fontsize=fs, color=INK, **kw)


def lines(ax, x, y, items, ha="center", fs=7.6, step=0.235):
    """Bloc de lignes [(texte, couleur), ...] centré verticalement sur y."""
    n = len(items)
    top = y + (n - 1) * step / 2
    for k, (t, c) in enumerate(items):
        ax.text(x, top - k * step, t, fontsize=fs, color=c, ha=ha, va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none", alpha=0.95))


def reset(ax, box, side="left", length=0.75, text="RESET_N = 0"):
    x, y = box.center
    w, h = box.size
    if side == "left":
        start, end = (x - w / 2 - length, y), (x - w / 2, y)
        tx, ty, ha = start[0], y + 0.27, "center"
    else:  # top
        start, end = (x, y + h / 2 + length), (x, y + h / 2)
        tx, ty, ha = x + 0.12, start[1], "left"
    ax.add_patch(Circle(start, 0.07, color=INK, zorder=4))
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=12, linewidth=1.3,
                                 color=INK, shrinkA=3, shrinkB=1, zorder=2))
    ax.text(tx, ty, text, fontsize=7.8, color=MUTED, ha=ha, va="center")


def save(f, name):
    f.savefig(os.path.join(OUT, name), dpi=300, bbox_inches="tight", pad_inches=0.06)
    plt.close(f)


# ===================================================================== 1. game_state
f, ax = fig(12.2, 8.75)
K, R = INK, OUTC
ax.add_patch(FancyBboxPatch((0.3, 2.65), 7.9, 5.8, boxstyle="round,pad=0,rounding_size=0.3",
                            linewidth=1.6, edgecolor=EDGE, facecolor="#F7F6FE", zorder=1))
ax.text(0.55, 8.18, "ST_PLAYING", fontsize=11.5, fontweight="bold", color=EDGE, ha="left", va="center")
ax.text(8.0, 8.18, "2 sous-états, codés par la bascule spawn_check", fontsize=7.8, color=MUTED,
        ha="right", va="center")

jeu = state(ax, 2.5, 5.45, "JEU", "spawn_check = 0", w=2.0, h=0.86)
att = state(ax, 6.55, 5.45, "TEST_APPARITION", "spawn_check = 1", w=2.5, h=0.86)
go = state(ax, 10.6, 6.6, "ST_GAME_OVER", "GAME_OVER = 1", w=2.45, h=0.86)
rs = state(ax, 10.6, 4.1, "ST_RESTART", "dure 1 cycle", w=2.45, h=0.86)
dr = state(ax, 2.5, 1.2, "ST_DROP", "chute directe", w=2.0, h=0.86)
dw = state(ax, 6.55, 1.2, "ST_DROP_WAIT", "1 cycle", w=2.2, h=0.86)
pa = state(ax, 10.6, 1.2, "ST_PAUSED", "PAUSED = 1", w=2.45, h=0.86)

reset(ax, jeu, side="left", length=0.85, text="RESET_N = 0")

loop(ax, jeu, "top", rad=1.6, span=0.42)
lines(ax, 2.5, 7.52, [("move_piece_down · CAN_MOVE_DOWN", K), ("/ MOVE_DOWN", R),
                      ("action_time · appui · CAN_*", K), ("/ ROTATE, MOVE_LEFT ou MOVE_RIGHT", R)])

arrow(ax, jeu, att, rad=-0.30)
lines(ax, 4.62, 6.42, [("move_piece_down · ¬CAN_MOVE_DOWN", K), ("/ MERGE, NEW_PIECE, row_check_req", R),
                       ("action_time · garder · ¬hold_used", K), ("/ NEW_PIECE", R)])
arrow(ax, att, jeu, rad=-0.26)
lines(ax, 4.62, 4.62, [("TIME_10MS · IDLE · CAN_MOVE_DOWN", K), ("· ¬PIECE_OVERLAPS", K)])

loop(ax, att, "top", rad=1.6, span=0.42)
lines(ax, 6.6, 7.2, [("sinon : rien", K), ("(la pièce neuve ne bouge pas)", MUTED)])

arrow(ax, att, go, rad=-0.12)
lines(ax, 9.3, 7.55, [("TIME_10MS · IDLE", K), ("· (¬CAN_MOVE_DOWN", K), ("ou PIECE_OVERLAPS)", K)])

loop(ax, go, "top", rad=1.6, span=0.42)
ax.text(10.6, 7.98, "sinon", fontsize=7.6, color=K, ha="center", va="center")

arrow(ax, go, rs)
lines(ax, 10.5, 5.35, [("↑ any_button", K), ("/ CLEAR", R)], ha="right")

arrow(ax, rs, att, rad=-0.16)
lines(ax, 8.85, 4.78, [("1 (cycle suivant)", K), ("/ NEW_PIECE", R)])

arrow(ax, jeu, dr)
lines(ax, 2.38, 3.35, [("action_time · drop,", K), ("aucun autre ordre à donner", K)])
arrow(ax, dr, dw, rad=-0.24)
lines(ax, 4.5, 1.93, [("CAN_MOVE_DOWN", K), ("/ MOVE_DOWN", R)])
arrow(ax, dw, dr, rad=-0.24)
lines(ax, 4.5, 0.52, [("1 (cycle suivant)", K)])
arrow(ax, dr, att, rad=0.10)
lines(ax, 5.35, 3.35, [("¬CAN_MOVE_DOWN", K), ("/ MERGE, NEW_PIECE, row_check_req", R)])

ax.add_patch(FancyArrowPatch((8.2, 3.05), (9.95, 1.65), arrowstyle="-|>", mutation_scale=13,
                             linewidth=1.3, color=INK, shrinkA=0, shrinkB=0, zorder=2))
ax.add_patch(FancyArrowPatch((9.37, 1.25), (7.75, 2.63), arrowstyle="-|>", mutation_scale=13,
                             linewidth=1.3, color=INK, shrinkA=0, shrinkB=0, zorder=2))
lines(ax, 10.7, 2.75, [("↑ start", K), ("(depuis JEU ou TEST_APPARITION)", MUTED)])
lines(ax, 8.62, 0.5, [("↑ start ou ¬GAMEPAD_ON", K), ("(même sous-état qu'avant)", MUTED)])

ax.text(0.3, 0.1, "IDLE : row_check_state = IDLE     ·  ET     ¬  NON     ↑ : front montant (nouvel appui)     "
        "garder, drop : appui mémorisé (hold_pending, drop_pending)     en rouge : sorties (1 cycle)",
        fontsize=7.4, color=MUTED, ha="left", va="center")
save(f, "fsm_game.png")

# ===================================================================== 2. row_check
f, ax = fig(10.4, 4.1)
idle = state(ax, 1.55, 1.95, "IDLE", "attente", w=1.7)
chk = state(ax, 5.2, 1.95, "CHECKING_ROW", "ROW_INDEX = compteur", w=2.5)
wt = state(ax, 8.85, 1.95, "WAIT_ROW_REMOVAL", "1 cycle", w=2.6)
reset(ax, idle, side="top", length=0.55, text="RESET_N = 0")

loop(ax, idle, "left", rad=2.1, span=0.45)
label(ax, 0.62, 2.75, "¬row_check_req", ha="right", fs=7.6)

arrow(ax, idle, chk, rad=0.0)
label(ax, 3.37, 2.45, "row_check_req", "/ compteur ← 19", fs=7.6)

loop(ax, chk, "top", rad=1.9, span=0.45)
lines(ax, 5.2, 3.62, [("¬ROW_IS_COMPLETE · compteur ≠ 0", INK), ("/ compteur ← compteur − 1 (ligne du dessus)", OUTC)])

arrow(ax, chk, wt, rad=-0.3)
label(ax, 7.05, 2.78, "ROW_IS_COMPLETE", "/ REMOVE_ROW", fs=7.6)
arrow(ax, wt, chk, rad=-0.3)
lines(ax, 7.05, 1.1, [("1", INK), ("(même ligne, revérifiée)", MUTED)])

arrow(ax, chk, idle, rad=-0.45)
lines(ax, 3.3, 0.5, [("¬ROW_IS_COMPLETE · compteur = 0", INK), ("(ligne 0 vérifiée : fin)", MUTED)])
save(f, "fsm_rowcheck.png")

# ===================================================================== 3. VGA phases
f, ax = fig(10.4, 5.5)


def phase_ring(y, title, items, advance, edge=VEDGE, fill=VFILL):
    ax.text(0.2, y + 1.05, title, fontsize=10, fontweight="bold", color=edge, ha="left", va="center")
    xs = [1.45, 3.95, 6.45, 8.95]
    boxes = []
    for x, (name, rng, out) in zip(xs, items):
        b = state(ax, x, y, name, rng, w=2.15, h=0.82, edge=edge, fill=fill, fs=9.5)
        ax.text(x, y + 0.6, out, fontsize=7.4, color=OUTC, ha="center", va="center")
        boxes.append(b)
    for a, b in zip(boxes, boxes[1:]):
        arrow(ax, a, b)
    p = FancyArrowPatch((boxes[-1].center[0], y - 0.41), (boxes[0].center[0], y - 0.41),
                        connectionstyle="arc3,rad=-0.06", arrowstyle="-|>", mutation_scale=12,
                        linewidth=1.2, color=INK, zorder=2)
    ax.add_patch(p)
    ax.text(5.2, y - 1.1, advance, fontsize=7.4, color=MUTED, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none"))
    return boxes


phase_ring(3.95, "Horizontal : h_count (0 à 799), avance à chaque pixel_tick",
           [("VISIBLE", "x = 0 … 639 (640)", "ACTIVE = 1 si ligne visible"),
            ("FRONT PORCH", "x = 640 … 655 (16)", "ACTIVE = 0"),
            ("SYNCHRO", "x = 656 … 751 (96)", "H_SYNC = 0, ACTIVE = 0"),
            ("BACK PORCH", "x = 752 … 799 (48)", "ACTIVE = 0")],
           "fin de ligne : h_count = 799 → 0 (et v_count avance d'une ligne)")
phase_ring(1.25, "Vertical : v_count (0 à 524), avance à la fin de chaque ligne",
           [("VISIBLE", "y = 0 … 479 (480)", "ACTIVE = 1 si x visible"),
            ("FRONT PORCH", "y = 480 … 489 (10)", "ACTIVE = 0"),
            ("SYNCHRO", "y = 490 … 491 (2)", "V_SYNC = 0, ACTIVE = 0"),
            ("BACK PORCH", "y = 492 … 524 (33)", "ACTIVE = 0")],
           "fin d'image : v_count = 524 → 0")
save(f, "fsm_vga.png")

# ===================================================================== 4. compteur modulo N
f, ax = fig(10.4, 2.9)
names = [("N − 1", "rechargement"), ("N − 2", ""), ("…", ""), ("1", ""), ("0", "sortie")]
xs = [1.2, 3.25, 5.2, 7.15, 9.2]
bs = []
for x, (n, s) in zip(xs, names):
    bs.append(state(ax, x, 1.45, n, s if s else None, w=1.45, h=0.75, edge=GEDGE, fill=GFILL, fs=10.5))
for a, b in zip(bs, bs[1:]):
    arrow(ax, a, b)
    label(ax, (a.center[0] + b.center[0]) / 2, 1.72, "EN", fs=7.4)
p = FancyArrowPatch((9.2, 1.08), (1.2, 1.08), connectionstyle="arc3,rad=-0.16", arrowstyle="-|>",
                    mutation_scale=12, linewidth=1.25, color=INK, zorder=2)
ax.add_patch(p)
label(ax, 5.2, 0.25, "EN", "/ impulsion de sortie (1 cycle) et compteur ← N − 1", fs=7.8)
for b in bs:
    loop(ax, b, "top", rad=1.8, span=0.25)
ax.text(5.2, 2.65, "sans EN, chaque état reste sur place (boucles du haut)", fontsize=7.4,
        color=MUTED, ha="center", va="center")
save(f, "fsm_counter.png")

# ===================================================================== 5. View : h_cell
f, ax = fig(10.4, 2.9)
items = [("HORS", "h_cell = 11", 1.0), ("COLONNE 0", "h_sub 0…19", 3.05), ("…", None, 4.85),
         ("COLONNE 9", "h_sub 0…19", 6.65), ("BORDURE", "h_cell = 10", 8.85)]
bs = []
for n, s, x in items:
    bs.append(state(ax, x, 1.5, n, s, w=1.7 if n != "…" else 0.9, h=0.78, edge=VEDGE, fill=VFILL,
                    fs=9.5))
arrow(ax, bs[0], bs[1])
label(ax, 2.02, 2.17, "PIXEL_X = 7", fs=7.4)
arrow(ax, bs[1], bs[2])
label(ax, 4.0, 2.17, "h_sub = 19", fs=7.4)
arrow(ax, bs[2], bs[3])
label(ax, 5.72, 2.17, "h_sub = 19", fs=7.4)
arrow(ax, bs[3], bs[4])
label(ax, 7.75, 2.17, "h_sub = 19", fs=7.4)
p = FancyArrowPatch((8.85, 1.11), (1.0, 1.11), connectionstyle="arc3,rad=-0.15", arrowstyle="-|>",
                    mutation_scale=12, linewidth=1.25, color=INK, zorder=2)
ax.add_patch(p)
label(ax, 4.9, 0.28, "h_sub = 0 (1 pixel de bordure, x = 208) → h_cell = 11", fs=7.6)
loop(ax, bs[0], "top", rad=1.8, span=0.3)
ax.text(1.0, 2.55, "PIXEL_X ≠ 7", fontsize=7.4, color=INK, ha="center", va="center")
ax.text(5.9, 2.72, "chaque transition a lieu sur pixel_tick ; dans une colonne, h_sub compte 0 → 19",
        fontsize=7.4, color=MUTED, ha="center", va="center")
save(f, "fsm_view.png")

# ===================================================================== 6. LFSR
f, ax = fig(10.4, 3.1)
seq = ["ACE1", "59C3", "B387", "670F", "CE1E", "…"]
xs = [1.0, 2.75, 4.5, 6.25, 8.0, 9.55]
bs = []
for s, x in zip(seq, xs):
    bs.append(state(ax, x, 1.75, s, None, w=1.35 if s != "…" else 0.7, h=0.66, edge=EDGE,
                    fill=FILL, fs=10))
for a, b in zip(bs, bs[1:]):
    arrow(ax, a, b)
p = FancyArrowPatch((9.55, 1.42), (1.0, 1.42), connectionstyle="arc3,rad=-0.08", arrowstyle="-|>",
                    mutation_scale=12, linewidth=1.25, color=INK, zorder=2)
ax.add_patch(p)
label(ax, 5.3, 0.48, "après 65 535 fronts d'horloge : retour à ACE1 (tous les états non nuls, une fois chacun)",
      fs=7.6)
reset(ax, bs[0], side="top", length=0.5, text="RESET_N = 0 : lfsr ← SEED (ACE1)")
z = state(ax, 9.35, 2.65, "0000", "inaccessible", w=1.3, h=0.62, edge="#9A9A9A", fill="#F4F4F4", fs=9)
loop(ax, z, "left", rad=2.0, span=0.4, color="#9A9A9A")
ax.text(5.3, 0.16, "chaque front de CLOCK_50 : décalage à gauche, bit entrant = b15 ⊕ b13 ⊕ b12 ⊕ b10",
        fontsize=7.6, color=MUTED, ha="center", va="center")
save(f, "fsm_lfsr.png")

# ===================================================================== 7. Shift_Reader
f, ax = fig(11.2, 3.9)
b1 = state(ax, 2.0, 1.9, "IDLE", "LOAD_N = 1, CLK = 0", w=1.9, edge=GEDGE, fill=GFILL)
b2 = state(ax, 4.75, 1.9, "LOAD", "LOAD_N = 0", w=1.7, edge=GEDGE, fill=GFILL)
b3 = state(ax, 7.3, 1.9, "SAMPLE", "CLK = 0", w=1.7, edge=GEDGE, fill=GFILL)
b4 = state(ax, 10.0, 1.9, "SHIFT", "CLK = 1", w=1.7, edge=GEDGE, fill=GFILL)
reset(ax, b1, side="top", length=0.55, text="RESET_N = 0")
loop(ax, b1, "left", rad=2.1, span=0.45)
label(ax, 0.95, 2.72, "scan_counter ≠ 0", ha="center", fs=7.4)
arrow(ax, b1, b2)
label(ax, 3.42, 2.52, "scan_counter = 0", fs=7.4)
arrow(ax, b2, b3)
label(ax, 6.02, 2.2, "1", fs=7.6)
arrow(ax, b3, b4, rad=-0.3)
lines(ax, 8.65, 2.72, [("1", INK), ("/ bits ← DATA & bits(7..1)", OUTC)])
arrow(ax, b4, b3, rad=-0.3)
lines(ax, 8.65, 1.08, [("bit_index ≠ 7", INK), ("/ bit_index + 1", OUTC)])
ax.plot([10.0, 10.0, 2.0], [1.49, 0.42, 0.42], color=INK, lw=1.3, zorder=2)
ax.add_patch(FancyArrowPatch((2.0, 0.41), (2.0, 1.49), arrowstyle="-|>", mutation_scale=13, linewidth=1.3,
                             color=INK, shrinkA=0, shrinkB=0, zorder=2))
lines(ax, 6.0, 0.42, [("bit_index = 7", INK), ("/ BUTTONS ← bits (les 8 boutons ensemble)", OUTC)])
ax.text(6.0, 3.6, "chaque transition a lieu sur step (toutes les 1 µs) ; une lecture complète : 1 + 16 pas, "
        "toutes les 1 ms", fontsize=7.8, color=MUTED, ha="center", va="center")
save(f, "fsm_shift.png")

# ===================================================================== 8. Auto_Repeat
f, ax = fig(10.4, 3.7)
b1 = state(ax, 1.6, 1.75, "RELEASED", "bouton relâché", w=2.0, edge=GEDGE, fill=GFILL)
b2 = state(ax, 5.3, 1.75, "WAIT_DELAY", "ticks_left : 19 → 0", w=2.2, edge=GEDGE, fill=GFILL)
b3 = state(ax, 9.0, 1.75, "REPEATING", "ticks_left : 4 → 0", w=2.2, edge=GEDGE, fill=GFILL)
reset(ax, b1, side="top", length=0.55, text="RESET_N = 0")
arrow(ax, b1, b2)
lines(ax, 3.4, 2.45, [("HELD", INK), ("/ PULSE, ticks_left ← 19", OUTC)])
arrow(ax, b2, b3)
lines(ax, 7.15, 2.5, [("TIME_10MS · ticks_left = 0", INK), ("/ PULSE, ticks_left ← 4", OUTC)])
loop(ax, b3, "top", rad=1.7, span=0.42)
lines(ax, 9.0, 3.3, [("TIME_10MS / ticks_left − 1", INK), ("à 0 : PULSE, ticks_left ← 4", OUTC)])
loop(ax, b2, "top", rad=1.7, span=0.42)
lines(ax, 5.3, 3.3, [("TIME_10MS · ticks_left ≠ 0", INK), ("/ ticks_left − 1", OUTC)])
arrow(ax, b2, b1, rad=-0.32)
lines(ax, 3.4, 1.05, [("¬HELD", INK)])
ax.plot([9.0, 9.0, 1.6], [1.34, 0.35, 0.35], color=INK, lw=1.3, zorder=2)
ax.add_patch(FancyArrowPatch((1.6, 0.34), (1.6, 1.34), arrowstyle="-|>", mutation_scale=13, linewidth=1.3,
                             color=INK, shrinkA=0, shrinkB=0, zorder=2))
lines(ax, 5.3, 0.35, [("¬HELD", INK)])
save(f, "fsm_repeat.png")

print("ok")
