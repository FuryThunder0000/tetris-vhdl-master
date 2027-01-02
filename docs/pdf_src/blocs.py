"""Explication du code de chaque bloc du schéma Tetris_DE2_70 (PDF, en français).

Usage: python blocs.py <sortie.pdf> <schema.png>   (schema.png : voir schema_blocs.py)
Les extraits de code sont lus dans le dépôt, avec leurs vrais numéros de ligne.
"""
import sys

from common import *  # noqa: F401,F403

# ================================================================ contenu
TOP = "Tetris_DE2_70.vhd"
OUT, SCHEMA = sys.argv[1], sys.argv[2]
story = []

# ---------------------------------------------------------------- page de garde
story += [
    Paragraph("Tetris_DE2_70 : le code, bloc par bloc", title_st),
    P("Explication du code VHDL de chaque bloc du schéma, dans l'ordre du schéma (de haut en "
      "bas, de gauche à droite). Code de la branche `" + BRANCH + "` "
      "(commit `" + COMMIT + "`), jeu complet avec les boutons KEY ou la manette : pièce suivante, score, chute directe, "
      "pièce gardée et pause.", small),
    Spacer(1, 5),
]
img = Image(SCHEMA)
iw, ih = img.imageWidth, img.imageHeight
img.drawWidth = 150 * mm
img.drawHeight = 150 * mm * ih / iw
story += [img, Spacer(1, 6)]

toc_rows = [
    ["1", "Entrées de la carte : KEY[3:0], manette, CLOCK_50, SW17, SW16, SW15", "Kabirou", "`.qsf` (broches)"],
    ["2", "Tetris_DE2_70 (top-level)", "Kabirou", "`Tetris_DE2_70.vhd`, `.sdc`"],
    ["3", "Input_Unit (KEY ou manette)", "Kabirou", "`Input_Unit.vhd`, `Synchroniser.vhd`, `Shift_Reader.vhd`, `Auto_Repeat.vhd`"],
    ["4", "timegen (impulsion 10 ms)", "Sarah", "`Tetris_DE2_70.vhd`"],
    ["5", "Synchroniseur SW16 et SW15", "Kabirou", "`Synchroniser.vhd`"],
    ["6", "Tetris_Controller (avec Random_Shape)", "Sarah", "`Tetris_Controller.vhd`, `Random_Shape.vhd`"],
    ["7", "Tetris_Datapath", "Anir", "`Tetris_Datapath.vhd`"],
    ["8", "Tetris_View", "Anir", "`Tetris_View.vhd`"],
    ["9", "VGA_Timing", "Anir", "`VGA_Timing.vhd`"],
    ["10", "Sortie vidéo", "Anir", "`Tetris_DE2_70.vhd`"],
    ["11", "ADV7123 (DAC) et connecteur VGA", "Anir", "`.qsf`, `Tetris_DE2_70.vhd`"],
    ["A", "Annexe : paquetages communs", "", "`tetris_package.vhd`, `vga_package.vhd`"],
]
story += table(["#", "Bloc", "Responsable", "Fichiers"], toc_rows, [8, 76, 26, 64])
story += [P("**Règles communes à tous les blocs.** Une seule horloge, `CLOCK_50` (50 MHz). "
            "Tout ce qui est plus lent (pixel à 25 MHz, temps de jeu à 10 ms) est une "
            "*validation d'horloge* : un signal à '1' pendant un seul cycle, testé dans un "
            "`if` à l'intérieur d'un process cadencé par `CLOCK_50`. Pas de PLL, pas d'horloge "
            "dérivée, pas de latch. Toutes les bascules ont le reset asynchrone `RESET_N`, "
            "lui-même produit de façon synchrone (section 2).", small)]

# ---------------------------------------------------------------- 1. entrées
story += [CondPageBreak(110 * mm)]
story += section_header("1", "Entrées de la carte", "KEY[3:0], manette, CLOCK_50, SW17, SW16, SW15",
                        "Kabirou", "ext", "Tetris_DE2_70.qsf")
story += [
    P("Les cases du haut du schéma ne sont pas du VHDL : ce sont des broches du FPGA, "
      "reliées aux composants de la carte DE2-70. Le lien entre un nom de port du top-level et "
      "une broche physique est fait dans `Tetris_DE2_70.qsf` (assignations "
      "`set_location_assignment`), d'après le manuel utilisateur DE2-70 (tableaux 5.1, 5.2, 5.5 et 5.8)."),
]
story += table(
    ["Port", "Broche", "Composant", "Niveau actif", "Rôle dans le jeu"],
    [
        ["`CLOCK_50`", "AD15", "oscillateur 50 MHz", "", "seule horloge du design (entrée horloge dédiée, réseau global)"],
        ["`KEY[3]`", "U29", "bouton-poussoir", "bas (appui = 0)", "gauche"],
        ["`KEY[2]`", "U30", "bouton-poussoir", "bas", "bas : chute rapide (et redémarrage)"],
        ["`KEY[1]`", "T28", "bouton-poussoir", "bas", "droite"],
        ["`KEY[0]`", "T29", "bouton-poussoir", "bas", "rotation horaire"],
        ["`SW[17]`", "L8", "interrupteur", "haut = 1", "reset global (haut = reset, bas = jeu)"],
        ["`SW[16]`", "L7", "interrupteur", "haut = 1", "mire de test (haut = mire, bas = jeu)"],
        ["`SW[15]`", "L4", "interrupteur", "haut = 1", "choix des entrées (haut = manette, bas = KEY)"],
        ["`GAMEPAD_DATA`", "J24", "connecteur GPIO_0, pin 31", "appui = 1", "entrée : sortie série Q7 du 74HC165"],
        ["`GAMEPAD_CLK`", "L22", "GPIO_0, pin 33", "front montant", "sortie : horloge de décalage du 74HC165 (CP)"],
        ["`GAMEPAD_LOAD_N`", "L21", "GPIO_0, pin 35", "bas", "sortie : chargement du 74HC165 (SH/LD)"],
    ],
    [34, 17, 34, 24, 65])
story += [sub("À retenir")]
story += bullets([
    "Les boutons et interrupteurs changent à n'importe quel moment par rapport à `CLOCK_50` : "
    "ce sont des signaux **asynchrones**. Ils passent tous par 2 bascules avant d'être utilisés "
    "(sections 2, 3 et 5).",
    "Aucun anti-rebond n'est codé en VHDL : les KEY sont déjà filtrées sur la carte (manuel, "
    "section 5.2) et chaque bouton de la manette a son filtre RC et son trigger de Schmitt "
    "74HC14 sur le circuit de la manette.",
    "**Manette** : elle est alimentée par le connecteur GPIO_0 (3,3 V = pin 29, GND = pin 30). La "
    "pin 11 est à **5 V** : ne jamais la relier. Le cavalier JP1 doit être sur 5-6 (3,3 V).",
    "Dans le `.sdc`, `set_false_path -from [get_ports {KEY[*] SW[*]}]` dit à TimeQuest de ne pas "
    "analyser ces entrées (idem pour `GAMEPAD_DATA`) : leur timing n'a pas de sens, c'est le synchroniseur qui les rend sûres.",
    "Le port `SW` fait 18 bits (`SW[17:0]`), mais seuls `SW[17]`, `SW[16]` et `SW[15]` sont lus. "
    "`SW[7]` est sur la broche double usage nCEO : le `.qsf` la libère en E/S normale après "
    "configuration.",
])

# ---------------------------------------------------------------- 2. top-level
story += [CondPageBreak(110 * mm)]
story += section_header("2", "Tetris_DE2_70 (top-level)",
                        "une horloge 50 MHz, validations d'horloge, pas de PLL",
                        "Kabirou", "infra", "Tetris_DE2_70.vhd, .sdc")
story += [
    P("Le top-level est le grand cadre du schéma. Il déclare les ports reliés aux broches, "
      "instancie tous les blocs et les relie entre eux, et contient quatre petits process "
      "communs : le reset synchronisé, `timegen` (section 4), le générateur de `pixel_tick` "
      "et l'étage de sortie vidéo (section 10)."),
    sub("Ports de l'entité"),
]
story += [excerpt(TOP, r"^entity Tetris_DE2_70", r"^end entity")]
story += [sub("Reset synchronisé (SW17 → RESET_N)")]
story += [excerpt(TOP, r"reset_sync : process", r"end process")]
story += bullets([
    "`reset_sync_reg` puis `RESET_N` : deux bascules en série, comme un synchroniseur. "
    "`RESET_N = not SW(17)` retardé de 2 cycles : SW17 en haut (1) donne `RESET_N = 0` (reset).",
    "Tous les autres process utilisent `RESET_N` comme reset **asynchrone** "
    "(`if (RESET_N = '0') then ... elsif rising_edge(clock)`), mais comme `RESET_N` sort d'une "
    "bascule cadencée par `CLOCK_50`, sa *libération* est synchrone : tout le design sort du "
    "reset sur le même front d'horloge.",
    "Au démarrage, les bascules valent 0, donc `RESET_N = 0` : le design reste en reset au "
    "moins 2 cycles, même si SW17 est en bas.",
])
story += [sub("pixel_tick : le pixel à 25 MHz sans deuxième horloge")]
story += [excerpt(TOP, r"pixel_clock : process", r"end process")]
story += bullets([
    "`pixel_tick` s'inverse à chaque front de `CLOCK_50` : il vaut '1' un cycle sur deux. "
    "Les blocs vidéo font `if (pixel_tick = '1') then` : ils avancent d'un pixel toutes les "
    "40 ns (25 MHz) tout en restant cadencés par `CLOCK_50`.",
    "`vga_clk_r` fait exactement la même chose, mais c'est un registre séparé qui ne sert qu'à "
    "sortir `VGA_CLK` vers le DAC (section 11). Il peut ainsi être placé dans le registre d'E/S "
    "de la broche (`FAST_OUTPUT_REGISTER` dans le `.qsf`).",
])
story += [sub("Contraintes de timing (Tetris_DE2_70.sdc)")]
story += [excerpt("Tetris_DE2_70.sdc", r"^create_clock", r"^derive_clock_uncertainty")]
story += bullets([
    "`create_clock` : `CLOCK_50`, période 20 ns. C'est la seule horloge de la logique.",
    "`create_generated_clock` : déclare `vga_clk_r` comme horloge divisée par 2, pour que "
    "TimeQuest connaisse la broche `VGA_CLK`.",
    "Résultat Quartus 13.0 SP1 (Step 13b) : 6 282 LE (9 % du EP2C70), 1 597 registres, Fmax "
    "68,2 MHz pour 50 MHz demandés, pire marge de setup 5,336 ns.",
])

# ---------------------------------------------------------------- 3. Input_Unit
story += [CondPageBreak(110 * mm)]
story += section_header("3", "Input_Unit", "boutons KEY ou manette, au choix de SW15", "Kabirou", "infra",
                        "Input_Unit, Synchroniser, Shift_Reader, Auto_Repeat")
story += [
    P("`Input_Unit` donne au contrôleur des boutons propres, quelle que soit leur origine. Il "
      "contient deux synchroniseurs (KEY et `GAMEPAD_DATA`), le lecteur du 74HC165 "
      "(`Shift_Reader`) et deux répétitions automatiques (`Auto_Repeat`, gauche et droite). "
      "`GAMEPAD_ON` (SW15) choisit la source."),
]
story += table(
    ["Bit de `buttons`", "Bouton", "Entrée du 74HC165", "Avec les KEY"],
    [["0", "gauche", "D7 (sort en premier)", "KEY3"], ["1", "droite", "D6", "KEY1"],
     ["2", "bas (chute rapide)", "D5", "KEY2"], ["3", "chute directe (Drop)", "D4", "toujours 0"],
     ["4", "rotation", "D3", "KEY0"], ["5", "garder la pièce (Hold)", "D2", "toujours 0"],
     ["6", "Start / Pause", "D1", "toujours 0"], ["7", "réserve (non utilisé)", "D0", "toujours 0"]],
    [32, 56, 50, 36])
story += [sub("3.1 Synchroniser : deux bascules par entrée")]
story += [
    P("**Problème.** Un bouton peut changer juste au moment du front d'horloge. La bascule qui "
      "l'échantillonne peut alors devenir *métastable* : sa sortie hésite entre 0 et 1 pendant "
      "un temps imprévisible. **Solution.** Deux bascules en série : la première a un cycle entier "
      "(20 ns) pour se stabiliser avant que la deuxième ne la lise."),
]
story += [excerpt("Synchroniser.vhd", r"^architecture RTL", r"^end architecture")]
story += bullets([
    "`WIDTH` est un generic : la même entité sert pour les 4 KEY, pour `GAMEPAD_DATA` et pour "
    "SW16 / SW15 (section 5). Latence : 2 cycles (40 ns), invisible pour un joueur.",
    "Pas de reset : après 2 cycles la sortie recopie l'entrée, et Quartus garde les deux étages "
    "côte à côte. L'attribut `SYNCHRONIZER_IDENTIFICATION` lui signale la chaîne.",
])
story += [sub("3.2 Le choix de la source")]
story += [excerpt("Input_Unit.vhd", r"SourceSelect : process", r"end process")]
story += bullets([
    "Les KEY sont actives à l'état bas : on les inverse après la synchronisation. Un bouton de la "
    "manette appuyé vaut déjà 1 (le 74HC14 inverse).",
    "Les 4 KEY remplissent les bits 0, 1, 2 et 4 ; chute directe, garder et pause n'existent que sur "
    "la manette. Le contrôleur ne sait pas d'où viennent les boutons, sauf pour le rythme de gauche "
    "et droite (3.4).",
])
story += [sub("3.3 Shift_Reader : lire 8 boutons avec 3 fils")]
story += [
    P("Le 74HC165 copie ses 8 entrées quand `LOAD_N` est à 0, puis sort un bit à chaque front montant "
      "de `SHIFT_CLK`. La lecture avance par pas de 1 µs (`STEP_CYCLES` = 50 cycles, une "
      "validation d'horloge), et une lecture complète a lieu toutes les 1 ms (`SCAN_STEPS`)."),
]
story += [excerpt("Shift_Reader.vhd", r"Reader : process", r"end process")]
story += bullets([
    "`LOAD` (1 µs), puis 8 fois `SAMPLE` (horloge à 0, `DATA` lue à la fin du pas) et `SHIFT` (horloge "
    "à 1). `DATA` a au moins 1 µs pour se stabiliser, bien plus que le 74HC165 et le câble.",
    "`bits <= DATA & bits(7 downto 1)` : chaque nouveau bit entre par la gauche. Gauche, lu en "
    "premier, finit donc en bit 0.",
    "`BUTTONS` change **une fois par lecture**, les 8 bits ensemble : le contrôleur ne voit jamais un "
    "mélange de deux lectures.",
    "`LOAD_N` et `SHIFT_CLK` sortent de registres : aucun glitch de décodage ne peut décaler la "
    "puce. `SHIFT_CLK` n'est qu'une sortie : rien dans le FPGA n'est cadencé par elle.",
])
story += [sub("3.4 Auto_Repeat : un appui, puis une répétition")]
story += [excerpt("Auto_Repeat.vhd", r"process\(CLOCK, RESET_N\)", r"end process")]
story += bullets([
    "Une impulsion dès l'appui, une deuxième après 200 ms (`DELAY_TICKS` = 20 tops de 10 ms), puis "
    "une toutes les 50 ms (`PERIOD_TICKS` = 5). Un appui bref déplace donc la pièce d'une seule "
    "colonne, et un appui long la fait glisser.",
    "Relâcher arrête tout de suite. Droite est ignorée tant que gauche est maintenue.",
])
story += [sub("Vérification")]
story += bullets([
    "`tb_Synchroniser` : l'entrée change à des instants aléatoires (2 000 fronts) ; la sortie doit "
    "valoir l'entrée d'il y a 2 fronts.",
    "`tb_Input_Unit`, avec un modèle du 74HC165 qui contrôle aussi la largeur des impulsions : chaque "
    "bouton seul, 300 combinaisons au hasard, boutons qui changent pendant la lecture, rythme de la "
    "répétition, mode KEY, durée réelle d'une lecture (1 ms, 8 coups d'horloge).",
    "**Vérifié sur la vraie manette**, à l'analyseur logique : `CLK` à 500 kHz, une lecture par ms, et chaque bouton "
    "met `DATA` à 1 dans son seul créneau de 2 µs. Sans manette branchée, garder SW15 en bas : la ligne "
    "DATA flotte et le jeu pourrait bouger tout seul.",
])

# ---------------------------------------------------------------- 4. timegen
story += [CondPageBreak(110 * mm)]
story += section_header("4", "timegen", "impulsion 10 ms", "Sarah", "infra", "Tetris_DE2_70.vhd")
story += [
    P("`timegen` fabrique la base de temps du jeu : le signal `time_10ms` vaut '1' pendant "
      "**un seul cycle** (20 ns) toutes les 10 ms. Le contrôleur compte ces impulsions pour "
      "la chute des pièces et la cadence des mouvements."),
]
story += [excerpt(TOP, r"timegen : process", r"end process")]
story += [excerpt(TOP, r"constant TIME_10MS_CYCLES", r"constant TIME_10MS_CYCLES", "constante")]
story += bullets([
    "50 MHz × 10 ms = 500 000 cycles. Le compteur va de 0 à 499 999 ; quand il atteint "
    "499 999, il repart à 0 et `time_10ms` passe à '1' pour ce cycle seulement.",
    "`counter` est une *variable* de process, mais elle garde sa valeur d'un front à l'autre "
    "(elle est lue avant d'être écrite) : Quartus en fait un registre de 19 bits.",
    "`time_10ms` est un registre : l'impulsion est propre, sans glitch.",
    "On n'utilise **pas** `time_10ms` comme horloge (ce serait une horloge dérivée, interdite par "
    "les règles du projet). C'est une validation : le contrôleur fait "
    "`if (TIME_10MS = '1') then` dans ses process cadencés par `CLOCK_50`.",
])
story += [sub("Ce que le contrôleur en fait")]
story += table(["Usage", "Nombre d'impulsions", "Durée"],
               [["chute normale (`STANDARD_FALL_SPEED`)", "50", "500 ms par ligne"],
                ["chute rapide, KEY2 appuyé (`FAST_FALL_SPEED`)", "10", "100 ms par ligne"],
                ["mouvement avec les KEY (`MOVEMENT_SPEED`)", "10", "100 ms entre deux mouvements"],
                ["mouvement avec la manette (`pad_time`)", "1", "au plus 10 ms après l'appui"],
                ["répétition gauche / droite de la manette", "20 puis 5", "200 ms puis 50 ms"],
                ["test de blocage après apparition d'une pièce", "1", "au plus 10 ms"]],
               [92, 38, 44])

# ---------------------------------------------------------------- 5. synchroniseur SW16
story += section_header("5", "Synchroniseur SW16 et SW15", "2 bascules : choix de la mire, choix des entrées",
                        "Kabirou", "infra", "Synchroniser.vhd")
story += [
    P("Même entité `Synchroniser` que pour les KEY, avec `WIDTH => 2`. SW16 choisit ce qui part "
      "vers l'écran : la mire de test ou l'image du jeu (flèche vers « Sortie vidéo »). SW15 "
      "choisit les entrées : KEY ou manette (flèche vers `Input_Unit`)."),
]
story += [excerpt(TOP, r"switch_synchroniser : entity", r"gamepad_on\s+<= sw_sync")]
story += [excerpt(TOP, r"pixel_color <= pattern_color_r", r"pixel_color <= pattern_color_r",
                  "le multiplexeur, dans la sortie vidéo")]
story += bullets([
    "Un interrupteur à glissière ne rebondit pas de façon gênante ici : au pire l'image change "
    "un pixel plus tôt ou plus tard, éventuellement au milieu d'une image.",
    "Le jeu continue de tourner sous la mire : on peut repasser au jeu sans le perdre.",
    "Pourquoi un interrupteur et pas un generic (comme au Step 1) : un seul fichier `.sof` "
    "donne la mire **et** le jeu, ce qui simplifie le test sur la carte.",
])

# ---------------------------------------------------------------- 6. Controller
story += [CondPageBreak(110 * mm)]
story += section_header("6", "Tetris_Controller", "règles et minuteries", "Sarah", "mvc",
                        "Tetris_Controller.vhd, Random_Shape.vhd")
story += [
    P("Le contrôleur (le *Controller* du modèle MVC) décide de ce qui arrive à la pièce. Il ne "
      "stocke pas le plateau : il lit les drapeaux `CAN_*` et `ROW_IS_COMPLETE` du Datapath et "
      "lui envoie des **commandes d'un cycle** (`MOVE_*`, `ROTATE`, `MERGE`, `NEW_PIECE`, "
      "`REMOVE_ROW`, `CLEAR`). Il est fait de cinq process et d'un sous-bloc aléatoire."),
]
story += table(
    ["Signal", "Sens", "Description"],
    [
        ["`TIME_10MS`", "entrée", "impulsion de `timegen` (section 4)"],
        ["`BUTTON_LEFT/RIGHT/DOWN/ROTATE`", "entrée", "boutons synchronisés, actifs à 1"],
        ["`BUTTON_DROP/HOLD/START`", "entrée", "manette seulement : chute directe, garder, pause"],
        ["`GAMEPAD_ON`, `REPEAT_LEFT/RIGHT`", "entrée", "mode manette, et ses impulsions de répétition"],
        ["`CAN_MOVE_LEFT/RIGHT/DOWN`, `CAN_ROTATE`", "entrée", "du Datapath : le mouvement est-il possible ?"],
        ["`PIECE_OVERLAPS`", "entrée", "du Datapath : la pièce chevauche des cases pleines (lu à l'apparition)"],
        ["`ROW_IS_COMPLETE`", "entrée", "du Datapath : la ligne `ROW_INDEX` est-elle pleine ?"],
        ["`MOVE_DOWN/LEFT/RIGHT`, `ROTATE`", "sortie", "impulsions : déplacer la pièce"],
        ["`MERGE`, `NEW_PIECE`, `NEW_PIECE_TYPE`", "sortie", "poser la pièce, en faire apparaître une nouvelle (type tiré au hasard)"],
        ["`ROW_INDEX`, `REMOVE_ROW`", "sortie", "ligne testée, impulsion : supprimer cette ligne"],
        ["`CLEAR`", "sortie", "impulsion : vider le plateau (redémarrage)"],
        ["`GAME_OVER`, `PAUSED`", "sortie", "vers la View : fin de partie, pause"],
        ["`NEXT_PIECE_TYPE`, `SCORE`", "sortie", "vers la View : pièce suivante, 6 chiffres du score"],
        ["`HOLD_PIECE`, `HOLD_VALID`", "sortie", "vers la View : pièce gardée, et s'il y en a une"],
    ],
    [62, 16, 96])
story += [sub("6.1 TimedFall : quand la pièce doit descendre")]
story += [excerpt("Tetris_Controller.vhd", r"TimedFall : process", r"end process")]
story += bullets([
    "`time_to_next_fall` décompte les impulsions de 10 ms. À 0 : il recharge `fall_speed - 1` "
    "et produit `move_piece_down` pendant un cycle.",
    "`fall_speed` vaut 10 si KEY2 (ou Bas sur la manette) est appuyé, sinon `normal_fall_speed` (50). C'est un "
    "**signal**, prêt pour des niveaux de vitesse plus tard.",
    "Si on appuie sur KEY2 au milieu d'un long décompte, la branche `>= fall_speed` coupe le "
    "décompte au lieu d'attendre jusqu'à 49 impulsions.",
    "Pendant une pause (`ST_PAUSED`), le décompte est arrêté.",
])
story += [sub("6.2 TimedMove : la cadence des mouvements, décalée de 2 cycles")]
story += [excerpt("Tetris_Controller.vhd", r"TimedMove : process", r"end process")]
story += bullets([
    "Même principe toutes les 10 impulsions (100 ms), mais l'impulsion passe par deux registres "
    "(`move_tick` → `move_tick_d` → `move_time`).",
    "**Pourquoi ce retard ?** Les deux minuteries comptent les mêmes impulsions depuis le reset, "
    "et 50 et 10 sont des multiples de 10 : sans décalage, chaque chute tombait sur le même "
    "cycle qu'un mouvement, et la chute est prioritaire. Avec KEY2 appuyé, gauche, droite et "
    "rotation ne marchaient jamais (bug trouvé au Step 5). Le décalage laisse aussi au "
    "Datapath le temps d'appliquer la chute avant que le mouvement ne lise les `CAN_*`.",
    "`pad_time` est la même impulsion décalée, mais à **chaque** top de 10 ms. `action_time` vaut "
    "`pad_time` avec la manette et `move_time` avec les KEY : la manette réagit en moins de 10 ms, "
    "car `Auto_Repeat` règle déjà le rythme.",
])
story += [sub("6.3 Controller_RTL : la machine à états du jeu")]
story += [P("Le process est long : il est montré en morceaux. D'abord les procédures communes : "
            "faire apparaître une pièce, et poser la pièce actuelle.")]
story += [excerpt("Tetris_Controller.vhd", r"procedure Spawn\(piece", r"procedure Lock_piece", extra=6,
                  title="procédures locales du process")]
story += [excerpt("Tetris_Controller.vhd", r"if \(start_press = '1'\) then", r"^\s+Lock_piece;", extra=1,
                  title="état ST_PLAYING : pause, test d'apparition, chute")]
story += [excerpt("Tetris_Controller.vhd", r"elsif \(action_time = '1'\) then", r"^                    end if;\s*$",
                  "état ST_PLAYING, suite : un ordre par action_time")]
story += [excerpt("Tetris_Controller.vhd", r"when ST_GAME_OVER =>", r"end process", "les autres états")]
story += table(
    ["État", "Ce qui se passe", "Sortie de l'état"],
    [
        ["`ST_PLAYING`", "sur `move_piece_down` : `MOVE_DOWN` si `CAN_MOVE_DOWN`, sinon la pièce est "
         "posée (`Lock_piece`). Sur `action_time`, un seul ordre, dans cet ordre de priorité : garder, "
         "rotation, gauche, droite, chute directe.",
         "pièce neuve bloquée → `ST_GAME_OVER` ; drop → `ST_DROP` ; start → `ST_PAUSED`"],
        ["`ST_DROP`, `ST_DROP_WAIT`", "chute directe : un `MOVE_DOWN` tous les 2 cycles (le second état "
         "laisse au Datapath le temps de recalculer `CAN_MOVE_DOWN`), au plus 40 cycles.",
         "plus de place dessous : pièce posée → `ST_PLAYING`"],
        ["`ST_PAUSED`", "aucun ordre, décompte de chute arrêté, appuis oubliés, « PAUSE » à l'écran.",
         "nouvel appui sur start, ou retour aux KEY → `ST_PLAYING`"],
        ["`ST_GAME_OVER`", "plus de chute ni de mouvement ; le plateau final reste affiché, bordure blanche.",
         "nouvel appui sur un bouton → `CLEAR`, `ST_RESTART`"],
        ["`ST_RESTART`", "dure un cycle : `NEW_PIECE` sur le plateau vide, plus de pièce gardée.", "→ `ST_PLAYING`"],
    ],
    [30, 94, 50])
story += bullets([
    "Au début du process, toutes les commandes sont remises à '0' : une commande écrite à '1' "
    "dans un état ne dure donc qu'**un cycle**. C'est ce que le Datapath attend.",
    "**Un appui = une action** : pour la rotation, garder, chute directe et start, le contrôleur "
    "détecte le front montant du bouton (`rotate_prev`...). L'appui est mémorisé (`*_pending`) "
    "jusqu'au prochain `action_time`, puis utilisé ou refusé : une rotation impossible n'est pas "
    "faite plus tard. Avant, la rotation se répétait toutes les 100 ms et était difficile à contrôler.",
    "**Test d'apparition** (`spawn_check`) : après `NEW_PIECE`, sur le premier top de 10 ms où le "
    "test des lignes est terminé (`row_check_state = IDLE`), la partie est finie si la pièce neuve "
    "ne peut pas descendre (`CAN_MOVE_DOWN = 0`) ou si elle chevauche la pile "
    "(`PIECE_OVERLAPS = 1`). `PIECE_OVERLAPS` n'est lu nulle part ailleurs.",
    "Tant que ce test n'est pas fait, la pièce neuve ne bouge pas. Sans cela, un bouton maintenu "
    "pouvait la déplacer avant le test (bug trouvé au Step 12 par `tb_Tetris_Random_Play`).",
    "**Garder** : la pièce qui tombe va dans `held_piece`, et la pièce gardée (ou la suivante la "
    "première fois) apparaît, comme toute apparition. `hold_used` limite à une fois par pièce.",
    "Redémarrage sur un **front montant** de « n'importe quel bouton » : un bouton encore maintenu à "
    "la fin de la partie ne relance pas le jeu tout seul.",
])
story += [sub("6.4 Row_check : effacer les lignes complètes")]
story += [excerpt("Tetris_Controller.vhd", r"Row_check : process", r"end process",
                  skip=(r"if \(RESET_N = '0'\) then", r"row_check_counter\s+<= BOARD_ROWS - 1;"))]
story += bullets([
    "Démarré par `row_check_req` à chaque verrouillage. Le compteur part de la ligne 19 (en bas) "
    "et remonte jusqu'à 0 ; `ROW_INDEX` = ce compteur, et le Datapath répond `ROW_IS_COMPLETE`.",
    "Ligne complète : impulsion `REMOVE_ROW`, attente d'un cycle (`WAIT_ROW_REMOVAL`) pour que "
    "le plateau soit décalé, puis on teste **la même ligne** : la ligne qui vient de descendre "
    "dedans peut être complète aussi. On ne remonte que si la ligne n'est pas complète.",
    "Durée : 20 cycles pour parcourir les lignes, plus 2 cycles par ligne effacée, donc une "
    "trentaine de cycles au plus (moins d'une microseconde) : invisible pour le joueur.",
    "Il compte aussi les lignes effacées (`rows_this_check`) et annonce le total à la fin "
    "(`check_done`, `check_rows`) : c'est ce que le score utilise.",
])
story += [sub("6.5 Random_Shape : le tirage de la pièce suivante (LFSR)")]
story += [excerpt("Random_Shape.vhd", r"process\(CLOCK, RESET_N\)", r"end process")]
story += bullets([
    "LFSR de Fibonacci 16 bits, polynôme x¹⁶ + x¹⁴ + x¹³ + x¹¹ + 1 : longueur maximale, il passe "
    "par les 65 535 valeurs non nulles avant de revenir au départ. Graine `X\"ACE1\"`, jamais 0 "
    "(un LFSR à 0 resterait à 0 ; une `assert` le vérifie).",
    "Il tourne en permanence à 50 MHz ; le contrôleur lit `random_piece` quand une pièce "
    "apparaît, pour remplir `next_piece` : la pièce est tirée **une apparition à l'avance**, ce qui "
    "permet de l'afficher. Comme ce moment dépend du joueur, la suite des pièces n'est pas prévisible "
    "(après un reset, le premier aperçu est toujours le T).",
    "Pour obtenir 0..6 sans diviseur : 3 bits espacés de 5 (bits 10, 5, 0) donnent 0..7 ; un 7 "
    "est rejeté (on garde la valeur précédente et on retire au cycle suivant). Biais restant : "
    "1 sur 8 192, négligeable.",
    "L'ancien compteur ne donnait que 6 valeurs : la pièce `DOG_R` n'apparaissait jamais.",
])
story += [sub("6.6 Score_counter : le score")]
story += [excerpt("Tetris_Controller.vhd", r"Score_counter : process", r"end process")]
story += bullets([
    "100, 300, 500 ou 800 points pour 1, 2, 3 ou 4 lignes effacées par la même pièce "
    "(`LOCK_HUNDREDS`). La chute directe ne donne pas de points.",
    "Le score est stocké en **décimal** (6 chiffres BCD) : on ajoute les centaines au chiffre 2 et la "
    "retenue remonte. La View peut afficher les chiffres directement, sans division par 10.",
    "Remis à 0 au redémarrage ; bloqué à 999 900 (limite non testée en simulation).",
])
story += [sub("Vérification")]
story += bullets([
    "`tb_Tetris_Controller` : périodes de chute (50 et 10) et de mouvement (10), priorités, "
    "verrouillage, une rotation par appui, 700 pièces tirées : chacune est celle que l'aperçu montrait.",
    "`tb_Tetris_Controller_rows` : 11 cas de lignes complètes (1 à 4 empilées, non adjacentes, "
    "tout le plateau...), et le score après chaque cas.",
    "`tb_Tetris_Gamepad` : répétition, chute directe, pause, garder et redémarrage avec le vrai Datapath.",
    "`tb_Random_Shape` : jamais 0, période exacte 65 535, répartition 1/7.",
    "`tb_Tetris_Game` et `tb_Tetris_Random_Play` (100 parties avec les KEY, puis 100 avec la "
    "manette, contre un modèle de référence) : fin de partie, redémarrage, toutes les commandes vérifiées.",
])

# ---------------------------------------------------------------- 7. Datapath
story += [CondPageBreak(110 * mm)]
story += section_header("7", "Tetris_Datapath", "terrain, pièce, collisions", "Anir", "mvc",
                        "Tetris_Datapath.vhd")
story += [
    P("Le Datapath (le *Model* du MVC) contient tout l'état du jeu : le **plateau** de 10 × 20 "
      "cases et la **pièce qui tombe**. Il exécute les commandes du contrôleur et calcule en "
      "permanence (logique combinatoire) les drapeaux `CAN_*`, `ROW_IS_COMPLETE` et le contenu "
      "de la case demandée par la View. C'est le plus gros bloc : 5 331 des 6 257 "
      "fonctions logiques du design."),
]
story += table(
    ["Process", "Type", "Rôle"],
    [
        ["`FallingPiece_RTL`", "séquentiel", "registre de la pièce qui tombe"],
        ["`NextFallingPiece`", "combinatoire", "position suivante selon la commande du cycle"],
        ["`RotatedBlocks`", "combinatoire", "les 4 blocs après rotation horaire"],
        ["`CanMove_Signals`", "combinatoire", "`CAN_MOVE_LEFT/RIGHT/DOWN`, `CAN_ROTATE`, `PIECE_OVERLAPS`"],
        ["`Board_rtl`", "séquentiel", "le plateau : `CLEAR`, `REMOVE_ROW`, `MERGE`"],
        ["`AffectedByMerge`", "combinatoire", "quelles cases la pièce occupe"],
        ["`RowCheck`", "combinatoire", "`ROW_IS_COMPLETE` pour `ROW_INDEX`"],
        ["`CellQuery`", "combinatoire", "`CELL_CONTENT` pour `QUERY_CELL` (lu par la View)"],
    ],
    [40, 26, 108])
story += [sub("7.1 La pièce qui tombe n'est jamais écrite dans le plateau")]
story += [excerpt("Tetris_Datapath.vhd", r"FallingPiece_RTL : process", r"end process")]
story += bullets([
    "`falling_piece` est un registre à part (forme + 4 positions colonne/ligne). Sur "
    "`NEW_PIECE`, il reçoit la nouvelle pièce placée par `Spawn_position` (colonnes 3 à 5, en "
    "haut) ; sinon il reçoit `next_falling_piece`.",
    "La pièce ne rejoint le plateau qu'au `MERGE`. Pour l'affichage, `CellQuery` la superpose "
    "au plateau (7.5).",
])
story += [sub("7.2 Mouvements et rotation, protégés aux bords")]
story += [excerpt("Tetris_Datapath.vhd", r"RotatedBlocks : process", r"end process")]
story += bullets([
    "Rotation horaire autour du bloc 0 (le pivot), avec les lignes qui croissent vers le bas : "
    "`col' = pc - (row - pr)` et `row' = pr + (col - pc)`.",
    "`NextFallingPiece` calcule le déplacement dans un type plus large (`wide_pos_type`, "
    "colonnes -4..13, lignes -4..23) et ne l'applique que si **les 4 blocs** restent dans le "
    "plateau. Sinon la pièce ne bouge pas. Le contrôleur vérifie déjà les `CAN_*`, mais cette "
    "protection maintient toujours la logique dans les bornes.",
    "Le carré ne tourne jamais (choix du projet) : son pivot est un coin, tourner le décalerait "
    "d'une case.",
])
story += [sub("7.3 Collisions : les drapeaux CAN_*")]
story += [excerpt("Tetris_Datapath.vhd", r"CanMove_Signals : process", r"end process",
                  skip=(r"if \(cur_block.col = \(BOARD_COLUMNS-1\)\) then",
                        r"-- Rotation: the rotated block"))]
story += bullets([
    "Chaque drapeau vaut '1' au départ et passe à '0' dès qu'**un** des 4 blocs serait bloqué : "
    "par un bord (colonne 0 pour la gauche, colonne 9 pour la droite, ligne 19 pour le bas) ou "
    "par une case déjà remplie à côté / en dessous.",
    "La partie droite et le bas (cachés par « ... ») suivent exactement le même modèle que la "
    "gauche.",
    "`CAN_ROTATE` vérifie que les 4 blocs tournés sont dans le plateau et sur des cases vides. "
    "L'ancien code le forçait à '1'.",
    "`PIECE_OVERLAPS` vaut '1' si un bloc de la pièce est **déjà** sur une case pleine. Un mouvement ne "
    "peut pas causer cela (les `CAN_*` l'interdisent) ; seule une pièce qui apparaît sur la pile le "
    "peut. Le contrôleur ne le lit qu'au test d'apparition. Dans le code, c'est une copie du signal interne "
    "`overlaps`, que `CellQuery` lit aussi (7.5).",
])
story += [sub("7.4 Le plateau : CLEAR, REMOVE_ROW, MERGE")]
story += [excerpt("Tetris_Datapath.vhd", r"Board_rtl : process", r"end process")]
story += bullets([
    "Les 200 cases sont mises à jour en parallèle (les deux boucles `for` sont déroulées par la "
    "synthèse : 200 copies du même petit circuit). Priorité : `CLEAR` > `REMOVE_ROW` > `MERGE`.",
    "`REMOVE_ROW` : les lignes 1 à `ROW_INDEX` reçoivent la ligne du dessus, la ligne 0 est "
    "vidée, les lignes sous `ROW_INDEX` ne bougent pas.",
    "`MERGE` : les 4 cases marquées par `AffectedByMerge` deviennent pleines, avec la forme "
    "(donc la couleur) de la pièce.",
])
story += [sub("7.5 Ce que la View lit : CellQuery")]
story += [excerpt("Tetris_Datapath.vhd", r"CellQuery : process", r"end process")]
story += bullets([
    "Sortie par défaut : la case du plateau demandée (un multiplexeur 200 vers 1). Si l'un des "
    "4 blocs de la pièce qui tombe est sur cette case, on la remplace par la pièce. Exception : "
    "si la pièce est sur des cases pleines (`overlaps = 1`, apparition bloquée), elle n'est pas "
    "dessinée et la pile reste visible en fin de partie.",
    "C'est combinatoire et lu à chaque pixel. La View lui laisse un pixel entier (40 ns, "
    "2 cycles). Le **chemin critique** du design est ailleurs : de la position de la pièce aux "
    "drapeaux de collision, puis au contrôleur, avec 5,3 ns de marge sur un cycle de 20 ns.",
    "`RowCheck` (juste au-dessus dans le fichier) fait la même chose pour une ligne : "
    "`ROW_IS_COMPLETE = 1` si les 10 cases de `ROW_INDEX` sont pleines.",
])
story += [sub("Vérification")]
story += bullets([
    "`tb_Tetris_Datapath_board` : `CLEAR`, `MERGE`, `REMOVE_ROW` avec une pile au-dessus, et "
    "les 200 cases relues après chaque commande.",
    "`tb_Tetris_Datapath_moves` : 400 pièces jouées au hasard contre un modèle ; "
    "10 880 comparaisons des drapeaux et 6 686 rotations, murs, sol et cases voisines.",
    "`tb_Tetris_Datapath_View` : les 7 pièces affichées à l'écran à la bonne place.",
])

# ---------------------------------------------------------------- 8. View
story += [CondPageBreak(110 * mm)]
story += section_header("8", "Tetris_View", "rendu pixel par pixel", "Anir", "mvc",
                        "Tetris_View.vhd")
story += [
    P("La View calcule la couleur de chaque pixel **au moment où le faisceau passe**, à partir "
      "de l'état actuel du jeu. Il n'y a pas d'image en mémoire (plus de framebuffer ni de "
      "SRAM) : l'écran est redessiné entièrement 60 fois par seconde."),
    P("Géométrie (identique à l'ancien projet) : fond noir ; bordure rouge d'un pixel de "
      "(8, 8) à (208, 408) ; la case (c, r) est un carré de 19 × 19 pixels dont le coin est en "
      "(8 + 20c + 1, 8 + 20r + 1). Le pas est de 20 pixels : 19 pixels de bloc + 1 pixel d'écart. "
      "À droite du plateau (x = 240), un panneau montre la pièce suivante, le score, la pièce gardée et, "
      "pendant une pause, le mot PAUSE."),
    sub("8.1 Compteurs qui suivent le faisceau (pas de division)"),
]
story += [excerpt("Tetris_View.vhd", r"-- Horizontal: values for pixel PIXEL_X \+ 1", r"^                end if;\s*$",
                  "colonne du plateau, dans BeamCounters")]
story += bullets([
    "Pour savoir dans quelle case est le pixel x, il faudrait calculer (x − 8) / 20 : une division, "
    "chère en matériel. À la place, deux compteurs avancent avec le faisceau : `h_cell` (numéro "
    "de colonne) et `h_sub` (position dans la case, 0 à 19). Quand `h_sub` atteint 19, il "
    "revient à 0 et `h_cell` augmente.",
    "Ils sont chargés à 0 quand `PIXEL_X = 7` : ils décrivent toujours le pixel **suivant**, "
    "donc ils sont justes au moment où `VGA_Timing` présente ce pixel.",
    "La partie verticale fait la même chose une fois par ligne "
    "(`PIXEL_X = 799`) avec `v_cell` / `v_sub`, chargés à la ligne 7.",
    "`H_OUTSIDE` (11) et `V_OUTSIDE` (21) veulent dire « hors du plateau » ; la valeur 10 "
    "(resp. 20) correspond à la bordure droite (resp. basse).",
    "Le panneau de droite a ses propres compteurs, sur le même principe : `p_hcell` / `p_vcell` pour les "
    "boîtes de 4 × 4 cases, `t_char` / `t_line` pour le texte.",
])
story += [excerpt("Tetris_View.vhd", r"QUERY_CELL.col <=", r"QUERY_CELL.row <=",
                  "la case demandée au Datapath")]
story += [sub("8.2 Couleur du pixel")]
story += [excerpt("Tetris_View.vhd", r"if \(ACTIVE = '0'\) then", r"^                end if;\s*$",
                  "la priorité des couleurs, dans PixelColor")]
story += bullets([
    "Priorité : hors zone visible → noir ; sur une bordure (plateau ou boîtes) → rouge (**blanc en fin "
    "de partie**) ; dans le carré 19 × 19 d'une case pleine → couleur de la forme (`Lookup_color`) ; bloc "
    "de la pièce suivante ou gardée ; texte (chiffres jaunes, mots blancs) ; sinon noir.",
    "`h_sub >= BLOCK_SPACING` (1) : le premier pixel de chaque case reste noir, c'est l'écart de "
    "1 pixel entre les blocs.",
    "**Latence** : `QUERY_CELL` sort des compteurs, le Datapath répond dans le même pixel, et "
    "`COLOR` est enregistré au pixel suivant. `COLOR` a donc **un pixel de retard** sur "
    "`PIXEL_X` / `PIXEL_Y`. La sortie vidéo retarde les synchros d'autant (section 10).",
])
story += table(["Forme", "Couleur", "Code"],
               [["T", "jaune", "`X\"FF0\"`"], ["carré", "magenta", "`X\"F0F\"`"],
                ["barre (STICK)", "orange", "`X\"F80\"`"], ["L et L inversé", "cyan", "`X\"0FF\"`"],
                ["S et Z (DOG_L, DOG_R)", "vert", "`X\"0F0\"`"],
                ["bordure / bordure en fin de partie", "rouge / blanc", "`X\"F00\"` / `X\"FFF\"`"]],
               [70, 50, 54])
story += [sub("8.3 Le panneau : pièce suivante, pièce gardée, texte")]
story += [excerpt("Tetris_View.vhd", r"if \(p_is_hold = '1'\) then", r"text_on  := glyph", extra=1,
                  title="les deux boîtes et le texte, dans PixelColor")]
story += table(
    ["Élément", "Position (pixels)", "Remarque"],
    [["« NEXT » et sa boîte", "texte y = 8 ; boîte (240, 32) à (320, 112)", "`NEXT_PIECE`"],
     ["« SCORE » et 6 chiffres", "y = 136 et y = 160", "chiffre des centaines de mille en premier"],
     ["« HOLD » et sa boîte", "texte y = 200 ; boîte (240, 224) à (320, 304)", "vide tant que `HOLD_VALID = 0`"],
     ["« PAUSE »", "y = 328", "seulement si `PAUSED = 1`"]],
    [44, 78, 52])
story += bullets([
    "Les deux boîtes ne sont jamais sur la même ligne d'écran : un seul jeu de compteurs suffit, et "
    "`p_is_hold` dit laquelle est en cours.",
    "Texte : chaque caractère est une grille de 5 × 7 bits (`FONT`, annexe A), dessinée en double "
    "taille (10 × 14 pixels), un caractère tous les 12 pixels.",
])
story += [sub("Vérification")]
story += [P("`tb_Tetris_View` : deux images rendues depuis un plateau de test, leurs "
            "307 200 pixels visibles comparés à un modèle de référence (avec division, "
            "indépendant des compteurs) : la première en pause avec une pièce gardée, la deuxième en fin "
            "de partie (bordure blanche), boîte HOLD vide.")]

# ---------------------------------------------------------------- 9. VGA_Timing
story += [CondPageBreak(110 * mm)]
story += section_header("9", "VGA_Timing", "640 × 480, pixel 25 MHz", "Anir", "video",
                        "VGA_Timing.vhd")
story += [
    P("`VGA_Timing` produit le balayage de l'écran : la position du pixel courant "
      "(`PIXEL_X`, `PIXEL_Y`), les impulsions de synchronisation `H_SYNC` / `V_SYNC` et "
      "`ACTIVE` (1 dans la zone visible). Tous les autres blocs vidéo se calent dessus."),
]
story += table(
    ["", "Visible", "Front porch", "Synchro", "Back porch", "Total"],
    [["Horizontal (pixels)", "640", "16", "96", "48", "800 → 31,25 kHz"],
     ["Vertical (lignes)", "480", "10", "2", "33", "525 → 59,5 Hz"]],
    [34, 22, 26, 22, 26, 44])
story += [excerpt("VGA_Timing.vhd", r"Counters : process", r"end process",
                  skip=(r"if \(RESET_N = '0'\) then", r"ACTIVE\s+<= '1';"))]
story += bullets([
    "`h_count` avance d'un pixel à chaque `PIXEL_TICK` (25 MHz) ; à 799 il revient à 0 et "
    "`v_count` avance d'une ligne ; à 524, l'image recommence.",
    "Les compteurs comptent d'abord la zone visible : `PIXEL_X` et `PIXEL_Y` sont donc "
    "directement les coordonnées du pixel quand `ACTIVE = 1`.",
    "Les sorties sont décodées à partir des valeurs **suivantes** (`h_next`, `v_next`) et "
    "enregistrées en même temps que les compteurs : `H_SYNC`, `V_SYNC`, `ACTIVE` et `PIXEL_X/Y` "
    "décrivent toujours le même pixel.",
    "Synchros négatives (`H_SYNC_ACTIVE = '0'`) comme le veut le mode 640 × 480 à 60 Hz. Toutes "
    "les valeurs sont des generics : un autre mode ne demande que de changer la `generic map`.",
    "L'ancien module comptait 527 lignes et produisait 513 × 481 pixels actifs (erreur d'un) ; "
    "il a été réécrit.",
])
story += [sub("Vérification")]
story += [P("`tb_VGA_Timing` : période de HSYNC 32 µs avec 96 pixels bas commençant à x = 656, "
            "période de VSYNC 16,8 ms avec 2 lignes basses commençant à y = 490, zone active "
            "640 × 480, x de 0 à 639 et y de 0 à 479.")]

# ---------------------------------------------------------------- 10. Sortie vidéo
story += [CondPageBreak(110 * mm)]
story += section_header("10", "Sortie vidéo", "alignement, mire, délai DAC", "Anir", "video",
                        "Tetris_DE2_70.vhd")
story += [
    P("« Sortie vidéo » n'est pas une entité séparée : ce sont trois process et quelques "
      "affectations du top-level. Leur travail : faire sortir couleur, synchros et blanking "
      "**alignés**, malgré les retards de la View et du DAC, et choisir entre jeu et mire."),
]
story += table(
    ["Étage (sur `pixel_tick`)", "Couleur", "HS, VS, ACTIVE"],
    [["0 : `VGA_Timing`", "(x, y) du pixel", "`timing_hs`, `timing_vs`, `timing_active`"],
     ["1 : View / `video_align`", "`view_color` ou `pattern_color_r`", "`hs_d`, `vs_d`, `active_d`"],
     ["2 : `video_out`", "`rgb_r` (noir hors zone visible)", "`hs_r`, `vs_r`, `active_r`"],
     ["DAC : + 1,5 pixel (60 ns)", "dans l'ADV7123", "`dac_sync_delay` : `hs_pin`, `vs_pin`"]],
    [50, 56, 68])
story += [sub("10.1 Alignement et mire de test")]
story += [excerpt(TOP, r"video_align : process", r"pixel_color <= pattern_color_r")]
story += bullets([
    "La View rend sa couleur avec un pixel de retard (section 8). `video_align` retarde HS, VS "
    "et ACTIVE du même pixel, et la mire passe aussi par un registre, pour avoir le même retard "
    "que la View.",
    "Le multiplexeur choisit la mire quand SW16 est en haut (section 5).",
])
story += [excerpt(TOP, r"function Test_pattern_color", r"end function", "la mire")]
story += [P("La mire : cadre blanc sur le bord de la zone visible, dix barres de couleur de "
            "64 pixels sur la moitié haute, damier de 32 pixels en bas. Elle sert à vérifier "
            "l'écran et le DAC sans dépendre du jeu.")]
story += [sub("10.2 Registres de sortie et 4 → 10 bits")]
story += [excerpt(TOP, r"video_out : process", r"VGA_B\s+<= Expand_channel")]
story += [excerpt(TOP, r"function Expand_channel", r"end function")]
story += bullets([
    "Hors zone visible, la couleur est forcée à noir, ce qu'exige le moniteur pendant le "
    "blanking.",
    "Le jeu travaille en 12 bits (4 par couleur, `color_type`) ; le DAC de la DE2-70 prend "
    "10 bits par couleur. On recopie les bits : `c & c & c(3 downto 2)`. Ainsi `0` donne "
    "`0000000000` et `F` donne `1111111111` (blanc maximal), avec des pas réguliers entre les deux.",
    "Ces registres sont placés dans les registres d'E/S des broches (`FAST_OUTPUT_REGISTER`) : "
    "toutes les sorties changent en même temps, à 0,06 ns près.",
])
story += [sub("10.3 Retard des synchros pour le DAC")]
story += [excerpt(TOP, r"dac_sync_delay : process", r"VGA_CLK\s+<= vga_clk_r")]
story += bullets([
    "Le DAC ADV7123 capture RGB et BLANK sur le front montant de `VGA_CLK` (un demi-pixel "
    "après leur sortie du FPGA) et les sort un cycle plus tard : la couleur arrive au "
    "connecteur 1,5 pixel = 60 ns après avoir quitté le FPGA.",
    "HSYNC et VSYNC, eux, vont directement au connecteur. On les retarde donc de 60 ns aussi : "
    "un étage sur `pixel_tick` (40 ns) + un registre à 50 MHz (20 ns).",
    "Sans ce retard, le moniteur voyait des porches de 14,5 et 49,5 pixels au lieu de 16 et 48 "
    "(corrigé au Step 11b).",
])

# ---------------------------------------------------------------- 11. ADV7123
story += [CondPageBreak(110 * mm)]
story += section_header("11", "ADV7123 (DAC) et connecteur VGA",
                        "RGB 10 bits, synchros, horloge 25 MHz", "Anir", "ext",
                        "Tetris_DE2_70.qsf, .vhd")
story += [
    P("L'ADV7123 est un composant de la carte, pas du VHDL : c'est un convertisseur "
      "numérique-analogique (DAC) triple 10 bits qui transforme les codes RGB en tensions "
      "analogiques pour le connecteur VGA. Le code doit respecter ce qu'il attend ; tout a été "
      "vérifié avec sa fiche technique (Rev. D)."),
]
story += table(
    ["Port FPGA", "Broche", "Vers", "Ce que le code y met"],
    [
        ["`VGA_R/G/B[9:0]`", "ex. `VGA_R[9]` = G20", "DAC", "couleur sur 10 bits (`Expand_channel`)"],
        ["`VGA_CLK`", "D24", "DAC (CLOCK)", "`vga_clk_r` : 25 MHz, front montant au milieu du pixel"],
        ["`VGA_BLANK_N`", "C15", "DAC (BLANK, actif bas)", "`active_r` : 0 hors zone visible"],
        ["`VGA_SYNC_N`", "B15", "DAC (SYNC)", "'0' : pas de synchro sur le vert"],
        ["`VGA_HS`", "J19", "connecteur VGA", "`hs_pin` : HSYNC retardé de 60 ns"],
        ["`VGA_VS`", "H19", "connecteur VGA", "`vs_pin` : VSYNC retardé de 60 ns"],
    ],
    [30, 34, 38, 72])
story += table(
    ["Exigence de l'ADV7123", "Dans le design", "État"],
    [
        ["RGB, BLANK, SYNC capturés sur le front montant de CLOCK", "les données changent sur "
         "le front descendant de `VGA_CLK` : 20 ns de setup et 20 ns de hold (il faut 0,2 ns "
         "et 1,5 ns)", "OK"],
        ["largeur d'impulsion de CLOCK ≥ 8 ns", "20 ns à 1, 20 ns à 0", "OK"],
        ["BLANK actif bas : 0 = niveau de blanking", "`VGA_BLANK_N <= active_r`, RGB aussi à 0", "OK"],
        ["SYNC à 0 si pas de synchro sur le vert", "`VGA_SYNC_N <= '0'`", "OK"],
        ["retard de pipeline d'un cycle", "HS et VS retardés d'autant (10.3)", "corrigé (11b)"],
    ],
    [62, 90, 22])
story += bullets([
    "Pourquoi ça marche sans contrainte de sortie dans le `.sdc` (`set_false_path -to "
    "[get_ports {VGA_*}]`) : toutes les sorties VGA, `VGA_CLK` compris, sortent de registres "
    "d'E/S cadencés par `CLOCK_50`, avec un temps horloge → sortie de 5,54 à 5,60 ns (modèle "
    "lent). Elles restent donc alignées entre elles à 0,06 ns près, et la marge de 20 ns est "
    "garantie par construction.",
    "Au connecteur, les porches mesurés en simulation sont exactement 16 / 96 / 48 pixels et "
    "10 / 2 / 33 lignes.",
])
story += [sub("Vérification")]
story += [P("`tb_Tetris_DE2_70` simule tout le top-level avec un modèle de l'ADV7123 (capture "
            "sur front montant, sortie un cycle plus tard). Il vérifie la forme de `VGA_CLK`, le "
            "setup et le hold (≥ 10 ns) à chaque front, `VGA_SYNC_N = 0`, RGB = 0 pendant le "
            "blanking, les porches au connecteur, la mire (SW16 en haut) puis l'écran du jeu "
            "(SW16 en bas), et enfin un appui sur Start de la manette (modèle du 74HC165) "
            "qui doit afficher PAUSE. Le test sur la vraie carte suit `docs/BOARD_TEST.md`.")]

# ---------------------------------------------------------------- annexe
story += [CondPageBreak(110 * mm)]
story += section_header("A", "Annexe : paquetages communs", "types et constantes partagés",
                        "", "ext", "tetris_package.vhd, vga_package.vhd")
story += [P("Ces deux paquetages ne sont pas des blocs du schéma, mais tous les blocs les "
            "utilisent (`use work.tetris_package.all;`).")]
story += [excerpt("tetris_package.vhd", r"constant  BOARD_COLUMNS", r"^\s+end record;\s*$",
                  "taille du plateau et type d'une case")]
story += [excerpt("tetris_package.vhd", r"type block_pos_type is record", r"^    end record;\s*$",
                  "position d'un bloc")]
story += [excerpt("tetris_package.vhd", r"constant PIECE_T : piece_type", r"^    \);\s*$",
                  "exemple de pièce : le T")]
story += bullets([
    "`board_cell_type` : une case = `filled` (1 bit) + `shape` (la forme, codée en one-hot sur "
    "7 bits, donc la couleur). `board_type` = 10 × 20 cases.",
    "`piece_type` : une forme + 4 positions (colonne, ligne). Le **bloc 0 est le pivot** de la "
    "rotation : centre de la barre pour T, L et L inversé, haut-milieu pour S et Z, deuxième "
    "bloc de la barre verticale, un coin pour le carré (qui ne tourne pas).",
    "`Spawn_position` décale une pièce de `NEW_PIECE_OFFSET` (3) colonnes : les pièces "
    "apparaissent en colonnes 3 à 5. `Lookup_color` donne la couleur d'une forme (tableau de "
    "la section 8).",
    "`vga_package` : `color_type` = 12 bits (4 rouge, 4 vert, 4 bleu) et les couleurs nommées "
    "(`COLOR_BLACK`, `COLOR_RED`...).",
])
story += [excerpt("tetris_package.vhd", r"-- Score \(Step 14\)", r"constant LOCK_HUNDREDS", "score")]
story += [excerpt("tetris_package.vhd", r"constant FONT : font_type", r"-- 1\s*$", "début de la police 5 × 7")]

build(story, OUT, "Tetris_DE2_70 : le code, bloc par bloc")
