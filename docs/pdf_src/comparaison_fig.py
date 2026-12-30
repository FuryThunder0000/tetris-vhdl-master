"""Figures du PDF « version d'origine et version finale ». Usage : python comparaison_fig.py <dossier>

Images de docs/img/compare/ :
- original_a.png, original_b.png : écran du projet d'origine (commit fe33d16), simulé avec GHDL et un
  modèle de la SRAM ; b est prise 30 pièces après a ;
- game_over_before_fix.png : fin de partie de notre version avant la correction 11d7a05.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "img")
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
INK, MUTED, GREY, ACC = "#222222", "#5F6368", "#8A8F98", "#4B3FC0"
plt.rcParams["font.family"] = "DejaVu Sans"


def shot(name, scale, box=None):
    im = Image.open(os.path.join(IMG, name)).convert("RGB")
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST) if scale > 1 else im
    return im.crop(box) if box else im


def panels(items, out, width=7.0):
    """Images côte à côte, titre au-dessus, légende dessous."""
    f, axs = plt.subplots(1, len(items), figsize=(width, items[0][0].height / items[0][0].width * width / len(items) + 0.62))
    for a, (im, title, text) in zip(axs, items):
        a.imshow(im)
        a.axis("off")
        a.set_title(title, fontsize=8.6, fontweight="bold", color=INK, loc="left", pad=5)
        a.text(0, -0.03, text, fontsize=7.4, color=MUTED, transform=a.transAxes, va="top")
    f.subplots_adjust(left=0.005, right=0.995, top=0.9, bottom=0.1, wspace=0.05)
    f.savefig(os.path.join(OUT, out), dpi=220)
    plt.close(f)


VUE = (0, 0, 660, 832)      # terrain et panneau, à l'échelle 2
panels([(shot("compare/original_a.png", 2, VUE), "Version d'origine", "terrain seul"),
        (shot("screens/2_playing.png", 1, VUE), "Version finale", "terrain, pièce suivante, score, pièce gardée")],
       "ecrans.png", 5.6)
panels([(shot("compare/original_a.png", 2, VUE), "Origine : la pile touche le haut", "la partie continue"),
        (shot("compare/original_b.png", 2, VUE), "Origine : 30 pièces plus tard", "seul le haut de la pile a changé"),
        (shot("screens/5_game_over.png", 1, VUE), "Finale : fin de partie", "bordure blanche, un bouton relance")],
       "fin.png")
HAUT = (0, 0, 430, 420)
panels([(shot("compare/game_over_before_fix.png", 1, HAUT), "Avant", "la barre orange cache un coin du carré"),
        (shot("screens/5_game_over.png", 1, HAUT), "Après", "la pile reste visible")], "corr_pile.png", 4.6)

# Tirage : 6 000 pièces pour l'origine (tirage simulé), 10 429 pour la version finale (200 parties)
noms = ["T", "carré", "barre", "L", "L inversé", "S (DOG_L)", "Z (DOG_R)"]
orig = [1009, 1025, 1012, 975, 999, 980, 0]
fin = [650 + 836, 654 + 834, 726 + 848, 685 + 799, 658 + 836, 643 + 743, 661 + 856]
f, axs = plt.subplots(1, 2, figsize=(7.0, 2.35), sharey=True)
for a, vals, col, t in ((axs[0], orig, GREY, "Version d'origine (6 000 pièces)"),
                        (axs[1], fin, ACC, f"Version finale ({sum(fin):,} pièces)".replace(",", " "))):
    pc = [100 * v / sum(vals) for v in vals]
    y = range(len(noms))[::-1]
    a.barh(list(y), pc, height=0.6, color=col)
    for yy, v in zip(y, pc):
        a.text(v + 0.3, yy, f"{v:.1f} %".replace(".", ","), fontsize=7.4, va="center", color=INK, fontweight="bold" if v == 0 else "normal")
    a.set_yticks(list(y), noms, fontsize=7.8)
    a.set_title(t, fontsize=8.6, fontweight="bold", color=INK, loc="left")
    a.set_xlim(0, 21)
    a.set_xticks([])
    a.tick_params(length=0)
    for s in a.spines.values():
        s.set_visible(False)
f.tight_layout()
f.savefig(os.path.join(OUT, "tirage.png"), dpi=220)
print("figures ok")
