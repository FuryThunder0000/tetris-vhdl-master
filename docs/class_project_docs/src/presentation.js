// Présentation PowerPoint du projet Tetris sur FPGA.
// Usage: node presentation.js <sortie.pptx> <dossier_figures>     (module npm : pptxgenjs)
// Les noms sont dans EQUIPE et ENCADRANT ci-dessous.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const JSZip = require("jszip");

const [OUT, FIG] = process.argv.slice(2);
const EQUIPE = "Anir Bouzit   ·   Sarah Bandar Ali   ·   Kabirou";
const ENCADRANT = "Mr. Hajji Bekkay";
const TITRE = "Conception et réalisation d’un jeu Tetris sur FPGA en VHDL";

const THEME = {
  name: "Tetris FPGA",
  colors: { dk1: "1E2233", lt1: "FFFFFF", dk2: "14162E", lt2: "F1F1F8", accent1: "4A3FC0", accent2: "F47230",
            accent3: "00A3B8", accent4: "12963C", accent5: "B513B5", accent6: "C9B100", hlink: "4A3FC0", folHlink: "4A3FC0" },
};
const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13,33 x 7,5 pouces
pres.title = TITRE;
pres.author = "Équipe Tetris DE2-70";
pres.theme = { headFontFace: "Calibri", bodyFontFace: "Calibri" };
const C = pres.SchemeColor;
const S = pres.shapes;

// ------------------------------------------------ motif : une pièce différente par partie
const PIECE = {
  intro: [C.accent6, [[0, 0], [1, 0], [2, 0], [1, 1]]], archi: [C.accent3, [[0, 0], [1, 0], [2, 0], [2, 1]]],
  jeu: [C.accent5, [[0, 0], [1, 0], [0, 1], [1, 1]]], manette: [C.accent2, [[0, 0], [1, 0], [2, 0], [3, 0]]],
  verif: [C.accent4, [[1, 0], [2, 0], [0, 1], [1, 1]]],
};
const blocks = (color, cells, x, y, s) =>
  cells.map(([c, r]) => ({ rect: { x: x + c * s, y: y + r * s, w: s * 0.92, h: s * 0.92, fill: { color } } }));

const titleOpts = { name: "title", type: "title", x: 0.6, y: 0.4, w: 10.9, h: 0.85, fontSize: 32, bold: true, color: C.text2, align: "left", valign: "middle", margin: 0 };
for (const [k, [color, cells]] of Object.entries(PIECE)) {
  const cols = Math.max(...cells.map((c) => c[0])) + 1;
  pres.defineSlideMaster({
    title: "Contenu " + k, background: { color: C.background1 },
    objects: [...blocks(color, cells, 12.73 - cols * 0.24, 0.55, 0.24), { placeholder: { options: titleOpts, text: "Titre" } },
      { text: { text: "Tetris sur FPGA  ·  ENSA Oujda, GE2", options: { x: 0.6, y: 7.0, w: 7, h: 0.3, fontSize: 11, color: C.text1, margin: 0 } } }],
    slideNumber: { x: 12.13, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color: C.text1, align: "right" },
  });
}
pres.defineSlideMaster({
  title: "Sombre", background: { color: C.text2 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.8, y: 0.7, w: 7.0, h: 2.6, fontSize: 40, bold: true, color: C.background1, align: "left", valign: "top", margin: 0 }, text: "Titre" } }],
});

// ------------------------------------------------ outils
const png = (f) => { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; };
function image(s, file, alt, x, y, w, h) { // tient dans la zone, centrée
  const f = path.isAbsolute(file) ? file : path.join(FIG, file);
  const [pw, ph] = png(f);
  const k = Math.min(w / pw, h / ph);
  s.addImage({ path: f, x: x + (w - pw * k) / 2, y: y + (h - ph * k) / 2, w: pw * k, h: ph * k, altText: alt, objectName: alt.slice(0, 40) });
}
const nb = (t) => (typeof t === "string" ? t.replace(/(\d) (?=(ns|ms|µs|MHz|kHz|Hz|Mbit|V|%|cases|lignes|\d{3})(?![a-zé]))/g, "$1\u00a0").replace(/ ([:;?!»])/g, "\u00a0$1").replace(/« /g, "«\u00a0")
  : Array.isArray(t) ? t.map((r) => ({ ...r, text: nb(r.text) })) : t); // espaces insécables
const text = (s, t, o) => s.addText(nb(t), { isTextBox: true, margin: 0, color: C.text1, fontSize: 16, valign: "top", ...o });
function points(s, items, o) {
  text(s, items.map((t, i) => ({ text: t, options: { bullet: { indent: 16 }, breakLine: i < items.length - 1, paraSpaceAfter: 9 } })), { fontSize: 18, ...o });
}
function stat(s, v, l, x, y, w, color = C.accent1) {
  text(s, v, { x, y, w, h: 0.85, fontSize: 48, bold: true, color, valign: "bottom" });
  text(s, l, { x, y: y + 0.92, w, h: 0.62, fontSize: 15 });
}
function card(s, x, y, w, h) {
  s.addShape(S.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "Carte" });
}
let part;
function slide(sec, title, notes) {
  const s = pres.addSlide({ masterName: "Contenu " + sec, sectionTitle: part });
  s.addText(title, { placeholder: "title" });
  s.addNotes(notes);
  return s;
}
function section(t) { part = t; pres.addSection({ title: t }); }
function table(s, header, rows, colW, o) {
  const b = [{ type: "none" }, { type: "none" }, { pt: 0.75, color: "C9CCD6" }, { type: "none" }];
  const H = header.map((t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, border: b } }));
  const R = rows.map((r) => r.map((t, i) => ({ text: t, options: { bold: i === 0, border: b, color: C.text1 } })));
  s.addTable([H, ...R], { x: 0.6, w: colW.reduce((a, c) => a + c), colW, fontSize: 16, valign: "middle", margin: [0.06, 0.12, 0.06, 0.12], ...o });
}

// ================================================================ introduction
section("Introduction");
{
  const s = pres.addSlide({ masterName: "Sombre", sectionTitle: part });
  s.addText(TITRE, { placeholder: "title" });
  text(s, "Carte Terasic DE2-70, Cyclone II EP2C70F896C6", { x: 0.8, y: 3.45, w: 7, h: 0.4, fontSize: 20, color: C.background1 });
  text(s, [{ text: "Réalisé par", options: { fontSize: 14, breakLine: true } }, { text: EQUIPE, options: { fontSize: 17, bold: true } }],
    { x: 0.8, y: 4.75, w: 7.4, h: 0.75, color: C.background1 });
  text(s, [{ text: "Encadré par", options: { fontSize: 14, breakLine: true } }, { text: ENCADRANT, options: { fontSize: 17, bold: true } }],
    { x: 0.8, y: 5.65, w: 6, h: 0.75, color: C.background1 });
  text(s, "ENSA Oujda, Génie Électrique (GE2), 2026 – 2027", { x: 0.8, y: 6.65, w: 7, h: 0.35, fontSize: 14, color: C.background1 });
  image(s, "2_playing_c.png", "Le jeu pendant une partie, image produite par le circuit en simulation", 8.7, 0.7, 3.9, 6.1);
  s.addNotes("Durée totale visée : environ 20 minutes, plus la démonstration et les questions.\n\nPrésenter l'équipe et le module, puis annoncer le plan : architecture, jeu, manette, vérification, démonstration.\n\nL'image à droite sort du circuit lui-même, en simulation.");
}
{
  const s = slide("intro", "Un jeu complet, sans processeur ni programme",
    "Intervenant suggéré : Anir.\n\nLe but est de réaliser Tetris uniquement avec de la logique : registres, machines à états, calcul combinatoire. Rien n'est exécuté, tout est câblé dans le FPGA.\n\nRappeler les règles en une phrase : des pièces de quatre blocs tombent, une ligne pleine disparaît, la partie s'arrête quand une pièce neuve n'a plus de place.\n\nLes trois chiffres reviendront dans la partie résultats.");
  image(s, "2_playing_c.png", "Partie en cours, image de simulation", 0.6, 1.55, 3.4, 4.3);
  image(s, "5_game_over_c.png", "Fin de partie, bordure blanche, image de simulation", 4.2, 1.55, 3.4, 4.3);
  text(s, "partie en cours", { x: 0.6, y: 5.95, w: 3.4, h: 0.3, fontSize: 14, align: "center" });
  text(s, "fin de partie : bordure blanche", { x: 4.2, y: 5.95, w: 3.4, h: 0.3, fontSize: 14, align: "center" });
  stat(s, "10 × 20", "cases, 7 pièces, score, pièce suivante", 8.1, 1.5, 4.6);
  stat(s, "640 × 480", "pixels à 60 Hz sur un écran VGA", 8.1, 3.25, 4.6);
  stat(s, "9 %", "de la logique du FPGA, aucune mémoire", 8.1, 5.0, 4.6, C.accent2);
}
{
  const s = slide("intro", "Nous partons d’un projet libre écrit pour une autre carte",
    "Intervenant suggéré : Anir.\n\nLe point de départ est tetris-vhdl de Primiano Tucci, publié sous licence GPL et écrit pour la carte DE1 à l'université de Bologne. Le dire clairement.\n\nNous avons gardé la structure, les pièces et une partie de la logique du jeu. Nous avons remplacé la vidéo et les horloges, corrigé des défauts et ajouté la manette, le score, la pièce gardée et la pause.\n\nExemple parlant : dans le code d'origine, une des sept pièces n'apparaissait jamais.");
  table(s, ["", "Projet d’origine (DE1)", "Notre version (DE2-70)"], [
    ["Image", "mémoire externe, double image", "calculée au passage du pixel"],
    ["Horloges", "PLL, 50 et 100 MHz", "50 MHz seulement"],
    ["Rotation", "toujours autorisée", "contrôlée sur les 4 blocs"],
    ["Tirage", "6 formes sur 7", "7 formes équiprobables"],
    ["Fin de partie", "absente", "détection et relance"],
    ["Commandes", "4 boutons", "4 boutons ou manette à 8 boutons"],
    ["Tests", "aucun", "14 bancs de test automatiques"]], [2.3, 4.7, 5.1], { y: 1.55, rowH: 0.56, fontSize: 18 });
  text(s, "P. Tucci, tetris-vhdl, licence GPL : github.com/primiano/tetris-vhdl", { x: 0.6, y: 6.45, w: 11, h: 0.3, fontSize: 13 });
}
{
  const s = slide("intro", "Trois responsables, chacun avec ses fichiers",
    "Intervenant suggéré : Anir, ou chacun présente son domaine en une phrase.\n\nChaque personne possède ses fichiers, donc deux personnes modifient rarement le même. Les interfaces ont été fixées au départ.\n\nLe projet avance par étapes courtes. Chaque étape a sa branche Git et doit laisser un projet qui compile.");
  const P = [["Anir", "Modèle de jeu et vidéo", "terrain, collisions, VGA_Timing, Tetris_View, sortie vers le convertisseur, simulations, coordination", C.accent1],
    ["Sarah", "Contrôle du jeu", "règles, minuteries, tirage des pièces, score", C.accent5], ["Kabirou", "Matériel et intégration", "manette, brochage, top‑level", C.accent2]];
  P.forEach(([n, r, t, c], i) => {
    const x = 0.6 + i * 4.12;
    card(s, x, 1.6, 3.88, 2.75);
    s.addShape(S.RECTANGLE, { x: x + 0.22, y: 1.84, w: 0.3, h: 0.3, fill: { color: c }, line: { color: c }, objectName: "Bloc" });
    text(s, n, { x: x + 0.66, y: 1.78, w: 3.0, h: 0.42, fontSize: 22, bold: true, valign: "middle" });
    text(s, r, { x: x + 0.22, y: 2.38, w: 3.45, h: 0.35, fontSize: 16, bold: true });
    text(s, t, { x: x + 0.22, y: 2.8, w: 3.45, h: 1.4, fontSize: 16 });
  });
  const E = ["Image stable", "Terrain, pièces, chute", "Collisions, lignes, rotation", "Version jouable figée", "Score, manette"];
  E.forEach((t, i) => {
    const x = 0.6 + i * 2.44;
    s.addShape(i < 4 ? S.PENTAGON : S.RECTANGLE, { x, y: 5.15, w: 2.38, h: 0.95, fill: { color: i === 3 ? C.accent2 : C.text2 }, line: { color: C.background1 }, objectName: "Étape " + (i + 1) });
    text(s, t, { x: x + 0.12, y: 5.15, w: 1.95, h: 0.95, fontSize: 15, bold: true, color: i === 3 ? C.text2 : C.background1, valign: "middle", align: "center" });
  });
  text(s, "Ordre de réalisation : chaque étape compile et passe tous les tests", { x: 0.6, y: 4.7, w: 9, h: 0.35, fontSize: 15 });
}

// ================================================================ architecture
section("Architecture");
{
  const s = slide("archi", "Trois rôles séparés : décider, mémoriser, dessiner",
    "Intervenant suggéré : Kabirou.\n\nLe contrôleur décide. Le chemin de données garde le terrain et la pièce, exécute les ordres et dit ce qui est possible. La vue dessine sans rien modifier.\n\nSuivre un appui : la manette, Input_Unit, le contrôleur qui envoie un ordre d'un cycle, le chemin de données qui déplace la pièce, la vue qui la redessine.\n\nCe découpage a permis de travailler et de tester séparément.");
  const X = [0.6, 3.1, 5.6, 8.1, 10.6], W = 2.1, H = 1.05;
  const bloc = (t, qui, x, y, fill, col) => {
    s.addShape(S.ROUNDED_RECTANGLE, { x, y, w: W, h: H, rectRadius: 0.08, fill: { color: fill }, line: { color: fill === C.background1 ? C.text1 : fill, width: 1.25 }, objectName: "Bloc " + t });
    text(s, [{ text: t, options: { bold: true, fontSize: 16, breakLine: !!qui } }, ...(qui ? [{ text: qui, options: { fontSize: 13 } }] : [])], { x, y, w: W, h: H, color: col, align: "center", valign: "middle" });
  };
  const fl = (x1, y1, x2, y2, both) => s.addShape(S.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipV: y2 < y1,
    line: { color: C.text1, width: 1.75, endArrowType: "triangle", beginArrowType: both ? "triangle" : "none" }, objectName: "Flèche" });
  bloc("Manette", "8 boutons", X[0], 1.6, C.background1, C.text1);
  bloc("Boutons KEY", "4 boutons", X[0], 3.0, C.background1, C.text1);
  bloc("Input_Unit", "Kabirou", X[1], 2.3, C.accent2, C.text2);
  bloc("Contrôleur", "Sarah", X[2], 2.3, C.accent5, C.background1);
  bloc("Chemin de données", "Anir", X[3], 2.3, C.accent1, C.background1);
  bloc("Vue", "Anir", X[4], 2.3, C.accent4, C.background1);
  bloc("Base de temps", "Sarah", X[2], 4.0, C.background2, C.text1);
  bloc("VGA_Timing", "Anir", X[3], 4.0, C.background2, C.text1);
  bloc("Sortie vidéo", "Anir", X[4], 4.0, C.background2, C.text1);
  bloc("Écran VGA", "par l’ADV7123", X[4], 5.7, C.background1, C.text1);
  fl(X[0] + W, 2.125, X[1], 2.6); fl(X[0] + W, 3.525, X[1], 3.05);
  fl(X[1] + W, 2.825, X[2], 2.825); fl(X[2] + W, 2.825, X[3], 2.825, true); fl(X[3] + W, 2.825, X[4], 2.825, true);
  fl(X[2] + W / 2, 4.0, X[2] + W / 2, 3.35); fl(X[3] + W, 4.35, X[4], 3.35); fl(X[3] + W, 4.7, X[4], 4.7);
  fl(X[4] + W / 2, 3.35, X[4] + W / 2, 4.0); fl(X[4] + W / 2, 5.05, X[4] + W / 2, 5.7);
  points(s, ["Contrôleur : envoie des ordres d’un seul cycle", "Chemin de données : dit en permanence quels mouvements sont possibles", "Vue : interroge le terrain, case par case, et ne modifie rien"], { x: 0.6, y: 5.35, w: 9.4, h: 1.5 });
}
{
  const s = slide("archi", "La couleur se calcule à la volée, sans mémoire",
    "Intervenant suggéré : Anir.\n\nUne image de 640 par 480 en 12 bits demande 3,7 Mbit. Le FPGA n'en contient que 1,15. Le projet d'origine utilisait donc une mémoire externe, une PLL et une horloge de 100 MHz.\n\nMais l'image d'un Tetris se déduit de 200 cases. Nous calculons la couleur au moment où l'écran demande le pixel.\n\nConséquence : plus de SRAM, plus de PLL, plus de commande de redessin. L'écran montre toujours l'état actuel.");
  image(s, "avant_apres.png", "Chaîne vidéo d'origine et chaîne retenue", 0.6, 1.4, 12.1, 3.95);
  stat(s, "3,7 Mbit", "pour stocker une image", 0.6, 5.35, 3.2, C.accent2);
  stat(s, "1,15 Mbit", "disponibles dans le FPGA", 4.1, 5.35, 3.4);
  text(s, "Supprimés : la mémoire SRAM, la PLL, l’horloge de 100 MHz et l’ordre de redessin", { x: 7.9, y: 5.55, w: 4.8, h: 1.1, fontSize: 18, valign: "middle" });
}
{
  const s = slide("archi", "Une seule horloge de 50 MHz, six rythmes",
    "Intervenant suggéré : Sarah.\n\nToutes les bascules utilisent la même horloge. Un bloc plus lent reçoit une validation : un signal à 1 pendant un seul cycle, testé dans le process.\n\nPourquoi pas une horloge divisée ? Elle créerait un second domaine d'horloge, avec des transferts délicats entre les deux.\n\nLe projet d'origine avait 36 passages entre domaines signalés par Quartus. Nous n'en avons plus dans la logique.");
  const T = [["40 ns", "pixel suivant", "affichage", C.accent4], ["1 µs", "lecture de la manette", "pas du 74HC165", C.accent2], ["10 ms", "base de temps", "mouvements avec la manette", C.accent1],
    ["100 ms", "mouvements", "avec les boutons de la carte", C.accent1], ["100 ms", "chute rapide", "bouton « bas » maintenu", C.accent5], ["500 ms", "chute normale", "une ligne à la fois", C.accent5]];
  T.forEach(([v, a, b, c], i) => {
    const x = 0.6 + (i % 3) * 4.1, y = 1.6 + Math.floor(i / 3) * 1.75;
    card(s, x, y, 3.85, 1.5);
    text(s, v, { x: x + 0.22, y, w: 1.55, h: 1.5, fontSize: 28, bold: true, color: c, valign: "middle" });
    text(s, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: { fontSize: 14 } }], { x: x + 1.8, y, w: 1.95, h: 1.5, fontSize: 16, valign: "middle" });
  });
  text(s, "if rising_edge(CLOCK) then\n    if (TIME_10MS = '1') then", { x: 0.6, y: 5.45, w: 4.6, h: 0.95, fontFace: "Courier New", fontSize: 16, bold: true, color: C.accent1, valign: "middle" });
  text(s, "Une validation vaut 1 pendant un seul cycle de 20 ns. Elle est testée dans le process : aucune horloge dérivée ne cadence de la logique.", { x: 5.4, y: 5.45, w: 7.3, h: 0.95, fontSize: 18, valign: "middle" });
}

// ================================================================ jeu
section("Le jeu en VHDL");
{
  const s = slide("jeu", "La pièce ne rejoint le terrain qu’en se posant",
    "Intervenant suggéré : Anir.\n\nLa pièce qui tombe est un registre à part : une forme et quatre positions. Elle n'est écrite dans le terrain qu'une fois posée. Il n'y a donc rien à effacer à chaque mouvement.\n\nLes sept pièces sont des constantes. Le cercle marque le pivot de rotation.\n\nLa rotation ne demande que des additions. Les quatre blocs tournés sont calculés en permanence, et la rotation est refusée si l'un d'eux sort du terrain ou touche un bloc. Dans le projet d'origine, ce contrôle n'existait pas.");
  image(s, "pieces.png", "Les sept pièces et leur pivot", 0.6, 1.45, 12.1, 2.3);
  image(s, "rotation.png", "Rotation d'une pièce autour du pivot", 0.6, 4.1, 7.0, 2.6);
  points(s, ["200 cases dans des registres, lues toutes à la fois", "Les collisions sont vérifiées en un seul cycle", "Une ligne pleine est supprimée en un seul cycle"], { x: 8.2, y: 4.45, w: 4.5, h: 2.2 });
}
{
  const s = slide("jeu", "Une machine à états dirige la partie",
    "Intervenant suggéré : Sarah.\n\nPartir de « Partie en cours ». La pièce descend toutes les 500 ms. Quand elle ne peut plus, elle est posée, la suivante apparaît et passe par le test d'apparition.\n\nSi la pièce neuve est bloquée ou apparaît sur la pile, c'est la fin de partie. Un nouvel appui vide le terrain et relance.\n\nLa chute directe descend d'une ligne tous les deux cycles : au plus 0,8 microseconde pour tout le terrain.\n\nUne deuxième machine, non montrée ici, parcourt les lignes et compte les points.");
  image(s, "r_fsm_jeu.png", "Machine à états du jeu", 0.4, 1.4, 9.2, 5.4);
  points(s, ["Un seul ordre par échéance, avec une priorité fixe", "Un appui donne une seule rotation", "Une pièce neuve reste immobile jusqu’à son test", "100, 300, 500 ou 800 points pour 1 à 4 lignes"], { x: 9.85, y: 1.9, w: 2.9, h: 4.6, fontSize: 17 });
}
{
  const s = slide("jeu", "Trouver la case sous un pixel, sans division",
    "Intervenant suggéré : Anir.\n\nPour connaître la case d'un pixel il faudrait diviser par 20, ce qui coûte cher en logique. Mais le faisceau avance toujours d'un pixel : deux petits compteurs suffisent, un pour la position dans la case, un pour le numéro de case.\n\nLa vue demande le contenu de la case, puis choisit la couleur. Le panneau de droite fonctionne de la même façon.\n\nDétail important : le convertisseur vidéo retarde la couleur de 60 ns. Nous retardons les synchronisations d'autant, sinon l'image serait décalée.");
  image(s, "ecran.png", "Organisation de l'écran du jeu", 0.5, 1.4, 8.8, 5.4);
  points(s, ["Deux compteurs par axe suivent le faisceau : 0 à 19 dans la case, puis le numéro de case", "Le terrain répond pendant le même pixel, en moins de 40 ns",
    "Synchronisations retardées de 60 ns, comme la couleur dans le convertisseur"], { x: 9.6, y: 1.8, w: 3.15, h: 4.8, fontSize: 17 });
}

// ================================================================ manette
section("La manette");
{
  const s = slide("manette", "Un filtre RC et un trigger de Schmitt par bouton",
    "Intervenant suggéré : Kabirou.\n\nUn contact mécanique rebondit pendant quelques millisecondes. À l'appui, le condensateur se vide vite, en 0,12 ms. Au relâchement, il se recharge lentement, en 9,3 ms : les rebonds n'ont pas le temps de repasser le seuil.\n\nLe 74HC14 transforme cette pente lente en un front net. Ses deux seuils l'empêchent d'osciller.\n\nPréciser que ces durées sont calculées avec les seuils typiques du composant.");
  image(s, "canal.png", "Voie d'un bouton : filtre RC et trigger de Schmitt", 0.5, 1.45, 8.1, 3.9);
  card(s, 9.0, 1.6, 3.75, 1.75);
  stat(s, "0,12 ms", "à l’appui : réponse immédiate", 9.25, 1.6, 3.4, C.accent2);
  card(s, 9.0, 3.6, 3.75, 1.75);
  stat(s, "9,3 ms", "au relâchement : rebonds filtrés", 9.25, 3.6, 3.4);
  points(s, ["Le condensateur se vide vite par R2 et se recharge lentement par R1", "Le 74HC14 change la pente lente en un front net, sans osciller"], { x: 0.6, y: 5.7, w: 12, h: 1.1 });
}
{
  const s = slide("manette", "Huit boutons lus par trois fils",
    "Intervenant suggéré : Kabirou.\n\nLe 74HC165 est un registre à décalage : il copie ses huit entrées quand LOAD est à 0, puis les sort une par une à chaque front de CLK.\n\nCinq fils en tout avec l'alimentation, prise sur le 3,3 V de la carte.\n\nInsister sur la broche 15 (CE), qui doit être à la masse : c'est là que se trouvait la panne présentée dans deux diapositives.");
  image(s, "manette.png", "Schéma complet de la manette", 0.4, 1.35, 9.1, 5.5);
  points(s, ["8 voies filtrées, puis un registre à décalage 74HC165", "LOAD copie les boutons, CLK les fait sortir un par un", "Alimentation en 3,3 V par le connecteur de la carte", "Broche 15 à la masse, sinon le circuit ne décale pas"],
    { x: 9.75, y: 1.8, w: 3.0, h: 4.9, fontSize: 17 });
}
{
  const s = slide("manette", "Une lecture dure 17 µs et se répète chaque milliseconde",
    "Intervenant suggéré : Kabirou.\n\nExemple du chronogramme : Drop est appuyé, donc DATA vaut 1 entre 6 et 8 microsecondes.\n\nLes huit boutons sont mis à jour ensemble à la fin de la lecture. CLK n'est qu'une sortie : rien dans le FPGA n'est cadencé par elle.\n\nPour gauche et droite, une petite machine répète le mouvement : tout de suite, après 200 ms, puis toutes les 50 ms.\n\nPire cas entre l'appui et l'image : 0,12 + 1 + 10 + 16,8, soit environ 28 ms.");
  image(s, "chrono_165.png", "Chronogramme de lecture des huit boutons, avec Drop appuyé", 0.4, 1.35, 8.7, 3.95);
  stat(s, "500 kHz", "fréquence de CLK pendant la lecture", 9.4, 1.45, 3.35);
  stat(s, "28 ms", "au pire entre l’appui et l’image, contre 116 ms avec les boutons KEY", 9.4, 3.2, 3.35, C.accent2);
  text(s, "Gauche ou droite maintenu", { x: 0.6, y: 5.65, w: 2.6, h: 0.95, fontSize: 18, bold: true, valign: "middle" });
  [["dès l’appui", "une colonne"], ["après 200 ms", "une deuxième"], ["puis toutes les 50 ms", "la pièce glisse"]].forEach(([a, b], i) => {
    const x = 3.4 + i * 3.12;
    s.addShape(i < 2 ? S.PENTAGON : S.RECTANGLE, { x, y: 5.65, w: 3.05, h: 0.95, fill: { color: C.text2 }, line: { color: C.background1 }, objectName: "Répétition " + (i + 1) });
    text(s, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: {} }], { x: x + 0.15, y: 5.65, w: 2.5, h: 0.95, fontSize: 16, color: C.background1, valign: "middle", align: "center" });
  });
}
{
  const s = slide("manette", "La panne : une seule broche non reliée",
    "Intervenant suggéré : Kabirou.\n\nRaconter la démarche. Au premier essai, la manette ne répondait pas.\n\n(a) et (b) : CLK et LOAD sont conformes au calcul, donc le FPGA et le brochage sont bons.\n(c) : DATA reste à 1 pendant tout l'appui. Le registre charge mais ne décale pas.\nLa broche 15, CE, n'était pas à la masse : le circuit ignorait l'horloge.\n(d) : après correction, seul le quatrième bit vaut 1 quand on appuie sur Drop, comme prévu par le chronogramme.\n\nLeçon : le VHDL était correct depuis le début.");
  image(s, "oscillo.png", "Quatre captures d'oscilloscope de la manette", 0.5, 1.4, 8.4, 5.4);
  const D = [["(a) (b)", "CLK et LOAD conformes : le FPGA est hors de cause"], ["(c)", "DATA recopie un bouton : le registre ne décale pas"], ["Cause", "broche 15 (CE) non reliée à la masse"], ["(d)", "Réparé : Drop est lu à sa place, entre 6 et 8 µs"]];
  D.forEach(([k, t], i) => {
    const y = 1.6 + i * 1.28;
    card(s, 9.2, y, 3.55, 1.12);
    text(s, k, { x: 9.38, y, w: 0.85, h: 1.12, fontSize: 16, bold: true, color: i === 2 ? C.accent2 : C.accent1, valign: "middle" });
    text(s, t, { x: 10.25, y, w: 2.4, h: 1.12, fontSize: 15, valign: "middle" });
  });
}

// ================================================================ vérification
section("Vérification et résultats");
{
  const s = slide("verif", "200 parties jouées contre un modèle de référence",
    "Intervenant suggéré : Anir.\n\nQuatorze bancs de test auto-vérifiants : chacun calcule le résultat attendu et rend un verdict. Un script les lance tous en une minute environ.\n\nLe plus exigeant joue des parties entières. Un joueur simulé appuie sur les boutons, et un vérificateur rejoue chaque ordre sur un modèle écrit indépendamment.\n\n100 parties avec les boutons de la carte, 100 avec la manette. Aucun écart.\n\nNous avons aussi introduit des erreurs volontaires pour vérifier que les tests les détectent.");
  image(s, "r_parties.png", "Principe du test par parties aléatoires", 0.5, 1.35, 8.1, 3.85);
  stat(s, "14", "bancs de test, tous réussis", 8.8, 1.4, 3.9);
  stat(s, "9,3 millions", "de cycles comparés un par un au modèle", 8.8, 3.05, 3.9, C.accent1);
  stat(s, "0", "écart constaté", 8.8, 4.7, 3.9, C.accent4);
  points(s, ["Drapeaux comparés à chaque cycle, 200 cases à chaque changement", "Des erreurs volontaires vérifient que les tests savent échouer"], { x: 0.6, y: 5.4, w: 7.6, h: 1.3 });
}
{
  const s = slide("verif", "Le circuit occupe 9 % du FPGA et tient 68 MHz",
    "Intervenant suggéré : Anir.\n\n6 282 éléments logiques sur 68 416. Aucune mémoire, aucune PLL.\n\nLe chemin de données représente 86 % de la logique : c'est le prix d'un terrain dans des registres, où les 200 cases sont accessibles en même temps.\n\nLa fréquence maximale est de 68,2 MHz pour 50 demandés. Le chemin le plus long est le contrôle des collisions : partir de la position de la pièce, lire les cases sous ses quatre blocs et, si elle est bloquée, préparer la pièce suivante, le tout en un cycle.");
  s.addChart(pres.charts.BAR, [{ name: "Fonctions logiques", labels: ["Chemin de données", "Vue", "Contrôleur", "Input_Unit", "Top-level", "VGA_Timing"], values: [5343, 361, 345, 80, 61, 44] }], {
    x: 0.5, y: 1.4, w: 7.4, h: 5.3, barDir: "bar", chartColors: [C.accent1], barGapWidthPct: 45, showTitle: true, title: "Fonctions logiques par module (total : 6 234)", titleFontSize: 16,
    titleFontFace: "+mn-lt", titleColor: C.text1, showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt", dataLabelColor: C.text1, dataLabelFormatCode: "# ##0",
    catAxisOrientation: "maxMin", catAxisLabelFontSize: 14, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: C.text1, valAxisHidden: true, valAxisMaxVal: 6000, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    catAxisLineShow: false, valAxisLineShow: false, showLegend: false, altText: "Diagramme en barres des fonctions logiques par module" });
  stat(s, "6 282", "éléments logiques sur 68 416", 8.5, 1.45, 4.2, C.accent2);
  stat(s, "68,2 MHz", "au maximum, pour 50 MHz demandés", 8.5, 3.2, 4.2);
  stat(s, "5,3 ns", "de marge sur le chemin le plus long", 8.5, 4.95, 4.2);
}
{
  const s = slide("verif", "Simulation et carte révèlent des défauts différents",
    "Intervenant suggéré : Sarah.\n\nLa simulation a trouvé des erreurs de quelques cycles, invisibles à l'œil. Exemple : avec « bas » maintenu, les mouvements ne marchaient plus, car les deux minuteries tombaient sur le même cycle.\n\nLa carte a révélé des défauts d'usage. Exemple : la pièce tournait plusieurs fois par appui.\n\nChaque défaut trouvé sur la carte a ensuite reçu son test, pour ne plus revenir.");
  table(s, ["Trouvé par", "Défaut", "Correction"], [
    ["Simulation", "mouvements bloqués avec « bas » maintenu", "échéances décalées de deux cycles"],
    ["Simulation", "couleur en retard de 60 ns sur la synchro", "synchro retardée d’autant"],
    ["Parties aléatoires", "fausses fins de partie", "pièce neuve immobile jusqu’à son test"],
    ["Carte", "plusieurs rotations par appui", "détection du front du bouton"],
    ["Carte", "une pièce neuve écrasait ou cachait la pile", "fin de partie, pièce bloquée non dessinée"],
    ["Oscilloscope", "un seul bouton transmis", "broche CE mise à la masse"]], [2.5, 5.0, 4.6], { y: 1.6, rowH: 0.68, fontSize: 17 });
}

// ================================================================ fin
section("Démonstration et conclusion");
{
  const s = slide("intro", "Démonstration",
    "Avant de commencer : SW17 et SW16 en bas. SW15 en haut pour la manette, en bas pour les boutons KEY. Ne pas laisser SW15 en haut sans manette branchée.\n\nDéroulé proposé :\n1. SW16 en haut : mire de test, puis en bas : le jeu.\n2. Déplacer et tourner une pièce : un appui, une rotation.\n3. Garder une pièce, puis chute directe.\n4. Pause et reprise.\n5. Fin de partie, bordure blanche, relance.\n\nPlan de secours si la manette ne répond pas : SW15 en bas et boutons KEY. Si l'écran ne marche pas : images de simulation du dossier docs/img/screens.");
  const E = [["1", "Mire de test", "SW16 en haut, puis en bas"], ["2", "Jouer", "gauche, droite, rotation, bas"], ["3", "Garder et lâcher", "Hold, puis Drop"], ["4", "Pause", "Start, puis Start"], ["5", "Fin de partie", "bordure blanche, relance"]];
  E.forEach(([n, a, b], i) => {
    const y = 1.55 + i * 1.05;
    s.addShape(S.RECTANGLE, { x: 0.6, y: y + 0.08, w: 0.66, h: 0.66, fill: { color: [C.accent6, C.accent3, C.accent5, C.accent2, C.accent4][i] }, line: { color: C.background1 }, objectName: "Bloc " + n });
    text(s, n, { x: 0.6, y: y + 0.08, w: 0.66, h: 0.66, fontSize: 22, bold: true, color: C.text2, align: "center", valign: "middle" });
    text(s, [{ text: a, options: { bold: true, fontSize: 20, breakLine: true } }, { text: b, options: { fontSize: 16 } }], { x: 1.5, y, w: 4.2, h: 0.82, valign: "middle" });
  });
  image(s, "6_pause_c.png", "Jeu en pause avec une pièce gardée", 7.2, 1.55, 5.0, 5.2);
}
{
  const s = pres.addSlide({ masterName: "Sombre", sectionTitle: part });
  s.addText("Un jeu complet, vérifié et jouable sur la carte", { placeholder: "title" });
  points(s, ["Une image calculée au passage du pixel, sans aucune mémoire", "Une seule horloge et des rôles séparés, donc un circuit facile à tester", "Une manette conçue et mise au point par l’équipe"],
    { x: 0.8, y: 2.6, w: 6.6, h: 2.2, fontSize: 20, color: C.background1 });
  text(s, "Et ensuite ?", { x: 0.8, y: 5.05, w: 6, h: 0.4, fontSize: 20, bold: true, color: C.accent2 });
  text(s, "Niveaux de vitesse, rotation inverse sur le huitième bouton, son, ombre de la pièce, mode deux joueurs", { x: 0.8, y: 5.5, w: 6.6, h: 0.9, fontSize: 18, color: C.background1 });
  text(s, "Merci. Vos questions ?", { x: 0.8, y: 6.6, w: 6, h: 0.45, fontSize: 22, bold: true, color: C.background1 });
  const G = [[C.accent3, [[0, 0], [0, 1], [0, 2], [1, 2]], 8.6, 1.0], [C.accent6, [[0, 0], [1, 0], [2, 0], [1, 1]], 10.4, 2.0], [C.accent2, [[0, 0], [1, 0], [2, 0], [3, 0]], 8.6, 6.0], [C.accent5, [[0, 0], [1, 0], [0, 1], [1, 1]], 11.0, 5.4], [C.accent4, [[0, 0], [1, 0], [1, 1], [2, 1]], 8.6, 4.8]];
  G.forEach(([c, cells, x, y], g) => cells.forEach(([a, b], i) => s.addShape(S.RECTANGLE, { x: x + a * 0.6, y: y + b * 0.6, w: 0.56, h: 0.56, fill: { color: c }, line: { color: c }, objectName: `Pièce ${g + 1}.${i + 1}` })));
  s.addNotes("Intervenant suggéré : Anir.\n\nRésumer les trois choix, puis les limites sans attendre qu'on les demande : pas de niveaux de vitesse, plafond du score non testé, durées du filtre calculées et non mesurées.\n\nQuestions probables :\n- Pourquoi pas un processeur ? Le but était de concevoir la logique elle-même.\n- Pourquoi le chemin de données est-il si gros ? 200 cases en registres, toutes lisibles à la fois.\n- Qu'avez-vous repris du projet d'origine ? La structure, les pièces et une partie de la logique du jeu, sous licence GPL.\n- Que se passe-t-il sans manette ? SW15 en bas, le jeu utilise les boutons KEY.");
}

// ================================================================ écriture, puis couleurs du thème
(async () => {
  await pres.writeFile({ fileName: OUT });
  const src = await JSZip.loadAsync(fs.readFileSync(OUT));
  const zip = new JSZip(); // copie sans les entrées de dossiers, que certains services refusent
  for (const [n, f] of Object.entries(src.files)) if (!f.dir) zip.file(n, await f.async("nodebuffer"), { createFolders: false });
  const c = THEME.colors;
  const scheme = `<a:clrScheme name="${THEME.name}">` + Object.entries(c).map(([k, v]) => `<a:${k}><a:srgbClr val="${v}"/></a:${k}>`).join("") + "</a:clrScheme>";
  for (const f of Object.keys(zip.files).filter((n) => /^ppt\/theme\/theme\d+\.xml$/.test(n))) {
    const x = await zip.file(f).async("string");
    zip.file(f, x.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, scheme).replace(/(<a:theme [^>]*name=")[^"]*"/, `$1${THEME.name}"`), { createFolders: false });
  }
  fs.writeFileSync(OUT, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log("ok", OUT);
})();
