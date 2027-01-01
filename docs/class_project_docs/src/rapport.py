"""Rapport académique du projet Tetris sur FPGA (PDF).

Usage: python rapport.py <sortie.pdf> <dossier_figures>
Les noms de la page de garde sont dans EQUIPE et ENCADRANT ci-dessous.
Les résultats chiffrés viennent de sim/run_all.sh et des rapports Quartus du commit d3ed738 (branche main).
"""
import os
import sys

from rapport_outils import *  # noqa: F401,F403

OUT, FIG = sys.argv[1:3]
TITRE = "Conception et réalisation d'un jeu Tetris sur FPGA en VHDL"
EQUIPE = ["Anir Bouzit", "Sarah Bandar Ali", "Kabirou"]
ENCADRANT = "Mr. Hajji Bekkay"
MODULE = "Logique programmable (FPGA) et systèmes embarqués"
ANNEE = "2026 – 2027"
SHOT = os.path.join(ROOT, "docs", "img", "screens")
PHOTO = os.path.join(ROOT, "docs", "img", "board")
d = Doc(FIG)
R = d.ref


def garde():
    c = lambda t, size, font="Serif", col=INK, sp=4, lead=None: Paragraph(
        typo(escape(t)), ParagraphStyle("g", parent=left, fontName=font, fontSize=size, leading=lead or size * 1.25,
                                        alignment=TA_CENTER, textColor=col, spaceAfter=sp))
    a = os.path.join(HERE, "assets")
    logos = Table([[d.img(os.path.join(a, "logo_ensao.png"), 34 * mm), "", d.img(os.path.join(a, "logo_ump.png"), 34 * mm)]],
                  colWidths=[45 * mm, 70 * mm, 45 * mm])
    logos.setStyle(TableStyle([("ALIGN", (0, 0), (0, 0), "LEFT"), ("ALIGN", (2, 0), (2, 0), "RIGHT"), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    titre = Table([[[c("Rapport de projet", 14, col=MUTED, sp=8), c(TITRE, 25, "Serif-B", HEAD, 8, 31),
                     c("Carte Terasic DE2-70, Cyclone II EP2C70F896C6", 12.5, "Serif-I", INK, 0)]]], colWidths=[W])
    titre.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1.4, HEAD), ("LINEBELOW", (0, -1), (-1, -1), 1.4, HEAD),
                               ("TOPPADDING", (0, 0), (-1, -1), 14), ("BOTTOMPADDING", (0, 0), (-1, -1), 16)]))
    bloc = Table([[[para("*Réalisé par*", left)] + [para(f"**{n}**", left) for n in EQUIPE],
                   [para("*Encadré par*", left), para(f"**{ENCADRANT}**", left)]]], colWidths=[W * 0.6, W * 0.4])
    bloc.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    d.add(logos, Spacer(1, 20), c("Deuxième année du cycle ingénieur, Génie Électrique (GE2)", 13),
          c("Module : " + MODULE, 13), Spacer(1, 42), titre, Spacer(1, 46), bloc, Spacer(1, 60),
          c("Année universitaire " + ANNEE, 13, "Serif-B"))


def liminaires(tocs):
    d.add(NextPageTemplate("front"))
    d.chapter("Résumé", numbered=False)
    d.P("Ce rapport présente la conception d'un jeu Tetris entièrement matériel, décrit en VHDL et réalisé sur la carte Terasic "
        "DE2-70 (FPGA Cyclone II EP2C70F896C6). Le circuit ne contient ni processeur ni programme. Il gère le terrain de 10 × 20 "
        "cases, les sept pièces, les collisions, l'effacement des lignes, le score et l'affichage VGA en 640 × 480 à 60 Hz.",
        "Le travail part d'un projet libre écrit pour une autre carte. Nous avons remplacé sa mémoire d'image externe par un calcul "
        "de la couleur au passage de chaque pixel, ramené tout le circuit à une seule horloge de 50 MHz et corrigé plusieurs "
        "défauts du jeu. Nous avons aussi conçu une manette à huit boutons, avec filtrage RC, triggers de Schmitt et registre à "
        "décalage 74HC165, lue par le FPGA sur trois fils.",
        "Quatorze bancs de test vérifient automatiquement le circuit. L'un d'eux joue deux cents parties complètes contre un modèle "
        "de référence. Le circuit final occupe 6 282 éléments logiques, soit 9 % du FPGA, et peut fonctionner jusqu'à 68,2 MHz "
        "pour 50 MHz demandés. Le jeu a été essayé sur la carte avec la manette : ses huit boutons et son filtre ont été mesurés à l'analyseur "
        "logique et à l'oscilloscope.")
    d.P("**Mots-clés :** FPGA, VHDL, Tetris, VGA, machine à états, chemin de données, 74HC165, vérification, Cyclone II.")
    d.h3("Abstract")
    d.P("*This report presents a Tetris game built entirely in hardware, described in VHDL and implemented on the Terasic DE2-70 board "
        "(Cyclone II EP2C70F896C6). Starting from an open-source design for another board, we replaced its external frame buffer with a "
        "pixel-scan renderer, moved the whole circuit to a single 50 MHz clock and fixed several game defects. We also designed an "
        "eight-button gamepad with RC debouncing, Schmitt triggers and a 74HC165 shift register, read by the FPGA over three wires. "
        "Fourteen self-checking testbenches verify the design; one of them plays two hundred complete games against a reference model. "
        "The final circuit uses 6,282 logic elements (9 % of the device) and reaches 68.2 MHz for the required 50 MHz.*")
    d.P("**Keywords:** FPGA, VHDL, Tetris, VGA, finite-state machine, datapath, 74HC165, verification, Cyclone II.")
    for t, toc in zip(("Table des matières", "Liste des figures", "Liste des tableaux"), tocs):
        if t == "Liste des tableaux":
            d.add(Spacer(1, 16), Titre(t, ParagraphStyle("h1b", parent=h1, spaceBefore=10), "TOCEntry", 0, t))
        else:
            d.chapter(t, numbered=False)
        d.add(toc)
    d.chapter("Abréviations", numbered=False)
    ab = [("BCD", "Binary-Coded Decimal : chiffre décimal codé sur 4 bits"), ("DAC", "Digital-to-Analog Converter : convertisseur numérique-analogique"),
          ("FPGA", "Field-Programmable Gate Array : circuit logique programmable"), ("FSM", "Finite-State Machine : machine à états finis"),
          ("GPIO", "General-Purpose Input/Output : broches d'usage général"), ("LE", "Logic Element : élément logique du Cyclone II"),
          ("LFSR", "Linear-Feedback Shift Register : registre à décalage à rétroaction linéaire"), ("MVC", "Modèle, Vue, Contrôleur"),
          ("RTL", "Register-Transfer Level : description au niveau transfert de registres"), ("SRAM", "Static Random-Access Memory : mémoire vive statique"),
          ("VGA", "Video Graphics Array : norme d'affichage analogique"), ("VHDL", "VHSIC Hardware Description Language")]
    t = Table([[para(f"**{a}**", left), para(b, left)] for a, b in ab], colWidths=[24 * mm, W - 24 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    d.add(t, NextPageTemplate("main"))


def introduction():
    d.chapter("Introduction générale", numbered=False)
    d.P("Un FPGA permet de réaliser un circuit numérique complet en le décrivant par du texte. Un jeu vidéo est un bon sujet pour "
        "apprendre à s'en servir : il réunit des machines à états, des registres, du calcul combinatoire, des contraintes de temps "
        "strictes et des échanges avec le monde extérieur. Le résultat se voit à l'écran, et la moindre erreur aussi.",
        "Le but de ce projet est de réaliser le jeu Tetris sur la carte DE2-70, uniquement avec de la logique : aucun processeur, "
        "aucun programme. Le joueur utilise les boutons de la carte ou une manette que nous avons conçue, et l'image sort sur un "
        "écran VGA ordinaire.",
        "La question centrale est la suivante : comment organiser un tel circuit pour qu'il soit à la fois simple, fiable et "
        "vérifiable ? Nous y répondons par trois choix. Le circuit sépare la décision, l'état du jeu et l'affichage. Il n'utilise "
        "qu'une seule horloge. Enfin, chaque module possède un banc de test qui décide lui-même si le résultat est correct.",
        "Le chapitre 1 présente le cahier des charges, le matériel et l'organisation de l'équipe. Le chapitre 2 décrit l'architecture "
        "et justifie les choix. Le chapitre 3 détaille la réalisation en VHDL. Le chapitre 4 est consacré à la manette, du circuit "
        "analogique à sa mise au point. Le chapitre 5 rassemble la vérification, les résultats et les limites du travail.")


def chapitre1():
    d.chapter("Contexte et cahier des charges")
    d.section("Le jeu Tetris")
    d.P("Des pièces formées de quatre blocs tombent une par une dans un terrain de 10 colonnes et 20 lignes. Le joueur les déplace et "
        "les tourne pour remplir des lignes. Une ligne pleine disparaît et tout ce qui est au-dessus descend d'un cran. La partie "
        "s'arrête quand une nouvelle pièce n'a plus la place d'apparaître.")
    d.section("Cahier des charges")
    d.P(f"Le tableau {R('t_cdc')} résume les exigences fixées au départ et leur état à la fin du projet. Les trois dernières lignes ont "
        "été ajoutées en cours de route, une fois le jeu de base stable.")
    d.table("t_cdc", "Exigences et état final", ["Exigence", "Critère", "État"], [
        ["Affichage VGA", "640 × 480 à 60 Hz, sans mémoire externe", "réalisé"],
        ["Terrain et pièces", "10 × 20 cases, 7 formes, une couleur par forme", "réalisé"],
        ["Mouvements", "gauche, droite, descente rapide, rotation, tous contrôlés contre les murs et les blocs", "réalisé"],
        ["Lignes", "effacement de 1 à 4 lignes à la fois", "réalisé"],
        ["Tirage des pièces", "pseudo-aléatoire, les 7 formes équiprobables", "réalisé"],
        ["Fin de partie", "détection, signal visible, redémarrage par un bouton", "réalisé"],
        ["Horloge", "un seul domaine à 50 MHz, aucune horloge dérivée dans la logique", "réalisé"],
        ["Manette", "8 boutons, anti-rebond matériel, 3,3 V", "réalisé"],
        ["Score et pièce suivante", "affichés à l'écran", "ajouté"],
        ["Chute directe, pièce gardée, pause", "depuis la manette", "ajouté"],
        ["Niveaux de vitesse", "chute de plus en plus rapide", "non réalisé"]], [44, 92, 24])
    d.section("Matériel et outils")
    d.P(f"Le circuit est décrit en VHDL-93 [7], le langage étudié en cours [10]. Le tableau {R('t_outils')} donne le matériel et les logiciels.")
    d.table("t_outils", "Matériel et logiciels utilisés", ["Élément", "Rôle"], [
        ["Carte Terasic DE2-70", "FPGA Cyclone II EP2C70F896C6, oscillateur de 50 MHz, boutons, interrupteurs, connecteurs GPIO [2]"],
        ["Convertisseur ADV7123", "trois DAC de 10 bits qui produisent les tensions rouge, vert et bleu du VGA [4]"],
        ["Quartus II 13.0 SP1", "synthèse, placement, analyse temporelle, programmation ; dernière version compatible Cyclone II"],
        ["GHDL 6.0", "simulateur VHDL libre, utilisé pour tous les bancs de test [8]"],
        ["Git et GitHub", "une branche par étape du projet"],
        ["Oscilloscope Hantek 6000", "mesure des signaux de la manette"],
        ["Analyseur logique 8 voies, logiciel Logic 2", "relevé de la liaison série de la manette"]], [46, 114])
    d.section("Projet de départ")
    d.P("Nous ne sommes pas partis d'une page blanche. Primiano Tucci a publié sous licence libre GPL un Tetris en VHDL, écrit pour la "
        "carte DE1 dans le cadre d'un cours à l'université de Bologne [1]. Nous en avons gardé la structure, les définitions des "
        "pièces, les noms des signaux et une partie de la logique du contrôleur et du chemin de données.",
        f"L'étude de ce code a montré ce qui devait changer. Le tableau {R('t_diff')} compare les deux versions. Notre travail reste "
        "distribué sous la licence GPL version 3, avec mention de l'auteur d'origine.")
    d.table("t_diff", "Projet d'origine et version réalisée", ["Aspect", "Projet d'origine (DE1)", "Notre version (DE2-70)"], [
        ["Image", "mémoire d'image double dans une SRAM externe", "couleur calculée au passage du pixel, aucune mémoire"],
        ["Horloges", "PLL, 50 MHz et 100 MHz, 36 croisements non synchronisés signalés par Quartus", "50 MHz seulement, validations d'horloge"],
        ["Résolution", "512 × 480, 527 lignes par trame", "640 × 480, 525 lignes par trame"],
        ["Rotation", "toujours autorisée, même dans un mur", "contrôlée sur les 4 blocs"],
        ["Tirage", "compteur : une des 7 formes n'apparaissait jamais", "LFSR de 16 bits : 7 formes équiprobables"],
        ["Fin de partie", "absente", "détection, bordure blanche, redémarrage"],
        ["Entrées", "boutons lus sans synchronisation", "synchroniseurs, manette"],
        ["Vérification", "aucun banc de test fourni", "14 bancs de test automatiques"]], [26, 66, 68])
    d.section("Organisation de l'équipe")
    d.P(f"Le projet est réalisé à trois. Chacun est responsable de ses domaines et de ses fichiers, ce qui limite les modifications "
        f"simultanées d'un même fichier (tableau {R('t_equipe')}).")
    d.table("t_equipe", "Répartition des responsabilités", ["Membre", "Domaine", "Modules et livrables"], [
        ["Anir", "modèle de jeu, vidéo, coordination", "`tetris_package`, `Tetris_Datapath`, `VGA_Timing`, `Tetris_View`, sortie vers le DAC, mire de test, dossier de simulation, mesures, assemblage du rapport"],
        ["Sarah", "contrôle du jeu", "`Tetris_Controller`, `Random_Shape`, base de temps, score"],
        ["Kabirou", "entrées, matériel, intégration", "top-level, brochage, `Input_Unit`, circuit de la manette"]], [22, 46, 92])
    d.section("Démarche")
    d.P("Le travail est découpé en étapes courtes. Chaque étape a sa branche Git [12], un critère d'acceptation et doit laisser un projet qui "
        "compile. L'ordre suit les dépendances : d'abord une image stable, puis le terrain, les pièces, la chute, les mouvements, les "
        "collisions, les lignes, la rotation, le tirage et la fin de partie. À ce stade, une première version jouable a été figée et "
        "essayée sur la carte. L'affichage du score et de la pièce suivante, puis la manette, ne sont venus qu'ensuite.")


def chapitre2():
    d.chapter("Architecture du système")
    d.section("Séparer la décision, l'état et l'affichage")
    d.P("L'architecture suit le modèle MVC, qui correspond ici au découpage classique entre contrôleur et chemin de données vu en cours. "
        "Le **contrôleur** décide de ce qui doit se passer. Le **chemin de données** garde le terrain et la pièce, exécute les ordres et "
        f"dit quels mouvements sont possibles. La **vue** dessine l'état du jeu sans jamais le modifier. La figure {R('f_schema')} "
        "montre l'ensemble et la personne responsable de chaque bloc.")
    d.figure("f_schema", "schema.png", "Architecture du circuit et responsables des blocs", 156)
    d.table("t_modules", "Modules VHDL du projet", ["Module", "Rôle", "Lignes"], [
        ["`Tetris_DE2_70`", "top-level : câblage, reset, base de temps, sortie vidéo", "422"],
        ["`Tetris_Controller`", "règles du jeu, minuteries, score, pièce suivante, pièce gardée", "562"],
        ["`Tetris_Datapath`", "terrain, pièce qui tombe, collisions, lecture d'une case", "306"],
        ["`Tetris_View`", "couleur de chaque pixel : terrain, boîtes, texte", "397"],
        ["`VGA_Timing`", "balayage 640 × 480 et signaux de synchronisation", "110"],
        ["`Input_Unit`", "choix entre les boutons de la carte et la manette", "121"],
        ["`Shift_Reader`", "lecture série du 74HC165", "131"],
        ["`Auto_Repeat`", "répétition d'un bouton maintenu", "74"],
        ["`Random_Shape`", "tirage pseudo-aléatoire", "62"],
        ["`Synchroniser`", "deux bascules par entrée externe", "41"],
        ["`tetris_package`, `vga_package`", "types, pièces, couleurs, police de caractères", "249"]], [46, 94, 20])
    d.section("Se passer de mémoire d'image")
    d.P("Le projet d'origine dessinait chaque image dans une mémoire externe, puis la relisait pour l'écran. Stocker une image complète "
        "en 12 bits par pixel demande :")
    d.eq("e_mem", r"640 \times 480 \times 12 = 3\,686\,400\ \mathrm{bits} \approx 3{,}7\ \mathrm{Mbit}")
    d.P("Le EP2C70 n'offre que 1 152 000 bits de mémoire interne [3] : il faudrait donc une mémoire externe, un second domaine d'horloge pour "
        "la relire, et un circuit d'arbitrage. Or l'image d'un Tetris se déduit entièrement de 200 cases. Il est plus simple de calculer "
        f"la couleur du pixel au moment où l'écran la demande (figure {R('f_avap')}).")
    d.figure("f_avap", "avant_apres.png", "Chaîne vidéo d'origine et chaîne retenue")
    d.P("Ce choix supprime la SRAM, la PLL, l'horloge de 100 MHz et la commande de redessin. L'écran reflète toujours l'état courant du "
        "jeu, puisqu'il est redessiné à chaque image. En contrepartie, le chemin de données doit répondre à la vue à la cadence des "
        f"pixels ; le chapitre 5 montre que c'est ce chemin qui fixe la fréquence maximale.")
    d.section("Une seule horloge")
    d.P("Toutes les bascules sont cadencées par `CLOCK_50`. Quand un bloc doit aller plus lentement, il reçoit une **validation "
        "d'horloge** : un signal qui vaut 1 pendant un seul cycle de 20 ns, et que le process teste avant d'agir. Une horloge dérivée "
        "produite par un compteur aurait créé un second domaine, avec des risques de décalage entre les deux. "
        f"Le tableau {R('t_ryth')} donne les rythmes du circuit.")
    d.table("t_ryth", "Rythmes obtenus à partir de l'horloge de 50 MHz", ["Validation", "Période", "Usage"], [
        ["`pixel_tick`", "40 ns", "avance du balayage et de la vue (25 MHz)"],
        ["`step`", "1 µs", "pas de lecture de la manette"],
        ["`TIME_10MS`", "10 ms", "base de temps du jeu"],
        ["`move_piece_down`", "500 ms ou 100 ms", "descente normale ou rapide"],
        ["`move_time`", "100 ms", "mouvements avec les boutons de la carte"],
        ["`pad_time`", "10 ms", "mouvements avec la manette"]], [40, 40, 80])
    d.section("Protéger les entrées")
    d.P("Un bouton change à n'importe quel instant par rapport à l'horloge. Si ce changement tombe pendant la fenêtre d'échantillonnage "
        "d'une bascule, sa sortie peut rester indécise un court moment : c'est la métastabilité [9]. Chaque entrée externe traverse donc "
        "deux bascules en série. La première peut hésiter ; elle dispose d'un cycle complet pour se stabiliser avant que la seconde ne "
        "la lise. Le retard ajouté, 40 ns, est invisible pour le joueur.",
        "Le reset, commandé par `SW17`, est traité de la même façon. Il est appliqué de manière asynchrone, mais relâché sur un front "
        "d'horloge, pour que toutes les bascules démarrent au même cycle.")
    d.section("Interfaces entre les blocs")
    d.P(f"Les échanges sont volontairement réduits (tableau {R('t_inter')}). Le contrôleur envoie des ordres qui durent un seul cycle. Le "
        "chemin de données répond en permanence par des drapeaux. Cette convention a permis d'écrire et de tester les modules séparément.")
    d.table("t_inter", "Principaux signaux entre les modules", ["De, vers", "Signaux", "Sens"], [
        ["Contrôleur, chemin de données", "`MOVE_DOWN`, `MOVE_LEFT`, `MOVE_RIGHT`, `ROTATE`, `MERGE`, `NEW_PIECE`, `REMOVE_ROW`, `CLEAR`", "ordres d'un cycle"],
        ["Chemin de données, contrôleur", "`CAN_MOVE_*`, `CAN_ROTATE`, `PIECE_OVERLAPS`, `ROW_IS_COMPLETE`", "réponses permanentes"],
        ["Vue, chemin de données", "`QUERY_CELL`, `CELL_CONTENT`", "question et réponse, dans le même pixel"],
        ["Contrôleur, vue", "`GAME_OVER`, `PAUSED`, `SCORE`, `NEXT_PIECE_TYPE`, `HOLD_PIECE`", "état à afficher"]], [44, 80, 36])


def chapitre3():
    d.chapter("Réalisation en VHDL")
    d.section("Types et pièces")
    d.P("Le paquetage `tetris_package` fixe le vocabulaire commun. Une case du terrain contient un bit « remplie » et une forme. Une pièce "
        f"est une forme et quatre positions. Les sept pièces sont des constantes (figure {R('f_pieces')}). Par convention, le bloc 0 est le "
        "**pivot** de la rotation.")
    d.figure("f_pieces", "pieces.png", "Les sept pièces ; le cercle marque le pivot (couleurs assombries pour l'impression)")
    d.section("Chemin de données")
    d.P("Le chemin de données contient deux registres : le terrain de 200 cases et la pièce qui tombe. **La pièce n'est pas écrite dans le "
        "terrain tant qu'elle bouge.** Elle y est copiée une seule fois, par l'ordre `MERGE`, quand elle se pose. Il n'y a donc rien à "
        "effacer à chaque mouvement. Lorsque la vue demande une case, le circuit répond avec le terrain, remplacé par la pièce si l'un de "
        "ses quatre blocs s'y trouve. Une seule exception : une pièce apparue sur des cases remplies n'est pas dessinée, pour que la pile reste "
        "visible en fin de partie.")
    d.h3("Collisions")
    d.P("Les drapeaux `CAN_*` sont calculés en permanence. Chacun part de 1 et passe à 0 dès qu'un seul des quatre blocs est bloqué, par un "
        f"bord ou par une case remplie. L'extrait {R('c_can')} montre le cas du mouvement vers la gauche.")
    d.code("c_can", "Tetris_Datapath.vhd", r"if \(cur_block.col = 0\) then", r"^ {12}end if;", "Contrôle du mouvement vers la gauche, pour un bloc")
    d.h3("Rotation")
    d.P("Une rotation de 90° dans le sens horaire autour du pivot, avec des lignes numérotées vers le bas, s'écrit pour chaque bloc :")
    d.eq("e_rot", r"c_{rot} = c_p - (l - l_p) \qquad\qquad l_{rot} = l_p + (c - c_p)")
    d.P(f"où *c* et *l* sont la colonne et la ligne du bloc avant rotation, et l'indice *p* désigne le pivot. Le calcul ne demande que des additions. Il est "
        f"fait en permanence pour les quatre blocs, ce qui donne aussitôt `CAN_ROTATE` (figure {R('f_rot')}). Le carré ne tourne pas : son "
        "pivot est un coin, et le tourner le décalerait d'une case.")
    d.figure("f_rot", "rotation.png", "Rotation autour du pivot et condition d'acceptation")
    d.section("Contrôleur")
    d.P(f"Le contrôleur est la partie la plus délicate, car il ordonne tout dans le temps. Sa machine principale comporte six états "
        f"(figure {R('f_fsm')}).")
    d.figure("f_fsm", "r_fsm_jeu.png", "Machine à états du jeu")
    d.B(["**Partie en cours** (`ST_PLAYING`). À chaque échéance de chute, la pièce descend si elle le peut. Sinon elle est posée, la suivante "
         "apparaît et le contrôle des lignes démarre. À chaque échéance de mouvement, un seul ordre est envoyé, par priorité : garder, "
         "rotation, gauche, droite, chute directe.",
         "**Chute directe** (`ST_DROP`, `ST_DROP_WAIT`). La pièce descend d'une ligne tous les deux cycles. Le second état laisse au chemin de "
         "données le temps de recalculer `CAN_MOVE_DOWN`. La chute dure au plus 40 cycles, soit 0,8 µs.",
         "**Pause** (`ST_PAUSED`). Aucun ordre n'est envoyé et le décompte de chute est gelé.",
         "**Fin de partie et relance** (`ST_GAME_OVER`, `ST_RESTART`). La bordure devient blanche. Un nouvel appui vide le terrain et relance le jeu."])
    d.h3("Test d'apparition")
    d.P("Une pièce neuve est bloquée si elle ne peut pas descendre, ou si elle apparaît sur des blocs déjà posés. Ce test doit attendre la "
        "fin de l'effacement des lignes, car une ligne qui disparaît peut libérer la place. Pendant cette attente, d'au plus 10 ms, la pièce "
        "neuve reste immobile. Nous verrons au chapitre 5 qu'un oubli à cet endroit produisait de fausses fins de partie.")
    d.h3("Un appui, une action")
    d.P("La rotation, la chute directe, « garder » et la pause réagissent au **front** du bouton. L'appui est mémorisé jusqu'à la prochaine "
        "échéance, puis utilisé ou refusé ; une rotation impossible n'est pas exécutée plus tard.")
    d.h3("Effacement des lignes")
    d.P(f"Une seconde machine à trois états parcourt le terrain de la ligne 19 à la ligne 0 (figure {R('f_row')}). Quand une ligne est pleine, "
        "elle ordonne sa suppression, puis **reteste la même ligne**, car celle qui vient d'y descendre peut être pleine aussi. Le parcours "
        "complet prend moins d'une microseconde.")
    d.figure("f_row", "r_fsm_lignes.png", "Machine de contrôle des lignes")
    d.section("Tirage des pièces")
    d.P("La forme suivante vient d'un registre à décalage à rétroaction linéaire (LFSR) de 16 bits. À chaque cycle, il se décale d'un rang et "
        "reçoit le OU exclusif de quatre de ses bits, selon le polynôme :")
    d.eq("e_lfsr", r"P(x) = x^{16} + x^{14} + x^{13} + x^{11} + 1")
    d.P("Ce polynôme est de longueur maximale : le registre passe par les 2§16¤ − 1 = 65 535 valeurs non nulles avant de "
        "recommencer. Trois de ses bits donnent un nombre de 0 à 7 ; la valeur 7 est rejetée et le tirage recommence au cycle suivant. Les "
        "sept formes sont ainsi équiprobables. Le registre tourne sans arrêt et n'est lu qu'à l'apparition d'une pièce : l'instant dépend du "
        "joueur, donc la suite n'est pas prévisible. La pièce est tirée une apparition à l'avance, ce qui permet de l'afficher.")
    d.section("Score")
    d.P("Une pièce qui complète 1, 2, 3 ou 4 lignes rapporte 100, 300, 500 ou 800 points. Le score est conservé en décimal, sur six chiffres "
        "BCD. L'addition se fait chiffre par chiffre avec une retenue, comme à la main. La vue n'a donc aucune division par 10 à faire pour "
        "l'afficher.")
    d.section("Affichage")
    d.h3("Balayage de l'écran")
    d.P(f"`VGA_Timing` parcourt l'écran avec deux compteurs, l'un pour les pixels, l'autre pour les lignes (figure {R('f_vga')}). La fréquence "
        "d'image obtenue est :")
    d.eq("e_vga", r"f_{image} = \dfrac{25\ \mathrm{MHz}}{800 \times 525} \approx 59{,}5\ \mathrm{Hz}")
    d.P("Cette valeur est très proche des 60 Hz nominaux, et les moniteurs l'acceptent.")
    d.figure("f_vga", "vga.png", "Durées des zones d'une ligne et d'une image (échelle non respectée)")
    d.h3("Trouver la case d'un pixel sans division")
    d.P(f"Une case mesure 20 pixels de côté. Trouver celle d'un pixel demanderait de calculer (x − 8) / 20, or une division coûte cher en "
        "logique. Le faisceau avance toujours d'un pixel : il suffit de deux petits compteurs par axe, l'un de 0 à 19 dans la case, l'autre "
        f"pour le numéro de case (extrait {R('c_beam')}).")
    d.code("c_beam", "Tetris_View.vhd", r"-- Horizontal: values for pixel PIXEL_X \+ 1", r"^ {16}end if;", "Colonne du terrain sous le faisceau")
    d.P(f"La vue envoie ce numéro au chemin de données, reçoit le contenu de la case et choisit la couleur. Le panneau de droite, avec la pièce "
        f"suivante, le score et la pièce gardée, suit le même principe (figure {R('f_ecran')}). Le texte utilise une police de 5 × 7 points "
        "affichée en double taille.")
    d.figure("f_ecran", "ecran.png", "Organisation de l'écran, sur une image produite par le circuit en simulation")
    d.h3("Alignement avec le convertisseur vidéo")
    d.P("La vue livre la couleur avec un pixel de retard, le temps d'interroger le chemin de données. Le convertisseur ADV7123 ajoute son propre "
        "retard : il capture la couleur sur le front montant de son horloge et la restitue au front suivant. La couleur arrive donc au "
        "connecteur 60 ns après avoir quitté le FPGA, alors que les synchronisations y vont directement. Nous retardons ces dernières "
        "d'autant. Sans cette correction, l'image serait décalée de 1,5 pixel.",
        "Le jeu travaille en 4 bits par couleur et le convertisseur en attend 10. Les bits sont recopiés : la valeur `F` devient `1111111111`, "
        "donc le blanc est bien maximal, et 0 reste 0.")


def chapitre4():
    d.chapter("Conception de la manette")
    d.section("Boutons et fonctions")
    d.P(f"La carte n'a que quatre boutons-poussoirs. La manette en ajoute huit (tableau {R('t_btn')}) ; son étude détaillée fait l'objet d'un document séparé [11]. L'interrupteur `SW15` choisit la source : en "
        "bas les boutons de la carte, en haut la manette.")
    d.table("t_btn", "Boutons de la manette", ["Bouton", "Entrée 74HC165", "Effet", "Comportement"], [
        ["Gauche, Droite", "D7, D6", "déplace d'une colonne", "répétition si maintenu"],
        ["Bas", "D5", "chute rapide", "tant que maintenu"],
        ["Drop", "D4", "chute directe et pose", "une fois par appui"],
        ["Rotation", "D3", "quart de tour horaire", "une fois par appui"],
        ["Hold", "D2", "échange avec la pièce gardée", "une fois par pièce"],
        ["Start", "D1", "pause et reprise", "une fois par appui"],
        ["Réserve", "D0", "aucun", "non utilisé"]], [32, 30, 56, 42])
    d.section("Anti-rebond d'un bouton")
    d.P("Quand un contact mécanique se ferme, il rebondit pendant quelques millisecondes et produit une rafale de fronts. Chaque voie élimine "
        f"ces rebonds avant le FPGA (figure {R('f_canal')}). Au repos, le condensateur est chargé à travers R1. Un appui le décharge à travers R2. "
        "Un inverseur à trigger de Schmitt 74HC14 [6] transforme ensuite cette variation lente en un front net ; ses deux seuils distincts "
        "l'empêchent d'osciller. Un bouton appuyé donne un niveau haut.")
    d.figure("f_canal", "canal.png", "Voie d'un bouton : filtre RC et trigger de Schmitt")
    d.P("Les valeurs sont calculées avec les seuils typiques du 74HC14 sous 3,3 V, soit environ 2,0 V à la montée et 1,0 V à la descente. Au "
        "relâchement, le condensateur se recharge à travers R1 jusqu'au seuil haut :")
    d.eq("e_rel", r"t_{rel} = R_1 C \,\ln\dfrac{V_{CC}}{V_{CC} - V_{T+}} = 100\ \mathrm{k\Omega} \times 100\ \mathrm{nF} \times \ln\dfrac{3{,}3}{1{,}3} \approx 9{,}3\ \mathrm{ms}")
    d.P("À l'appui, il se décharge à travers R2 jusqu'au seuil bas :")
    d.eq("e_app", r"t_{app} = R_2 C \,\ln\dfrac{V_{CC}}{V_{T-}} = 1\ \mathrm{k\Omega} \times 100\ \mathrm{nF} \times \ln\dfrac{3{,}3}{1{,}0} \approx 0{,}12\ \mathrm{ms}")
    d.P(f"L'appui est donc pris en compte presque aussitôt, et le relâchement attend plus longtemps que des rebonds typiques, de 1 à 10 ms "
        f"(figure {R('f_rc')}). Ces durées dépendent des seuils réels et de la tolérance des composants ; la section {R('s_mesures')} les compare "
        "aux mesures.")
    d.figure("f_rc", "filtre_rc.png", "Tension calculée au nœud RC, au relâchement et à l'appui")
    d.section("Lecture série par le 74HC165")
    d.P(f"Relier huit boutons au FPGA demanderait huit fils. Le registre à décalage 74HC165 [5] les ramène à trois : il copie ses huit entrées quand "
        f"`LOAD` est à 0, puis les sort une par une à chaque front montant de `CLK` (figure {R('f_man')}). La liaison compte cinq fils avec "
        "l'alimentation. Celle-ci vient de la broche 3,3 V du connecteur ; la broche 5 V du même connecteur ne doit jamais être utilisée. Chacun "
        "des trois circuits intégrés a son condensateur céramique de 100 nF entre 3,3 V et la masse. Il fournit les brefs appels de courant "
        "des commutations et évite qu'un circuit perturbe ses voisins.")
    d.figure("f_man", "manette.png", "Schéma complet de la manette")
    d.P(f"Le module `Shift_Reader` produit la séquence de la figure {R('f_chrono')}. Il avance par pas de 1 µs. `CLK` a donc une fréquence de "
        "500 kHz pendant la lecture, et une lecture complète a lieu toutes les millisecondes. Les huit boutons sont mis à jour ensemble, à la "
        "fin : le jeu ne voit jamais un mélange de deux lectures. `CLK` n'est qu'une sortie ; aucune bascule du FPGA n'est cadencée par elle.")
    d.figure("f_chrono", "chrono_165.png", "Une lecture des huit boutons, avec Drop appuyé")
    d.figure("f_shift", "r_fsm_lecture.png", "Machine à états de Shift_Reader")
    d.section("Répétition automatique")
    d.P(f"Un appui bref sur gauche ou droite doit déplacer la pièce d'une seule colonne, et un appui maintenu la faire glisser. La machine de la "
        f"figure {R('f_rep')} envoie une impulsion dès l'appui, une deuxième après 200 ms, puis une toutes les 50 ms.")
    d.figure("f_rep", "r_fsm_repetition.png", "Machine à états de Auto_Repeat")
    d.section("Temps de réaction")
    d.P("Entre l'appui et l'image, le pire cas s'obtient en additionnant le filtre, une période de lecture, un top du jeu et une image :")
    d.eq("e_lat", r"t_{max} \approx 0{,}12 + 1 + 10 + 16{,}8 \approx 28\ \mathrm{ms}")
    d.P("Avec les boutons de la carte, qui ne sont pris en compte que toutes les 100 ms, le pire cas dépasse 116 ms. La manette est donc "
        "environ quatre fois plus réactive.")
    d.section("Montage", need=110)
    d.P(f"La manette est montée sur des plaques d'essai fixées au-dessus de la carte (figures {R('f_boutons')} et {R('f_arriere')}). Les boutons sont dans "
        "l'ordre des entrées du 74HC165, de `D7` à `D0` : Gauche est lu le premier et la réserve la dernière.")
    d.figure("f_boutons", "photo_boutons.png", "Les huit boutons et leurs filtres ; `SW15` en haut choisit la manette", 128)
    d.figure("f_arriere", "photo_arriere.png", "Les circuits intégrés, leurs condensateurs et la liaison avec la carte", 128)
    d.section("Mise au point à l'oscilloscope")
    d.P(f"Au premier essai, la manette ne répondait pas. Les mesures de la figure {R('f_scope')} ont permis de localiser la panne en procédant par "
        "élimination.")
    d.figure("f_scope", "oscillo.png", "Signaux relevés pendant la mise au point")
    d.table("t_panne", "Démarche de diagnostic", ["Observation", "Conclusion"], [
        ["(a) `CLK` alterne 1 µs haut et 1 µs bas, entre 0 et 3,3 V ; (b) `LOAD` descend une fois par ms", "le FPGA et son brochage sont corrects"],
        ["(c) `DATA` reste à 1 pendant tout l'appui sur Gauche, au lieu de 2 µs par ms", "le 74HC165 charge les boutons mais ne décale pas"],
        ["la broche 15 (`CE`) du 74HC165 n'était pas à la masse", "le circuit ignorait l'horloge : c'est la cause"],
        ["(d) après correction, `DATA` ne vaut 1 qu'entre 6 et 8 µs quand on appuie sur Drop", "le quatrième bit seul est à 1 : lecture correcte"]], [92, 68])
    d.P("La capture (d) correspond exactement au chronogramme prévu. Le niveau haut de `DATA` n'y atteignait que 2,3 V au lieu de 3,3 V. Il "
        "reste suffisant pour l'entrée du FPGA, mais invite à contrôler l'alimentation du 74HC165 (broche 16).")
    d.section("Mesures de la manette réelle", need=70)
    d.nums["s_mesures"] = f"{d.cid()}.{d.sec}"
    d.h3("Liaison série, à l'analyseur logique")
    d.P(f"Une fois la manette réparée, un analyseur logique a enregistré les trois signaux, manette branchée sur la carte, à 24 millions d'échantillons par "
        f"seconde (figures {R('f_ana')} et {R('f_ensemble')}). Le tableau {R('t_mes')} compare les durées au calcul.")
    d.figure("f_ana", "analyseur_brut.png", "Capture de l'analyseur logique, aucun bouton appuyé : `CLK` à 500 kHz", 158)
    d.table("t_mes", "Liaison série : valeurs prévues et mesurées", ["Grandeur", "Prévue", "Mesurée"], [
        ["Période de `CLK`", "2 µs, soit 500 kHz", "2 µs, rapport cyclique 50 %"],
        ["Impulsions de `CLK` par lecture", "8", "8"],
        ["Durée de `LOAD` à 0", "1 µs", "1 µs"],
        ["Période des lectures", "1 ms", "1,00004 ms"],
        ["Retard de `DATA` après un front", "très inférieur à 1 µs", "moins de 0,1 µs"]], [60, 48, 52])
    d.P("L'écart de 42 ns sur la période des lectures est un pas d'échantillonnage de l'analyseur : il ne mesure pas une erreur du circuit. "
        "`DATA` change moins de 0,1 µs après chaque front, alors que le FPGA le lit près de 2 µs plus tard. La marge est donc très large.",
        f"Chaque bouton a ensuite été appuyé seul. La figure {R('f_huit')} superpose les huit relevés. `DATA` vaut 1 pendant le créneau de 2 µs du bouton "
        "appuyé et 0 dans les sept autres : aucun bouton n'en déclenche un autre, et l'ordre est celui attendu par `Shift_Reader`.")
    d.images("f_ensemble", [os.path.join(PHOTO, n) for n in ("manette_ensemble.jpg", "analyseur_logique.jpg")],
             "La manette montée sur la carte, puis reliée à l'analyseur logique pendant les mesures", 118, 6)
    d.figure("f_huit", "releve_data.png", "`DATA` pour chacun des huit boutons, tracé d'après les fronts mesurés")
    d.P("Après le huitième front, `DATA` remonte à 1. Le registre présente alors son entrée série `DS` (broche 10), qui n'est donc pas à 0 sur "
        "notre montage, alors que le schéma la prévoit à la masse. C'est sans effet : le FPGA a déjà lu ses huit bits. Une entrée CMOS ne doit "
        "toutefois pas rester en l'air, et cette broche est à relier.")
    d.h3("Filtre anti-rebond, à l'oscilloscope")
    d.P(f"La figure {R('f_scope_rc')} montre neuf appuis sur le bouton de réserve. Chaque appui vide le condensateur presque aussitôt ; chaque "
        "relâchement le recharge lentement. La sortie du 74HC14 est inversée, et ne montre qu'une transition par appui et une par relâchement.")
    d.figure("f_scope_rc", "scope_rc_brut.png", "Nœud RC et sortie du 74HC14 pendant neuf appuis (2 V/div, 500 ms/div)")
    d.P(f"Les neuf charges sont superposées à la figure {R('f_rc_mes')}. Elles donnent une constante de temps moyenne de 9,8 ms, pour 10 ms calculés. La "
        "sortie bascule 8 à 14 ms après le relâchement, 11,6 ms en moyenne, pour 9,3 ms calculés. À cette échelle, un point de la capture vaut "
        "environ 3 ms ; l'écart s'explique aussi par un seuil réel un peu supérieur à 2,0 V.")
    d.figure("f_rc_mes", "rc_mesure.png", "Charge du nœud RC au relâchement : mesure et calcul")
    d.P("Cette base de temps est trop lente pour montrer les rebonds eux-mêmes : l'oscilloscope ne prend qu'un échantillon toutes les 2 ms, et une "
        "impulsion plus brève lui échapperait. La mesure confirme la charge du filtre et une transition visible par geste, pas la forme des rebonds.")


def chapitre5():
    d.chapter("Vérification et résultats")
    d.section("Méthode")
    d.P("Regarder des chronogrammes ne suffit pas pour un circuit de cette taille. Nos bancs de test sont **auto-vérifiants** : chacun calcule "
        "ce que le circuit doit produire, compare et termine par un verdict. Un script les lance tous et s'arrête sur le moindre échec "
        f"(figure {R('f_tool')}). Il a été relancé à chaque étape, ce qui évite qu'une modification casse une fonction déjà acquise.")
    d.figure("f_tool", "r_simulation.png", "Chaîne de simulation")
    d.table("t_tb", "Bancs de test et contenu vérifié", ["Banc de test", "Ce qui est vérifié"], [
        ["`tb_Synchroniser`", "retard de deux cycles sur 2 000 fronts à des instants aléatoires"],
        ["`tb_Input_Unit`", "chaque bouton, 300 combinaisons, répétition, avec un modèle du 74HC165"],
        ["`tb_Random_Shape`", "période de 65 535, jamais 0, sept formes à 1/7 chacune"],
        ["`tb_VGA_Timing`", "durées et positions des synchronisations sur 2 images"],
        ["`tb_Tetris_View`", "307 200 pixels par image comparés à une référence, sur 2 images"],
        ["`tb_Tetris_Datapath_board`", "200 cases relues après chaque ordre, 4 641 vérifications"],
        ["`tb_Tetris_Datapath_moves`", "400 pièces au hasard, 10 880 vérifications de drapeaux"],
        ["`tb_Tetris_Datapath_View`", "les 7 pièces à la bonne place à l'écran, 1 800 cases"],
        ["`tb_Tetris_Controller`", "périodes, priorités, une rotation par appui, 700 pièces"],
        ["`tb_Tetris_Controller_rows`", "11 configurations de lignes, score obtenu"],
        ["`tb_Tetris_Game`", "pose, murs, fin de partie, redémarrage"],
        ["`tb_Tetris_Gamepad`", "répétition, chute directe, pause, pièce gardée"],
        ["`tb_Tetris_Random_Play`", "parties complètes contre un modèle de référence"],
        ["`tb_Tetris_DE2_70`", "circuit complet, avec des modèles du DAC et du 74HC165"]], [54, 106])
    d.section("Deux cents parties contre un modèle de référence")
    d.P("Le banc de test le plus exigeant joue des parties entières. Un joueur simulé place deux pièces sur trois avec une stratégie simple et "
        "appuie au hasard pour la troisième, afin de provoquer des situations variées. En parallèle, un vérificateur rejoue chaque ordre sur "
        f"un modèle du jeu écrit indépendamment du circuit (figure {R('f_rand')}). Il compare les drapeaux à **chaque cycle d'horloge** et les "
        "200 cases après chaque changement du terrain.")
    d.figure("f_rand", "r_parties.png", "Principe du test par parties aléatoires")
    d.table("t_rand", "Résultats du test par parties aléatoires", ["Mesure", "Boutons de la carte", "Manette"], [
        ["Parties jouées", "100", "100"], ["Pièces apparues", "4 677", "5 752"], ["Lignes effacées", "668", "510"],
        ["Cycles comparés au modèle", "5 820 437", "3 476 069"], ["Pièces gardées", "–", "1 573"], ["Pauses", "–", "680"],
        ["Écarts constatés", "0", "0"]], [70, 45, 45])
    d.h3("Tester les tests")
    d.P("Un banc de test qui réussit toujours ne prouve rien. Nous avons donc introduit volontairement des erreurs dans des copies du circuit : "
        "rotation dans le mauvais sens, voisin ignoré, ordre des bits inversé, attente supprimée pendant la chute directe, pièce gardée "
        "sans limite. Les bancs de test les ont détectées. Une erreur qui passe inaperçue signale un test trop faible ; ce cas s'est présenté "
        "pour la pause et le test d'apparition, et les vérifications manquantes ont été ajoutées.")
    d.section("Résultats de synthèse", need=95)
    d.P(f"Le tableau {R('t_synth')} rassemble les résultats du circuit final, manette comprise. La compilation se termine sans erreur.")
    d.table("t_synth", "Synthèse avec Quartus II 13.0 SP1, EP2C70F896C6", ["Grandeur", "Résultat", "Disponible ou exigé"], [
        ["Éléments logiques", "6 282 (9 %)", "68 416"], ["Registres", "1 597", ""], ["Broches", "61 (10 %)", "622"],
        ["Mémoire interne, PLL, multiplieurs", "0", ""], ["Fréquence maximale", "68,2 MHz", "50 MHz"],
        ["Marge de setup la plus faible", "5,336 ns", "> 0"], ["Marge de hold la plus faible", "0,391 ns (modèle lent)", "> 0"]], [66, 52, 42])
    d.P("La fréquence maximale se déduit de la marge :")
    d.eq("e_fmax", r"f_{max} = \dfrac{1}{T - t_{marge}} = \dfrac{1}{20 - 5{,}336\ \mathrm{ns}} \approx 68{,}2\ \mathrm{MHz}")
    d.P("Le chemin le plus long part de la position de la pièce qui tombe, traverse le contrôle des collisions et arrive aux registres du "
        "contrôleur qui contiennent la pièce suivante. En un seul cycle de 20 ns, le circuit doit lire les cases situées sous les quatre blocs, décider "
        "si la pièce est bloquée et, dans ce cas, préparer la pièce suivante.")
    d.figure("f_mod", "le_modules.png", "Fonctions combinatoires par module (total : 6 234)")
    d.P(f"Le chemin de données représente 86 % de la logique (figure {R('f_mod')}). C'est le prix d'un terrain rangé dans des registres : les 200 "
        "cases sont toutes accessibles en même temps, ce qui permet de contrôler les collisions et de supprimer une ligne en un seul cycle. "
        f"La figure {R('f_step')} montre l'effet de chaque ajout ; le contrôle réel de la rotation a été la fonction la plus coûteuse, avec "
        "environ 950 éléments logiques.")
    d.figure("f_step", "le_etapes.png", "Éléments logiques au fil des étapes")
    d.section("Résultat à l'écran")
    d.images("f_jeu", [os.path.join(SHOT, n) for n in ("2_playing.png", "5_game_over.png", "6_pause.png")],
             "Images produites par le circuit en simulation : partie en cours, fin de partie, pause avec une pièce gardée", 158)
    d.section("Essais sur la carte")
    d.P("La première version jouable a été essayée sur la carte avec les boutons `KEY`. Un léger décalage de l'image, visible sur la "
        "mire, a été corrigé par le réglage de position du moniteur. Ces essais ont surtout révélé deux défauts de jeu que les tests ne "
        f"cherchaient pas (tableau {R('t_bugs')}). La version finale a ensuite été essayée avec la manette : ses sept boutons "
        "actifs font l'action prévue, et la fin de partie s'affiche correctement.")
    d.P(f"La figure {R('f_carte')} réunit plusieurs fonctions. À gauche, une ligne a été effacée, le score vaut 100, une pièce est gardée et le jeu "
        "est en pause. À droite, la pile occupe les vingt lignes : la bordure est blanche et la pièce bloquée n'est pas dessinée par-dessus. "
        f"La mire de la figure {R('f_mire')} montre que l'image de 640 × 480 pixels est complète, avec son cadre d'un pixel sur les quatre bords.")
    d.images("f_carte", [os.path.join(PHOTO, n) for n in ("ecran_partie.jpg", "ecran_game_over.jpg")],
             "Photos du moniteur, jeu sur la carte : partie en pause après une ligne effacée, puis fin de partie", 128, 8)
    d.add(KeepTogether([Spacer(1, 4), d.img(os.path.join(PHOTO, "ecran_mire.jpg"), 105 * mm), d.caption("Figure", "f_mire", "Photo du moniteur : mire de test, `SW16` en haut")]))
    d.P(f"Le tableau {R('t_bugs')} résume les anomalies trouvées par chaque méthode.")
    d.table("t_bugs", "Principales anomalies trouvées et corrigées", ["Trouvée par", "Anomalie", "Correction"], [
        ["simulation du contrôleur", "avec « bas » maintenu, gauche, droite et rotation ne répondaient plus : les deux minuteries tombaient sur le même cycle", "mouvements décalés de deux cycles"],
        ["simulation du circuit complet", "synchronisations en avance de 60 ns sur la couleur", "retard équivalent à celui du DAC"],
        ["parties aléatoires", "une pièce neuve pouvait bouger avant son test d'apparition : fausses fins de partie", "pièce immobile jusqu'au test"],
        ["essai sur la carte", "la rotation se répétait tant que le bouton était maintenu", "une rotation par appui"],
        ["essai sur la carte", "une pièce apparue sur la pile effaçait des blocs, puis les cachait en fin de partie", "fin de partie si la pièce chevauche la pile ; pièce bloquée non dessinée"],
        ["oscilloscope", "la manette ne transmettait qu'un bouton", "broche `CE` du 74HC165 mise à la masse"]], [34, 78, 48])
    d.section("Discussion et limites")
    d.P("Le partage entre simulation et essais réels est instructif. La simulation a trouvé des erreurs de quelques cycles, impossibles à voir à "
        "l'œil. La carte a révélé des défauts d'usage que personne n'avait pensé à tester. Les deux approches se complètent.",
        "Plusieurs points restent ouverts :")
    d.B(["la vitesse de chute est constante ; elle est déjà portée par un signal, mais les niveaux ne sont pas réalisés ;",
         "le plafond du score, 999 900 points, n'est pas couvert par les tests : il demanderait 1 250 effacements de quatre lignes ;",
         "la période exacte de la base de temps de 10 ms n'est mesurée par aucun banc de test ;",
         "le filtre RC est mesuré, mais à une échelle trop lente pour voir les rebonds eux-mêmes ;",
         "la broche 10 (`DS`) du 74HC165 reste à relier à la masse, sans effet sur le jeu ;",
         "si `SW15` est en haut sans manette branchée, l'entrée `DATA` est flottante et le jeu peut bouger tout seul."])


def fin():
    d.chapter("Conclusion générale", numbered=False)
    d.P("Ce projet aboutit à un jeu Tetris complet, réalisé uniquement avec de la logique et jouable sur la carte DE2-70 avec une manette conçue "
        "par l'équipe. Il utilise 9 % du FPGA, aucune mémoire et une seule horloge.",
        "Trois choix ont compté. Calculer l'image au passage du faisceau a supprimé la mémoire externe et toute une classe de problèmes "
        "d'horloges. Séparer le contrôleur, le chemin de données et la vue a permis de travailler et de tester en parallèle. Enfin, les bancs "
        "de test automatiques ont rendu possible l'ajout du score, de la manette et de nouvelles fonctions sans casser l'existant.",
        "Le projet nous a aussi fait parcourir toute la chaîne, d'un filtre RC à une machine à états, puis à une analyse temporelle. La panne "
        "de la manette en est un bon exemple : le VHDL était correct, et c'est une broche non reliée qu'il fallait trouver, mesure après mesure.")
    d.h3("Perspectives")
    d.B(["augmenter la vitesse de chute avec le nombre de lignes effacées ;", "donner une fonction au huitième bouton, par exemple la rotation inverse ;",
         "ajouter du son avec le codec audio de la carte ;", "afficher à l'avance l'endroit où la pièce va se poser ;",
         "proposer un mode à deux joueurs, la logique occupant moins d'un dixième du FPGA."])
    d.chapter("Bibliographie", numbered=False)
    refs = ["P. Tucci, *tetris-vhdl*, code source sous licence GPL. https://github.com/primiano/tetris-vhdl",
            "Terasic Technologies, *Altera DE2-70 Board, User Manual*, version 1.03, 2008.",
            "Altera Corporation, *Cyclone II Device Handbook*, volume 1.",
            "Analog Devices, *ADV7123: CMOS, 330 MHz Triple 10-Bit High Speed Video DAC*, fiche technique, rév. D.",
            "Nexperia, *74HC165; 74HCT165: 8-bit parallel-in/serial-out shift register*, fiche technique.",
            "Nexperia, *74HC14; 74HCT14: Hex inverting Schmitt trigger*, fiche technique.",
            "IEEE, *IEEE Standard VHDL Language Reference Manual*, IEEE Std 1076-1993.",
            "T. Gingold et al., *GHDL Documentation*. https://ghdl.github.io/ghdl",
            "C. E. Cummings, *Clock Domain Crossing (CDC) Design & Verification Techniques Using SystemVerilog*, SNUG Boston, 2008.",
            "B. Hajji, *Conception des systèmes VLSI : le langage VHDL*, support de cours, ENSA Oujda.",
            "Équipe du projet, *Gamepad Circuit Design with 74HC165 Shift Register*, document interne, 2026.",
            "Équipe du projet, dépôt du projet, branche `main`. https://github.com/FuryThunder0000/tetris-vhdl-master"]
    st = ParagraphStyle("ref", parent=left, leftIndent=24, firstLineIndent=-24, spaceAfter=6)
    for i, r in enumerate(refs, 1):
        d.add(Paragraph(f"[{i}]&nbsp;&nbsp;" + md(r).replace("{S}", "9"), st))

    d.chapter("Brochage", appendix=True)
    d.P("Les broches viennent du manuel de la carte [2]. Les bits de couleur sont dans le fichier `Tetris_DE2_70.qsf`.")
    d.table("t_pins", "Broches principales", ["Signal", "Broche FPGA", "Élément de la carte"], [
        ["`CLOCK_50`", "AD15", "oscillateur 50 MHz"], ["`KEY[3]`, `KEY[2]`", "U29, U30", "gauche, bas"], ["`KEY[1]`, `KEY[0]`", "T28, T29", "droite, rotation"],
        ["`SW[17]`", "L8", "reset (haut = reset)"], ["`SW[16]`", "L7", "mire de test (haut = mire)"], ["`SW[15]`", "L4", "entrées (haut = manette)"],
        ["`VGA_HS`, `VGA_VS`", "J19, H19", "synchronisations"], ["`VGA_CLK`", "D24", "horloge du DAC, 25 MHz"],
        ["`VGA_BLANK_N`, `VGA_SYNC_N`", "C15, B15", "commandes du DAC"]], [56, 40, 64])
    d.table("t_j1", "Raccordement de la manette au connecteur GPIO_0", ["Manette (J1)", "Broche du connecteur", "Broche FPGA", "Sens"], [
        ["3V3", "29", "–", "alimentation 3,3 V"], ["GND", "30", "–", "masse"], ["`DATA`", "31", "J24", "manette vers FPGA"],
        ["`CLK`", "33", "L22", "FPGA vers manette"], ["`LOAD`", "35", "L21", "FPGA vers manette"]], [36, 44, 34, 46])
    d.P("Le cavalier JP1 doit être sur 5-6 pour que les signaux du connecteur soient en 3,3 V. La broche 11 délivre 5 V et ne doit pas être reliée.")
    d.chapter("Reproduire les résultats", appendix=True)
    d.h3("Compiler et programmer la carte")
    d.P("Ouvrir `Tetris_DE2_70.qpf` avec Quartus II 13.0 SP1, puis lancer la compilation, ou depuis un terminal :")
    d.add(cmd("quartus_sh --flow compile Tetris_DE2_70", 'quartus_pgm -c USB-Blaster -m JTAG -o "p;output_files/Tetris_DE2_70.sof"'))
    d.h3("Lancer les simulations")
    d.P("Avec GHDL et Python dans le `PATH`, depuis Git Bash :")
    d.add(cmd("bash sim/run_all.sh        # 14 bancs de test, environ une minute", "bash sim/screenshots.sh    # 6 images du jeu en PNG"))
    d.h3("Jouer")
    d.B(["mettre `SW17` et `SW16` en bas ;", "mettre `SW15` en haut pour la manette, en bas pour les boutons `KEY` ;",
         "après une fin de partie, n'importe quel bouton, sauf la réserve, lance une nouvelle partie."])
    d.h3("Organisation du dépôt")
    d.table("t_rep", "Dossiers du dépôt", ["Chemin", "Contenu"], [
        ["racine", "sources VHDL et projet Quartus (`.qpf`, `.qsf`, `.sdc`)"], ["`sim/`", "bancs de test, modèles et scripts"],
        ["`docs/`", "interfaces, journal des étapes, procédure d'essai, diagrammes"], ["`legacy/`", "fichiers d'origine retirés du circuit"]], [30, 130])


def cmd(*lines):
    t = Table([[Preformatted("\n".join(lines), ParagraphStyle("cmd", parent=code_st, fontSize=8.2, leading=11.5))]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F6F6F9")), ("BOX", (0, 0), (-1, -1), 0.4, RULE),
                           ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return KeepTogether([t, Spacer(1, 8)])


def contenu(tocs):
    d.start()
    garde()
    liminaires(tocs)
    introduction()
    chapitre1()
    chapitre2()
    chapitre3()
    chapitre4()
    chapitre5()
    fin()


doc = Rapport(OUT, TITRE, ", ".join(EQUIPE), "Tetris sur FPGA")


def tables():
    out = []
    for kind, st in (("TOCEntry", [toc0, toc1]), ("FigEntry", [toc_f]), ("TabEntry", [toc_f])):
        t = Toc(kind, levelStyles=st, dotsMinLevel=0)
        t.formatter = doc.label
        out.append(t)
    return out


contenu(tables())
d.missing.clear()
contenu(tables())
assert not d.missing, d.missing


def first_main(c, dd):
    if not getattr(dd, "_seen", False):
        dd.front, dd._seen = dd.page - 1, True


doc.pageTemplates[2].onPage = first_main
_bd = doc.beforeDocument


def reset():
    _bd()
    doc._seen = False


doc.beforeDocument = reset
doc.multiBuild(d.s, maxPasses=8)
print("ok", OUT, doc.page, "pages, dont", doc.front, "liminaires")
