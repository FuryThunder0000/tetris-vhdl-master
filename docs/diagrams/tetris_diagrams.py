"""Tetris_DE2_70 : schéma des signaux et diagrammes d'états par bloc (PDF, A4 paysage).

Usage : python docs/diagrams/tetris_diagrams.py docs/Tetris_Diagrams.pdf

Tout est dessiné à l'échelle réelle : les coordonnées sont en pouces sur une page
A4 paysage (11,69 x 8,27 in) et les tailles de police en points imprimés.
Sortie vectorielle, polices TrueType incorporées (pdf.fonttype = 42).
Seule dépendance : matplotlib.
"""
import sys
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["font.family"] = "DejaVu Sans"

PAGE_W, PAGE_H = 11.69, 8.27
MARGIN = 0.5                     # 12,7 mm
MIN_PT = 8.0
MONO = "DejaVu Sans Mono"

INK = "#1F1F1F"
MUTED = "#555B63"
FAM = {   # remplissage, bordure, texte
    "jeu":     ("#ECEAFB", "#5B4FC4", "#33288F"),
    "video":   ("#DDF2EF", "#17897A", "#0E5E54"),
    "support": ("#EFEEEA", "#7F7A70", "#45413A"),
    "carte":   ("#FFFFFF", "#6B6B6B", "#2B2B2B"),
}
OWNER = {"Siham": "video", "Anir": "jeu", "Sarah": "jeu", "Kabirou": "support"}

TOTAL_PAGES = 11
pdf = None
page_no = 0


# ---------------------------------------------------------------------------- outils
def new_page(title, subtitle=None, family=None, owner=None):
    global page_no
    page_no += 1
    fig = plt.figure(figsize=(PAGE_W, PAGE_H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, PAGE_W)
    ax.set_ylim(0, PAGE_H)
    ax.axis("off")
    if family:
        fill, edge, txt = FAM[family]
        ax.add_patch(Rectangle((MARGIN, 7.42), PAGE_W - 2 * MARGIN, 0.36, facecolor=fill,
                               edgecolor=edge, linewidth=1.0))
        ax.text(MARGIN + 0.12, 7.60, title, fontsize=14, fontweight="bold", color=txt, va="center")
        if owner:
            ax.text(PAGE_W - MARGIN - 0.12, 7.60, "Responsable : " + owner, fontsize=9.5,
                    fontweight="bold", color=txt, va="center", ha="right")
        if subtitle:
            ax.text(MARGIN + 0.12, 7.25, subtitle, fontsize=9, color=MUTED, va="center")
    else:
        ax.text(MARGIN, 7.62, title, fontsize=16, fontweight="bold", color=INK, va="center")
        if subtitle:
            ax.text(MARGIN, 7.30, subtitle, fontsize=9.5, color=MUTED, va="center")
    ax.text(MARGIN, 0.25, "Tetris_DE2_70 : diagrammes du système · branche step-13-gamepad",
            fontsize=8, color=MUTED, va="center")
    ax.text(PAGE_W - MARGIN, 0.25, f"page {page_no} / {TOTAL_PAGES}", fontsize=8, color=MUTED,
            va="center", ha="right")
    return fig, ax


def end_page(fig):
    pdf.savefig(fig)
    plt.close(fig)


def box(ax, x, y, w, h, family, title, lines=(), mono=(), owner=None, kind="bloc", fs=9.0):
    """Boîte centrée en (x, y). kind : 'bloc' (arrondi), 'etat' (très arrondi),
    'reg' (registre, coins carrés), 'comb' (logique combinatoire, bord pointillé)."""
    fill, edge, txt = FAM[family]
    if kind == "reg":
        p = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="square,pad=0", linewidth=1.5,
                           edgecolor=edge, facecolor=fill, zorder=3)
    elif kind == "comb":
        p = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.06",
                           linewidth=1.2, edgecolor=edge, facecolor="white", linestyle=(0, (3, 2)),
                           zorder=3)
    elif kind == "etat":
        p = FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                           boxstyle=f"round,pad=0,rounding_size={min(h / 2, 0.22)}", linewidth=1.5,
                           edgecolor=edge, facecolor=fill, zorder=3)
    else:
        p = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.08",
                           linewidth=1.4, edgecolor=edge, facecolor=fill, zorder=3)
    ax.add_patch(p)
    n = 1 + len(lines) + len(mono)
    step = 0.155
    top = y + (n - 1) * step / 2
    ax.text(x, top, title, fontsize=fs, fontweight="bold", color=txt, ha="center", va="center", zorder=5)
    k = 1
    for t in lines:
        ax.text(x, top - k * step, t, fontsize=8, color=INK, ha="center", va="center", zorder=5)
        k += 1
    for t in mono:
        ax.text(x, top - k * step, t, fontsize=8, color=txt, ha="center", va="center", zorder=5,
                family=MONO)
        k += 1
    if owner:
        ax.text(x + w / 2 - 0.05, y + h / 2 + 0.09, owner, fontsize=8, color=txt, ha="right",
                va="center", fontweight="bold", zorder=5)
    return (x - w / 2, x + w / 2, y - h / 2, y + h / 2)


def path(ax, pts, style="cmd", color=INK, lw=1.3, head=True):
    """Ligne brisée ; flèche sur le dernier segment. style : 'cmd' (plein) ou 'data' (pointillé)."""
    ls = "-" if style == "cmd" else (0, (4, 2.5))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if len(pts) > 2:
        ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, linestyle=ls, zorder=2, solid_capstyle="butt")
    if head:
        a = FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=11, linewidth=lw,
                            color=color, linestyle=ls, shrinkA=0, shrinkB=0, zorder=2)
        ax.add_patch(a)
    else:
        ax.plot(xs[-2:], ys[-2:], color=color, lw=lw, linestyle=ls, zorder=2)


def label(ax, x, y, text, mono=None, ha="center", fs=8.0, color=INK, va="center"):
    """Étiquette en clair, éventuellement suivie du nom réel en police à chasse fixe."""
    kw = dict(zorder=6, bbox=dict(boxstyle="round,pad=0.08", facecolor="white", edgecolor="none"))
    if mono:
        ax.text(x, y + 0.08, text, fontsize=fs, color=color, ha=ha, va=va, **kw)
        ax.text(x, y - 0.08, mono, fontsize=8, color=MUTED, ha=ha, va=va, family=MONO, **kw)
    else:
        ax.text(x, y, text, fontsize=fs, color=color, ha=ha, va=va, **kw)


def dot(ax, x, y):
    ax.add_patch(Circle((x, y), 0.055, color=INK, zorder=4))


def para(ax, x, y, width, text, fs=8.5, color=INK, leading=1.32, bold=False):
    """Paragraphe découpé à la largeur donnée (pouces). Rend la coordonnée y suivante."""
    chars = max(10, int(width * 72 / (fs * 0.53)))
    for raw in text.split("\n"):
        for ln in textwrap.wrap(raw, chars) or [""]:
            ax.text(x, y, ln, fontsize=fs, color=color, va="top",
                    fontweight="bold" if bold else "normal")
            y -= fs * leading / 72
    return y


def three_blocks(ax, role, comment, tests, y_top=2.12, x0=MARGIN, width=PAGE_W - 2 * MARGIN):
    """Les trois textes sous un dessin : Rôle, Comment ça marche, À retenir pour les tests."""
    col = [width * 0.25, width * 0.43, width * 0.32]
    xs = [x0, x0 + col[0], x0 + col[0] + col[1]]
    heads = ["Rôle", "Comment ça marche", "À retenir pour les tests"]
    bodies = [role, comment, "\n".join("• " + t for t in tests)]
    ax.plot([x0, x0 + width], [y_top + 0.06, y_top + 0.06], color="#C9CDD2", lw=0.8)
    for x, w, h, b in zip(xs, col, heads, bodies):
        ax.text(x, y_top - 0.05, h, fontsize=9.5, fontweight="bold", color=INK, va="top")
        para(ax, x, y_top - 0.27, w - 0.18, b, fs=8.5)


def stacked_blocks(ax, x0, y_top, width, role, comment, tests):
    heads = ["Rôle", "Comment ça marche", "À retenir pour les tests"]
    bodies = [role, comment, "\n".join("• " + t for t in tests)]
    y = y_top
    for h, b in zip(heads, bodies):
        ax.text(x0, y, h, fontsize=9.5, fontweight="bold", color=INK, va="top")
        y = para(ax, x0, y - 0.21, width, b, fs=8.5) - 0.06
    return y


def io_side(ax, items, x_text, x_arrow0, x_arrow1, side="in"):
    """Liste d'entrées (à gauche) ou de sorties (à droite) avec une courte flèche."""
    for y, text, mono, style in items:
        if side == "in":
            ax.text(x_text, y + 0.11, text, fontsize=8, color=INK, ha="left", va="center")
            if mono:
                ax.text(x_text, y - 0.11, mono, fontsize=8, color=MUTED, ha="left", va="center",
                        family=MONO)
        else:
            ax.text(x_text, y + 0.11, text, fontsize=8, color=INK, ha="right", va="center")
            if mono:
                ax.text(x_text, y - 0.11, mono, fontsize=8, color=MUTED, ha="right", va="center",
                        family=MONO)
        path(ax, [(x_arrow0, y), (x_arrow1, y)], style=style)


def frame(ax, x0, x1, y0, y1, family, title=None, title_pos="tl"):
    fill, edge, txt = FAM[family]
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=0.12",
                                linewidth=1.2, edgecolor=edge, facecolor="#FCFCFE" if family == "jeu"
                                else "#FBFDFC", zorder=1))
    if title:
        if title_pos == "tl":
            ax.text(x0 + 0.1, y1 - 0.14, title, fontsize=9, fontweight="bold", color=txt, va="center",
                    zorder=5)
        else:
            ax.text(x0 + 0.1, y0 + 0.14, title, fontsize=9, fontweight="bold", color=txt, va="center",
                    zorder=5)


# ============================================================================ page 1
def page_cover():
    fig, ax = new_page("Tetris sur FPGA (carte DE2-70) : diagrammes du système",
                       "Du bouton à l'écran, puis le fonctionnement de chaque bloc. "
                       "Code de la branche step-13-gamepad.")
    y = para(ax, MARGIN, 6.95, 6.3,
             "Ce Tetris est entièrement réalisé en matériel : il n'y a ni processeur ni programme. "
             "Le FPGA lit quatre boutons de la carte, ou une manette à 8 boutons. Il fait tomber les pièces dans une grille de "
             "10 colonnes sur 20 lignes, efface les lignes complètes, tire la pièce suivante au hasard, "
             "compte le score et détecte la fin de partie. Il dessine l'image pixel par pixel, 60 fois par seconde, "
             "sur un écran VGA de 640 × 480 pixels. Tout le circuit utilise une seule horloge de "
             "50 MHz.", fs=10)
    # ---- liste des pages
    ax.text(MARGIN, 5.45, "Pages", fontsize=11, fontweight="bold", color=INK, va="center")
    pages = [
        ("1", "Couverture et légende"),
        ("2", "Partie A : le schéma des signaux, du bouton à l'écran"),
        ("3", "B1 · Tetris_Controller : les règles du jeu (4 machines liées)"),
        ("4", "B2 · Tetris_Datapath : la grille et la pièce (pas de machine à états)"),
        ("5", "B3 · Tetris_View : la couleur de chaque pixel"),
        ("6", "B4 · VGA_Timing : le balayage de l'écran"),
        ("7", "B5 · Étage de sortie vidéo (dans le top-level)"),
        ("8", "B6 · Random_Shape : le tirage de la forme"),
        ("9", "B7 · Support : synchroniseur et reset"),
        ("10", "B8 · Support : base de temps 10 ms et validation pixel"),
        ("11", "B9 · Input_Unit : la lecture de la manette et la répétition"),
    ]
    yy = 5.18
    for n, t in pages:
        ax.text(MARGIN + 0.05, yy, n, fontsize=9, color=MUTED, va="center", ha="left")
        ax.text(MARGIN + 0.4, yy, t, fontsize=9, color=INK, va="center")
        yy -= 0.235
    # ---- légende (colonne de droite)
    lx = 7.25
    ax.text(lx, 6.95, "Légende", fontsize=11, fontweight="bold", color=INK, va="center")
    ax.text(lx, 6.68, "Couleurs et responsables", fontsize=9, fontweight="bold", color=MUTED, va="center")
    rows = [("jeu", "Logique du jeu : Controller, Datapath, View",
             "Sarah (commande), Anir (modèle), Siham (View)"),
            ("video", "Vidéo : VGA_Timing, sortie vidéo", "Siham"),
            ("support", "Support : synchroniseurs, minuteries, reset", "Kabirou (entrées, top-level), Sarah (10 ms)"),
            ("carte", "Composants et broches de la carte", "Kabirou (entrées), Siham (DAC, VGA)")]
    yy = 6.38
    for fam, t1, t2 in rows:
        fill, edge, txt = FAM[fam]
        ax.add_patch(FancyBboxPatch((lx, yy - 0.15), 0.42, 0.3, boxstyle="round,pad=0,rounding_size=0.05",
                                    facecolor=fill, edgecolor=edge, linewidth=1.3))
        ax.text(lx + 0.55, yy + 0.07, t1, fontsize=8.5, color=INK, va="center")
        ax.text(lx + 0.55, yy - 0.1, t2, fontsize=8, color=MUTED, va="center")
        yy -= 0.45
    ax.text(lx, yy + 0.05, "Flèches", fontsize=9, fontweight="bold", color=MUTED, va="center")
    yy -= 0.25
    path(ax, [(lx, yy), (lx + 0.55, yy)], "cmd")
    ax.text(lx + 0.7, yy, "trait plein : ordre ou contrôle (« fais ceci »)", fontsize=8.5, va="center")
    yy -= 0.27
    path(ax, [(lx, yy), (lx + 0.55, yy)], "data")
    ax.text(lx + 0.7, yy, "pointillé : donnée (une valeur, une réponse)", fontsize=8.5, va="center")
    yy -= 0.35
    ax.text(lx, yy, "Machines à états", fontsize=9, fontweight="bold", color=MUTED, va="center")
    yy -= 0.3
    box(ax, lx + 0.4, yy, 0.8, 0.3, "jeu", "état", kind="etat", fs=8.5)
    ax.text(lx + 0.95, yy, "un état (le nom réel est entre crochets)", fontsize=8.5, va="center")
    yy -= 0.38
    box(ax, lx + 0.4, yy, 0.8, 0.3, "support", "registre", kind="reg", fs=8.5)
    ax.text(lx + 0.95, yy, "un compteur ou un registre (élément d'état)", fontsize=8.5, va="center")
    yy -= 0.38
    box(ax, lx + 0.4, yy, 0.8, 0.3, "jeu", "calcul", kind="comb", fs=8.5)
    ax.text(lx + 0.95, yy, "logique combinatoire (pas de mémoire)", fontsize=8.5, va="center")
    yy -= 0.33
    dot(ax, lx + 0.06, yy)
    path(ax, [(lx + 0.06, yy), (lx + 0.55, yy)], "cmd")
    ax.text(lx + 0.7, yy, "état de départ après le reset", fontsize=8.5, va="center")
    yy -= 0.27
    ax.text(lx, yy, "condition / action", fontsize=8.5, va="center", fontweight="bold")
    ax.text(lx + 1.25, yy, ": la flèche est suivie quand la condition est vraie,", fontsize=8.5,
            va="center")
    yy -= 0.19
    ax.text(lx + 1.25, yy, "  et l'action (une impulsion d'un cycle) est envoyée.", fontsize=8.5,
            va="center")
    yy -= 0.24
    ax.text(lx, yy, "[NOM]", fontsize=8.5, va="center", family=MONO, color=MUTED)
    ax.text(lx + 0.6, yy, ": nom du signal ou de l'état dans le code VHDL.", fontsize=8.5, va="center")
    yy -= 0.24
    ax.text(lx, yy, "Sans flèche de sortie pour une condition, l'état ne change pas.", fontsize=8.5,
            va="center")

    # ---- encadré technique
    y = 2.15
    ax.add_patch(FancyBboxPatch((MARGIN, 0.55), 6.3, 1.55, boxstyle="round,pad=0,rounding_size=0.08",
                                facecolor="#F6F7F9", edgecolor="#C9CDD2", linewidth=0.8))
    para(ax, MARGIN + 0.15, 1.98, 6.0,
         "Une seule horloge de 50 MHz ; les validations d'horloge remplacent les horloges dérivées. "
         "Un signal de validation vaut 1 pendant un seul cycle : par exemple la validation pixel "
         "vaut 1 un cycle sur deux (25 MHz) et le top de 10 ms vaut 1 une fois tous les 500 000 "
         "cycles. Les blocs plus lents restent cadencés par l'horloge de 50 MHz et n'avancent que "
         "quand leur validation vaut 1.\n"
         "Les ordres du contrôleur sont des impulsions d'un cycle (20 ns).", fs=8.5)
    end_page(fig)


# ============================================================================ page 2 : partie A
def page_signal_flow():
    fig, ax = new_page("Partie A : le schéma des signaux, du bouton à l'écran",
                       "Couches de gauche à droite : entrées, support, commande, modèle, vidéo, sorties.")
    # en-têtes de couches
    heads = [(0.88, "Entrées"), (2.35, "Support"), (4.55, "Commande"), (6.8, "Modèle"),
             (9.05, "Vidéo"), (10.68, "Sorties")]
    for x, t in heads:
        ax.text(x, 7.14, t, fontsize=9, fontweight="bold", color=MUTED, ha="center", va="center")

    # ---------------- boîtes
    # entrées (broches de la carte)
    bw = 0.78
    box(ax, 0.88, 6.2, bw, 0.42, "carte", "CLOCK_50", ["50 MHz"], fs=8.5)
    box(ax, 0.88, 5.3, bw, 0.42, "carte", "Manette", ["8 boutons"], fs=8.5)
    box(ax, 0.88, 4.7, bw, 0.42, "carte", "KEY[3:0]", ["4 boutons"], fs=8.5)
    box(ax, 0.88, 3.95, bw, 0.42, "carte", "SW17", ["reset"], fs=8.5)
    box(ax, 0.88, 3.2, bw, 0.42, "carte", "SW16, 15", ["mire, entrées"], fs=8.5)
    # support
    sx, sw = 2.35, 1.2
    box(ax, sx, 6.2, sw, 0.5, "support", "Validation pixel", ["25 MHz"], owner="Kabirou", fs=8.5)
    box(ax, sx, 5.45, sw, 0.5, "support", "Base de temps", ["top de 10 ms"], owner="Sarah", fs=8.5)
    box(ax, sx, 4.7, sw, 0.5, "support", "Input_Unit", ["KEY ou manette"], owner="Kabirou", fs=8.5)
    box(ax, sx, 3.95, sw, 0.5, "support", "Reset", ["2 bascules"], owner="Kabirou", fs=8.5)
    box(ax, sx, 3.2, sw, 0.5, "support", "Synchroniseur", ["2 bascules"], owner="Kabirou", fs=8.5)
    # commande
    cx, cw = 4.55, 1.25
    box(ax, cx, 5.2, cw, 1.5, "jeu", "Tetris_Controller", ["règles du jeu", "minuteries"],
        owner="Sarah", fs=9)
    box(ax, cx, 3.35, cw, 0.5, "jeu", "Random_Shape", ["forme au hasard"], owner="Sarah", fs=8.5)
    # modèle
    mx, mw = 6.85, 1.25
    box(ax, mx, 5.2, mw, 1.5, "jeu", "Tetris_Datapath", ["grille 10 × 20", "pièce qui tombe"],
        owner="Anir", fs=9)
    # vidéo
    vx, vw = 9.05, 1.35
    box(ax, vx, 5.55, vw, 0.8, "jeu", "Tetris_View", ["couleur du pixel"], owner="Siham", fs=9)
    box(ax, 9.3, 4.3, 0.95, 0.6, "video", "VGA_Timing", ["640 × 480"], owner="Siham", fs=8.5)
    box(ax, vx, 3.05, vw, 0.9, "video", "Sortie vidéo", ["alignement, mire,", "retard du DAC"],
        owner="Siham", fs=8.5)
    # sorties
    ox, ow = 10.7, 0.92
    box(ax, ox, 4.25, ow, 0.7, "carte", "DAC", ["ADV7123"], owner="Siham", fs=8.5)
    box(ax, 10.72, 2.75, 0.85, 0.6, "carte", "Connecteur", ["VGA"], fs=8.5)

    # ---------------- flèches
    # entrées -> support
    path(ax, [(1.27, 6.2), (1.75, 6.2)], "cmd")
    label(ax, 1.51, 6.36, "horloge")
    path(ax, [(1.45, 6.2), (1.45, 5.45), (1.75, 5.45)], "cmd")
    path(ax, [(1.27, 4.7), (1.75, 4.7)], "data")
    label(ax, 1.51, 4.54, "appuis")
    path(ax, [(1.27, 5.2), (1.6, 5.2), (1.6, 4.85), (1.75, 4.85)], "data")
    path(ax, [(1.27, 3.95), (1.75, 3.95)], "cmd")
    label(ax, 1.51, 4.11, "reset")
    path(ax, [(1.27, 3.2), (1.75, 3.2)], "data")
    label(ax, 1.51, 3.36, "choix")
    # support -> commande
    path(ax, [(2.95, 5.45), (3.925, 5.45)], "cmd")
    label(ax, 3.44, 5.62, "top 10 ms", "TIME_10MS")
    path(ax, [(2.95, 4.7), (3.925, 4.7)], "cmd")
    label(ax, 3.44, 4.87, "bouton appuyé", "BUTTON_*")
    # SW15 -> Input_Unit
    path(ax, [(2.95, 3.32), (3.1, 3.32), (3.1, 4.55), (2.95, 4.55)], "cmd")
    label(ax, 3.17, 3.5, "SW15", ha="left")
    path(ax, [(2.95, 3.95), (3.25, 3.95)], "cmd")
    ax.text(3.3, 4.03, "reset de tous", fontsize=8, ha="left", va="center", color=INK)
    ax.text(3.3, 3.87, "RESET_N", fontsize=8, ha="left", va="center", color=MUTED, family=MONO)
    # random -> controller
    path(ax, [(4.55, 3.6), (4.55, 4.45)], "data")
    label(ax, 4.62, 4.05, "forme tirée", ha="left")
    # controller <-> datapath
    path(ax, [(5.175, 5.65), (6.225, 5.65)], "cmd")
    label(ax, 5.7, 5.83, "ordres", "MOVE_*, MERGE…")
    path(ax, [(6.225, 4.9), (5.175, 4.9)], "data")
    label(ax, 5.7, 5.07, "possible ?", "CAN_*")
    label(ax, 5.7, 4.68, "ligne pleine ?", "ROW_IS_COMPLETE")
    # controller -> view (fin de partie), au-dessus du Datapath
    path(ax, [(4.85, 5.95), (4.85, 6.3), (8.75, 6.3), (8.75, 5.95)], "cmd")
    label(ax, 6.85, 6.3, "fin de partie, pause, score, pièces suivante et gardée",
          "GAME_OVER, PAUSED, SCORE, NEXT_*, HOLD_*")
    # view <-> datapath
    path(ax, [(8.375, 5.75), (7.475, 5.75)], "cmd")
    label(ax, 7.93, 5.93, "case ?", "QUERY_CELL")
    path(ax, [(7.475, 5.3), (8.375, 5.3)], "data")
    label(ax, 7.93, 5.12, "contenu", "CELL_CONTENT")
    # validation pixel -> vidéo (couloir du haut puis couloir de droite)
    path(ax, [(2.55, 6.45), (2.55, 6.72), (9.95, 6.72), (9.95, 3.38), (9.725, 3.38)], "cmd")
    path(ax, [(9.95, 5.75), (9.725, 5.75)], "cmd")
    path(ax, [(9.95, 4.45), (9.775, 4.45)], "cmd")
    label(ax, 6.3, 6.72, "validation pixel (1 cycle sur 2)", "pixel_tick")
    # horloge du DAC
    path(ax, [(2.1, 6.45), (2.1, 6.95), (10.45, 6.95), (10.45, 4.6)], "cmd")
    label(ax, 10.45, 5.6, "horloge", "VGA_CLK", ha="center")
    # VGA_Timing -> view, -> sortie
    path(ax, [(9.3, 4.6), (9.3, 5.15)], "data")
    label(ax, 9.24, 4.88, "x, y", None, ha="right")
    path(ax, [(9.3, 4.0), (9.3, 3.5)], "data")
    label(ax, 9.24, 3.76, "synchros", None, ha="right")
    # view -> sortie (couleur)
    path(ax, [(8.6, 5.15), (8.6, 3.5)], "data")
    label(ax, 8.55, 4.25, "couleur", "COLOR", ha="right")
    # SW16 -> sortie
    path(ax, [(2.95, 3.2), (3.5, 3.2), (3.5, 2.6), (8.2, 2.6), (8.2, 2.85), (8.375, 2.85)], "cmd")
    label(ax, 6.0, 2.6, "mire ou jeu ?", "test_pattern_on")
    # sortie -> DAC, -> connecteur
    path(ax, [(9.725, 3.22), (10.05, 3.22), (10.05, 4.1), (10.24, 4.1)], "data")
    label(ax, 10.12, 3.62, "couleur", None, ha="left")
    path(ax, [(9.725, 2.75), (10.295, 2.75)], "cmd")
    label(ax, 9.76, 2.6, "synchros", None, ha="left")
    path(ax, [(10.9, 3.9), (10.9, 3.05)], "data")
    label(ax, 10.95, 3.38, "RGB", None, ha="left")

    # note horloge
    ax.text(MARGIN, 2.3, "Une seule horloge de 50 MHz ; les validations d'horloge remplacent les horloges "
            "dérivées.   CLOCK_50 et RESET_N vont aussi à toutes les bascules (non dessiné).",
            fontsize=8, color=MUTED, va="center")

    # chemin du bouton à l'écran
    ax.plot([MARGIN, PAGE_W - MARGIN], [2.12, 2.12], color="#C9CDD2", lw=0.8)
    ax.text(MARGIN, 1.98, "Du bouton à l'écran (exemple : le joueur appuie sur KEY3, gauche)",
            fontsize=9.5, fontweight="bold", va="top")
    steps = [
        "La broche KEY3 passe à 0 quand le bouton est appuyé.",
        "Input_Unit recopie l'appui à travers 2 bascules (40 ns) et l'inverse : "
        "« gauche appuyé » vaut 1.",
        "Au prochain top de mouvement (toutes les 100 ms, compté sur les tops de 10 ms), le "
        "contrôleur lit le bouton. Si le Datapath répond « mouvement possible », il envoie l'ordre "
        "« gauche » pendant un cycle. (Avec la manette : au prochain top de 10 ms.)",
        "Au front d'horloge suivant, le Datapath décale la pièce d'une colonne. Ses réponses "
        "(mouvement possible ?) sont recalculées aussitôt.",
        "Quand le faisceau de l'écran passe sur une case, la View demande cette case ; le Datapath "
        "répond avec la pièce posée sur la grille.",
        "La View choisit la couleur de la forme ; la sortie vidéo l'aligne avec les synchros et "
        "la passe de 4 à 10 bits.",
        "Le DAC transforme la couleur en tension pour l'écran. Au plus une image plus tard "
        "(16,7 ms), la pièce apparaît à sa nouvelle place.",
    ]
    colw = (PAGE_W - 2 * MARGIN - 0.3) / 2
    y_left = 1.72
    y_right = 1.72
    for i, s in enumerate(steps):
        if i < 3:
            ax.text(MARGIN, y_left, f"{i + 1}.", fontsize=8.5, va="top", fontweight="bold")
            y_left = para(ax, MARGIN + 0.22, y_left, colw - 0.25, s, fs=8.5, leading=1.25) - 0.04
        else:
            x0 = MARGIN + colw + 0.3
            ax.text(x0, y_right, f"{i + 1}.", fontsize=8.5, va="top", fontweight="bold")
            y_right = para(ax, x0 + 0.22, y_right, colw - 0.25, s, fs=8.5, leading=1.25) - 0.04
    end_page(fig)


# ============================================================================ B1 Controller
def page_controller():
    fig, ax = new_page("B1 · Tetris_Controller : les règles du jeu", "Quatre machines qui travaillent "
                       "ensemble : deux minuteries, la machine du jeu, la machine du test des lignes, "
                       "plus le tirage de la forme.", "jeu", "Sarah")
    # cadre du bloc
    frame(ax, 1.95, 9.85, 2.3, 7.08, "jeu")
    # entrées
    ins = [(6.8, "top de 10 ms", "TIME_10MS", "cmd"),
           (6.25, "bouton bas", "BUTTON_DOWN", "cmd"),
           (5.7, "gauche, droite, rotation", "BUTTON_*, REPEAT_*", "cmd"),
           (5.1, "garder, drop, start", "BUTTON_HOLD…", "cmd"),
           (4.5, "mouvement possible ?", "CAN_*", "data"),
           (3.9, "sur la pile ?", "PIECE_OVERLAPS", "data"),
           (3.2, "ligne pleine ?", "ROW_IS_COMPLETE", "data")]
    io_side(ax, ins, MARGIN, 1.6, 1.95, "in")
    # sorties
    outs = [(6.65, "vers l'écran", "SCORE, NEXT_*…", "data"),
            (6.05, "ordres de déplacement", "MOVE_*, ROTATE", "cmd"),
            (5.45, "poser, nouvelle pièce", "MERGE, NEW_PIECE", "cmd"),
            (4.9, "forme de la pièce", "NEW_PIECE_TYPE", "data"),
            (4.35, "vider la grille", "CLEAR", "cmd"),
            (3.8, "effacer la ligne", "REMOVE_ROW", "cmd"),
            (3.25, "ligne testée", "ROW_INDEX", "data"),
            (2.7, "fin de partie, pause", "GAME_OVER, PAUSED", "cmd")]
    io_side(ax, outs, PAGE_W - MARGIN, 9.85, 10.2, "out")

    # minuteries et tirage
    tf = box(ax, 2.7, 6.72, 1.3, 0.55, "support", "Minuterie de chute", ["50 tops (10 si bas)"],
             mono=["TimedFall"], kind="reg", fs=8.5)
    tm = box(ax, 4.2, 6.68, 1.3, 0.68, "support", "Minuterie de", ["mouvement : 10 tops", "(manette : 1 top)"],
             mono=["TimedMove"], kind="reg", fs=8.5)
    rg = box(ax, 6.1, 6.72, 1.4, 0.55, "jeu", "Tirage de forme", ["0 à 6, à chaque cycle"],
             mono=["Random_Shape"], kind="reg", fs=8.5)

    box(ax, 8.55, 6.62, 2.2, 0.66, "jeu", "Score, suivante, gardée", ["100, 300, 500, 800 points"],
        mono=["score_r, next_piece, held_piece"], kind="reg", fs=8.5)
    path(ax, [(9.2, 5.95), (9.2, 6.29)], "data")
    label(ax, 9.14, 6.12, "lignes effacées", ha="right")

    # machine du jeu
    frame(ax, 2.1, 7.0, 3.85, 5.95, "jeu")
    ax.text(2.74, 3.99, "Partie en cours  [ST_PLAYING]", fontsize=9, fontweight="bold", color=FAM["jeu"][2],
            va="center", zorder=5)
    jeu = box(ax, 3.45, 5.15, 2.0, 0.6, "jeu", "pièce en jeu", mono=["spawn_check = 0"], kind="etat", fs=8.5)
    tst = box(ax, 6.1, 5.15, 1.55, 0.6, "jeu", "test d'apparition", ["au top, lignes finies"],
              mono=["spawn_check = 1"], kind="etat", fs=8.5)
    gov = box(ax, 6.95, 2.82, 1.1, 0.62, "jeu", "fin de partie", ["bordure blanche"],
              mono=["ST_GAME_OVER"], kind="etat", fs=8.5)
    rst = box(ax, 5.35, 2.82, 1.1, 0.62, "jeu", "relance", ["dure 1 cycle"], mono=["ST_RESTART"],
              kind="etat", fs=8.5)
    pau = box(ax, 4.05, 2.82, 1.1, 0.62, "jeu", "pause", ["rien ne bouge"], mono=["ST_PAUSED"],
              kind="etat", fs=8.5)
    drp = box(ax, 2.72, 2.82, 1.15, 0.62, "jeu", "chute directe", ["1 ligne / 2 cycles"],
              mono=["ST_DROP(_WAIT)"], kind="etat", fs=8.5)
    # départ
    dot(ax, 2.22, 5.15)
    path(ax, [(2.22, 5.15), (2.45, 5.15)])
    # minuteries -> jeu
    path(ax, [(2.7, 6.445), (2.7, 5.45)], "cmd")
    label(ax, 2.77, 6.15, "descendre !", "move_piece_down", ha="left")
    path(ax, [(4.2, 6.34), (4.2, 5.45)], "cmd")
    label(ax, 4.27, 6.15, "bouger !", "action_time", ha="left")
    path(ax, [(6.1, 6.445), (6.1, 5.45)], "data")
    label(ax, 6.04, 6.15, "forme tirée", "random_piece", ha="right")
    # boucle sur JEU (en bas)
    ax.add_patch(FancyArrowPatch((3.85, 4.85), (3.4, 4.85), connectionstyle="arc3,rad=-1.6",
                                 arrowstyle="-|>", mutation_scale=11, lw=1.3, color=INK, zorder=2))
    label(ax, 2.85, 4.38, "descend ou bouge si possible", "MOVE_DOWN / MOVE_* / ROTATE", ha="left", fs=8)
    # jeu -> test (pièce posée ou gardée)
    path(ax, [(4.45, 5.3), (5.325, 5.3)], "cmd")
    label(ax, 4.88, 5.68, "posée ou gardée", "NEW_PIECE")
    # test -> jeu
    path(ax, [(5.325, 5.0), (4.45, 5.0)], "cmd")
    label(ax, 4.88, 4.75, "place libre", None)
    # jeu -> chute directe -> test
    path(ax, [(2.62, 4.85), (2.62, 3.13)], "cmd")
    label(ax, 2.68, 3.68, "drop", ha="left")
    path(ax, [(3.1, 3.13), (3.1, 3.42), (5.5, 3.42), (5.5, 4.85)], "cmd")
    label(ax, 4.72, 3.42, "au fond : MERGE", None)
    # pause <-> partie en cours
    path(ax, [(3.8, 3.85), (3.8, 3.13)], "cmd")
    path(ax, [(4.1, 3.13), (4.1, 3.85)], "cmd")
    label(ax, 4.16, 3.64, "start", ha="left")
    # test -> fin de partie
    path(ax, [(6.6, 4.85), (6.6, 3.13)], "cmd")
    label(ax, 6.66, 3.55, "bloquée ou sur", ha="left")
    label(ax, 6.66, 3.39, "la pile", ha="left")
    # fin de partie -> relance
    path(ax, [(6.4, 2.82), (5.9, 2.82)], "cmd")
    label(ax, 6.15, 3.0, "appui", None)
    label(ax, 6.15, 2.64, "CLEAR", None, color=MUTED)
    # relance -> test
    path(ax, [(5.78, 3.13), (5.78, 4.85)], "cmd")
    label(ax, 5.83, 3.62, "NEW_PIECE", ha="left")

    # machine du test des lignes
    frame(ax, 7.75, 9.75, 2.45, 5.95, "jeu", "Test des lignes", "tl")
    ax.text(7.85, 5.62, "[Row_check]", fontsize=8, family=MONO, color=MUTED, va="center")
    rx = 8.75
    box(ax, rx, 5.0, 1.3, 0.55, "jeu", "au repos", mono=["IDLE"], kind="etat", fs=8.5)
    box(ax, rx, 3.85, 1.3, 0.75, "jeu", "teste la ligne n°", ["(19 → 0)", "incomplète : n° − 1"],
        mono=["CHECKING_ROW"], kind="etat", fs=8.5)
    box(ax, rx, 2.85, 1.3, 0.5, "jeu", "attend 1 cycle", mono=["WAIT_ROW_REMOVAL"], kind="etat", fs=8.5)
    dot(ax, rx, 5.55)
    path(ax, [(rx, 5.55), (rx, 5.275)])
    path(ax, [(8.4, 4.725), (8.4, 4.225)], "cmd")
    label(ax, 8.34, 4.48, "demande", ha="right")
    path(ax, [(9.1, 4.225), (9.1, 4.725)], "cmd")
    label(ax, 9.16, 4.56, "ligne 0", ha="left")
    label(ax, 9.16, 4.4, "finie", ha="left")
    path(ax, [(8.4, 3.475), (8.4, 3.1)], "cmd")
    label(ax, 8.34, 3.36, "pleine :", ha="right")
    label(ax, 8.34, 3.2, "effacer", ha="right")
    path(ax, [(9.1, 3.1), (9.1, 3.475)], "cmd")
    label(ax, 9.16, 3.36, "même", ha="left")
    label(ax, 9.16, 3.2, "ligne", ha="left")
    # boucle sur CHECKING (à gauche)
    ax.add_patch(FancyArrowPatch((8.1, 3.72), (8.1, 3.98), connectionstyle="arc3,rad=-1.6",
                                 arrowstyle="-|>", mutation_scale=11, lw=1.3, color=INK, zorder=2))
    label(ax, 7.95, 3.6, "sinon", ha="center")
    # liens entre les deux machines
    path(ax, [(6.875, 5.15), (8.1, 5.15)], "cmd")
    label(ax, 7.45, 5.4, "tester les lignes", "row_check_req", fs=8)
    path(ax, [(8.1, 4.88), (6.875, 4.88)], "data")
    label(ax, 7.45, 4.62, "fini ?", "IDLE", fs=8)

    three_blocks(
        ax,
        "Le contrôleur applique les règles du jeu. Il décide quand la pièce descend, bouge ou se "
        "pose, quand une ligne est effacée et quand la partie se termine.",
        "Une minuterie dit « descendre » toutes les 500 ms (100 ms si bas est appuyé), l'autre dit "
        "« bouger » toutes les 100 ms (10 ms avec la manette). La machine du jeu envoie alors un ordre "
        "d'un cycle, si le mouvement est possible. Une pièce au fond est posée, la suivante apparaît et "
        "le test des lignes démarre ; il compte aussi les points. La pièce neuve attend la fin de ce "
        "test : bloquée ou sur la pile, la partie est finie. « Garder » échange la pièce avec celle "
        "mise de côté, une fois par pièce ; « drop » la fait tomber d'un coup.",
        ["une chute tous les 50 tops (10 avec bas), un mouvement tous les 10 tops, jamais sur le "
         "même cycle ;",
         "jamais deux ordres dans le même cycle ; un appui = une rotation ;",
         "la pièce qui apparaît est celle de l'aperçu ; rien ne bouge en pause ; un bouton déjà "
         "appuyé ne relance pas."])
    end_page(fig)


# ============================================================================ B2 Datapath
def page_datapath():
    fig, ax = new_page("B2 · Tetris_Datapath : la grille et la pièce qui tombe",
                       "Ce bloc n'a pas de machine à états : il garde l'état du jeu et obéit aux ordres "
                       "du contrôleur.", "jeu", "Anir")
    frame(ax, 2.3, 9.6, 2.3, 7.05, "jeu")
    ins = [(6.55, "ordres de déplacement", "MOVE_*, ROTATE", "cmd"),
           (5.85, "nouvelle pièce + forme", "NEW_PIECE(_TYPE)", "cmd"),
           (5.0, "poser, effacer, vider", "MERGE, REMOVE_ROW", "cmd"),
           (4.3, "ligne à tester", "ROW_INDEX", "data"),
           (3.5, "case demandée (View)", "QUERY_CELL", "cmd")]
    io_side(ax, ins, MARGIN, 1.95, 2.3, "in")
    ax.text(MARGIN, 4.69, "CLEAR", fontsize=8, color=MUTED, family=MONO, va="center")
    ax.text(PAGE_W - MARGIN, 6.29, "CAN_ROTATE", fontsize=8, color=MUTED, family=MONO, ha="right", va="center")
    ax.text(PAGE_W - MARGIN, 6.09, "PIECE_OVERLAPS", fontsize=8, color=MUTED, family=MONO, ha="right", va="center")
    outs = [(6.6, "mouvement possible ?", "CAN_MOVE_*", "data"),
            (5.15, "ligne pleine ?", "ROW_IS_COMPLETE", "data"),
            (3.7, "contenu de la case", "CELL_CONTENT", "data")]
    io_side(ax, outs, PAGE_W - MARGIN, 9.6, 9.95, "out")

    # bandeau "pas de FSM"
    ax.text(5.95, 6.88, "Pas de machine à états : aucun état « étape » ; deux registres + des calculs",
            fontsize=8.5, fontweight="bold", color=FAM["jeu"][2], ha="center", va="center")

    rot = box(ax, 3.3, 6.25, 1.6, 0.5, "jeu", "Rotation", ["autour du bloc 0"], mono=["RotatedBlocks"],
              kind="comb", fs=8.5)
    nxt = box(ax, 3.3, 5.3, 1.6, 0.6, "jeu", "Position suivante", ["selon l'ordre du cycle"],
              mono=["NextFallingPiece"], kind="comb", fs=8.5)
    pc = box(ax, 5.55, 5.3, 1.75, 0.95, "jeu", "Pièce qui tombe", ["forme + 4 blocs",
                                                                     "1 NEW_PIECE  2 MOVE_DOWN",
                                                                     "3 ROTATE  4 LEFT  5 RIGHT"],
             mono=["falling_piece"], kind="reg", fs=8.5)
    cas = box(ax, 3.3, 4.05, 1.6, 0.5, "jeu", "Cases de la pièce", ["masque 10 × 20"],
              mono=["AffectedByMerge"], kind="comb", fs=8.5)
    brd = box(ax, 5.55, 3.25, 1.75, 1.15, "jeu", "Grille 10 × 20", ["case = pleine + forme",
                                                                    "priorité : 1 CLEAR",
                                                                    "2 REMOVE_ROW  3 MERGE"],
              mono=["board"], kind="reg", fs=8.5)
    flg = box(ax, 8.4, 6.25, 1.9, 0.6, "jeu", "Mouvement possible ?", ["murs, sol, cases pleines"],
              mono=["CanMove_Signals"], kind="comb", fs=8.5)
    row = box(ax, 8.4, 5.0, 1.9, 0.5, "jeu", "Ligne pleine ?", ["grille seulement"], mono=["RowCheck"],
              kind="comb", fs=8.5)
    cel = box(ax, 8.4, 3.7, 1.9, 0.6, "jeu", "Contenu d'une case", ["grille + pièce par-dessus"],
              mono=["CellQuery"], kind="comb", fs=8.5)

    path(ax, [(3.3, 6.0), (3.3, 5.6)], "data")
    label(ax, 3.36, 5.8, "blocs tournés", ha="left")
    path(ax, [(4.1, 5.3), (4.675, 5.3)], "cmd")
    label(ax, 4.39, 5.5, "chargée", None)
    path(ax, [(5.55, 5.775), (5.55, 6.25), (4.1, 6.25)], "data")
    label(ax, 4.82, 6.42, "pièce actuelle", None)
    path(ax, [(4.675, 4.98), (4.4, 4.98), (4.4, 4.05), (4.1, 4.05)], "data")
    path(ax, [(3.3, 3.8), (3.3, 3.0), (4.675, 3.0)], "cmd")
    label(ax, 3.95, 3.15, "MERGE : écrire", None)
    # bus de lecture
    path(ax, [(6.425, 5.55), (7.0, 5.55), (7.0, 6.25), (7.45, 6.25)], "data")
    path(ax, [(6.425, 3.6), (7.15, 3.6), (7.15, 5.0), (7.45, 5.0)], "data")
    path(ax, [(7.15, 3.6), (7.45, 3.6)], "data")
    path(ax, [(7.0, 5.55), (7.0, 3.85), (7.45, 3.85)], "data")
    path(ax, [(7.15, 4.4), (7.15, 6.05), (7.45, 6.05)], "data")
    dot(ax, 7.15, 3.6)
    dot(ax, 7.0, 5.55)
    # rotation -> drapeaux
    path(ax, [(3.3, 6.5), (3.3, 6.68), (8.4, 6.68), (8.4, 6.55)], "data")
    label(ax, 6.2, 6.68, "blocs tournés (rotation possible ?)", None)
    label(ax, 6.72, 5.72, "pièce", None)
    label(ax, 6.78, 3.45, "grille", None)
    ax.text(6.9, 2.5, "pointillés : lu en permanence, sans attendre l'horloge", fontsize=8,
            color=MUTED, ha="center", va="center")

    three_blocks(
        ax,
        "Le Datapath garde l'état du jeu : la grille de 200 cases et la pièce qui tombe. Il "
        "exécute les ordres du contrôleur et répond aux questions des autres blocs.",
        "Il n'a pas de machine à états : il ne choisit jamais l'étape suivante, il obéit à l'ordre "
        "reçu à chaque cycle. À chaque front, la pièce prend sa position suivante (appliquée "
        "seulement si ses 4 blocs restent dans la grille ; le carré ne tourne pas) et la grille "
        "applique l'ordre le plus prioritaire. La pièce n'est écrite dans la grille qu'au MERGE. "
        "Les réponses sont calculées en permanence par de la logique combinatoire.",
        ["après chaque ordre, comparer les 200 cases avec un modèle de référence ;",
         "les drapeaux CAN_* aux murs, au sol, contre une case pleine ; PIECE_OVERLAPS si la pièce "
         "est sur une case pleine ;",
         "REMOVE_ROW ne fait descendre que les lignes au-dessus de ROW_INDEX ; CLEAR passe avant tout."])
    end_page(fig)


# ============================================================================ B3 View
def page_view():
    fig, ax = new_page("B3 · Tetris_View : la couleur de chaque pixel",
                       "Pas d'image en mémoire : la couleur est calculée au moment où le faisceau passe.",
                       "jeu", "Siham")
    frame(ax, 2.2, 9.7, 2.3, 7.05, "jeu")
    ins = [(6.5, "validation pixel", "PIXEL_TICK", "cmd"),
           (5.75, "position du faisceau", "PIXEL_X, PIXEL_Y", "data"),
           (5.0, "zone visible ?", "ACTIVE", "data"),
           (3.75, "contenu de la case", "CELL_CONTENT", "data"),
           (3.25, "fin de partie, pause", "GAME_OVER, PAUSED", "cmd"),
           (2.72, "pièces, score", "NEXT_*, HOLD_*, SCORE", "data")]
    io_side(ax, ins, MARGIN, 1.85, 2.2, "in")
    outs = [(5.75, "case demandée", "QUERY_CELL", "cmd"),
            (3.4, "couleur du pixel", "COLOR", "data")]
    io_side(ax, outs, PAGE_W - MARGIN, 9.7, 10.05, "out")

    def chain(y, title, names, reload_txt, next_txt, last_txt):
        ax.text(2.35, y + 0.66, title, fontsize=9, fontweight="bold", color=FAM["jeu"][2], va="center")
        xs = [3.0, 4.25, 5.35, 6.45, 7.7]
        bx = []
        for x, (n, s) in zip(xs, names):
            bx.append(box(ax, x, y, 1.0 if n != "…" else 0.55, 0.55, "jeu", n, [s] if s else [],
                          kind="reg" if n != "…" else "etat", fs=8.5))
        for a, b in zip(bx, bx[1:]):
            path(ax, [(a[1], y), (b[0], y)], "cmd")
        path(ax, [(xs[-1], y - 0.275), (xs[-1], y - 0.42), (xs[0], y - 0.42), (xs[0], y - 0.275)], "cmd")
        label(ax, 5.35, y - 0.42, last_txt, None)
        label(ax, 3.0, y + 0.42, reload_txt, None)
        label(ax, 6.45, y + 0.42, next_txt, None)

    chain(6.0, "Horizontal : colonne et position dans la case (avance à chaque validation pixel)",
          [("hors grille", "h_cell = 11"), ("colonne 0", "h_sub 0 → 19"), ("…", None),
           ("colonne 9", "h_sub 0 → 19"), ("bordure", "h_cell = 10")],
          "chargé quand x = 7", "case suivante quand h_sub = 19",
          "reste « hors grille » jusqu'à la ligne suivante")
    chain(4.35, "Vertical : ligne et position dans la case (avance à la fin de chaque ligne)",
          [("hors grille", "v_cell = 21"), ("ligne 0", "v_sub 0 → 19"), ("…", None),
           ("ligne 19", "v_sub 0 → 19"), ("bordure", "v_cell = 20")],
          "chargé quand y = 7", "case suivante quand v_sub = 19",
          "reste « hors grille » jusqu'à l'image suivante")

    box(ax, 8.85, 3.35, 1.5, 1.55, "jeu", "Choix de la couleur",
        ["au pixel suivant :", "1 hors zone : noir", "2 bordures : rouge,", "blanches si fin",
         "3 case pleine : forme", "4 pièce du panneau", "5 texte", "6 sinon : noir"], kind="reg", fs=8.5)
    # QUERY_CELL depuis les compteurs
    path(ax, [(8.2, 6.0), (8.4, 6.0), (8.4, 5.75), (9.7, 5.75)], "cmd")
    path(ax, [(8.2, 4.35), (8.4, 4.35), (8.4, 5.75)], "cmd")
    label(ax, 9.05, 5.93, "case du faisceau", None)
    path(ax, [(8.4, 4.35), (8.85, 4.35), (8.85, 4.125)], "data")
    label(ax, 9.25, 4.27, "position", None)
    # entrées vers la décision
    path(ax, [(2.2, 3.75), (8.1, 3.75)], "data")
    path(ax, [(2.2, 3.25), (8.1, 3.25)], "cmd")
    path(ax, [(2.2, 2.72), (3.65, 2.72)], "data")
    box(ax, 5.3, 2.72, 3.3, 0.46, "jeu", "Panneau de droite (x = 240)", ["2 boîtes de 4 × 4 cases, texte 5 × 7 en double"],
        kind="comb", fs=8.5)
    path(ax, [(6.95, 2.72), (8.1, 2.72)], "data")
    path(ax, [(9.6, 3.4), (9.7, 3.4)], "data")
    ax.text(5.2, 3.6, "réponse du Datapath, dans le même pixel (2 cycles)", fontsize=8,
            color=MUTED, ha="center", va="center")
    ax.text(5.2, 3.12, "bordures blanches en fin de partie, mot PAUSE pendant une pause", fontsize=8, color=MUTED, ha="center",
            va="center")

    three_blocks(
        ax,
        "La View calcule la couleur de chaque pixel au moment où le faisceau de l'écran passe "
        "dessus. L'écran est redessiné 60 fois par seconde à partir de l'état actuel du jeu.",
        "Pour chaque axe, deux compteurs suivent le faisceau : le numéro de case et la position "
        "dans la case (0 à 19). Ils avancent avec la validation pixel et sont rechargés au bord "
        "gauche et au bord haut de la grille : pas de division. Le numéro de case part vers le "
        "Datapath, qui renvoie le contenu dans le même pixel. Au pixel suivant, la View choisit la "
        "couleur. À droite, d'autres compteurs dessinent la pièce suivante, le score et la pièce gardée.",
        ["la couleur arrive exactement un pixel après PIXEL_X / PIXEL_Y ;",
         "bordure de (8, 8) à (208, 408) ; blocs de 19 × 19 pixels séparés d'un pixel ;",
         "noir partout hors de la zone visible ; bordure blanche si GAME_OVER = 1."])
    end_page(fig)


# ============================================================================ B4 VGA_Timing
def page_vga():
    fig, ax = new_page("B4 · VGA_Timing : le balayage de l'écran",
                       "640 × 480 à 60 Hz : 800 pixels par ligne, 525 lignes par image.", "video", "Siham")
    frame(ax, 2.0, 9.4, 2.3, 7.05, "video")
    io_side(ax, [(4.7, "validation pixel", "PIXEL_TICK (25 MHz)", "cmd")], MARGIN, 1.65, 2.0, "in")
    outs = [(6.25, "synchro horizontale", "H_SYNC", "cmd"),
            (5.55, "position x", "PIXEL_X", "data"),
            (4.7, "zone visible", "ACTIVE", "data"),
            (3.85, "position y", "PIXEL_Y", "data"),
            (3.15, "synchro verticale", "V_SYNC", "cmd")]
    io_side(ax, outs, PAGE_W - MARGIN, 9.4, 9.75, "out")

    def ring(y, title, items, back_txt):
        ax.text(2.15, y + 0.66, title, fontsize=9, fontweight="bold", color=FAM["video"][2], va="center")
        xs = [3.05, 4.65, 6.25, 7.85]
        bx = []
        for x, (n, r, o) in zip(xs, items):
            bx.append(box(ax, x, y, 1.35, 0.6, "video", n, [r], kind="etat", fs=8.5))
            ax.text(x, y - 0.45, o, fontsize=8, color=FAM["video"][2], ha="center", va="center")
        for a, b in zip(bx, bx[1:]):
            path(ax, [(a[1], y), (b[0], y)], "cmd")
        path(ax, [(xs[-1], y + 0.3), (xs[-1], y + 0.45), (xs[0], y + 0.45), (xs[0], y + 0.3)], "cmd")
        label(ax, 5.45, y + 0.45, back_txt, None)

    ring(5.95, "Compteur horizontal : 0 → 799, un pas à chaque validation pixel",
         [("visible", "x 0 → 639", "ACTIVE = 1"), ("palier avant", "x 640 → 655", "ACTIVE = 0"),
          ("synchro", "x 656 → 751", "H_SYNC = 0"), ("palier arrière", "x 752 → 799", "ACTIVE = 0")],
         "x = 799 : retour à 0")
    ring(3.55, "Compteur vertical : 0 → 524, un pas à chaque fin de ligne",
         [("visible", "y 0 → 479", "ACTIVE = 1"), ("palier avant", "y 480 → 489", "ACTIVE = 0"),
          ("synchro", "y 490 → 491", "V_SYNC = 0"), ("palier arrière", "y 492 → 524", "ACTIVE = 0")],
         "y = 524 : retour à 0 (nouvelle image)")
    path(ax, [(8.525, 5.95), (8.95, 5.95), (8.95, 4.21), (6.45, 4.21)], "cmd")
    label(ax, 7.75, 4.38, "fin de ligne (x = 799) :", None)
    label(ax, 7.75, 4.21, "le compteur vertical avance d'un pas", None)
    ax.text(2.15, 2.5, "Au reset : x = 0, y = 0 (premier pixel visible).  ACTIVE = 1 seulement quand "
            "les deux compteurs sont dans leur phase « visible ».", fontsize=8, color=MUTED, va="center")

    three_blocks(
        ax,
        "VGA_Timing produit le balayage de l'écran : la position du pixel courant, la zone "
        "visible et les deux signaux de synchronisation.",
        "Le compteur horizontal avance d'un pixel à chaque validation pixel et fait 800 pas par "
        "ligne. Quand il repart à 0, le compteur vertical avance d'une ligne ; il fait 525 pas par "
        "image. Chaque compteur passe toujours par les mêmes phases : zone visible, palier avant, "
        "synchronisation, palier arrière. Les sorties sont calculées à partir de la valeur suivante "
        "des compteurs, donc elles décrivent toutes le même pixel au même moment.",
        ["HSYNC : période 32 µs, 96 pixels à 0, début à x = 656 ;",
         "VSYNC : période 16,8 ms, 2 lignes à 0, début à y = 490 ;",
         "ACTIVE = 1 seulement pour x de 0 à 639 et y de 0 à 479."])
    end_page(fig)


# ============================================================================ B5 sortie vidéo
def page_video_out():
    fig, ax = new_page("B5 · Étage de sortie vidéo (dans le top-level)",
                       "Une suite de registres : chaque colonne est un pixel plus tard (40 ns).",
                       "video", "Siham")
    frame(ax, 2.05, 9.55, 2.3, 7.05, "video")
    ins = [(6.35, "couleur de la View", "view_color", "data"),
           (5.75, "position x, y", "pixel_x, pixel_y", "data"),
           (4.95, "mire ou jeu ? (SW16)", "test_pattern_on", "cmd"),
           (3.9, "synchros, zone visible", "timing_hs/vs/active", "data"),
           (2.75, "validation pixel", "pixel_tick", "cmd")]
    io_side(ax, ins, MARGIN, 1.7, 2.05, "in")
    outs = [(5.9, "couleur 3 × 10 bits", "VGA_R, VGA_G, VGA_B", "data"),
            (5.1, "zone visible (DAC)", "VGA_BLANK_N", "cmd"),
            (4.45, "toujours 0", "VGA_SYNC_N", "cmd"),
            (3.6, "synchros retardées", "VGA_HS, VGA_VS", "cmd"),
            (2.75, "horloge du DAC", "VGA_CLK", "cmd")]
    io_side(ax, outs, PAGE_W - MARGIN, 9.55, 9.9, "out")

    cols = [(2.9, "pixel n"), (4.55, "n + 1"), (6.55, "n + 2"), (7.85, "n + 3"), (8.95, "+ 20 ns")]
    for x, t in cols:
        ax.text(x, 6.85, t, fontsize=8.5, fontweight="bold", color=MUTED, ha="center", va="center")
        ax.plot([x, x], [6.72, 6.62], color=MUTED, lw=0.8)
    # rangée couleur
    box(ax, 3.05, 5.75, 1.25, 0.6, "video", "Mire", ["calculée"], mono=["Test_pattern_color"],
        kind="comb", fs=8.5)
    box(ax, 4.55, 5.75, 1.2, 0.55, "video", "Registre mire", mono=["pattern_color_r"], kind="reg", fs=8.5)
    box(ax, 5.45, 6.05, 0.55, 0.9, "video", "choix", kind="etat", fs=8.5)
    box(ax, 6.55, 6.05, 1.15, 0.6, "video", "Registre", ["noir hors zone"], mono=["rgb_r"], kind="reg", fs=8.5)
    box(ax, 7.95, 6.05, 1.1, 0.5, "video", "4 → 10 bits", ["recopie des bits"], kind="comb", fs=8.5)
    # rangée synchros
    box(ax, 4.55, 4.0, 1.45, 0.65, "video", "Alignement", ["+1 pixel"], mono=["hs_d, vs_d, active_d"],
        kind="reg", fs=8.5)
    box(ax, 6.55, 4.0, 1.45, 0.65, "video", "Registres de sortie", ["+1 pixel"],
        mono=["hs_r, vs_r, active_r"], kind="reg", fs=8.5)
    box(ax, 7.85, 3.3, 0.95, 0.55, "video", "+1 pixel", mono=["hs_dly"], kind="reg", fs=8.5)
    box(ax, 8.95, 3.3, 0.85, 0.55, "video", "+20 ns", mono=["hs_pin"], kind="reg", fs=8.5)
    # flèches couleur
    path(ax, [(2.05, 5.75), (2.425, 5.75)], "data")
    path(ax, [(3.675, 5.75), (3.95, 5.75)], "data")
    path(ax, [(5.15, 5.75), (5.175, 5.75)], "data")
    path(ax, [(2.05, 6.35), (5.175, 6.35)], "data")
    label(ax, 3.9, 6.5, "couleur de la View (déjà +1 pixel)", None)
    path(ax, [(2.05, 4.95), (5.45, 4.95), (5.45, 5.6)], "cmd")
    path(ax, [(5.725, 6.05), (5.975, 6.05)], "data")
    path(ax, [(7.125, 6.05), (7.4, 6.05)], "data")
    path(ax, [(8.5, 6.05), (8.85, 6.05), (8.85, 5.9), (9.55, 5.9)], "data")
    # flèches synchros
    path(ax, [(2.05, 3.9), (3.825, 3.9)], "data")
    path(ax, [(5.275, 4.0), (5.825, 4.0)], "data")
    path(ax, [(7.275, 4.15), (9.2, 4.15), (9.2, 5.1), (9.55, 5.1)], "cmd")
    label(ax, 8.3, 4.32, "zone visible", None)
    path(ax, [(6.55, 4.325), (6.55, 5.75)], "cmd")
    label(ax, 6.6, 5.05, "visible ?", None, ha="left")
    path(ax, [(7.275, 3.85), (7.6, 3.85), (7.6, 3.575)], "data")
    path(ax, [(8.325, 3.3), (8.525, 3.3)], "data")
    path(ax, [(9.375, 3.3), (9.45, 3.3), (9.45, 3.6), (9.55, 3.6)], "data")
    path(ax, [(2.05, 2.75), (9.55, 2.75)], "cmd")
    label(ax, 5.8, 2.75, "validation pixel → bascule VGA_CLK : front montant au milieu du pixel", None)
    ax.text(5.8, 4.6, "VGA_SYNC_N : constante 0 (pas de synchro sur le vert)", fontsize=8,
            color=MUTED, ha="center", va="center")
    ax.text(5.55, 3.25, "le DAC retarde la couleur de 1,5 pixel :", fontsize=8, color=MUTED, ha="center",
            va="center")
    ax.text(5.55, 3.09, "les synchros sont retardées de 60 ns aussi", fontsize=8, color=MUTED,
            ha="center", va="center")

    three_blocks(
        ax,
        "Cet étage aligne la couleur avec les synchros et les envoie au DAC et au connecteur VGA. "
        "Il choisit aussi entre l'image du jeu et la mire de test.",
        "La View donne sa couleur avec un pixel de retard : les synchros et la zone visible sont "
        "donc retardées d'un pixel, et la mire passe aussi par un registre. SW16 choisit la mire ou "
        "le jeu. Un deuxième registre sort tout en même temps ; la couleur y est forcée à noir hors "
        "zone visible, puis passée de 4 à 10 bits. Le DAC retarde la couleur de 1,5 pixel : HSYNC "
        "et VSYNC passent donc par un pixel et 20 ns de retard de plus.",
        ["au connecteur : paliers de 16, 96 et 48 pixels, et de 10, 2 et 33 lignes ;",
         "RGB = 0 quand VGA_BLANK_N = 0 ; VGA_SYNC_N toujours à 0 ;",
         "SW16 en haut : la mire ; en bas : l'écran du jeu."])
    end_page(fig)


# ============================================================================ B6 Random_Shape
def page_random():
    fig, ax = new_page("B6 · Random_Shape : le tirage de la forme",
                       "Registre à décalage à rétroaction (LFSR) de 16 bits, dans le contrôleur.",
                       "jeu", "Sarah")
    frame(ax, 1.9, 9.6, 2.3, 7.05, "jeu")
    io_side(ax, [(5.9, "horloge 50 MHz", "CLOCK", "cmd"), (4.2, "reset : graine", "RESET_N, SEED", "cmd")],
            MARGIN, 1.55, 1.9, "in")
    io_side(ax, [(3.45, "forme 0 à 6", "SHAPE", "data"), (5.78, "état (pour les tests)", "STATE", "data")],
            PAGE_W - MARGIN, 9.6, 9.95, "out")
    x0, w = 2.3, 0.4
    y = 5.9
    taps = [15, 13, 12, 10]
    win = [10, 5, 0]
    pos = {}
    for k, bit in enumerate(range(15, -1, -1)):
        x = x0 + k * w
        fill = "#D7D2F7" if bit in taps else ("#FFF1C9" if bit in win else "white")
        ax.add_patch(Rectangle((x, y - 0.2), w, 0.4, facecolor=fill, edgecolor=FAM["jeu"][1], lw=1.1, zorder=3))
        ax.text(x + w / 2, y, str(bit), fontsize=8.5, ha="center", va="center", zorder=4)
        pos[bit] = x + w / 2
    reg_right = x0 + 16 * w
    ax.text(5.0, 6.32, "registre lfsr : décalage d'un rang vers la gauche à chaque cycle", fontsize=8.5,
            color=FAM["jeu"][2], fontweight="bold", va="center")
    # rétroaction : bits 15, 13, 12, 10 -> OU exclusif -> bit 0
    xx, xy = 3.9, 6.85
    for b in taps:
        ax.plot([pos[b], pos[b]], [y + 0.2, 6.5], color=INK, lw=1.2, linestyle=(0, (4, 2.5)), zorder=2)
    ax.plot([pos[15], pos[10]], [6.5, 6.5], color=INK, lw=1.2, linestyle=(0, (4, 2.5)), zorder=2)
    path(ax, [(xx, 6.5), (xx, xy - 0.16)], "data")
    ax.add_patch(Circle((xx, xy), 0.16, facecolor="white", edgecolor=INK, lw=1.2, zorder=3))
    ax.text(xx, xy, "⊕", fontsize=11, ha="center", va="center", zorder=4)
    ax.text(2.3, 6.85, "bits 15, 13, 12, 10", fontsize=8, color=MUTED, va="center")
    path(ax, [(xx + 0.16, xy), (9.0, xy), (9.0, 6.0), (reg_right, 6.0)], "data")
    label(ax, 6.6, xy, "OU exclusif : le bit qui entre à droite (bit 0)", None)
    path(ax, [(reg_right, 5.78), (9.6, 5.78)], "data")
    # fenêtre de 3 bits
    for b in win:
        path(ax, [(pos[b], y - 0.2), (pos[b], 4.825)], "data")
    box(ax, 6.5, 4.55, 4.6, 0.55, "jeu", "bits 10, 5 et 0 → nombre de 0 à 7", kind="comb", fs=8.5)
    box(ax, 5.6, 3.45, 1.7, 0.6, "jeu", "égal à 7 ?", kind="etat", fs=8.5)
    path(ax, [(5.6, 4.275), (5.6, 3.75)], "data")
    box(ax, 8.3, 3.45, 1.5, 0.6, "jeu", "Forme gardée", ["0 à 6"], mono=["shape_r"], kind="reg", fs=8.5)
    path(ax, [(6.45, 3.45), (7.55, 3.45)], "cmd")
    label(ax, 7.0, 3.63, "non : écrire", None)
    path(ax, [(5.6, 3.15), (5.6, 2.75), (8.3, 2.75), (8.3, 3.15)], "cmd")
    label(ax, 6.95, 2.75, "oui : pas d'écriture, la forme garde sa valeur", None)
    path(ax, [(9.05, 3.45), (9.6, 3.45)], "data")
    ax.text(2.3, 3.55, "graine au reset : ACE1 (jamais 0)", fontsize=8, color=MUTED, va="center")
    ax.text(2.3, 3.35, "l'état 0000 resterait bloqué", fontsize=8, color=MUTED, va="center")
    ax.text(2.3, 2.6, "nouveau tirage à chaque cycle", fontsize=8, color=MUTED, va="center")

    three_blocks(
        ax,
        "Random_Shape fournit la forme de la prochaine pièce : un nombre de 0 à 6, tiré de façon "
        "pseudo-aléatoire. Le contrôleur le traduit en T, carré, barre, L, L inversé, S ou Z.",
        "Le registre de 16 bits se décale d'un rang à chaque cycle de 50 MHz. Le bit qui entre est "
        "le OU exclusif des bits 15, 13, 12 et 10 : le registre passe par les 65 535 valeurs non "
        "nulles avant de recommencer. Les bits 10, 5 et 0 donnent un nombre de 0 à 7 ; un 7 est "
        "refusé et la sortie garde sa valeur. Le contrôleur lit la sortie quand une pièce "
        "apparaît, pour choisir la suivante (celle de l'aperçu) : ce moment dépend du joueur, donc la suite n'est pas prévisible.",
        ["l'état n'est jamais 0 et revient à la graine après exactement 65 535 cycles ;",
         "les 7 valeurs apparaissent chacune environ 1/7 du temps ;",
         "après un reset, le registre reprend la graine ACE1."])
    end_page(fig)


# ============================================================================ B7 support
def sync_drawing(ax, x0, y0):
    """Synchroniseur : 2 bascules. Zone de 5,1 x 2,4 in, origine en bas à gauche."""
    f = x0 + 0.1
    frame(ax, f + 0.95, f + 4.35, y0 + 0.2, y0 + 2.35, "support", "Synchroniser (2 bascules)")
    io_side(ax, [(y0 + 1.2, "entrée", "KEY, DATA, SW", "data")], x0, x0 + 0.8, f + 0.95, "in")
    box(ax, f + 1.75, y0 + 1.2, 0.9, 0.6, "support", "bascule 1", mono=["stage1"], kind="reg", fs=8.5)
    box(ax, f + 3.2, y0 + 1.2, 0.9, 0.6, "support", "bascule 2", mono=["stage2"], kind="reg", fs=8.5)
    path(ax, [(f + 0.95, y0 + 1.2), (f + 1.3, y0 + 1.2)], "data")
    path(ax, [(f + 2.2, y0 + 1.2), (f + 2.75, y0 + 1.2)], "data")
    path(ax, [(f + 3.65, y0 + 1.2), (f + 4.35, y0 + 1.2)], "data")
    ax.text(f + 1.75, y0 + 0.66, "peut hésiter", fontsize=8, color=MUTED, ha="center")
    ax.text(f + 1.75, y0 + 0.5, "(métastable)", fontsize=8, color=MUTED, ha="center")
    ax.text(f + 3.2, y0 + 0.66, "propre", fontsize=8, color=MUTED, ha="center")
    ax.text(f + 2.47, y0 + 1.9, "à chaque front de 50 MHz", fontsize=8, color=MUTED, ha="center")
    ax.text(f + 4.43, y0 + 1.31, "sortie,", fontsize=8, va="center")
    ax.text(f + 4.43, y0 + 1.15, "2 cycles", fontsize=8, va="center")
    ax.text(f + 4.43, y0 + 0.99, "plus tard", fontsize=8, va="center")


def reset_drawing(ax, x0, y0):
    f = x0 + 0.1
    frame(ax, f + 0.95, f + 4.35, y0 + 0.2, y0 + 2.35, "support", "Reset synchronisé  [reset_sync]")
    io_side(ax, [(y0 + 1.2, "interrupteur", "SW17", "cmd")], x0, x0 + 0.8, f + 0.95, "in")
    box(ax, f + 1.35, y0 + 1.2, 0.42, 0.4, "support", "NON", kind="comb", fs=8.5)
    box(ax, f + 2.3, y0 + 1.2, 1.05, 0.6, "support", "bascule 1", mono=["reset_sync_reg"], kind="reg", fs=8.5)
    box(ax, f + 3.55, y0 + 1.2, 0.85, 0.6, "support", "bascule 2", mono=["RESET_N"], kind="reg", fs=8.5)
    path(ax, [(f + 0.95, y0 + 1.2), (f + 1.14, y0 + 1.2)], "cmd")
    path(ax, [(f + 1.56, y0 + 1.2), (f + 1.775, y0 + 1.2)], "cmd")
    path(ax, [(f + 2.825, y0 + 1.2), (f + 3.125, y0 + 1.2)], "cmd")
    path(ax, [(f + 3.975, y0 + 1.2), (f + 4.35, y0 + 1.2)], "cmd")
    ax.text(f + 4.43, y0 + 1.28, "vers tous", fontsize=8, va="center")
    ax.text(f + 4.43, y0 + 1.12, "les blocs", fontsize=8, va="center")
    ax.text(f + 2.65, y0 + 0.55, "SW17 en haut (1) → RESET_N = 0 : reset", fontsize=8, color=MUTED,
            ha="center")


def timegen_drawing(ax, x0, y0):
    f = x0 + 0.1
    frame(ax, f + 0.95, f + 4.35, y0 + 0.2, y0 + 2.35, "support", "Base de temps  [timegen]")
    io_side(ax, [(y0 + 1.2, "horloge", "50 MHz", "cmd")], x0, x0 + 0.8, f + 0.95, "in")
    box(ax, f + 2.1, y0 + 1.15, 1.55, 0.8, "support", "Compteur", ["0 → 499 999", "+1 à chaque cycle",
                                                               "puis retour à 0"],
        mono=[], kind="reg", fs=8.5)
    path(ax, [(f + 0.95, y0 + 1.15), (f + 1.325, y0 + 1.15)], "cmd")
    ax.add_patch(FancyArrowPatch((f + 2.6, y0 + 1.55), (f + 1.6, y0 + 1.55),
                                 connectionstyle="arc3,rad=0.55", arrowstyle="-|>", mutation_scale=11,
                                 lw=1.3, color=INK, zorder=2))
    box(ax, f + 3.65, y0 + 1.15, 0.95, 0.55, "support", "impulsion", mono=["time_10ms"], kind="reg", fs=8.5)
    path(ax, [(f + 2.875, y0 + 1.15), (f + 3.175, y0 + 1.15)], "cmd")
    path(ax, [(f + 4.125, y0 + 1.15), (f + 4.35, y0 + 1.15)], "cmd")
    ax.text(f + 4.43, y0 + 1.23, "top de", fontsize=8, va="center")
    ax.text(f + 4.43, y0 + 1.07, "10 ms", fontsize=8, va="center")
    ax.text(f + 2.65, y0 + 0.42, "1 pendant un seul cycle (20 ns), toutes les 10 ms", fontsize=8,
            color=MUTED, ha="center")


def pixel_drawing(ax, x0, y0):
    f = x0 + 0.1
    frame(ax, f + 0.95, f + 4.35, y0 + 0.2, y0 + 2.35, "support", "Validation pixel  [pixel_clock]")
    io_side(ax, [(y0 + 1.55, "horloge", "50 MHz", "cmd")], x0, x0 + 0.8, f + 0.95, "in")
    box(ax, f + 1.85, y0 + 1.55, 1.05, 0.5, "support", "bascule", mono=["pixel_tick"], kind="reg", fs=8.5)
    box(ax, f + 3.35, y0 + 1.55, 1.05, 0.5, "support", "bascule", mono=["vga_clk_r"], kind="reg", fs=8.5)
    path(ax, [(f + 0.95, y0 + 1.55), (f + 1.325, y0 + 1.55)], "cmd")
    path(ax, [(f + 1.15, y0 + 1.55), (f + 1.15, y0 + 1.97), (f + 3.35, y0 + 1.97), (f + 3.35, y0 + 1.8)], "cmd")
    ax.text(f + 3.1, y0 + 1.17, "chacune s'inverse à chaque front", fontsize=8, color=MUTED, ha="center",
            va="center")
    path(ax, [(f + 3.875, y0 + 1.55), (f + 4.35, y0 + 1.55)], "cmd")
    ax.text(f + 4.43, y0 + 1.55, "VGA_CLK", fontsize=8, va="center", family=MONO)
    path(ax, [(f + 1.85, y0 + 1.3), (f + 1.85, y0 + 0.98), (f + 4.35, y0 + 0.98)], "cmd")
    ax.text(f + 4.43, y0 + 1.06, "validation", fontsize=8, va="center")
    ax.text(f + 4.43, y0 + 0.9, "vidéo", fontsize=8, va="center")
    # chronogramme
    t0 = f + 1.75
    for i, (name, period) in enumerate([("50 MHz", 1), ("pixel_tick", 2)]):
        yy = y0 + 0.66 - i * 0.3
        ax.text(t0 - 0.06, yy + 0.06, name, fontsize=8, ha="right", va="center",
                family=MONO if i else None)
        xs, ys = [], []
        for k in range(12):
            v = (k // period) % 2 == 0
            xs += [t0 + k * 0.2, t0 + (k + 1) * 0.2]
            ys += [yy + (0.13 if v else 0), yy + (0.13 if v else 0)]
        ax.plot(xs, ys, color=FAM["support"][1], lw=1.0)


def shift_drawing(ax, x0, y0):
    """Lecture du 74HC165 : 4 états en carré."""
    f = x0 + 0.1
    frame(ax, f + 0.95, f + 4.35, y0 + 0.2, y0 + 2.35, "support", "Lecture de la manette  [Shift_Reader]")
    io_side(ax, [(y0 + 0.72, "bit lu", "DATA", "data")], x0, x0 + 0.8, f + 0.95, "in")
    xl, xr, yt, yb = f + 1.65, f + 3.6, y0 + 1.68, y0 + 0.72
    box(ax, xl, yt, 1.0, 0.42, "support", "attend", mono=["IDLE"], kind="etat", fs=8.5)
    box(ax, xr, yt, 1.0, 0.42, "support", "charge", mono=["LOAD"], kind="etat", fs=8.5)
    box(ax, xr, yb, 1.0, 0.42, "support", "lit un bit", mono=["SAMPLE"], kind="etat", fs=8.5)
    box(ax, xl, yb, 1.0, 0.42, "support", "décale", mono=["SHIFT"], kind="etat", fs=8.5)
    path(ax, [(xl + 0.5, yt), (xr - 0.5, yt)], "cmd")
    label(ax, (xl + xr) / 2, yt + 0.14, "toutes les 1 ms")
    path(ax, [(xr, yt - 0.21), (xr, yb + 0.21)], "cmd")
    path(ax, [(xr - 0.5, yb + 0.08), (xl + 0.5, yb + 0.08)], "cmd")
    path(ax, [(xl + 0.5, yb - 0.08), (xr - 0.5, yb - 0.08)], "cmd")
    label(ax, (xl + xr) / 2, yb - 0.24, "8 fois")
    path(ax, [(xl, yb + 0.21), (xl, yt - 0.21)], "cmd")
    label(ax, xl + 0.06, (yt + yb) / 2, "fini : 8 boutons mis à jour", ha="left")
    dot(ax, f + 1.08, yt + 0.32)
    path(ax, [(f + 1.08, yt + 0.32), (f + 1.25, yt + 0.19)], "cmd")
    ax.text(f + 4.43, yt + 0.08, "LOAD_N,", fontsize=8, va="center", family=MONO)
    ax.text(f + 4.43, yt - 0.08, "CLK", fontsize=8, va="center", family=MONO)
    ax.text(f + 4.43, yb + 0.08, "BUTTONS", fontsize=8, va="center", family=MONO)
    ax.text(f + 4.43, yb - 0.08, "(8 bits)", fontsize=8, va="center")


def repeat_drawing(ax, x0, y0):
    f = x0 + 0.1
    frame(ax, f + 0.95, f + 4.35, y0 + 0.2, y0 + 2.35, "support", "Répétition  [Auto_Repeat]")
    io_side(ax, [(y0 + 1.3, "maintenu", "HELD", "cmd")], x0, x0 + 0.8, f + 0.95, "in")
    yy = y0 + 1.3
    xs = [f + 1.45, f + 2.65, f + 3.85]
    for x, t, m in zip(xs, ["relâché", "attend", "répète"], ["RELEASED", "WAIT_DELAY", "REPEATING"]):
        box(ax, x, yy, 0.88, 0.46, "support", t, mono=[m], kind="etat", fs=8.5)
    path(ax, [(xs[0] + 0.44, yy), (xs[1] - 0.44, yy)], "cmd")
    path(ax, [(xs[1] + 0.44, yy), (xs[2] - 0.44, yy)], "cmd")
    label(ax, (xs[0] + xs[1]) / 2, yy + 0.38, "appui", "/ PULSE")
    label(ax, (xs[1] + xs[2]) / 2 - 0.02, yy + 0.38, "200 ms", "/ PULSE")
    ax.add_patch(FancyArrowPatch((xs[2] + 0.1, yy + 0.23), (xs[2] + 0.34, yy + 0.23),
                                 connectionstyle="arc3,rad=-1.7", arrowstyle="-|>", mutation_scale=10,
                                 lw=1.3, color=INK, zorder=2))
    label(ax, xs[2] - 0.02, yy + 0.6, "50 ms / PULSE")
    path(ax, [(xs[2], yy - 0.23), (xs[2], yy - 0.6), (xs[0], yy - 0.6), (xs[0], yy - 0.23)], "cmd")
    path(ax, [(xs[1], yy - 0.23), (xs[1], yy - 0.6)], "cmd", head=False)
    label(ax, (xs[0] + xs[2]) / 2, yy - 0.6, "bouton relâché")
    ax.text(f + 4.43, yy + 0.08, "une", fontsize=8, va="center")
    ax.text(f + 4.43, yy - 0.08, "colonne", fontsize=8, va="center")


def support_page(title, subtitle, owner_band, blocks):
    fig, ax = new_page(title, subtitle, "support", owner_band)
    for k, (draw, owner, role, comment, tests) in enumerate(blocks):
        x0 = MARGIN + k * 5.45
        draw(ax, x0, 4.4)
        ax.text(x0 + 0.1 + 4.35, 4.4 + 2.47, owner, fontsize=8, fontweight="bold",
                color=FAM["support"][2], ha="right", va="center")
        stacked_blocks(ax, x0, 4.3, 5.0, role, comment, tests)
    end_page(fig)


def page_support1():
    support_page(
        "B7 · Blocs de support (1) : synchroniseur et reset",
        "Deux petits blocs du top-level qui rendent les entrées sûres.", "Kabirou",
        [(sync_drawing, "Kabirou",
          "Rendre un signal extérieur (bouton, interrupteur) sûr pour l'horloge de 50 MHz.",
          "Le signal peut changer à n'importe quel moment. La première bascule peut alors hésiter un "
          "court instant entre 0 et 1 ; elle a un cycle entier pour se stabiliser avant que la "
          "deuxième ne la lise. La sortie arrive 2 cycles (40 ns) plus tard. Input_Unit "
          "inverse ensuite les KEY, car un bouton de la carte appuyé vaut 0.",
          ["après chaque front, la sortie vaut l'entrée vue deux fronts plus tôt ;",
           "une version à une seule bascule doit être détectée par le test."]),
         (reset_drawing, "Kabirou",
          "Produire le signal de reset de tout le circuit à partir de l'interrupteur SW17.",
          "SW17 en haut met RESET_N à 0 après deux bascules. Toutes les bascules du design se "
          "remettent à zéro dès que RESET_N vaut 0, et redémarrent ensemble sur le même front quand "
          "il revient à 1. Au démarrage du FPGA, ces bascules valent 0 : le circuit commence donc en "
          "reset.",
          ["SW17 en haut = reset ; en bas = jeu ;",
           "RESET_N revient à 1 sur un front d'horloge, 2 cycles après SW17."])])


def page_support2():
    support_page(
        "B8 · Blocs de support (2) : base de temps et validation pixel",
        "Les deux rythmes du design, tirés de la même horloge de 50 MHz.", "Sarah · Kabirou",
        [(timegen_drawing, "Sarah",
          "Donner la base de temps du jeu : une impulsion d'un cycle toutes les 10 ms.",
          "Un compteur va de 0 à 499 999 au rythme de 50 MHz. Quand il arrive au bout, il repart à 0 "
          "et la sortie vaut 1 pendant un seul cycle. Ce n'est pas une horloge : le contrôleur compte "
          "ces impulsions dans ses process cadencés à 50 MHz.",
          ["une impulsion exactement tous les 500 000 cycles, longue d'un cycle ;",
           "aucun testbench actuel ne mesure cette période : les tests du contrôleur fabriquent "
           "leur propre top de 10 ms."]),
         (pixel_drawing, "Kabirou",
          "Donner le rythme de 25 MHz de la vidéo sans créer une deuxième horloge.",
          "Une bascule s'inverse à chaque front de 50 MHz : la validation pixel vaut 1 un cycle sur "
          "deux. VGA_Timing, la View et la sortie vidéo n'avancent que quand elle vaut 1. Une "
          "deuxième bascule identique sort sur la broche VGA_CLK pour le DAC : son front montant "
          "tombe au milieu de chaque pixel.",
          ["la validation pixel vaut 1 exactement un cycle sur deux ;",
           "VGA_CLK : période 40 ns, 20 ns à 1, front montant 20 ns après le changement des "
           "données."])])


def page_input():
    support_page(
        "B9 · Input_Unit : la lecture de la manette et la répétition",
        "SW15 en bas : les 4 KEY. SW15 en haut : la manette, 8 boutons lus par 3 fils (LOAD_N, CLK, DATA).",
        "Kabirou",
        [(shift_drawing, "Kabirou",
          "Lire les 8 boutons de la manette à travers le registre à décalage 74HC165.",
          "Toutes les 1 ms, LOAD_N passe à 0 pendant 1 µs : la puce copie les 8 boutons. Ensuite, 8 fois, le "
          "FPGA lit DATA puis envoie un coup d'horloge pour faire sortir le bouton suivant. Le premier bit lu "
          "est gauche, le dernier la réserve. Les 8 boutons sont mis à jour ensemble à la fin : jamais un "
          "mélange de deux lectures. CLK n'est qu'une sortie, elle ne cadence rien dans le FPGA.",
          ["chaque bouton seul donne le bon bit, et lui seul ;",
           "des boutons qui changent pendant une lecture ne donnent jamais un mélange ;",
           "pas encore testé avec la vraie manette : SW15 en bas si elle n'est pas branchée."]),
         (repeat_drawing, "Kabirou",
          "Transformer gauche ou droite maintenu en une suite d'impulsions, une par colonne.",
          "L'appui donne une impulsion tout de suite, une deuxième après 200 ms, puis une toutes les 50 ms. "
          "Relâcher revient au début : un appui bref déplace la pièce d'une seule colonne. Il y a un "
          "exemplaire pour gauche et un pour droite ; droite est ignorée tant que gauche est maintenue. Les "
          "autres boutons (rotation, drop, garder, start) vont directement au contrôleur, qui réagit une fois "
          "par appui.",
          ["un appui bref = une impulsion ; maintenu : 20 tops, puis tous les 5 tops ;",
           "aucune impulsion en mode KEY."])])


# ============================================================================ main
def main(out):
    global pdf
    with PdfPages(out, metadata={"Title": "Tetris_DE2_70 : diagrammes du système",
                                 "Subject": "Schéma des signaux et machines à états par bloc"}) as p:
        pdf = p
        page_cover()
        page_signal_flow()
        page_controller()
        page_datapath()
        page_view()
        page_vga()
        page_video_out()
        page_random()
        page_support1()
        page_support2()
        page_input()
    assert page_no == TOTAL_PAGES, page_no
    print(f"{out} : {page_no} pages")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "docs/Tetris_Diagrams.pdf")
