"""Simulation et vérification de Tetris_DE2_70 (PDF, en français).

Usage: python simu.py <sortie.pdf> <dossier_figures> <dossier_images>
  figures : voir simu_fig.py ; images : tb_Tetris_View.png et tb_Tetris_Datapath_View.png,
  converties depuis sim/out/ (voir build_all.sh).
Les chiffres viennent d'une exécution de sim/run_all.sh et sim/screenshots.sh : à relire
si le design ou les testbenches changent.
"""
import os
import sys

from common import *  # noqa: F401,F403

OUT, FIG, FRAMES = sys.argv[1:4]
story = []


def fig(name, **kw):
    return figure(os.path.join(FIG, name), **kw)


def images_row(paths, captions, width_mm=174, gap_mm=3):
    n = len(paths)
    w = (width_mm - gap_mm * (n - 1)) / n
    cells, caps = [], []
    for pth, c in zip(paths, captions):
        im = Image(pth)
        iw, ih = im.imageWidth, im.imageHeight
        im.drawWidth = w * mm
        im.drawHeight = w * mm * ih / iw
        cells.append(im)
        caps.append(Paragraph(md(c), cap))
    t = Table([cells, caps], colWidths=[(w + gap_mm) * mm] * n)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    return [t, Spacer(1, 6)]


def card(dut, stim, checks, result, mutation=None):
    rows = [["**Module testé**", dut], ["**Stimuli**", stim], ["**Vérifications**", checks],
            ["**Résultat (ce run)**", result]]
    if mutation:
        rows.append(["**Test de mutation**", mutation])
    data = [[Paragraph(md(a), cell), Paragraph(md(b), cell)] for a, b in rows]
    t = Table(data, colWidths=[32 * mm, 142 * mm])
    t.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CDD3DA")),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F3F4F6")),
        ("BACKGROUND", (1, 3), (1, 3), colors.HexColor("#E6F4EA")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return [t, Spacer(1, 5)]


# ---------------------------------------------------------------- page 1
story += [
    Paragraph("Tetris_DE2_70 : simulation et vérification", title_st),
    P("Testbenches, scripts, outil Python et résultats de la branche `" + BRANCH + "` "
      "(commit `" + COMMIT + "`). Tous les chiffres de ce document viennent d'une exécution complète "
      "faite pour ce document avec GHDL 6.0.0 : `bash sim/run_all.sh` puis `bash sim/screenshots.sh`.",
      small),
    Spacer(1, 4),
    P("La version du Step 12 a tourné sur la carte (image correcte après réglage de la position sur le "
      "moniteur). La suite, manette comprise, n'est **vérifiée qu'en "
      "simulation**. Chaque testbench est **auto-vérifiant** : il calcule lui-même ce que le "
      "design doit produire, compare, et termine par `PASS` ou par une erreur. Personne n'a besoin "
      "de lire des chronogrammes pour savoir si le design est correct."),
]
story += [sub("Résultat global")]
summary = Table([[Paragraph(md("**15 / 15 simulations PASS**"), ParagraphStyle(
    "big", parent=body, fontSize=13, leading=17, textColor=colors.HexColor("#1E7B34"))),
    Paragraph(md("`sim/run_all.sh` : 14 testbenches (l'un joue deux fois), 76 s de calcul sur "
                 "le PC, code de retour 0. `sim/screenshots.sh` : 49 s, 6 images. Aucune erreur ; seulement "
                 "4 avertissements « metavalue » avant le reset du top-level (30 premières ns)."), body)]], colWidths=[58 * mm, 116 * mm])
summary.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#E6F4EA")),
                             ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#2E9B6E")),
                             ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                             ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 7),
                             ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
story += [summary, Spacer(1, 6)]
story += [sub("Contenu du dossier sim/")]
story += table(
    ["Fichier", "Rôle", "Section"],
    [
        ["`run_all.sh`", "script de régression : analyse le design, lance les 14 testbenches", "1"],
        ["`tb_tetris_model.vhd`", "paquetage : modèle de référence du plateau et des pièces", "2"],
        ["`hc165_model.vhd`", "modèle du registre 74HC165 de la manette, contrôle aussi les impulsions", "3.9"],
        ["`tb_Synchroniser`, `tb_Input_Unit`, `tb_Random_Shape`, `tb_VGA_Timing`, `tb_Tetris_View`",
         "testbenches unitaires (un module)", "3"],
        ["`tb_Tetris_Datapath_board`, `tb_Tetris_Datapath_moves`, `tb_Tetris_Controller`, "
         "`tb_Tetris_Controller_rows`", "testbenches unitaires du Datapath et du Controller", "3"],
        ["`tb_Tetris_Datapath_View`, `tb_Tetris_Game`, `tb_Tetris_Gamepad`, `tb_Tetris_Random_Play`, `tb_Tetris_DE2_70`",
         "testbenches d'intégration (plusieurs modules, jusqu'au top-level)", "4"],
        ["`tb_Tetris_Screenshots.vhd`, `screenshots.sh`", "captures d'écran du jeu (hors régression)", "5"],
        ["`ppm2png.py`", "outil Python : convertit les images .ppm en .png", "5"],
        ["`work/`, `work_screens/`, `out/`", "fichiers générés (bibliothèques GHDL, images), "
         "ignorés par git", ""],
    ],
    [68, 88, 18])

# ---------------------------------------------------------------- 1. outils
story += [CondPageBreak(110 * mm)]
story += section_header("1", "Outils et méthode", "GHDL, run_all.sh, testbenches auto-vérifiants",
                        "", "infra", "sim/run_all.sh")
story += [P("**GHDL** est un simulateur VHDL libre (version 6.0.0 ici). Il fonctionne en trois "
            "commandes : `-a` analyse un fichier et range le résultat dans la bibliothèque `work`, "
            "`-e` élabore une entité de plus haut niveau (relie tous les composants), `-r` lance la "
            "simulation. Les testbenches utilisent VHDL-2008 (`--std=08`) pour `finish`, `to_string` "
            "et les types protégés ; le design lui-même reste en VHDL-93, comme pour Quartus.")]
story += fig("sim_toolchain.png", caption="Figure 1 : chaîne d'outils de la simulation.")
story += [sub("Le script de régression")]
story += [excerpt("sim/run_all.sh", r"^failed=0", r"== All testbenches passed")]
story += bullets([
    "Le script efface `sim/work`, analyse les 12 fichiers du design dans l'ordre du `.qsf`, élabore "
    "`Tetris_DE2_70` (le top-level doit au moins se construire), analyse le modèle de référence, "
    "puis compile et lance chaque testbench. Une ligne de la liste peut ajouter un generic : "
    "`tb_Tetris_Random_Play -gGAMEPAD=true` rejoue le même testbench avec la manette.",
    "`--assert-level=error` : la première assertion de sévérité `error` arrête la simulation avec "
    "un code de retour non nul. Le script compte alors le testbench comme échoué et rend 1 à la fin.",
    "Utilisation : `bash sim/run_all.sh` depuis n'importe quel dossier (Git Bash sous Windows).",
])
story += [sub("Ce que tous les testbenches ont en commun")]
story += bullets([
    "**Horloge** : `clock <= not clock after CLK_PERIOD/2 when running;` (50 MHz, 20 ns). Quand "
    "`running` passe à `false`, l'horloge s'arrête et `finish` termine la simulation proprement.",
    "**Échantillonnage** : les sorties sont lues 1 ns **après** le front d'horloge "
    "(`wait until rising_edge(clock); wait for 1 ns;`), quand les registres ont changé.",
    "**Commandes d'un cycle** : comme le contrôleur, un testbench met une commande à 1, attend un "
    "front, puis la remet à 0 (procédure `Pulse`).",
    "**Temps compressé** : attendre 50 × 10 ms en simulation serait très long. Les testbenches du "
    "contrôleur génèrent eux-mêmes `TIME_10MS` tous les `TICK` cycles (4, 8 ou 40) au lieu de "
    "500 000 : la logique est la même, seule l'échelle de temps change.",
    "**Hasard reproductible** : `uniform(s1, s2, r)` de `ieee.math_real` avec des graines fixes "
    "(generics `SEED1`, `SEED2`) : une simulation aléatoire donne toujours le même résultat, une "
    "erreur se reproduit à l'identique.",
    "**Comptage des erreurs** : une procédure `Fail` compte et affiche les erreurs ; à la fin, "
    "`report ... severity note` pour `PASS`, `severity failure` pour `FAIL`.",
])
story += [excerpt("sim/tb_Synchroniser.vhd", r"check : process", r"end process",
                  "un testbench complet en 29 lignes")]

# ---------------------------------------------------------------- 2. modèle
story += [CondPageBreak(110 * mm)]
story += section_header("2", "Le modèle de référence", "paquetage tb_tetris_model", "", "infra",
                        "sim/tb_tetris_model.vhd")
story += [P("Pour vérifier le Datapath et le Controller, il faut savoir à chaque instant ce que le "
            "plateau **devrait** contenir. Le paquetage `tb_tetris_model` le calcule avec des "
            "fonctions simples, écrites **indépendamment du RTL** : entiers sans bornes, pas de "
            "registres, pas d'astuces de synthèse. Si le RTL et le modèle sont d'accord, c'est que "
            "deux écritures différentes de la même règle donnent le même résultat.")]
story += table(
    ["Fonction", "Ce qu'elle calcule"],
    [
        ["`Empty_board`", "un plateau vide 10 × 20"],
        ["`Cell_at(b, p, c, r)`", "la case (c, r) avec la pièce qui tombe superposée, sauf si elle chevauche la pile : ce que `CELL_CONTENT` doit montrer"],
        ["`Merged(b, p)`", "le plateau après `MERGE` de la pièce"],
        ["`Removed(b, r)`", "le plateau après `REMOVE_ROW` de la ligne r (lignes 1..r descendent, ligne 0 vidée)"],
        ["`Row_complete(b, r)`", "la ligne r est-elle pleine : ce que `ROW_IS_COMPLETE` doit valoir"],
        ["`Moved(p, dc, dr)`", "les 4 blocs déplacés (positions possiblement hors du plateau)"],
        ["`Rotated(p)`", "les 4 blocs tournés dans le sens horaire autour du bloc 0"],
        ["`Fits(b, w)`", "les 4 blocs sont dans le plateau et sur des cases vides"],
        ["`Score_value`, `Lock_points`", "le score affiché en nombre ; les points attendus pour 0 à 4 lignes"],
        ["`Constant_of(s)`", "la pièce d'une forme dans son orientation d'apparition (pour la pièce gardée)"],
        ["`Can_move`, `Rotation_allowed`", "ce que `CAN_MOVE_*` et `CAN_ROTATE` doivent valoir (le carré ne tourne pas)"],
    ],
    [44, 130])
story += [excerpt("sim/tb_tetris_model.vhd", r"function Rotated\(p : piece_type\) return wide_blocks_type is",
                  r"end function;")]
story += [excerpt("sim/tb_tetris_model.vhd", r"function Fits\(b : model_board_type; w : wide_blocks_type\) return boolean is",
                  r"end function;")]
story += [P("Le modèle est utilisé par `tb_Tetris_Datapath_View`, `tb_Tetris_Datapath_moves`, "
            "`tb_Tetris_Game`, `tb_Tetris_Gamepad`, `tb_Tetris_Random_Play` et `tb_Tetris_Screenshots`. `tb_Tetris_Datapath_board` a son "
            "propre petit modèle (il a été écrit avant le paquetage).")]

# ---------------------------------------------------------------- 3. unitaires
story += [CondPageBreak(110 * mm)]
story += section_header("3", "Testbenches unitaires", "un module à la fois, ses voisins remplacés "
                        "par le testbench", "", "mvc", "sim/tb_*.vhd")

story += [sub("3.1 tb_Synchroniser")]
story += card("`Synchroniser` (WIDTH = 4)",
              "l'entrée change à des instants aléatoires (3 à 50 ns), jamais alignés sur l'horloge.",
              "après chaque front k, la sortie vaut l'entrée échantillonnée au front k − 1 "
              "(2 bascules = 2 cycles de retard).",
              "PASS, 2 000 fronts vérifiés.",
              "une version à une seule bascule est détectée.")

story += [sub("3.2 tb_Random_Shape")]
story += card("`Random_Shape` (LFSR 16 bits, graine `ACE1`)",
              "aucune : le LFSR tourne seul pendant 2 périodes (131 070 cycles).",
              "l'état n'est jamais 0000 ; retour à la graine après exactement 65 535 cycles (longueur "
              "maximale) ; chacune des 7 valeurs de `SHAPE` occupe 1/7 du temps à 1 % près.",
              "PASS : 18 723 à 18 728 cycles par valeur (143 ‰ chacune, 1/7 = 142,9 ‰).",
              "en retirant une prise de rétroaction, la période tombe à 1 533 : détecté.")
story += [excerpt("sim/tb_Random_Shape.vhd", r"for n in 1 to 2 \* PERIOD loop",
                  r"end loop;")]

story += [sub("3.3 tb_VGA_Timing")]
story += card("`VGA_Timing` (640 × 480 à 60 Hz), avec le même `pixel_tick` que le top-level",
              "aucune : 2 images complètes à partir du pixel (0, 0).",
              "HSYNC : période 32 µs, 96 pixels à 0, début à x = 656 ; VSYNC : période 16,8 ms, "
              "2 lignes à 0, début à y = 490 ; 640 pixels actifs par ligne, 480 lignes visibles ; "
              "`PIXEL_X` 0..639 et `PIXEL_Y` 0..479 quand `ACTIVE = 1`, sans saut.",
              "PASS : 2 images, 1 050 impulsions HSYNC, 2 VSYNC (50,4 ms simulées).")
story += [excerpt("sim/tb_VGA_Timing.vhd", r"-- HSYNC", r"prev_hs := hs;")]

story += [sub("3.4 tb_Tetris_View")]
story += card("`Tetris_View` + `VGA_Timing` ; le Datapath est remplacé par un plateau de test "
              "combinatoire (ligne du bas pleine, coins du haut, diagonale de toutes les formes)",
              "2 images : en pause avec une pièce gardée et le score 123456, puis `GAME_OVER = 1`, sans pièce "
              "gardée, score 789000.",
              "les **307 200 pixels visibles** de chaque image sont comparés à un modèle de la géométrie "
              "écrit avec division et modulo (indépendant des compteurs de la View) ; la couleur doit "
              "arriver exactement un pixel après `PIXEL_X/Y` ; noir hors zone visible ; bordure de "
              "1 200 pixels (rouge, puis blanche) ; 19 × 19 pixels par case pleine ; panneau : pièce suivante, "
              "pièce gardée ou boîte vide, les 10 chiffres, PAUSE présent puis absent.",
              "PASS : 2 × 307 200 pixels, 38 cases pleines ; image `sim/out/tb_Tetris_View.ppm`.",
              "boîte HOLD décalée d'une ligne : 792 pixels faux, détecté.")
story += [excerpt("sim/tb_Tetris_View.vhd", r"function Expected_color", r"end function;",
                  "la référence, avec division")]
story += images_row([os.path.join(FRAMES, "tb_Tetris_View.png")], ["Image rendue par `tb_Tetris_View` (plateau de test)."],
                    width_mm=95)

story += [sub("3.5 tb_Tetris_Datapath_board")]
story += card("`Tetris_Datapath` : registres du plateau, `CLEAR`, `MERGE`, `REMOVE_ROW`, `RowCheck`, `CellQuery`",
              "le testbench joue le rôle du contrôleur : 5 carrés côte à côte remplissent les lignes 18-19, "
              "un T et un L par-dessus, `REMOVE_ROW(19)` deux fois, `REMOVE_ROW(17)` au milieu de la pile, `CLEAR` ; "
              "puis une pièce laissée sur des cases pleines.",
              "après chaque commande, les **200 cases** (`QUERY_CELL` → `CELL_CONTENT`) et les **20 lignes** "
              "(`ROW_IS_COMPLETE`) sont comparées au modèle ; `CAN_MOVE_DOWN` est vérifié pendant chaque chute, et "
              "`PIECE_OVERLAPS` après chaque commande.",
              "PASS : 4 641 vérifications.",
              "3 erreurs injectées détectées : décalage d'une ligne dans `REMOVE_ROW`, mauvaise forme "
              "superposée, mauvaise forme fusionnée.")

story += [sub("3.6 tb_Tetris_Datapath_moves")]
story += card("`Tetris_Datapath` : `CAN_MOVE_*`, `CAN_ROTATE`, mouvements et rotation",
              "400 pièces au hasard ; la moitié reçoit 15 à 55 actions au hasard, l'autre moitié est "
              "posée là où elle tombe le plus bas (pour remplir des lignes) ; lignes complètes effacées, "
              "plateau vidé quand une pièce ne peut plus apparaître.",
              "avant **chaque** action, les 4 drapeaux sont comparés au modèle ; après chaque rotation et "
              "chaque verrouillage, les 200 cases. Des **compteurs de couverture** prouvent que chaque raison "
              "de refus a été rencontrée (mur, case voisine, sol, case du dessous ; pour la rotation : mur, sol, "
              "haut, case pleine, carré), et que chaque forme a tourné, été refusée au bord et refusée par une case.",
              "PASS : 5 962 mouvements, 10 880 vérifications de drapeaux, 9 lignes effacées, 13 parties "
              "recommencées. Refus : mur gauche 1 405, case gauche 941, mur droit 915, case droite 810, sol 46, "
              "case dessous 2 052. Rotation : autorisée 6 686, refusée au mur 679, au sol 5, en haut 1 133, "
              "sur une case 897, carré 1 480.",
              "détectés : voisin gauche ignoré, sol une ligne trop haut, `CAN_ROTATE` forcé à 1, rotation "
              "dans le mauvais sens, carré autorisé à tourner.")
story += [excerpt("sim/tb_Tetris_Datapath_moves.vhd", r"exp := Can_move\(m_board, m_piece, -1, 0\);",
                  r"^\s+end if;\s*$", "un drapeau comparé au modèle, avec sa couverture")]

story += [sub("3.7 tb_Tetris_Controller")]
story += card("`Tetris_Controller` seul (avec `Random_Shape`) ; les drapeaux `CAN_*` sont pilotés par le testbench",
              "`TIME_10MS` tous les 4 cycles ; boutons et drapeaux changés scénario par scénario.",
              "période de chute 50 ticks, 10 avec KEY2, passage immédiat au rapide ; mouvements tous les "
              "10 ticks **même avec KEY2 maintenu** ; aucun mouvement si le `CAN_*` vaut 0 ; priorité "
              "rotation > gauche > droite ; **une rotation par appui**, même bref, jamais refaite plus tard si elle "
              "est refusée ; `PIECE_OVERLAPS` ignoré pendant le jeu, fin de partie à l'apparition ; verrouillage = `MERGE` + `NEW_PIECE` ensemble, sans `MOVE_DOWN` ; "
              "minuteries alignées depuis le reset (10 chutes et 10 mouvements en 100 ticks) ; 700 pièces "
              "tirées avec les bons blocs, chacune annoncée par l'aperçu. Un **moniteur** vérifie à chaque cycle : au plus une commande, "
              "jamais deux cycles de suite, `MERGE` toujours avec `NEW_PIECE`.",
              "PASS. Pièces tirées sur 700 : T 97, carré 102, barre 108, L 87, L inversé 117, S 82, Z 107.",
              "l'ancien `move_time` sans retard donne 0 mouvement en 100 ticks avec KEY2 maintenu : "
              "c'est ainsi que le bug du Step 5 a été trouvé. L'ancienne rotation continue donne 5 rotations "
              "pour un appui maintenu : détecté.")
story += [excerpt("sim/tb_Tetris_Controller.vhd", r"monitor : process", r"end process", "le moniteur")]

story += [sub("3.8 tb_Tetris_Controller_rows")]
story += card("la machine `Row_check` du `Tetris_Controller` ; le Datapath est remplacé par un modèle de lignes "
              "(chaque ligne a un numéro d'origine et un drapeau « complète »)",
              "11 configurations de lignes complètes (voir ci-dessous).",
              "critère tiré de la **spécification**, pas de l'algorithme : après le test, plus aucune ligne "
              "complète, les lignes incomplètes sont toutes là, dans leur ordre d'origine, tassées en bas ; "
              "autant de `REMOVE_ROW` que de lignes complètes ; jamais de `REMOVE_ROW` sur une ligne incomplète ; "
              "le score augmente de 100, 300, 500 ou 800 points selon le cas.",
              "PASS, 11 cas : 0, 1, 2, 3, 4 lignes empilées ; 19-17-10 ; deux paires séparées ; 4 lignes au "
              "milieu ; ligne du haut ; haut et bas ; les 20 lignes (20 effacées). Score final 5 000.",
              "remonter à la ligne suivante après un effacement (au lieu de revérifier la même) est détecté.")
story += [excerpt("sim/tb_Tetris_Controller_rows.vhd", r'Run_case\("no complete row"', r'Run_case\("every row"',
                  "les 11 cas")]

story += [sub("3.9 tb_Input_Unit")]
story += card("`Input_Unit` complet (`Synchroniser`, `Shift_Reader`, `Auto_Repeat`), relié à un modèle du 74HC165",
              "chaque bouton seul, 300 combinaisons au hasard, 200 changements des boutons **pendant** les lectures, "
              "appui bref, appui long, gauche et droite ensemble, puis les 4 KEY. Les lectures sont plus rapprochées "
              "que la réalité (20 µs) ; une deuxième instance garde les vraies durées.",
              "chaque bouton donne sa sortie et elle seule ; jamais un mélange de deux lectures ; répétition : "
              "1 impulsion, puis 20 tops, puis tous les 5 tops ; droite ignorée quand gauche est maintenue ; en mode "
              "KEY la manette est ignorée, et inversement ; durée réelle : `LOAD_N` à 0 pendant 1 µs, 8 coups "
              "d'horloge, une lecture par ms. Le modèle refuse toute impulsion de moins de 200 ns.",
              "PASS.",
              "détectés : ordre des bits inversé, 7 bits lus au lieu de 8, sortie mise à jour pendant la lecture, "
              "répétition trop lente d'un top, KEY non synchronisée.")
story += [excerpt("sim/hc165_model.vhd", r"if SH_LD = '0' then", r"end if;", "le cœur du modèle 74HC165")]

# ---------------------------------------------------------------- 4. intégration
story += [CondPageBreak(110 * mm)]
story += section_header("4", "Testbenches d'intégration", "plusieurs vrais modules ensemble, jusqu'au "
                        "top-level", "", "video", "sim/tb_*.vhd")

story += [sub("4.1 tb_Tetris_Datapath_View")]
story += card("vrais `Tetris_Datapath` + `VGA_Timing` + `Tetris_View`",
              "chacune des 7 pièces apparaît, est déplacée, tombe et est fusionnée ; une image complète est "
              "rendue après le reset et après chaque apparition (9 images).",
              "la couleur **au centre de chacune des 200 cases** à l'écran est comparée au modèle (plateau + "
              "pièce superposée) : la pièce apparaît au bon endroit, avec la bonne couleur.",
              "PASS : 1 800 vérifications à l'écran ; dernière image `sim/out/tb_Tetris_Datapath_View.ppm`.")
story += images_row([os.path.join(FRAMES, "tb_Tetris_Datapath_View.png")],
                    ["Dernière image de `tb_Tetris_Datapath_View` : les 7 pièces posées, un T qui tombe."],
                    width_mm=95)

story += [sub("4.2 tb_Tetris_Game")]
story += card("vrais `Tetris_Controller` + `Tetris_Datapath` (sans la View)",
              "`TIME_10MS` tous les 4 cycles ; scénario écrit à la main.",
              "le carré de départ tombe de 18 lignes et se pose au sol ; la pièce suivante se pose dessus "
              "(12 cases pleines) ; gauche maintenu jusqu'au mur (les mouvements s'arrêtent seuls), droite "
              "jusqu'à l'autre mur ; bas maintenu = une ligne tous les 10 ticks ; empilement au milieu "
              "jusqu'à la **fin de partie** ; rien ne bouge pendant 100 ticks de fin de partie, même avec "
              "le bouton bas encore appuyé ; relâcher ne relance pas ; un nouvel appui donne `CLEAR` puis "
              "`NEW_PIECE` au cycle suivant, plateau vide sauf la nouvelle pièce, qui tombe.",
              "PASS : fin de partie après 7 pièces posées, redémarrage correct (score à 0).",
              "redémarrer sur un bouton déjà maintenu est détecté.")
story += [excerpt("sim/tb_Tetris_Game.vhd", r"New press: CLEAR, then NEW_PIECE", r'Fail\("still game over after the restart"\);', extra=1)]

story += [sub("4.3 tb_Tetris_Gamepad")]
story += card("`Auto_Repeat` + vrais `Tetris_Controller` (mode manette) + `Tetris_Datapath`",
              "`TIME_10MS` tous les 8 cycles ; scénario écrit à la main.",
              "**mouvements** : un appui = une colonne en 2 tops au plus, glissement jusqu'au mur, rotation et gauche "
              "ensemble donnent les deux ; **chute directe** : la pièce est posée exactement où le modèle le prévoit, "
              "un appui maintenu ne lâche pas la suivante ; **pause** : aucune commande pendant 150 tops, appuis "
              "oubliés, le décompte de chute reprend où il était, test d'apparition conservé ; **garder** : bonne "
              "pièce gardée puis rendue dans son orientation de départ, une fois par pièce ; **fin de partie** par "
              "chutes directes, redémarrage avec Start.",
              "PASS.",
              "détectés : pas de cycle d'attente entre deux descentes, chute répétée, décompte qui continue en pause, "
              "test d'apparition perdu par une pause, garder illimité, pièce gardée non effacée au redémarrage.")

story += [sub("4.4 tb_Tetris_Random_Play : 100 parties complètes, deux fois")]
story += [P("C'est le test le plus fort du projet. Un **joueur** simulé joue 100 parties sur le vrai "
            "contrôleur et le vrai Datapath, pendant qu'un **vérificateur** refait chaque commande sur "
            "le modèle de référence et compare tout, à chaque cycle d'horloge. La régression le lance deux fois : "
            "avec les KEY, puis avec la manette (répétition, garder, chute directe, pause).")]
story += fig("sim_random_play.png", caption="Figure 2 : architecture de `tb_Tetris_Random_Play`.")
story += table(
    ["Le joueur", "Le vérificateur (à chaque front d'horloge)"],
    [[
        "2 pièces sur 3 : **glouton**. Il essaie toutes les rotations (0 à 3) et tous les décalages "
        "(−5 à +5) sur le modèle, fait tomber la pièce, et note le plateau obtenu : "
        "760 × lignes − 510 × hauteur totale − 360 × trous − 180 × relief. Il appuie ensuite sur "
        "rotation, gauche ou droite le bon nombre de fois, puis maintient bas (ou chute directe).<br/><br/>"
        "1 pièce sur 3 : **chaos**. Trois combinaisons de boutons au hasard, 1 à 30 ticks chacune : "
        "cela crée des trous, les parties finissent.<br/><br/>"
        "Après une fin de partie : relâche tout, attend, appuie sur rotation pour recommencer.",
        "• chaque commande est **légale** sur le modèle (`MOVE_*` / `ROTATE` seulement si possible, "
        "`MERGE` seulement si la pièce ne peut plus tomber, toujours avec `NEW_PIECE`, `REMOVE_ROW` "
        "seulement sur une ligne complète, au plus un mouvement par cycle) ;<br/>"
        "• le test des lignes est fini avant la chute suivante ;<br/>"
        "• `GAME_OVER` seulement pour une pièce neuve bloquée, jamais manqué ;<br/>"
        "• rien pendant la fin de partie, `CLEAR` puis `NEW_PIECE` au redémarrage ;<br/>"
        "• les 4 `CAN_*` et `PIECE_OVERLAPS` égaux au modèle **à chaque cycle** ;<br/>"
        "• la pièce qui apparaît est celle de l'aperçu, le score est celui du modèle ;<br/>"
        "• manette : au plus un « garder » par pièce, bonne pièce rendue, rien pendant une pause ;<br/>"
        "• les **200 cases** égales au modèle après chaque `MERGE`, `REMOVE_ROW` et `CLEAR`."
    ]],
    [74, 100])
story += [excerpt("sim/tb_Tetris_Random_Play.vhd", r"if c_md = '1' then", r"Fail\(\"blocked spawn moved instead of game over", extra=1)]
story += card("vrais `Tetris_Controller` (avec `Random_Shape`) + `Tetris_Datapath`",
              "joueur glouton / chaos, graines 7 et 1234, `TIME_10MS` tous les 8 cycles.",
              "voir le tableau ci-dessus ; à la fin, la couverture est exigée : 100 parties, des lignes "
              "effacées, au moins une fois 2 lignes d'un coup, les 7 formes, les 3 types de mouvement.",
              "**KEY** : PASS, 100 parties, 4 677 pièces, 668 lignes effacées (jusqu'à 3 d'un coup), 54 370 "
              "descentes, 5 865 gauche, 7 975 droite, 2 227 rotations ; **5 820 437 cycles, tous comparés** ; "
              "5 346 comparaisons du plateau complet ; meilleur score 2 100. Les 116 ms simulées valent environ "
              "**2 h de jeu réel** (un tick de 10 ms dure 160 ns).<br/>**Manette** : PASS, 100 parties, 5 752 "
              "apparitions, 510 lignes, 1 573 pièces gardées (dont 1 473 échanges), 680 pauses, 20 323 lignes de "
              "chute directe ; 3 476 069 cycles comparés.",
              "ce testbench a trouvé le bug de la pièce neuve déplacée avant son test d'apparition "
              "(Step 12) : avec le contrôleur du Step 11, il échoue dès la première partie.")

story += [sub("4.5 tb_Tetris_DE2_70 : le top-level et le convertisseur vidéo")]
story += [P("Le seul testbench qui simule **tout** le design tel qu'il sera dans le FPGA, avec un "
            "modèle du convertisseur ADV7123 de la carte, écrit d'après sa fiche technique (Rev. D), et le modèle "
            "du 74HC165 de la manette.")]
story += fig("sim_top_dac.png", caption="Figure 3 : `tb_Tetris_DE2_70`, top-level complet, modèles du DAC et de la manette.")
story += [excerpt("sim/tb_Tetris_DE2_70.vhd", r"-- ADV7123: latch on the rising edge", r"dac_active <= dac_out\(0\);",
                  "le modèle du DAC")]
story += card("`Tetris_DE2_70` complet : `Input_Unit`, synchroniseurs, reset, `timegen`, `VGA_Timing`, View, Datapath, "
              "Controller, sortie vidéo",
              "SW17 relâché (fin du reset), SW16 en haut (mire) pendant 2 images, puis en bas (jeu) ; "
              "SW15 en haut ; Start appuyé sur la manette pendant la deuxième image.",
              "forme de `VGA_CLK` (40 ns, 20 ns à 1) ; setup et hold ≥ 10 ns de chaque entrée du DAC à "
              "chaque front montant ; `VGA_SYNC_N = 0` ; RGB = 0 pendant le blanking ; au connecteur : "
              "porches 16 / 96 / 48 pixels et 10 / 2 / 33 lignes, 640 pixels et 480 lignes visibles ; mire "
              "à la sortie du DAC (cadre blanc, barre jaune) ; écran du jeu (bordures rouges en x = 8 et "
              "x = 240, noir en x = 0 et 400) ; **PAUSE affiché** : l'appui a traversé toute la chaîne.",
              "PASS : 3 images, 1 918 lignes mesurées au connecteur, 3 533 pixels de mire et 1 442 pixels "
              "du jeu vérifiés à la sortie du DAC, PAUSE vu.",
              "sans le retard des synchros (`VGA_HS <= hs_r`), le test échoue : « front porch 580 ns at "
              "the connector, expected 640 ns ». Start et Hold échangés : PAUSE n'apparaît pas, détecté.")

# ---------------------------------------------------------------- 5. captures + python
story += [CondPageBreak(110 * mm)]
story += section_header("5", "Captures d'écran et outil Python", "tb_Tetris_Screenshots, screenshots.sh, "
                        "ppm2png.py", "", "tb", "sim/")
story += [P("`tb_Tetris_Screenshots` n'est **pas** un test : il ne vérifie rien, il produit des images. "
            "Les vrais Controller, Datapath, VGA_Timing et View jouent une partie avec le joueur glouton. "
            "À six moments, le testbench **met le jeu en pause** en arrêtant `TIME_10MS` (signal "
            "`freeze`) : plus rien ne bouge, et une image complète de la sortie `COLOR` de la View est "
            "écrite dans un fichier .ppm.")]
story += [excerpt("sim/tb_Tetris_Screenshots.vhd", r"procedure Capture\(name : string\) is",
                  r"wait for 200 \* CLK_PERIOD;", "début de la capture : pause")]
story += bullets([
    "Phase 0 : construction normale (1 pièce sur 8 posée au hasard) ; capture « playing » à la 22e pièce.",
    "Phase 1 : le joueur garde la dernière colonne libre (un « puits ») et attend une barre qui efface "
    "au moins 3 lignes (2 après 150 pièces, 1 après 400) : captures avant et après l'effacement.",
    "Phase 2 : pièces lâchées n'importe où jusqu'à la fin de partie : capture « game_over ».",
    "Puis une nouvelle partie : une pièce gardée, 8 chutes directes, et une pause : capture « pause ».",
    "Ce run : captures aux pièces 0, 22, 517, 518, 532 et 542 ; 202 ms simulées en 49 s.",
])
SHOT = os.path.join(ROOT, "docs", "img", "screens")
story += images_row([os.path.join(SHOT, n) for n in ("1_start.png", "2_playing.png", "3_before_clear.png")],
                    ["1 : départ (le carré tombe)", "2 : partie en cours", "3 : le carré va compléter 2 lignes"])
story += images_row([os.path.join(SHOT, n) for n in ("4_after_clear.png", "5_game_over.png", "6_pause.png")],
                    ["4 : 2 lignes effacées, + 300 points", "5 : fin de partie (bordure blanche)", "6 : pièce gardée et pause"])
story += [sub("Le script screenshots.sh")]
story += [P("Il analyse seulement les fichiers utiles (sans le top-level) dans un dossier séparé "
            "`sim/work_screens`, lance la simulation, filtre les messages, puis appelle `ppm2png.py` "
            "sur les 6 images.")]
story += [sub("L'outil Python ppm2png.py")]
story += [P("GHDL sait écrire du texte, pas des images compressées. Les testbenches écrivent donc "
            "le format **PPM ASCII (P3)** : un en-tête `P3`, la taille, la valeur maximale (15, car "
            "chaque couleur fait 4 bits), puis trois nombres par pixel. Ces fichiers font environ "
            "2 Mo chacun ; `ppm2png.py` les convertit en PNG (2 à 3 Ko) avec la **bibliothèque "
            "standard seulement** (`zlib`, `struct`) : rien à installer.")]
story += [excerpt("sim/ppm2png.py", r"^def ppm_to_png", r"return dst")]
story += bullets([
    "Les valeurs 0..15 sont remises à l'échelle 0..255 (`* 255 // maxval`).",
    "Un PNG est fait de blocs (`IHDR` taille et format, `IDAT` pixels compressés, `IEND` fin), chacun "
    "avec sa longueur et un CRC32 ; chaque ligne de pixels commence par un octet de filtre 0.",
    "Utilisation : `python sim/ppm2png.py sim/out/fichier.ppm [autres.ppm ...]` ; le .png est écrit à "
    "côté du .ppm.",
])
story += [P("Autre script Python du dépôt, hors simulation : `docs/img/block_diagram.py` dessine le "
            "schéma bloc du projet (PNG ou PDF de deux pages) avec matplotlib, et `docs/pdf_src/` produit les PDF "
            "en français, dont celui-ci.", small)]

# ---------------------------------------------------------------- 6. résultats
story += [CondPageBreak(110 * mm)]
story += section_header("6", "Résultats", "exécution complète sur main", "", "video",
                        "sim/run_all.sh, sim/screenshots.sh")
story += table(
    ["Testbench", "Temps simulé", "Résultat"],
    [
        ["`tb_Synchroniser`", "40 µs", "PASS : 2 000 fronts"],
        ["`tb_Input_Unit`", "29,7 ms", "PASS : boutons, répétition, mode KEY, durée réelle d'une lecture"],
        ["`tb_Random_Shape`", "2,62 ms", "PASS : période 65 535, jamais 0, 7 valeurs à 1/7"],
        ["`tb_VGA_Timing`", "50,4 ms", "PASS : 2 images, 1 050 lignes, 2 VSYNC"],
        ["`tb_Tetris_View`", "50,4 ms", "PASS : 2 × 307 200 pixels comparés"],
        ["`tb_Tetris_Datapath_board`", "8,4 µs", "PASS : 4 641 vérifications"],
        ["`tb_Tetris_Datapath_View`", "302 ms", "PASS : 1 800 cases vérifiées à l'écran"],
        ["`tb_Tetris_Datapath_moves`", "469 µs", "PASS : 400 pièces, 10 880 vérifications de drapeaux"],
        ["`tb_Tetris_Controller`", "652 µs", "PASS : périodes, priorités, 700 pièces"],
        ["`tb_Tetris_Controller_rows`", "409 µs", "PASS : 11 cas de lignes, score 5 000"],
        ["`tb_Tetris_Game`", "236 µs", "PASS : fin de partie après 7 pièces, redémarrage"],
        ["`tb_Tetris_Gamepad`", "243 µs", "PASS : mouvements, chute directe, pause, garder"],
        ["`tb_Tetris_Random_Play` (KEY)", "116 ms", "PASS : 100 parties, 4 677 pièces, 5,8 millions de cycles comparés"],
        ["`tb_Tetris_Random_Play` (manette)", "69,5 ms", "PASS : 100 parties, 5 752 apparitions, 3,5 millions de cycles comparés"],
        ["`tb_Tetris_DE2_70`", "66,1 ms", "PASS : 3 images, 1 918 lignes au connecteur, PAUSE"],
        ["Total : `run_all.sh`", "", "**15 / 15 PASS en 76 s**"],
        ["`tb_Tetris_Screenshots`", "202 ms", "6 images (pas de vérification)"],
    ],
    [52, 26, 96])
story += [sub("Quel testbench couvre quel module")]
Y = "●"
story += table(
    ["Testbench", "Entrées", "LFSR", "VGA_T.", "View", "Datap.", "Contr.", "Top", "Modèle"],
    [
        ["`tb_Synchroniser`", "sync", "", "", "", "", "", "", ""],
        ["`tb_Input_Unit`", Y, "", "", "", "", "", "", "74HC165"],
        ["`tb_Random_Shape`", "", Y, "", "", "", "", "", ""],
        ["`tb_VGA_Timing`", "", "", Y, "", "", "", "", ""],
        ["`tb_Tetris_View`", "", "", Y, Y, "", "", "", ""],
        ["`tb_Tetris_Datapath_board`", "", "", "", "", Y, "", "", "propre"],
        ["`tb_Tetris_Datapath_moves`", "", "", "", "", Y, "", "", Y],
        ["`tb_Tetris_Controller`", "", Y, "", "", "", Y, "", ""],
        ["`tb_Tetris_Controller_rows`", "", Y, "", "", "", Y, "", "lignes"],
        ["`tb_Tetris_Datapath_View`", "", "", Y, Y, Y, "", "", Y],
        ["`tb_Tetris_Game`", "", Y, "", "", Y, Y, "", ""],
        ["`tb_Tetris_Gamepad`", "répét.", Y, "", "", Y, Y, "", Y],
        ["`tb_Tetris_Random_Play`", "répét.", Y, "", "", Y, Y, "", Y],
        ["`tb_Tetris_DE2_70`", Y, Y, Y, Y, Y, Y, Y, "DAC, 74HC165"],
    ],
    [50, 17, 14, 15, 13, 15, 15, 11, 24])
story += [sub("Bugs trouvés pendant le projet")]
story += table(
    ["Étape", "Testbench", "Bug"],
    [
        ["Step 1", "analyse GHDL", "constructions acceptées par Quartus mais pas par la norme (`'high` sur des "
         "scalaires, expressions dans les port maps, parenthèses d'agrégat) : corrigées."],
        ["Step 3", "`tb_Tetris_Datapath_board`", "positions hors bornes si une commande de mouvement est "
         "maintenue contre un mur : calculs rendus sûrs au Step 9."],
        ["Step 5", "`tb_Tetris_Controller`", "les deux minuteries tombaient sur le même cycle : avec KEY2 "
         "maintenu, gauche, droite et rotation ne marchaient jamais (déjà dans le code d'origine)."],
        ["Step 11b", "`tb_Tetris_DE2_70`", "HSYNC/VSYNC en avance de 60 ns sur la couleur sortie du DAC : "
         "porches faux au connecteur."],
        ["Step 12", "`tb_Tetris_Random_Play`", "une pièce neuve pouvait bouger avant son test d'apparition : "
         "fausse fin de partie, ou pièce bloquée qui s'échappe."],
        ["Step 12b", "essai sur la carte", "une pièce neuve apparue sur la pile mais encore libre de tomber remplaçait des "
         "blocs : maintenant fin de partie (`PIECE_OVERLAPS`), vérifié par `tb_Tetris_Random_Play`."],
        ["Step 12c", "essai sur la carte", "la rotation se répétait toutes les 100 ms, impossible à doser : maintenant une "
         "rotation par appui, vérifié par `tb_Tetris_Controller`."],
        ["Step 13b", "essai sur la carte", "en fin de partie, la pièce bloquée était dessinée par-dessus la pile : maintenant elle "
         "n'est plus dessinée, vérifié par `tb_Tetris_Datapath_board` et `tb_Tetris_Random_Play`."],
    ],
    [18, 46, 110])
story += [P("**Tests de mutation.** Pour vérifier qu'un testbench sait vraiment détecter une erreur, on "
            "a introduit volontairement une erreur dans le design (une « mutation ») et vérifié que le "
            "testbench échoue. Les mutations listées dans les fiches des sections 3 et 4 ont toutes été "
            "détectées ; elles ont été faites pendant le développement, chaque étape, puis retirées : elles ne "
            "sont pas rejouées par `run_all.sh`.", small)]

# ---------------------------------------------------------------- 7. limites
story += [sub("Ce que la simulation ne couvre pas")]
story += bullets([
    "**La carte réelle** : tension, câble, moniteur, DAC physique. Le Step 12 a tourné sur la carte ; "
    "la manette aussi. La liste complète des essais est dans `docs/BOARD_TEST.md`.",
    "**Le timing réel** : la simulation est fonctionnelle (sans délais de portes). Les marges de "
    "temps viennent de l'analyse TimeQuest de Quartus (Fmax 68,2 MHz pour 50 MHz demandés).",
    "**La métastabilité** : un simulateur ne la reproduit pas ; on vérifie seulement la structure "
    "à 2 bascules du synchroniseur.",
    "**La période du top de 10 ms** (`timegen`, 500 000 cycles) n'est vérifiée par aucun testbench : les "
    "testbenches du contrôleur génèrent `TIME_10MS` eux-mêmes, et `tb_Tetris_DE2_70` ne mesure "
    "que la vidéo. De même, `tb_Tetris_DE2_70` n'appuie sur aucune KEY : ce chemin est "
    "vérifié dans `tb_Input_Unit`, pas jusqu'à l'écran.",
    "**Le plafond du score** (999 900) : il faudrait 1 250 effacements de 4 lignes.",
    "**La vraie manette** : filtres RC, 74HC14, câble et soudures. Seule la lecture du 74HC165 est simulée.",
])
story += [sub("Relancer la vérification")]
story += [P("Depuis Git Bash, à la racine du dépôt (GHDL et Python dans le `PATH`) : "
            "`bash sim/run_all.sh` pour la régression complète, `bash sim/screenshots.sh` pour les "
            "6 captures (dans `sim/out/`). Un seul testbench : analyser le design comme dans "
            "`run_all.sh`, puis `ghdl -a --std=08 --workdir=sim/work sim/tb_X.vhd`, "
            "`ghdl -e ... tb_X`, `ghdl -r ... tb_X --assert-level=error`.")]

build(story, OUT, "Tetris_DE2_70 : simulation et vérification")
