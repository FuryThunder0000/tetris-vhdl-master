"""PDF « version d'origine et version finale ». Usage : python comparaison.py <sortie.pdf> <dossier_figures>

Les chiffres sont saisis à la main : compilation des deux versions avec Quartus 13.0 SP1, mesures du
code d'origine dans GHDL (commit fe33d16), résultats de sim/run_all.sh pour la version finale.
"""
import os
import sys

from common import *  # noqa: F401,F403

OUT, FIG = sys.argv[1:3]
TITLE = "Tetris : version d'origine et version finale"
TITRE1 = "Tetris : de l'origine à notre version"
fig = lambda n, w, c: figure(os.path.join(FIG, n), w, c)
_n = [0]


def titre(text, intro, family="mvc"):
    _n[0] += 1
    return section_header(_n[0], text, intro, "", family, "")


def avant_apres(avant, apres):
    """Deux extraits de code côte à côte."""
    col = lambda t, code: [Paragraph(md(f"**{t}**"), cap), Preformatted(code, ParagraphStyle("c", parent=code_st, fontSize=6.7, leading=8.6))]
    t = Table([[col("Avant", avant), col("Maintenant", apres)]], colWidths=[87 * mm, 87 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F6F7F9")), ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CDD3DA")),
                           ("LINEAFTER", (0, 0), (0, 0), 0.5, colors.HexColor("#CDD3DA")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return KeepTogether([t, Spacer(1, 6)])


def correction(num, nom, trouve, commit, probleme, cause, solution, preuve, extra=()):
    rows = [["Problème", probleme], ["Cause", cause], ["Correction", solution], ["Vérification", preuve]]
    t = Table([[Paragraph(md(a), cell_b), Paragraph(md(b), cell)] for a, b in rows], colWidths=[24 * mm, 150 * mm])
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#CDD3DA")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#CDD3DA")), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    head = [sub(f"{num} {nom}"), Paragraph(md(f"Trouvé par : {trouve} · commit `{commit}`"), cap), t, Spacer(1, 4)]
    return [KeepTogether(head + list(extra))]


story = [Paragraph(TITRE1, title_st),
         P("Ce document compare le projet de départ, **tetris-vhdl** de Primiano Tucci (carte DE1, licence GPL), et notre version pour la "
           "DE2-70. Il sépare trois choses : ce que nous avons **ajouté**, ce que nous avons **amélioré** dans l'existant, et les erreurs "
           "que nous avons **corrigées dans notre propre version**."),
         P("Sources : le code des deux versions (commits `fe33d16` et `" + COMMIT + "`), une compilation de chacune avec Quartus 13.0 SP1, et des "
           "simulations GHDL des deux.", small)]
story += fig("ecrans.png", 116, "Les deux jeux, tels que le circuit les dessine en simulation (joueur simulé, parties différentes).")
story += [sub("En bref")]
story += table(["", "Version d'origine", "Version finale"], [
    ["Carte", "DE1, Cyclone II EP2C20F484C7", "DE2-70, Cyclone II EP2C70F896C6"],
    ["Image", "dessinée dans une SRAM externe, puis relue", "calculée au passage de chaque pixel, sans mémoire"],
    ["Horloges", "PLL, 50 MHz et 100 MHz", "50 MHz seulement"],
    ["Commandes", "4 boutons `KEY`", "4 boutons `KEY` ou manette à 8 boutons"],
    ["Pièces tirées", "6 formes sur 7", "7 formes, équiprobables"],
    ["Rotation", "toujours acceptée", "refusée contre un mur ou un bloc"],
    ["Fin de partie", "aucune, il faut un reset", "détectée, signalée, relance par un bouton"],
    ["Affichage en plus du terrain", "aucun", "pièce suivante, score, pièce gardée, pause"],
    ["Tests automatiques", "aucun fourni", "14 bancs de test"]], [40, 62, 72])
story += [P("**Ce que nous avons gardé.** L'organisation en trois blocs (`Tetris_Controller`, `Tetris_Datapath`, `Tetris_View`), les noms des "
            "signaux, les 7 pièces et leur pivot, la formule de rotation, l'effacement des lignes, la règle de la pièce qui n'entre dans le "
            "terrain qu'une fois posée, et la géométrie du dessin (cases de 20 pixels, bordure rouge). C'était un projet d'enseignement : "
            "l'auteur signale lui-même dans le code que le contrôle de la rotation reste à faire.")]

# ---------------------------------------------------------------- nouvelles fonctions
story += [PageBreak()] + titre("Nouvelles fonctions", "ce qui n'existait pas dans la version d'origine", "video")
story += table(["Fonction", "Ce qu'elle apporte", "Où dans le code"], [
    ["**Fin de partie et relance**", "Si une pièce neuve n'a pas la place d'apparaître, le jeu s'arrête et la bordure devient blanche. Un nouvel appui vide "
     "le terrain et relance. Dans l'origine, l'ordre `CLEAR` existait mais n'était jamais envoyé.", "`Tetris_Controller` : `ST_GAME_OVER`, `ST_RESTART`"],
    ["**Pièce suivante**", "Une boîte à droite du terrain montre la prochaine pièce, tirée une apparition à l'avance.", "`next_piece`, `Tetris_View`"],
    ["**Score**", "6 chiffres : 100, 300, 500 ou 800 points pour 1, 2, 3 ou 4 lignes effacées d'un coup.", "`Score_counter`, police 5 × 7"],
    ["**Manette à 8 boutons**", "Circuit conçu par l'équipe (filtres RC, 74HC14, 74HC165), lu sur 3 fils chaque milliseconde. `SW15` choisit manette ou `KEY`.",
     "`Input_Unit`, `Shift_Reader`"],
    ["**Répétition automatique**", "Sur la manette, gauche et droite agissent tout de suite, puis après 200 ms, puis toutes les 50 ms.", "`Auto_Repeat`"],
    ["**Chute directe**", "Drop pose la pièce en moins de 1 µs : 2 cycles par ligne.", "`ST_DROP`, `ST_DROP_WAIT`"],
    ["**Pièce gardée**", "Hold met la pièce de côté et la rend plus tard, une fois par pièce. Une boîte la montre.", "`held_piece`, `hold_used`"],
    ["**Pause**", "Start fige le jeu et affiche PAUSE.", "`ST_PAUSED`"],
    ["**Mire de test**", "`SW16` affiche des barres de couleur, pour vérifier l'écran sans le jeu.", "`Tetris_DE2_70`"],
    ["**Vérification**", "14 bancs de test, dont un qui joue 200 parties complètes contre un modèle de référence.", "`sim/`"]], [38, 92, 44])
story += [P("La chute directe, la pièce gardée et la pause sont réservées à la manette : la carte n'a que 4 boutons.", small)]
story += [sub("La fin de partie, avant et maintenant")]
story += fig("fin.png", 158, "À gauche et au centre, le code d'origine : la pile touche le haut, mais les pièces continuent d'apparaître et de remplacer les blocs "
             "du haut. À droite, notre version.")
story += [P("Mesure sur le code d'origine, sans déplacer les pièces : la pile touche le haut après une dizaine de pièces. Sur 700 pièces, 692 sont "
            "apparues bloquées et `CLEAR` n'a jamais été envoyé.")]

# ---------------------------------------------------------------- améliorations
story += [PageBreak()] + titre("Améliorations de l'existant", "la fonction existait déjà ; elle marche mieux ou plus simplement", "mvc")
story += [sub("Le jeu")]
story += table(["Fonction", "Version d'origine", "Version finale"], [
    ["**Rotation**", "`CAN_ROTATE` toujours à '1' : une pièce pouvait tourner dans un mur ou sur des blocs", "les 4 blocs tournés sont testés : dans le terrain et sur une case vide"],
    ["**Rotation du carré**", "le décalait d'une case, car son pivot est un coin", "le carré ne tourne pas"],
    ["**Tirage**", "compteur de 0 à 5 : la 7e forme n'apparaissait jamais", "registre LFSR de 16 bits, 7 formes à 1/7 chacune"],
    ["**« Bas » maintenu**", "gauche, droite et rotation ne répondaient plus", "tous les mouvements restent possibles"],
    ["**Déplacement tenu**", "un pas toutes les 200 ms, dont un sur cinq perdu", "un pas toutes les 100 ms (`KEY`), aucun perdu"],
    ["**Accélération**", "pouvait attendre jusqu'à 0,5 s la fin du décompte lent", "agit en 100 ms au plus"],
    ["**Première pièce**", "un carré dans le coin en haut à gauche", "un carré à la place normale, au centre"],
    ["**Bornes**", "positions calculées sans protection", "un mouvement qui sort du terrain est ignoré"]], [34, 70, 70])
story += [avant_apres("CAN_ROTATE <= '1'; --TODO rotation detection",
                      "if (not Inside_board(rotated_blocks(i))) then\n    CAN_ROTATE <= '0';\nelsif (board.cells(Clamp_col(...),\n       Clamp_row(...)).filled = '1') then\n    CAN_ROTATE <= '0';\nend if;")]
story += fig("tirage.png", 160, "Part de chaque forme. Origine : tirage simulé avec des appuis au hasard. Finale : les 200 parties de `tb_Tetris_Random_Play`.")
story += [P("**Pourquoi « bas » bloquait les mouvements.** Les deux minuteries comptaient les mêmes tops de 10 ms. Avec « bas » maintenu, chaque mouvement tombait "
            "sur le même cycle qu'une chute, et la chute était prioritaire. Mesure sur le code d'origine, « bas » et gauche tenus 1 s : 0 mouvement. "
            "L'échéance des mouvements est maintenant retardée de deux cycles.")]
story += [sub("La vidéo et l'architecture")]
story += table(["Élément", "Version d'origine", "Version finale"], [
    ["**Affichage**", "la vue envoie des ordres de dessin ; deux images dans la SRAM, échangées à chaque mouvement (`REDRAW`)", "la vue demande la case sous le faisceau et sort sa couleur ; ni SRAM, ni `REDRAW`"],
    ["**Résolution**", "512 × 480, 527 lignes par trame (environ 59,3 Hz)", "640 × 480, 525 lignes par trame, minutage standard à 60 Hz"],
    ["**Couleur**", "12 bits, réduits à 8 bits dans la SRAM", "12 bits conservés, étendus à 30 bits pour le convertisseur ADV7123"],
    ["**Horloges**", "jeu à 50 MHz, vidéo à 100 MHz ; 36 passages non synchronisés signalés par Quartus", "une horloge de 50 MHz et des validations ; aucun passage entre horloges"],
    ["**Entrées et reset**", "boutons lus sans synchronisation ; reset synchronisé sur une autre horloge que celle du jeu", "2 bascules par entrée ; reset synchronisé sur l'horloge du jeu"],
    ["**Portabilité**", "quelques écritures acceptées par Quartus seulement", "code lu par Quartus et par GHDL"]], [34, 70, 70])
story += [P("Les boutons « bas » et « droite » ont aussi été échangés : `KEY2` = bas, `KEY1` = droite (l'inverse dans l'origine).", small)]

# ---------------------------------------------------------------- nos corrections
story += [CondPageBreak(95 * mm), Spacer(1, 8)] + titre("Corrections de notre version", "erreurs apparues ou restées dans notre code, puis corrigées", "tb")
story += [P("Ces erreurs ne viennent pas d'une comparaison avec l'origine : nous les avons trouvées en testant **notre** version, en simulation ou en jouant sur la "
            "carte. Elles sont dans l'ordre où elles ont été corrigées.")]
story += correction("3.1", "Image décalée par rapport aux synchronisations", "lecture de la fiche technique de l'ADV7123, puis simulation", "a094053",
    "L'image sortait du convertisseur 60 ns, soit 1,5 pixel, après les signaux `HSYNC` et `VSYNC`.",
    "La couleur traverse le convertisseur, qui a un cycle de retard. Les synchronisations vont directement au connecteur. La DE1 n'a pas ce convertisseur.",
    "`HSYNC` et `VSYNC` sont retardés de la même durée.",
    "`tb_Tetris_DE2_70` mesure les marges au connecteur avec un modèle de l'ADV7123 : 16, 96 et 48 pixels, comme dans la norme.")
story += correction("3.2", "Fausses fins de partie", "simulation, `tb_Tetris_Random_Play`", "16aa5a0",
    "Une partie pouvait s'arrêter alors que la pièce neuve avait la place, ou continuer alors qu'elle était bloquée.",
    "Le mouvement d'un bouton tenu arrivait un cycle après l'apparition, donc avant le test de fin de partie. Le test portait sur une pièce déjà déplacée.",
    "La pièce neuve ne bouge plus avant son test, au plus 10 ms après son apparition.",
    "Le contrôleur précédent échoue dès la première partie simulée.")
story += correction("3.3", "Pièce apparue sur la pile", "essai sur la carte", "819a5e0",
    "En fin de partie, une pièce neuve pouvait apparaître sur des blocs, continuer à tomber et les remplacer.",
    "Notre test de fin de partie regardait seulement si la pièce pouvait descendre (`CAN_MOVE_DOWN`), pas si elle était déjà sur des blocs.",
    "Nouveau signal `PIECE_OVERLAPS`, lu seulement au moment de l'apparition : la partie s'arrête.",
    "`tb_Tetris_Controller` et `tb_Tetris_Random_Play` ; les bancs de test précédents ne cherchaient pas ce cas.")
story += correction("3.4", "Plusieurs rotations par appui", "essai sur la carte", "ceec1e7",
    "Un appui normal sur `KEY0` faisait tourner la pièce 1 à 3 fois : impossible à doser.",
    "La rotation se répétait tant que le bouton était tenu, comme dans l'origine (200 ms). En passant les mouvements à 100 ms, nous l'avions rendue deux fois plus rapide.",
    "Une rotation par appui : le front du bouton est mémorisé jusqu'à la prochaine échéance. Gauche et droite se répètent toujours.",
    "`tb_Tetris_Controller` : bouton tenu 1 s, une seule rotation (5 avant la correction) ; un appui très court est pris en compte.")
story += correction("3.5", "Pièce bloquée dessinée sur la pile", "essai sur la carte", "11d7a05",
    "Après la correction 3.3, la partie s'arrêtait bien, mais la dernière pièce restait dessinée par-dessus les blocs.",
    "Pour l'affichage, `CellQuery` superposait toujours la pièce qui tombe au terrain.",
    "Une pièce qui chevauche la pile n'est plus dessinée.",
    "`tb_Tetris_Datapath_board` avec les 7 formes, et les 200 cases comparées à la fin de chacune des 200 parties ; puis confirmé sur la carte.",
    extra=[avant_apres("if(falling_piece.blocks(i) = QUERY_CELL) then", "if(falling_piece.blocks(i) = QUERY_CELL\n   and overlaps = '0') then")._content[0], Spacer(1, 6)]
          + fig("corr_pile.png", 100, "La même fin de partie, avant et après la correction 3.5 (haut du terrain).")[0]._content)
story += [sub("Réglages du matériel, sans changement du VHDL")]
story += bullets([
    "**Manette muette** : la broche 15 (`CE`) du 74HC165 n'était pas à la masse, donc le circuit ignorait l'horloge. Trouvé à l'oscilloscope : `CLK` et `LOAD` "
    "étaient corrects, mais `DATA` ne suivait que le premier bouton. Une fois réparée, la manette a été mesurée à l'analyseur logique : les huit "
    "boutons arrivent chacun à leur place.",
    "**Image décalée à l'écran** : corrigée par le réglage de position du moniteur."])

# ---------------------------------------------------------------- bilan
story += [CondPageBreak(110 * mm)] + titre("Bilan chiffré", "les deux versions compilées avec Quartus II 13.0 SP1", "infra")
story += table(["Grandeur", "Version d'origine", "Version finale"], [
    ["Éléments logiques", "4 975 (27 % de l'EP2C20)", "6 282 (9 % de l'EP2C70)"],
    ["Registres", "1 472", "1 597"],
    ["Mémoire externe", "SRAM, 2 images", "aucune"],
    ["PLL", "1", "0"],
    ["Marge de setup la plus faible", "2,396 ns, sur l'horloge de 100 MHz", "5,336 ns, sur l'horloge de 50 MHz"],
    ["Marge de setup de la logique du jeu", "6,081 ns", "5,336 ns"],
    ["Avertissements à la compilation", "425", "63"],
    ["VHDL du circuit, hors PLL générée", "1 617 lignes", "2 480 lignes"],
    ["VHDL des tests", "0", "5 330 lignes"]], [62, 56, 56])
story += table(["Fonctions combinatoires par bloc", "Version d'origine", "Version finale"], [
    ["Chemin de données", "4 361", "5 343"], ["Contrôleur", "88", "345"], ["Vue", "121", "361"],
    ["Mémoire d'image et minutage VGA", "359", "44"], ["Lecture des entrées", "–", "80"], ["Top-level", "33", "61"], ["**Total**", "**4 962**", "**6 234**"]], [62, 56, 56])
story += [P("Notre version utilise 26 % d'éléments logiques en plus. Le contrôle de la rotation en représente environ 950 à lui seul. En échange, elle n'a plus besoin "
            "de mémoire externe ni de PLL. La marge du jeu baisse un peu, mais reste large. Les deux FPGA ont des vitesses différentes (C7 et C6), donc les marges "
            "se comparent à titre indicatif.")]
story += [sub("Ce qui reste ouvert")]
story += bullets([
    "Les niveaux de vitesse n'existent dans aucune des deux versions ; la vitesse de chute est déjà un signal, prêt à être modifié.",
    "La broche 10 (`DS`) du 74HC165 est à relier à la masse sur la manette ; c'est sans effet sur le jeu.",
    "Le huitième bouton de la manette (Spare) n'a pas de fonction."])
build(story, OUT, TITLE)
