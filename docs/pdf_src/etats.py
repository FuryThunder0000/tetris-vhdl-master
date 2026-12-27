"""Les machines à états de Tetris_DE2_70 : diagrammes, type, code (PDF, en français).

Usage: python etats.py <sortie.pdf> <dossier_figures>   (figures : voir etats_fig.py)
"""
import os
import sys

from common import *  # noqa: F401,F403

OUT, IMG = sys.argv[1], sys.argv[2]
CTRL = "Tetris_Controller.vhd"
TOP = "Tetris_DE2_70.vhd"
story = []


def fig(name):
    return figure(os.path.join(IMG, name))


def kv(rows):
    """Tableau 2 colonnes « caractéristique : valeur »."""
    return table(["Caractéristique", "Dans ce projet"], rows, [44, 130])


# ---------------------------------------------------------------- page 1
story += [
    Paragraph("Tetris_DE2_70 : les machines à états", title_st),
    P("Diagrammes, type et code VHDL de chaque machine à états du projet. Code de la branche "
      "`" + BRANCH + "` (commit `" + COMMIT + "`) ; codage des états d'après le rapport de synthèse "
      "Quartus II 13.0 SP1 (`Tetris_DE2_70.map.rpt`).", small),
    Spacer(1, 4),
    P("Le projet contient **quatre machines à états explicites** : leurs états sont un type "
      "énuméré VHDL et Quartus les reconnaît comme machines à états. Les deux dernières lisent la manette. Il contient aussi des "
      "**machines implicites** : des compteurs ou des registres dont la valeur joue le rôle de "
      "l'état (balayage VGA, compteurs de la View, minuteries, générateur aléatoire). Elles se "
      "dessinent et se raisonnent exactement de la même façon."),
]
story += table(
    ["#", "Machine", "Fichier : process", "États", "Codage", "Type", "Resp."],
    [
        ["1", "**Jeu** (`game_state` + `spawn_check`)", "`Tetris_Controller` : `Controller_RTL`",
         "6 (+ 2 sous-états)", "one-hot, 6 bascules + 1", "Mealy à sorties registrées ; `GAME_OVER`, `PAUSED` de Moore", "Sarah"],
        ["2", "**Test des lignes** (`row_check_state`)", "`Tetris_Controller` : `Row_check`",
         "3 + compteur 0..19", "one-hot, 3 bascules + 5 bits", "Mealy à sorties registrées (FSM + chemin de données)", "Sarah"],
        ["3", "**Lecture de la manette** (`state`)", "`Shift_Reader` : `Reader`",
         "4 + compteur de bits", "one-hot, 4 bascules + 3 bits", "Moore, sorties registrées", "Kabirou"],
        ["4", "**Répétition** (`state`), 2 exemplaires", "`Auto_Repeat`",
         "3 + compteur", "one-hot, 3 bascules + 5 bits", "Mealy à sortie registrée", "Kabirou"],
        ["5", "Balayage VGA (implicite)", "`VGA_Timing` : `Counters`",
         "4 phases × 2 axes", "binaire, 10 + 10 bits", "Moore, sorties registrées", "Siham"],
        ["6", "Position du faisceau (implicite)", "`Tetris_View` : `BeamCounters`",
         "12 × 20 par axe (plateau)", "binaire, 4 + 5 bits par axe", "Moore", "Siham"],
        ["7", "Minuteries (implicites)", "`timegen`, `TimedFall`, `TimedMove`",
         "N = 500 000, 50/10, 10", "binaire", "Moore (compteur modulo N)", "Sarah"],
        ["8", "Générateur aléatoire (implicite)", "`Random_Shape`",
         "65 535", "l'état est la valeur (16 bits)", "Moore autonome (sans entrée)", "Sarah"],
    ],
    [6, 35, 34, 21, 26, 37, 15])

story += [sub("Vocabulaire utilisé dans ce document")]
story += bullets([
    "**Moore** : les sorties ne dépendent que de l'état. **Mealy** : elles dépendent de l'état "
    "**et** des entrées.",
    "**Sorties registrées** : les sorties sont affectées dans le process cadencé, donc elles "
    "passent par une bascule. Elles apparaissent **au cycle qui suit** la condition, sans "
    "glitch. Toutes les commandes du contrôleur (`MOVE_DOWN`, `MERGE`...) sont de ce type : "
    "une machine de Mealy à sorties registrées (on dit aussi « Mealy synchrone »).",
    "**Machine à un seul process** : l'état, les transitions et les sorties sont dans le même "
    "process synchrone (`if RESET_N = '0' ... elsif rising_edge(CLOCK)`). C'est le style de toutes "
    "les machines du projet : pas de process combinatoire séparé, donc pas de latch possible.",
    "**One-hot** : une bascule par état. Quartus choisit ce codage (option « State Machine "
    "Processing = Auto ») pour les types énumérés ; l'état de reset est codé tout à zéro "
    "(la bascule du premier état est inversée).",
    "Notation des diagrammes : `condition / sorties`. « · » = ET, « ¬ » = NON, « ↑ » = front "
    "montant. Les sorties (en rouge) sont des impulsions d'**un** cycle de 20 ns.",
])

# ---------------------------------------------------------------- 1. jeu
story += [CondPageBreak(120 * mm)]
story += section_header("1", "Machine du jeu", "game_state (6 états) + spawn_check", "Sarah", "mvc", "Tetris_Controller.vhd")
story += [P("Elle décide de tout ce qui arrive à la pièce : descendre, bouger, se poser, "
            "tomber d'un coup, être gardée, détecter la fin de partie, la pause et le redémarrage. `ST_PLAYING` contient deux sous-états, "
            "codés par la bascule `spawn_check` : **JEU** (partie normale) et **TEST_APPARITION** "
            "(une pièce vient d'apparaître, on n'a pas encore vérifié si elle est bloquée).")]
story += fig("fsm_game.png")
story += kv([
    ["Type", "Mealy à sorties registrées : les commandes dépendent de l'état et des entrées "
     "(`CAN_*`, boutons, minuteries). `GAME_OVER` et `PAUSED` sont des sorties de **Moore** : elles ne "
     "dépendent que de l'état (`GAME_OVER <= '1' when game_state = ST_GAME_OVER`)."],
    ["Style VHDL", "un seul process synchrone, `Controller_RTL` ; reset asynchrone `RESET_N`."],
    ["État de reset", "`ST_PLAYING` avec `spawn_check = 0` (sous-état JEU). La pièce de départ est "
     "le carré placé par le Datapath : pas de test d'apparition, le plateau est vide."],
    ["Codage (Quartus)", "`game_state` : one-hot sur 6 bascules ; `spawn_check` : 1 bascule."],
    ["Entrées", "`move_piece_down`, `action_time` (minuteries), `TIME_10MS`, `BUTTON_*`, `REPEAT_*`, `CAN_*`, "
     "`PIECE_OVERLAPS`, `GAMEPAD_ON`, `row_check_state` (machine 2)."],
    ["Sorties", "`MOVE_DOWN`, `MOVE_LEFT`, `MOVE_RIGHT`, `ROTATE`, `MERGE`, `NEW_PIECE`, "
     "`NEW_PIECE_TYPE`, `CLEAR`, `row_check_req` (vers la machine 2), `GAME_OVER`, `PAUSED`."],
])
story += [sub("Table des transitions")]
story += table(
    ["Depuis", "Condition (testée à chaque front, dans cet ordre)", "Vers", "Sorties (cycle suivant)"],
    [
        ["JEU, TEST_APPARITION", "↑ `BUTTON_START` (avant tout le reste)", "ST_PAUSED", "aucune (`PAUSED` passe à 1)"],
        ["JEU", "`move_piece_down` · `CAN_MOVE_DOWN`", "JEU", "`MOVE_DOWN`"],
        ["JEU", "`move_piece_down` · ¬`CAN_MOVE_DOWN` (la pièce est posée)", "TEST_APPARITION",
         "`MERGE`, `NEW_PIECE`, `NEW_PIECE_TYPE` ← `next_piece`, `row_check_req`"],
        ["JEU", "`action_time` · `hold_pending` · ¬`hold_used`", "TEST_APPARITION",
         "`NEW_PIECE`, `NEW_PIECE_TYPE` ← `held_piece` (ou `next_piece` la première fois)"],
        ["JEU", "`action_time` · `rotate_pending` · `CAN_ROTATE` (sinon)", "JEU", "`ROTATE`"],
        ["JEU", "`action_time` · gauche demandée · `CAN_MOVE_LEFT` (sinon)", "JEU", "`MOVE_LEFT`"],
        ["JEU", "`action_time` · droite demandée · `CAN_MOVE_RIGHT` (sinon)", "JEU", "`MOVE_RIGHT`"],
        ["JEU", "`action_time` · `drop_pending` (sinon)", "ST_DROP", "aucune"],
        ["TEST_APPARITION", "`TIME_10MS` · IDLE · `CAN_MOVE_DOWN` · ¬`PIECE_OVERLAPS`", "JEU", "aucune"],
        ["TEST_APPARITION", "`TIME_10MS` · IDLE · (¬`CAN_MOVE_DOWN` ou `PIECE_OVERLAPS`)",
         "ST_GAME_OVER", "aucune (`GAME_OVER` passe à 1)"],
        ["TEST_APPARITION", "sinon (la pièce neuve ne bouge ni ne tombe)", "TEST_APPARITION", "aucune"],
        ["ST_DROP", "`CAN_MOVE_DOWN`", "ST_DROP_WAIT", "`MOVE_DOWN`"],
        ["ST_DROP", "¬`CAN_MOVE_DOWN`", "TEST_APPARITION", "comme « pièce posée » ci-dessus"],
        ["ST_DROP_WAIT", "toujours (dure un cycle)", "ST_DROP", "aucune"],
        ["ST_PAUSED", "↑ `BUTTON_START` ou ¬`GAMEPAD_ON`", "JEU ou TEST_APPARITION", "aucune (`spawn_check` n'a pas changé)"],
        ["ST_GAME_OVER", "`any_button` · ¬`any_button_prev` (nouvel appui)", "ST_RESTART", "`CLEAR`"],
        ["ST_RESTART", "toujours (dure un cycle)", "TEST_APPARITION",
         "`NEW_PIECE`, `NEW_PIECE_TYPE` ← `next_piece`"],
    ],
    [31, 62, 31, 50])
story += [sub("Codage des états choisi par Quartus")]
story += table(
    ["État", "PAUSED", "DROP_WAIT", "DROP", "RESTART", "GAME_OVER", "PLAYING (inversé)"],
    [["ST_PLAYING", "0", "0", "0", "0", "0", "0"], ["ST_GAME_OVER", "0", "0", "0", "0", "1", "1"],
     ["ST_RESTART", "0", "0", "0", "1", "0", "1"], ["ST_DROP", "0", "0", "1", "0", "0", "1"],
     ["ST_DROP_WAIT", "0", "1", "0", "0", "0", "1"], ["ST_PAUSED", "1", "0", "0", "0", "0", "1"]],
    [36, 20, 24, 18, 22, 24, 30])
story += [P("One-hot « à reset nul » : l'état de reset `ST_PLAYING` vaut 000000 ; chacun des "
            "autres états allume son propre bit et le bit de `ST_PLAYING` (stocké inversé). "
            "Chaque état se reconnaît en lisant un seul bit, par exemple `GAME_OVER` = bit "
            "ST_GAME_OVER : 6 bascules au lieu de 3 en binaire, mais un décodage immédiat.", small)]
story += [sub("Code VHDL")]
story += [excerpt(CTRL, r"-- Game state\. ST_RESTART", r"signal\s+start_prev", "déclarations")]
story += [excerpt(CTRL, r"ROW_INDEX <= row_check_counter", r"any_button <= BUTTON_LEFT", extra=1,
                  title="sorties de Moore GAME_OVER et PAUSED, any_button")]
story += [excerpt(CTRL, r"procedure Spawn\(piece", r"procedure Lock_piece", extra=6,
                  title="actions communes : faire apparaître, poser")]
story += [excerpt(CTRL, r"rotate_prev     <= BUTTON_ROTATE", r"^            end if;\s*$", "fronts des boutons et source de gauche / droite")]
story += [excerpt(CTRL, r"if \(start_press = '1'\) then", r"^\s+Lock_piece;", extra=1,
                  title="ST_PLAYING : pause, test d'apparition, chute")]
story += [excerpt(CTRL, r"elsif \(action_time = '1'\) then", r"^                    end if;\s*$",
                  "ST_PLAYING, suite : un ordre par action_time")]
story += [excerpt(CTRL, r"when ST_GAME_OVER =>", r"end process", "les autres états")]
story += [sub("Points importants")]
story += bullets([
    "**Une commande dure un cycle.** En tête de la branche `elsif rising_edge`, toutes les "
    "commandes sont remises à '0' ; un état qui écrit '1' ne le fait que pour un cycle. C'est "
    "ce qu'attend le Datapath : une impulsion = un déplacement.",
    "**Priorités** : dans JEU, la chute (`move_piece_down`) passe avant les mouvements, et entre "
    "les mouvements : garder, rotation, gauche, droite, puis chute directe. Les deux minuteries ne "
    "tombent jamais sur le même cycle (`action_time` est décalé de 2 cycles, voir section 7).",
    "**Pourquoi TEST_APPARITION existe** : le test « la pièce neuve est-elle bloquée ? » "
    "(`CAN_MOVE_DOWN = 0`, ou `PIECE_OVERLAPS = 1` si elle apparaît sur la pile) "
    "doit attendre que le test des lignes soit fini (sinon une ligne effacée par le même "
    "verrouillage donnerait une fausse fin de partie) et que la pièce n'ait pas encore bougé "
    "(un bouton maintenu pouvait la déplacer avant le test : bug trouvé par "
    "`tb_Tetris_Random_Play` au Step 12). Le test a lieu au plus 10 ms après l'apparition.",
    "**Front de bouton** : `any_button_prev` mémorise `any_button` du cycle précédent ; "
    "`any_button = 1` et `any_button_prev = 0` est un front montant. Un bouton déjà maintenu à "
    "la fin de la partie ne relance donc pas le jeu. `any_button_prev` est mis à 1 au reset "
    "pour la même raison.",
    "**Un appui = une action** : rotation, garder, chute directe et start réagissent au front montant. "
    "L'appui est gardé dans une bascule `*_pending` jusqu'au prochain `action_time`, puis utilisé ou "
    "refusé. Une apparition efface les appuis en attente : ils étaient pour la pièce précédente.",
    "**Pourquoi ST_DROP_WAIT** : comme pour `REMOVE_ROW` (section 2), `MOVE_DOWN` n'est appliqué qu'au "
    "front suivant. Sans ce cycle d'attente, la machine lirait un `CAN_MOVE_DOWN` périmé et ferait "
    "descendre la pièce une ligne trop bas. Une chute complète dure au plus 40 cycles (0,8 µs).",
    "**Dialogue entre les deux machines** : la machine du jeu démarre le test des lignes "
    "(`row_check_req`) et lit son état (`row_check_state = IDLE`) avant de tester l'apparition.",
])

# ---------------------------------------------------------------- 2. row check
story += [CondPageBreak(120 * mm)]
story += section_header("2", "Machine du test des lignes", "row_check_state (IDLE, CHECKING_ROW, "
                        "WAIT_ROW_REMOVAL) + row_check_counter", "Sarah", "mvc", "Tetris_Controller.vhd")
story += [P("Après chaque verrouillage de pièce, elle parcourt le plateau de la ligne 19 (en bas) "
            "à la ligne 0 et fait effacer chaque ligne complète. C'est une machine à états "
            "**avec chemin de données** (FSMD) : en plus des 3 états, elle pilote un compteur "
            "de ligne, `row_check_counter`, qui sort sur `ROW_INDEX`.")]
story += fig("fsm_rowcheck.png")
story += kv([
    ["Type", "Mealy à sorties registrées : `REMOVE_ROW` dépend de l'état (`CHECKING_ROW`) et de "
     "l'entrée `ROW_IS_COMPLETE`. `ROW_INDEX` = le compteur (registre)."],
    ["Style VHDL", "un seul process synchrone, `Row_check` ; reset asynchrone `RESET_N`."],
    ["État de reset", "`IDLE`, compteur = 19."],
    ["Codage (Quartus)", "`row_check_state` : one-hot sur 3 bascules (IDLE = 000) ; compteur 0..19 "
     "en binaire sur 5 bits."],
    ["Entrées", "`row_check_req` (machine 1), `ROW_IS_COMPLETE` (Datapath, pour la ligne `ROW_INDEX`)."],
    ["Sorties", "`REMOVE_ROW` (vers le Datapath), `ROW_INDEX`, `check_done` et `check_rows` (vers le score), et "
     "son état, lu par la machine 1."],
])
story += [sub("Table des transitions")]
story += table(
    ["Depuis", "Condition", "Vers", "Actions (cycle suivant)"],
    [
        ["IDLE", "`row_check_req`", "CHECKING_ROW", "compteur ← 19"],
        ["IDLE", "sinon", "IDLE", "aucune"],
        ["CHECKING_ROW", "`ROW_IS_COMPLETE`", "WAIT_ROW_REMOVAL", "`REMOVE_ROW`, `rows_this_check` + 1"],
        ["CHECKING_ROW", "¬`ROW_IS_COMPLETE` · compteur ≠ 0", "CHECKING_ROW", "compteur ← compteur − 1"],
        ["CHECKING_ROW", "¬`ROW_IS_COMPLETE` · compteur = 0", "IDLE", "`check_done` : le score est mis à jour"],
        ["WAIT_ROW_REMOVAL", "toujours", "CHECKING_ROW", "aucune (compteur inchangé)"],
    ],
    [38, 54, 38, 44])
story += [sub("Code VHDL")]
story += [excerpt(CTRL, r"type\s+row_check_state_type", r"signal\s+row_check_state\s", "déclarations")]
story += [excerpt(CTRL, r"Row_check : process", r"end process", "la machine")]
story += [sub("Pourquoi l'état WAIT_ROW_REMOVAL ?")]
story += [P("`REMOVE_ROW` est une sortie registrée : elle vaut 1 **au cycle suivant** la décision, "
            "et le plateau du Datapath n'est décalé qu'au front qui termine ce cycle. Sans état "
            "d'attente, la machine relirait la ligne avant le décalage, la trouverait encore "
            "complète et l'effacerait une deuxième fois. Exemple avec les lignes 18 et 19 "
            "complètes :")]
story += table(
    ["Cycle", "État", "Compteur", "Ce qui se passe"],
    [
        ["0", "IDLE", "19", "`row_check_req` = 1 (la pièce vient d'être posée)"],
        ["1", "CHECKING_ROW", "19", "ligne 19 complète → `REMOVE_ROW` au cycle 2"],
        ["2", "WAIT_ROW_REMOVAL", "19", "`REMOVE_ROW` = 1 : le plateau descend d'une ligne à la fin du cycle"],
        ["3", "CHECKING_ROW", "19", "l'ancienne ligne 18 est maintenant en 19 : complète → `REMOVE_ROW`"],
        ["4", "WAIT_ROW_REMOVAL", "19", "deuxième décalage"],
        ["5", "CHECKING_ROW", "19", "ligne 19 incomplète → compteur 18"],
        ["6 … 24", "CHECKING_ROW", "18 → 0", "une ligne par cycle, aucune complète"],
        ["25", "IDLE", "0", "fin : la machine 1 peut faire son test d'apparition"],
    ],
    [16, 36, 20, 102])
story += [P("Au pire (4 lignes effacées) le test dure une trentaine de cycles, moins d'une "
            "microseconde : bien avant la prochaine impulsion de 10 ms.", small)]

# ---------------------------------------------------------------- 3. Shift_Reader
story += [CondPageBreak(120 * mm)]
story += section_header("3", "Lecture de la manette", "Shift_Reader : IDLE, LOAD, SAMPLE, SHIFT + bit_index",
                        "Kabirou", "infra", "Shift_Reader.vhd")
story += [P("Elle lit les 8 boutons à travers le registre à décalage 74HC165 de la manette, avec 3 fils : "
            "`LOAD_N` (charger), `SHIFT_CLK` (décaler) et `DATA`. Elle avance d'un pas toutes les 1 µs et fait "
            "une lecture complète toutes les 1 ms.")]
story += fig("fsm_shift.png")
story += kv([
    ["Type", "Moore : `LOAD_N` et `SHIFT_CLK` ne dépendent que de l'état. Elles passent par un registre "
     "(process `Outputs`), un cycle après l'état : aucun glitch ne peut décaler la puce."],
    ["Style VHDL", "un process synchrone pour l'état et les données (`Reader`), avec la validation `step` ; "
     "un pour les sorties."],
    ["État de reset", "`IDLE` ; `BUTTONS` = 0 (aucun bouton appuyé)."],
    ["Codage (Quartus)", "one-hot sur 4 bascules (IDLE = 0000) ; `bit_index` 0..7 sur 3 bits, "
     "`scan_counter` 0..999 sur 10 bits."],
    ["Entrée", "`DATA`, déjà synchronisée (2 bascules dans `Input_Unit`)."],
])
story += [sub("Table des transitions (sur step)")]
story += table(
    ["Depuis", "Condition", "Vers", "Actions"],
    [
        ["IDLE", "`scan_counter` = 0 (toutes les 1 ms)", "LOAD", "aucune"],
        ["LOAD", "toujours (1 pas : `LOAD_N` = 0 pendant 1 µs)", "SAMPLE", "le 74HC165 copie les 8 boutons"],
        ["SAMPLE", "toujours", "SHIFT", "`bits` ← `DATA` & `bits(7..1)`"],
        ["SHIFT", "`bit_index` ≠ 7", "SAMPLE", "`bit_index` + 1 ; le front montant a sorti le bit suivant"],
        ["SHIFT", "`bit_index` = 7", "IDLE", "`BUTTONS` ← `bits`"],
    ],
    [24, 62, 24, 64])
story += [sub("Code VHDL")]
story += [excerpt("Shift_Reader.vhd", r"Reader : process", r"end process", "la machine")]
story += [excerpt("Shift_Reader.vhd", r"Outputs : process", r"end process", "les sorties de Moore")]
story += bullets([
    "`SAMPLE` lit **avant** de décaler : après `LOAD`, la première entrée (D7, gauche) est déjà sur "
    "`DATA`. Il faut donc 8 lectures.",
    "`DATA` est lue à la fin du pas `SAMPLE`, au moins 1 µs après le dernier changement.",
])

# ---------------------------------------------------------------- 4. Auto_Repeat
story += [CondPageBreak(120 * mm)]
story += section_header("4", "Répétition automatique", "Auto_Repeat : RELEASED, WAIT_DELAY, REPEATING + ticks_left",
                        "Kabirou", "infra", "Auto_Repeat.vhd")
story += [P("Un exemplaire pour gauche, un pour droite. Elle transforme un bouton maintenu en impulsions : une "
            "dès l'appui, une après 200 ms, puis une toutes les 50 ms.")]
story += fig("fsm_repeat.png")
story += kv([
    ["Type", "Mealy à sortie registrée : `PULSE` dépend de l'état et des entrées (`HELD`, `TIME_10MS`)."],
    ["Style VHDL", "un seul process synchrone ; reset asynchrone `RESET_N`."],
    ["État de reset", "`RELEASED`."],
    ["Codage (Quartus)", "one-hot sur 3 bascules (RELEASED = 000) ; `ticks_left` 0..19 sur 5 bits."],
    ["Entrées", "`HELD` : bouton maintenu, en mode manette seulement. Pour droite, `HELD` = 0 tant que "
     "gauche est maintenue."],
])
story += [sub("Code VHDL")]
story += [excerpt("Auto_Repeat.vhd", r"process\(CLOCK, RESET_N\)", r"end process", "la machine")]
story += bullets([
    "`WAIT_DELAY` et `REPEATING` partagent le même code : seule la valeur rechargée dans `ticks_left` "
    "change (20 tops avant la première répétition, 5 ensuite).",
    "Relâcher ramène à `RELEASED` sans attendre un top : l'appui suivant repart avec le long délai.",
    "Le premier top peut arriver n'importe quand dans les 10 ms : le délai réel est de 190 à 200 ms.",
])

# ---------------------------------------------------------------- 5. VGA
story += [CondPageBreak(120 * mm)]
story += section_header("5", "Balayage VGA (machine implicite)", "h_count et v_count : 4 phases par axe",
                        "Siham", "video", "VGA_Timing.vhd")
story += [P("`VGA_Timing` n'a pas de type énuméré, mais ses deux compteurs forment une machine à "
            "états : l'état est le couple (`h_count`, `v_count`), 800 × 525 = 420 000 états. Vus "
            "de plus haut, chaque axe passe par 4 **phases** dans un ordre fixe, toujours le même.")]
story += fig("fsm_vga.png")
story += kv([
    ["Type", "Moore : `H_SYNC`, `V_SYNC` et `ACTIVE` ne dépendent que des compteurs. Ils sont "
     "décodés à partir de l'état **suivant** (`h_next`, `v_next`) et mis en registre en même temps "
     "que les compteurs : sorties registrées, toujours alignées avec `PIXEL_X` / `PIXEL_Y`."],
    ["Style VHDL", "un seul process synchrone, `Counters`, avec la validation `PIXEL_TICK` (25 MHz)."],
    ["État de reset", "(0, 0), premier pixel visible ; `ACTIVE = 1`, synchros inactives (1)."],
    ["Codage", "binaire : `h_count` 0..799 sur 10 bits, `v_count` 0..524 sur 10 bits."],
    ["Entrée", "`PIXEL_TICK` uniquement : la machine est autonome, elle avance d'un pixel par tick."],
])
story += [sub("Code VHDL")]
story += [excerpt("VGA_Timing.vhd", r"Counters : process", r"end process")]
story += bullets([
    "Transition : `h_count` + 1 à chaque tick ; à 799 il revient à 0 et `v_count` avance ; à "
    "(799, 524) tout revient à (0, 0).",
    "Les phases ne sont pas stockées : elles sont décodées par comparaison (`h_next >= "
    "H_SYNC_START and h_next < H_SYNC_END`...). Les bornes sont des generics, un autre mode vidéo "
    "ne change que la `generic map`.",
])

# ---------------------------------------------------------------- 4. View
story += [CondPageBreak(120 * mm)]
story += section_header("6", "Position du faisceau dans la grille (machine implicite)",
                        "h_cell / h_sub et v_cell / v_sub", "Siham", "video", "Tetris_View.vhd")
story += [P("Pour savoir dans quelle case du plateau se trouve le pixel, la View n'utilise pas de "
            "division mais deux petites machines par axe : `h_cell` (colonne, ou hors du plateau) "
            "et `h_sub` (position dans la case, 0 à 19). Le diagramme montre l'axe horizontal ; "
            "l'axe vertical (`v_cell`, `v_sub`) est identique, il avance une fois par ligne et "
            "part de la ligne 7. Le panneau de droite (pièce suivante, pièce gardée, texte) a ses propres "
            "compteurs, construits de la même façon.")]
story += fig("fsm_view.png")
story += kv([
    ["Type", "Moore : `QUERY_CELL` et les conditions de couleur (bordure, intérieur d'un bloc) ne "
     "dépendent que de l'état (`h_cell`, `h_sub`, `v_cell`, `v_sub`)."],
    ["Style VHDL", "un seul process synchrone, `BeamCounters`, avec la validation `PIXEL_TICK`."],
    ["États", "`h_cell` : 0..9 = colonne, 10 = bordure droite, 11 = hors du plateau "
     "(`H_OUTSIDE`) ; `v_cell` : 0..19, 20 = bordure basse, 21 = hors (`V_OUTSIDE`)."],
    ["État de reset", "hors du plateau (`h_cell = 11`, `v_cell = 21`)."],
    ["Codage", "binaire : `h_cell` 4 bits, `h_sub` 5 bits, `v_cell` 5 bits, `v_sub` 5 bits."],
    ["Entrées", "`PIXEL_TICK`, `PIXEL_X`, `PIXEL_Y` (de la machine 5)."],
])
story += [sub("Code VHDL (partie horizontale)")]
story += [excerpt("Tetris_View.vhd", r"-- Horizontal: values for pixel PIXEL_X \+ 1", r"^                end if;\s*$",
                  "dans BeamCounters, validé par PIXEL_TICK")]
story += bullets([
    "`h_cell` change de colonne quand `h_sub` atteint 19 ; il reste à 11 (« hors ») jusqu'au "
    "`PIXEL_X = 7` de la ligne suivante, qui le recharge à 0.",
    "Les compteurs sont chargés avec les valeurs du pixel **suivant** : ils décrivent toujours "
    "le pixel que `VGA_Timing` présente au même moment.",
])

# ---------------------------------------------------------------- 5. minuteries
story += [CondPageBreak(120 * mm)]
story += section_header("7", "Minuteries (machines implicites)", "compteurs modulo N : timegen, "
                        "TimedFall, TimedMove", "Sarah", "infra", "Tetris_DE2_70.vhd, Tetris_Controller.vhd")
story += [P("Les trois minuteries du jeu sont la même machine : un compteur qui décompte de N − 1 "
            "à 0 à chaque validation (EN), produit une impulsion d'un cycle en passant par 0 et "
            "se recharge. Chaque valeur du compteur est un état.")]
story += fig("fsm_counter.png")
story += table(
    ["Minuterie", "Process", "N", "Validation EN", "Sortie"],
    [
        ["`timegen`", "`Tetris_DE2_70` : `timegen`", "500 000 (compte en montant)", "chaque front de `CLOCK_50`",
         "`time_10ms` : 1 cycle toutes les 10 ms"],
        ["chute", "`Tetris_Controller` : `TimedFall`", "`fall_speed` = 50, ou 10 si KEY2", "`TIME_10MS`",
         "`move_piece_down` : toutes les 500 ms ou 100 ms"],
        ["mouvements", "`Tetris_Controller` : `TimedMove`", "10", "`TIME_10MS`",
         "`move_tick` → `move_tick_d` → `move_time` (2 cycles de retard), toutes les 100 ms (KEY). Avec la "
         "manette, `pad_time` : même retard, à chaque top"],
    ],
    [22, 40, 34, 32, 46])
story += kv([
    ["Type", "Moore : l'impulsion de sortie ne dépend que de l'état (compteur arrivé au bout) ; "
     "elle est registrée."],
    ["Codage", "binaire : `timegen` 19 bits, `time_to_next_fall` 7 bits (0..99), `time_to_next_move` 4 bits."],
])
story += [sub("Code VHDL")]
story += [excerpt(CTRL, r"TimedFall : process", r"end process")]
story += [excerpt(CTRL, r"TimedMove : process", r"end process")]
story += bullets([
    "`TimedFall` a une transition de plus que le diagramme générique : si `fall_speed` devient "
    "plus petit que le compteur (KEY2 appuyé pendant une chute lente), le compteur est ramené à "
    "`fall_speed − 1` au lieu de finir le long décompte.",
    "La chute s'arrête pendant une pause (`game_state /= ST_PAUSED`).",
    "`TimedMove` ajoute un petit registre à décalage de 2 étages après le compteur : sans ce "
    "retard, `move_time` tombait sur le même cycle que `move_piece_down` (50 et 10 sont des "
    "multiples de 10) et le mouvement était perdu.",
    "Le code de `timegen` (même principe, comptage en montant de 0 à 499 999) est dans "
    "`Tetris_DE2_70.vhd`, process `timegen`.",
])

# ---------------------------------------------------------------- 6. LFSR
story += [CondPageBreak(120 * mm)]
story += section_header("8", "Générateur aléatoire (machine implicite)", "LFSR 16 bits de Random_Shape",
                        "Sarah", "mvc", "Random_Shape.vhd")
story += [P("Un LFSR (registre à décalage à rétroaction linéaire) est une machine à états "
            "**autonome** : il n'a aucune entrée, son état suivant ne dépend que de son état "
            "actuel. Avec le polynôme x¹⁶ + x¹⁴ + x¹³ + x¹¹ + 1, il parcourt les 65 535 valeurs "
            "non nulles dans un ordre fixe, en un seul cycle.")]
story += figure(os.path.join(IMG, "fsm_lfsr.png"), width_mm=135)
story += kv([
    ["Type", "Moore autonome : la sortie `SHAPE` (0..6) est calculée à partir de l'état (bits 10, "
     "5 et 0) et mise en registre ; une valeur 7 est rejetée (on garde la précédente)."],
    ["Style VHDL", "un seul process synchrone, avance à **chaque** front de `CLOCK_50` (pas de validation)."],
    ["État de reset", "`SEED` = `X\"ACE1\"`. L'état 0000 se boucle sur lui-même : il est "
     "inaccessible depuis un état non nul, et une `assert` interdit une graine nulle."],
    ["Codage", "l'état est la valeur du registre `lfsr` (16 bits)."],
    ["Lien avec le jeu", "la machine 1 lit `random_piece` quand une pièce apparaît, pour choisir la suivante (`next_piece`) ; ce "
     "moment dépend du joueur, donc la suite des pièces n'est pas prévisible."],
])
story += [sub("Code VHDL")]
story += [excerpt("Random_Shape.vhd", r"process\(CLOCK, RESET_N\)", r"end process")]

# ---------------------------------------------------------------- 7. pas des FSM
story += [sub("9. Ce qui n'est pas une machine à états")]
story += bullets([
    "**Les registres de forme.** Le rapport Quartus liste 211 « State Machine » : en plus des 5 "
    "vraies (machines 1 à 4, la quatrième en double), il y a les 200 cases du plateau "
    "(`board.cells[c][r].shape`) et les formes des pièces (`falling_piece`, `NEW_PIECE_TYPE`, "
    "`next_piece`, `current_piece`, `held_piece`, et `box_piece` dans la View). Ce sont des "
    "données du type énuméré `shape_type` (codé en one-hot par l'attribut "
    "`enum_encoding`) : Quartus les classe comme machines à états à cause du type, mais ils "
    "n'ont pas de transitions, ils recopient des valeurs.",
    "**Les synchroniseurs et le reset** (`Synchroniser`, `reset_sync`) et les étages de la "
    "sortie vidéo (`video_align`, `video_out`, `dac_sync_delay`) : ce sont des registres à "
    "décalage, la sortie recopie l'entrée avec un retard fixe.",
    "`pixel_clock` : une bascule qui s'inverse à chaque front. Formellement une machine "
    "à 2 états, en pratique un diviseur par 2 qui produit `pixel_tick` et `VGA_CLK`.",
])

build(story, OUT, "Tetris_DE2_70 : les machines à états")
