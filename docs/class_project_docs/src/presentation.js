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
  top: [C.accent3, [[0, 0], [1, 0], [2, 0], [0, 1]]], manette: [C.accent2, [[0, 0], [1, 0], [2, 0], [3, 0]]],
  ctrl: [C.accent5, [[0, 0], [1, 0], [0, 1], [1, 1]]], data: [C.accent1, [[0, 0], [1, 0], [2, 0], [1, 1]]],
  vue: [C.accent4, [[1, 0], [2, 0], [0, 1], [1, 1]]], verif: [C.accent6, [[0, 0], [1, 0], [1, 1], [2, 1]]],
};
// Repère au bas des parties techniques : le bloc présenté est en couleur.
const REPERE = [["top", "Top-level"], ["manette", "Manette"], ["ctrl", "Contrôleur"], ["data", "Datapath"], ["vue", "Vue et VGA"]];
const repere = (k) => !REPERE.some(([n]) => n === k) ? [] : REPERE.map(([n, t], i) => ({ text: { text: t, options: {
  x: 5.55 + i * 1.28, y: 6.97, w: 1.22, h: 0.34, fontSize: 12, bold: n === k, align: "center", valign: "middle", margin: 0,
  fill: { color: n === k ? PIECE[k][0] : C.background2 }, color: n === k && k !== "manette" ? C.background1 : C.text1 } } }));
const blocks = (color, cells, x, y, s) =>
  cells.map(([c, r]) => ({ rect: { x: x + c * s, y: y + r * s, w: s * 0.92, h: s * 0.92, fill: { color } } }));

const titleOpts = { name: "title", type: "title", x: 0.6, y: 0.4, w: 10.9, h: 0.85, fontSize: 32, bold: true, color: C.text2, align: "left", valign: "middle", margin: 0 };
for (const [k, [color, cells]] of Object.entries(PIECE)) {
  const cols = Math.max(...cells.map((c) => c[0])) + 1;
  pres.defineSlideMaster({
    title: "Contenu " + k, background: { color: C.background1 },
    objects: [...blocks(color, cells, 12.73 - cols * 0.24, 0.55, 0.24), { placeholder: { options: titleOpts, text: "Titre" } }, ...repere(k),
      { text: { text: "Tetris sur FPGA  ·  ENSA Oujda, GE2", options: { x: 0.6, y: 7.0, w: 4.5, h: 0.3, fontSize: 11, color: C.text1, margin: 0 } } }],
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
section("1. Introduction");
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
  s.addNotes("Intervenant : Anir (environ 30 s).\n\nDurée totale visée : environ 20 minutes, plus 3 minutes de démonstration et les questions.\n\nPrésenter l'équipe et le module, puis annoncer le plan : le projet d'origine et l'architecture, puis chaque bloc en suivant un appui de la manette jusqu'à l'écran, enfin la vérification et la démonstration.\n\nL'image à droite sort du circuit lui-même, en simulation.");
}
{
  const s = slide("intro", "Un jeu complet, sans processeur ni programme",
    "Intervenant : Anir (environ 1 min).\n\nLe but est de réaliser Tetris uniquement avec de la logique : registres, machines à états, calcul combinatoire. Rien n'est exécuté, tout est câblé dans le FPGA.\n\nRappeler les règles en une phrase : des pièces de quatre blocs tombent, une ligne pleine disparaît, la partie s'arrête quand une pièce neuve n'a plus de place.\n\nLes trois chiffres reviendront dans la partie résultats.");
  image(s, "2_playing_c.png", "Partie en cours, image de simulation", 0.6, 1.55, 3.4, 4.3);
  image(s, "5_game_over_c.png", "Fin de partie, bordure blanche, image de simulation", 4.2, 1.55, 3.4, 4.3);
  text(s, "partie en cours", { x: 0.6, y: 5.95, w: 3.4, h: 0.3, fontSize: 14, align: "center" });
  text(s, "fin de partie : bordure blanche", { x: 4.2, y: 5.95, w: 3.4, h: 0.3, fontSize: 14, align: "center" });
  stat(s, "10 × 20", "cases, 7 pièces, score, pièce suivante", 8.1, 1.5, 4.6);
  stat(s, "640 × 480", "pixels à 60 Hz sur un écran VGA", 8.1, 3.25, 4.6);
  stat(s, "9 %", "de la logique du FPGA, aucune mémoire", 8.1, 5.0, 4.6, C.accent2);
}
// ================================================================ architecture et outils
section("2. Architecture et outils");
{
  const s = slide("archi", "Nous partons d’un projet libre écrit pour une autre carte",
    "Intervenant : Sarah (environ 45 s).\n\nLe point de départ est tetris-vhdl de Primiano Tucci, publié sous licence GPL et écrit pour la carte DE1 à l'université de Bologne. Le dire clairement.\n\nNous avons gardé la structure, les pièces et une partie de la logique du jeu. Nous avons remplacé la vidéo et les horloges, corrigé des défauts et ajouté la manette, le score, la pièce gardée et la pause.\n\nExemple parlant : dans le code d'origine, une des sept pièces n'apparaissait jamais.");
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
  const s = slide("archi", "Un appui traverse quatre blocs jusqu’à l’écran",
    "Intervenant : Sarah (environ 45 s).\n\nLe contrôleur décide. Le chemin de données garde le terrain et la pièce, exécute les ordres et dit ce qui est possible. La vue dessine sans rien modifier.\n\nSuivre un appui : la manette, Input_Unit, le contrôleur qui envoie un ordre d'un cycle, le chemin de données qui déplace la pièce, la vue qui la redessine.\n\nLes couleurs sont reprises au bas des diapositives suivantes : le bloc en cours y est coloré.\n\nOutils : le code est en VHDL-93, compilé par Quartus II 13.0 SP1, la dernière version qui accepte le Cyclone II, et simulé avec GHDL.");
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
  text(s, "Outils", { x: 0.6, y: 5.2, w: 3, h: 0.35, fontSize: 18, bold: true });
  [["VHDL‑93", "langage"], ["Quartus II 13.0 SP1", "synthèse et timing"], ["GHDL 6.0", "simulation"], ["Git, GitHub", "une branche par étape"]].forEach(([a, b], i) => {
    const w = [1.75, 2.75, 1.75, 2.55][i], x = 0.6 + [0, 1.9, 4.8, 6.7][i];
    card(s, x, 5.7, w, 1.0);
    text(s, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: { fontSize: 14 } }], { x: x + 0.08, y: 5.7, w: w - 0.16, h: 1.0, fontSize: 16, align: "center", valign: "middle" });
  });
}
// ================================================================ top-level
section("3. Top-level");
{
  const s = slide("top", "Tetris_DE2_70 relie les blocs et donne le rythme",
    "Intervenant : Kabirou (environ 1 min 30).\n\nLe top-level ne contient aucune règle du jeu. Il relie les broches aux blocs et prépare trois choses : un reset propre, le top de 10 ms et la validation pixel de 25 MHz.\n\nPoint à retenir : une seule horloge de 50 MHz. Un signal lent n'est pas une horloge, c'est une validation qui vaut 1 pendant un seul cycle et qui est testée dans le process. Diviser l'horloge créerait un second domaine, avec des transferts délicats.\n\nÀ gauche les entrées, à droite les sorties : 61 broches en tout. Les synchronisations sont retardées de 60 ns, comme la couleur dans le convertisseur ADV7123.\n\nNe pas lire toutes les lignes : montrer timegen en détail, citer les autres.");
  const col = (x, w, t, rows, c) => {
    s.addShape(S.RECTANGLE, { x, y: 1.5, w, h: 0.48, fill: { color: c }, line: { color: c }, objectName: t });
    text(s, t, { x, y: 1.5, w, h: 0.48, fontSize: 18, bold: true, color: C.background1, align: "center", valign: "middle" });
    s.addTable(rows.map(([a, b]) => [{ text: nb(a), options: { bold: true, fontFace: "Courier New", fontSize: 13 } }, { text: nb(b), options: { fontSize: 14 } }]),
      { x, y: 2.05, w, colW: [w * 0.46, w * 0.54], rowH: 0.52, valign: "middle", color: C.text1, margin: [0.03, 0.06, 0.03, 0.06], border: { type: "none" }, objectName: "Table " + t });
  };
  col(0.6, 3.75, "Entrées", [["CLOCK_50", "horloge, 50 MHz"], ["KEY[3:0]", "4 boutons"], ["SW[17]", "reset"], ["SW[16]", "mire de test"], ["SW[15]", "KEY ou manette"], ["GAMEPAD_DATA", "bits de la manette"]], C.text2);
  col(4.65, 4.15, "Process", [["reset_sync", "reset propre, 2 bascules"], ["timegen", "un top toutes les 10 ms"], ["pixel_clock", "validation à 25 MHz"], ["video_align", "aligne couleur et synchros"], ["video_out", "registres de sortie"], ["dac_sync_delay", "retard de 60 ns du DAC"]], C.accent3);
  col(9.1, 3.65, "Sorties", [["VGA_R/G/B", "3 × 10 bits"], ["VGA_HS/VS", "synchronisations"], ["VGA_CLK", "25 MHz pour le DAC"], ["BLANK/SYNC", "commandes du DAC"], ["GAMEPAD_CLK", "avance d’un bit"], ["GAMEPAD_LOAD_N", "copie les boutons"]], C.text2);
  s.addShape(S.ROUNDED_RECTANGLE, { x: 0.6, y: 5.4, w: 12.15, h: 1.35, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "Carte" });
  text(s, "if rising_edge(clock) then\n  if (pixel_tick = '1') then", { x: 0.85, y: 5.4, w: 4.2, h: 1.35, fontFace: "Courier New", fontSize: 16, bold: true, color: C.accent1, valign: "middle" });
  text(s, "Une seule horloge dans tout le circuit. Un rythme lent est une validation : elle vaut 1 pendant un cycle de 20 ns et le process la teste.", { x: 5.3, y: 5.4, w: 7.2, h: 1.35, fontSize: 18, valign: "middle" });
}
// ================================================================ manette
section("4. Manette et lecture");
{
  const s = slide("manette", "Huit boutons filtrés, lus par trois fils",
    "Intervenant : Kabirou (environ 1 min).\n\nUn contact mécanique rebondit pendant quelques millisecondes. À l'appui, le condensateur se vide vite par R2, en 0,12 ms. Au relâchement, il se recharge lentement par R1, en 9,3 ms : les rebonds n'ont pas le temps de repasser le seuil. Le 74HC14 transforme cette pente lente en un front net.\n\nLe 74HC165 copie ses huit entrées quand LOAD est à 0, puis les sort une par une à chaque front de CLK. Cinq fils en tout avec l'alimentation, prise sur le 3,3 V de la carte.\n\nPréciser que les durées du filtre sont calculées avec les seuils typiques du composant.\n\nMontrer la broche 15 (CE), qui doit être à la masse : elle revient dans deux diapositives.");
  image(s, "manette.png", "Schéma complet de la manette", 0.4, 1.35, 8.5, 5.4);
  card(s, 9.2, 1.45, 3.55, 1.6);
  stat(s, "0,12 ms", "à l’appui : réponse immédiate", 9.42, 1.4, 3.2, C.accent2);
  card(s, 9.2, 3.2, 3.55, 1.6);
  stat(s, "9,3 ms", "au relâchement : rebonds filtrés", 9.42, 3.15, 3.2);
  points(s, ["74HC14 : une pente lente devient un front net", "74HC165 : huit boutons, un seul fil DATA"], { x: 9.2, y: 5.05, w: 3.55, h: 1.7, fontSize: 17 });
}
{
  const s = slide("manette", "Une lecture dure 17 µs et se répète chaque milliseconde",
    "Intervenant : Kabirou (environ 1 min).\n\nExemple du chronogramme : Drop est appuyé, donc DATA vaut 1 entre 6 et 8 microsecondes.\n\nLe lecteur est Shift_Reader, une machine à quatre états dans Input_Unit. Les huit boutons sont mis à jour ensemble à la fin de la lecture. CLK n'est qu'une sortie : rien dans le FPGA n'est cadencé par elle.\n\nPour gauche et droite, un autre bloc, Auto_Repeat, répète le mouvement : tout de suite, après 200 ms, puis toutes les 50 ms.\n\nPire cas entre l'appui et l'image : 0,12 + 1 + 10 + 16,8, soit environ 28 ms.");
  image(s, "chrono_165.png", "Chronogramme de lecture des huit boutons, avec Drop appuyé", 0.4, 1.35, 8.7, 3.95);
  stat(s, "500 kHz", "fréquence de CLK pendant la lecture", 9.4, 1.45, 3.35);
  stat(s, "28 ms", "au pire entre l’appui et l’image, contre 116 ms avec les boutons KEY", 9.4, 3.2, 3.35, C.accent2);
  text(s, "Auto_Repeat : gauche ou droite maintenu", { x: 0.6, y: 5.65, w: 2.6, h: 0.95, fontSize: 18, bold: true, valign: "middle" });
  [["dès l’appui", "une colonne"], ["après 200 ms", "une deuxième"], ["puis toutes les 50 ms", "la pièce glisse"]].forEach(([a, b], i) => {
    const x = 3.4 + i * 3.12;
    s.addShape(i < 2 ? S.PENTAGON : S.RECTANGLE, { x, y: 5.65, w: 3.05, h: 0.95, fill: { color: C.text2 }, line: { color: C.background1 }, objectName: "Répétition " + (i + 1) });
    text(s, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: {} }], { x: x + 0.15, y: 5.65, w: 2.5, h: 0.95, fontSize: 16, color: C.background1, valign: "middle", align: "center" });
  });
}
{
  const s = slide("manette", "La panne : une seule broche non reliée",
    "Intervenant : Kabirou (environ 1 min).\n\nRaconter la démarche. Au premier essai, la manette ne répondait pas.\n\n(a) et (b) : CLK et LOAD sont conformes au calcul, donc le FPGA et le brochage sont bons.\n(c) : DATA reste à 1 pendant tout l'appui. Le registre charge mais ne décale pas.\nLa broche 15, CE, n'était pas à la masse : le circuit ignorait l'horloge.\n(d) : après correction, seul le quatrième bit vaut 1 quand on appuie sur Drop, comme prévu par le chronogramme.\n\nLeçon : le VHDL était correct depuis le début.");
  image(s, "oscillo.png", "Quatre captures d'oscilloscope de la manette", 0.5, 1.4, 8.4, 5.4);
  const D = [["(a) (b)", "CLK et LOAD conformes : le FPGA est hors de cause"], ["(c)", "DATA recopie un bouton : le registre ne décale pas"], ["Cause", "broche 15 (CE) non reliée à la masse"], ["(d)", "Réparé : Drop est lu à sa place, entre 6 et 8 µs"]];
  D.forEach(([k, t], i) => {
    const y = 1.6 + i * 1.28;
    card(s, 9.2, y, 3.55, 1.12);
    text(s, k, { x: 9.38, y, w: 0.85, h: 1.12, fontSize: 16, bold: true, color: i === 2 ? C.accent2 : C.accent1, valign: "middle" });
    text(s, t, { x: 10.25, y, w: 2.4, h: 1.12, fontSize: 15, valign: "middle" });
  });
}
// ================================================================ contrôleur et LFSR
section("5. Contrôleur et LFSR");
{
  const s = slide("ctrl", "Le contrôleur : une machine à états dirige la partie",
    "Intervenant : Sarah (environ 1 min 45).\n\nPartir de « Partie en cours ». La pièce descend toutes les 500 ms. Quand elle ne peut plus, elle est posée, la suivante apparaît et passe par le test d'apparition.\n\nSi la pièce neuve est bloquée ou apparaît sur la pile, c'est la fin de partie. Un nouvel appui vide le terrain et relance.\n\nLa chute directe descend d'une ligne tous les deux cycles : au plus 0,8 microseconde pour tout le terrain.\n\nUne deuxième machine, non montrée ici, parcourt les lignes et compte les points.");
  image(s, "r_fsm_jeu.png", "Machine à états du jeu", 0.4, 1.4, 9.2, 5.4);
  points(s, ["Chute : une ligne toutes les 500 ms, ou 100 ms avec « bas »", "Un seul ordre à la fois, avec une priorité fixe", "Un appui donne une seule rotation", "Une pièce neuve reste immobile jusqu’à son test", "100, 300, 500 ou 800 points pour 1 à 4 lignes"], { x: 9.85, y: 1.9, w: 2.9, h: 4.6, fontSize: 17 });
}
{
  const s = slide("ctrl", "LFSR : une pièce au hasard avec 16 bascules",
    "Intervenant : Sarah (environ 1 min 15).\n\nUn LFSR est un registre à décalage dont l'entrée est un OU exclusif de quelques bits. Avec les bons bits, ici 15, 13, 12 et 10 (les termes 16, 14, 13 et 11 du polynôme), il passe par 65 535 états avant de se répéter. L'état tout à zéro est interdit, car il ne changerait plus : le registre démarre donc à la valeur ACE1.\n\nTrois bits espacés donnent un nombre de 0 à 7. Il n'y a que sept pièces : la valeur 7 est refusée et on reprend au cycle suivant, 20 ns plus tard. Les sept formes ont donc la même chance.\n\nLe registre tourne sans arrêt à 50 MHz et n'est lu qu'au moment où une pièce apparaît. Comme ce moment dépend du joueur, la suite est imprévisible.\n\nDans le projet d'origine, un simple compteur allait de 0 à 5 : une pièce n'apparaissait jamais.");
  image(s, "lfsr.png", "Registre à décalage à rétroaction de 16 bits", 0.5, 1.45, 12.2, 3.2);
  stat(s, "65 535", "états avant de se répéter", 0.6, 4.75, 3.6, C.accent5);
  stat(s, "1 / 7", "pour chaque forme, mesuré en simulation", 4.6, 4.75, 3.7, C.accent5);
  points(s, ["Tourne à 50 MHz, lu seulement quand une pièce apparaît", "La pièce suivante est tirée à l’avance, pour l’afficher", "Origine : un compteur, et 6 formes sur 7"], { x: 8.6, y: 4.95, w: 4.15, h: 1.85, fontSize: 17 });
}
// ================================================================ datapath et tetris_package
section("6. Datapath et tetris_package");
{
  const s = slide("data", "tetris_package : sept pièces, sept constantes",
    "Intervenant : Anir (environ 1 min 15).\n\nLe paquetage tetris_package contient les types et les constantes partagés par tous les blocs : la taille du terrain, les formes, les sept pièces, le score et la police de caractères.\n\nUne pièce est un enregistrement : une forme et quatre positions. Le bloc 0 est toujours le pivot, marqué par un cercle.\n\nGrâce à cette convention, la rotation ne demande que des additions et des soustractions. Les quatre blocs tournés sont calculés en permanence, et la rotation est refusée si l'un d'eux sort du terrain ou touche un bloc. Dans le projet d'origine, ce contrôle n'existait pas.\n\nLe carré ne tourne pas : son pivot est un coin, tourner le décalerait.");
  image(s, "pieces.png", "Les sept pièces et leur pivot", 0.6, 1.35, 12.1, 2.25);
  card(s, 0.6, 3.85, 5.3, 2.9);
  text(s, "constant PIECE_T : piece_type := (\n  shape  => SHAPE_T,\n  blocks => (\n    (col => 1, row => 0),  -- pivot\n    (col => 0, row => 0),\n    (col => 2, row => 0),\n    (col => 1, row => 1)));", { x: 0.82, y: 3.85, w: 5.0, h: 2.9, fontFace: "Courier New", fontSize: 14, bold: true, color: C.accent1, valign: "middle" });
  image(s, "rotation.png", "Rotation d'une pièce autour du pivot", 6.2, 3.85, 6.55, 2.2);
  text(s, "Rotation : des additions seulement, et un contrôle des 4 blocs", { x: 6.2, y: 6.2, w: 6.55, h: 0.5, fontSize: 18, bold: true, valign: "middle" });
}
{
  const s = slide("data", "Datapath : la pièce reste hors du terrain jusqu’à la pose",
    "Intervenant : Anir (environ 1 min 45).\n\nLe chemin de données ne décide de rien. Il garde deux registres : la pièce qui tombe et le terrain de 200 cases.\n\nÀ gauche, les ordres du contrôleur, qui durent un seul cycle. À droite, les réponses, calculées en permanence : le contrôleur sait à tout instant quels mouvements sont possibles.\n\nIdée principale : la pièce n'est pas écrite dans le terrain tant qu'elle bouge. Il n'y a donc rien à effacer à chaque mouvement. Elle est copiée une seule fois, par MERGE.\n\nComme les 200 cases sont des registres, elles sont lues toutes à la fois : une collision ou la suppression d'une ligne prend un seul cycle. Le prix est la logique : 86 % du circuit.\n\nSi une pièce neuve apparaît sur la pile, PIECE_OVERLAPS termine la partie, et la pièce n'est pas dessinée.");
  const boite = (x, y, w, h, t, l, c, tc) => {
    s.addShape(S.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: c }, line: { color: c }, objectName: t });
    text(s, [{ text: t, options: { bold: true, fontSize: 18, breakLine: true } }, ...l.map((v, i) => ({ text: v, options: { fontSize: 15, breakLine: i < l.length - 1 } }))], { x: x + 0.12, y, w: w - 0.24, h, color: tc, align: "center", valign: "middle" });
  };
  const fl = (x1, y1, x2, y2, t, tx, ty) => {
    s.addShape(S.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), line: { color: C.text1, width: 2, endArrowType: "triangle" }, objectName: "Flèche " + t });
    text(s, t, { x: tx, y: ty, w: 1.45, h: 0.3, fontSize: 14, bold: true, align: "center", valign: "middle" });
  };
  boite(0.6, 1.75, 3.1, 3.0, "Ordres", ["MOVE_LEFT, RIGHT, DOWN", "ROTATE", "NEW_PIECE, MERGE", "REMOVE_ROW, CLEAR"], C.accent5, C.background1);
  boite(5.05, 1.55, 3.2, 1.25, "falling_piece", ["1 forme, 4 positions"], C.accent1, C.background1);
  boite(5.05, 3.7, 3.2, 1.25, "board", ["10 × 20 cases en registres"], C.accent1, C.background1);
  boite(9.6, 1.75, 3.15, 3.0, "Réponses", ["CAN_MOVE_*, CAN_ROTATE", "PIECE_OVERLAPS", "ROW_IS_COMPLETE", "CELL_CONTENT (vers la vue)"], C.background2, C.text1);
  fl(3.7, 2.18, 5.05, 2.18, "1 cycle", 3.65, 1.83); fl(3.7, 4.33, 5.05, 4.33, "1 cycle", 3.65, 3.98);
  fl(8.25, 2.18, 9.6, 2.18, "toujours", 8.2, 1.83); fl(8.25, 4.33, 9.6, 4.33, "toujours", 8.2, 3.98);
  fl(6.65, 2.8, 6.65, 3.7, "MERGE", 6.75, 3.1);
  points(s, ["La pièce est copiée dans le terrain une seule fois, quand elle se pose", "Collision contrôlée et ligne supprimée en un seul cycle", "Une pièce neuve sur la pile termine la partie et n’est pas dessinée"], { x: 0.6, y: 5.3, w: 12.1, h: 1.5 });
}
// ================================================================ vue, VGA et vga_package
section("7. Vue, VGA et vga_package");
{
  const s = slide("vue", "VGA_Timing : un pixel toutes les 40 ns, sans mémoire",
    "Intervenant : Anir (environ 1 min 30).\n\nVGA_Timing contient deux compteurs : 800 pixels par ligne et 525 lignes par image. Seuls 640 × 480 sont visibles ; le reste sert au retour du balayage et aux synchronisations.\n\nUne image de 640 par 480 en 12 bits demande 3,7 Mbit. Le FPGA n'en contient que 1,15. Le projet d'origine dessinait dans une mémoire externe. Nous calculons la couleur au moment où l'écran demande le pixel : aucune mémoire n'est nécessaire.\n\nLe paquetage vga_package définit le type couleur, 12 bits, et neuf constantes. Le top-level étend chaque canal de 4 à 10 bits pour le convertisseur ADV7123.\n\nLa fonction qui associe une couleur à chaque forme, Lookup_color, est dans tetris_package.");
  image(s, "vga.png", "Découpage d'une ligne et d'une image VGA", 0.5, 1.4, 8.4, 3.5);
  stat(s, "3,7 Mbit", "pour stocker une image", 9.3, 1.35, 3.45, C.accent2);
  stat(s, "1,15 Mbit", "disponibles dans le FPGA", 9.3, 3.05, 3.45, C.accent4);
  text(s, "vga_package : une couleur = 12 bits, étendus à 30 pour le convertisseur", { x: 0.6, y: 5.1, w: 12, h: 0.4, fontSize: 18, bold: true, valign: "middle" });
  [["BLACK", "000", 0], ["WHITE", "FFF", 1], ["RED", "F00", 0], ["ORANGE", "F80", 1], ["GREEN", "0F0", 1], ["BLUE", "00F", 0], ["YELLOW", "FF0", 1], ["CYAN", "0FF", 1], ["MAGENTA", "F0F", 1]].forEach(([n, h, sombre], i) => {
    const x = 0.6 + i * 1.355;
    s.addShape(S.RECTANGLE, { x, y: 5.65, w: 1.27, h: 1.05, fill: { color: h.split("").map((v) => v + v).join("") }, line: { color: "C9CCD6", width: 0.75 }, objectName: "Couleur " + n });
    text(s, [{ text: n, options: { fontSize: 13, bold: true, breakLine: true } }, { text: 'X"' + h + '"', options: { fontSize: 13, fontFace: "Courier New", bold: true } }], { x, y: 5.65, w: 1.27, h: 1.05, align: "center", valign: "middle", color: sombre ? "000000" : "FFFFFF" });
  });
}
{
  const s = slide("vue", "La vue trouve la case sous un pixel, sans division",
    "Intervenant : Anir (environ 1 min 30).\n\nPour connaître la case d'un pixel il faudrait diviser par 20, ce qui coûte cher en logique. Mais le faisceau avance toujours d'un pixel : deux petits compteurs suffisent, un pour la position dans la case, un pour le numéro de case.\n\nLa vue demande le contenu de la case, puis choisit la couleur. Le panneau de droite fonctionne de la même façon.\n\nDétail important : le convertisseur vidéo retarde la couleur de 60 ns. Nous retardons les synchronisations d'autant, sinon l'image serait décalée.");
  image(s, "ecran.png", "Organisation de l'écran du jeu", 0.5, 1.4, 8.8, 5.4);
  points(s, ["Deux compteurs par axe suivent le faisceau : 0 à 19 dans la case, puis le numéro de case", "Le terrain répond pendant le même pixel, en moins de 40 ns",
    "Synchronisations retardées de 60 ns, comme la couleur dans le convertisseur"], { x: 9.6, y: 1.8, w: 3.15, h: 4.8, fontSize: 17 });
}
// ================================================================ vérification et validation
section("8. Vérification et validation");
{
  const s = slide("verif", "200 parties jouées contre un modèle de référence",
    "Intervenant : Sarah (environ 1 min).\n\nQuatorze bancs de test auto-vérifiants : chacun calcule le résultat attendu et rend un verdict. Un script les lance tous en une minute environ.\n\nLe plus exigeant joue des parties entières. Un joueur simulé appuie sur les boutons, et un vérificateur rejoue chaque ordre sur un modèle écrit indépendamment.\n\n100 parties avec les boutons de la carte, 100 avec la manette. Aucun écart.\n\nNous avons aussi introduit des erreurs volontaires pour vérifier que les tests les détectent.");
  image(s, "r_parties.png", "Principe du test par parties aléatoires", 0.5, 1.35, 8.1, 3.85);
  stat(s, "14", "bancs de test, tous réussis", 8.8, 1.4, 3.9);
  stat(s, "9,3 millions", "de cycles comparés un par un au modèle", 8.8, 3.05, 3.9, C.accent1);
  stat(s, "0", "écart constaté", 8.8, 4.7, 3.9, C.accent4);
  points(s, ["Drapeaux comparés à chaque cycle, 200 cases à chaque changement", "Des erreurs volontaires vérifient que les tests savent échouer"], { x: 0.6, y: 5.4, w: 7.6, h: 1.3 });
}
{
  const s = slide("verif", "Le circuit occupe 9 % du FPGA et tient 68 MHz",
    "Intervenant : Sarah (environ 45 s).\n\n6 282 éléments logiques sur 68 416. Aucune mémoire, aucune PLL.\n\nLe chemin de données représente 86 % de la logique : c'est le prix d'un terrain dans des registres, où les 200 cases sont accessibles en même temps.\n\nLa fréquence maximale est de 68,2 MHz pour 50 demandés. Le chemin le plus long est le contrôle des collisions : partir de la position de la pièce, lire les cases sous ses quatre blocs et, si elle est bloquée, préparer la pièce suivante, le tout en un cycle.");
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
    "Intervenant : Sarah (environ 45 s).\n\nLa simulation a trouvé des erreurs de quelques cycles, invisibles à l'œil. Exemple : avec « bas » maintenu, les mouvements ne marchaient plus, car les deux minuteries tombaient sur le même cycle.\n\nLa carte a révélé des défauts d'usage. Exemple : la pièce tournait plusieurs fois par appui.\n\nChaque défaut trouvé sur la carte a ensuite reçu son test, pour ne plus revenir.");
  table(s, ["Trouvé par", "Défaut", "Correction"], [
    ["Simulation", "mouvements bloqués avec « bas » maintenu", "échéances décalées de deux cycles"],
    ["Simulation", "couleur en retard de 60 ns sur la synchro", "synchro retardée d’autant"],
    ["Parties aléatoires", "fausses fins de partie", "pièce neuve immobile jusqu’à son test"],
    ["Carte", "plusieurs rotations par appui", "détection du front du bouton"],
    ["Carte", "une pièce neuve écrasait ou cachait la pile", "fin de partie, pièce bloquée non dessinée"],
    ["Oscilloscope", "un seul bouton transmis", "broche CE mise à la masse"]], [2.5, 5.0, 4.6], { y: 1.6, rowH: 0.68, fontSize: 17 });
}
// ================================================================ démonstration
section("9. Démonstration");
{
  const s = slide("intro", "Démonstration",
    "Intervenant : toute l'équipe (environ 3 min). Une personne joue, une autre commente.\n\nAvant de commencer : SW17 et SW16 en bas. SW15 en haut pour la manette, en bas pour les boutons KEY. Ne pas laisser SW15 en haut sans manette branchée.\n\nDéroulé proposé :\n1. SW16 en haut : mire de test, puis en bas : le jeu.\n2. Déplacer et tourner une pièce : un appui, une rotation.\n3. Garder une pièce, puis chute directe.\n4. Pause et reprise.\n5. Fin de partie, bordure blanche, relance.\n\nPlan de secours si la manette ne répond pas : SW15 en bas et boutons KEY. Si l'écran ne marche pas : images de simulation du dossier docs/img/screens. Une vidéo filmée la veille est la meilleure sécurité.");
  const E = [["1", "Mire de test", "SW16 en haut, puis en bas"], ["2", "Jouer", "gauche, droite, rotation, bas"], ["3", "Garder et lâcher", "Hold, puis Drop"], ["4", "Pause", "Start, puis Start"], ["5", "Fin de partie", "bordure blanche, relance"]];
  E.forEach(([n, a, b], i) => {
    const y = 1.55 + i * 1.05;
    s.addShape(S.RECTANGLE, { x: 0.6, y: y + 0.08, w: 0.66, h: 0.66, fill: { color: [C.accent6, C.accent3, C.accent5, C.accent2, C.accent4][i] }, line: { color: C.background1 }, objectName: "Bloc " + n });
    text(s, n, { x: 0.6, y: y + 0.08, w: 0.66, h: 0.66, fontSize: 22, bold: true, color: C.text2, align: "center", valign: "middle" });
    text(s, [{ text: a, options: { bold: true, fontSize: 20, breakLine: true } }, { text: b, options: { fontSize: 16 } }], { x: 1.5, y, w: 4.2, h: 0.82, valign: "middle" });
  });
  image(s, "6_pause_c.png", "Jeu en pause avec une pièce gardée", 7.2, 1.55, 5.0, 5.2);
}
// ================================================================ conclusion
section("10. Conclusion");
{
  const s = pres.addSlide({ masterName: "Sombre", sectionTitle: part });
  s.addText("Un jeu complet, vérifié et jouable sur la carte", { placeholder: "title" });
  points(s, ["Une image calculée au passage du pixel, sans aucune mémoire", "Une seule horloge et des rôles séparés, donc un circuit facile à tester", "Une manette conçue et mise au point par l’équipe"],
    { x: 0.8, y: 2.6, w: 6.6, h: 2.2, fontSize: 20, color: C.background1 });
  text(s, "Limites et suite", { x: 0.8, y: 5.05, w: 6, h: 0.4, fontSize: 20, bold: true, color: C.accent2 });
  text(s, "Niveaux de vitesse, rotation inverse sur le huitième bouton, son, ombre de la pièce, mode deux joueurs", { x: 0.8, y: 5.5, w: 6.6, h: 0.9, fontSize: 18, color: C.background1 });
  text(s, "Merci. Vos questions ?", { x: 0.8, y: 6.6, w: 6, h: 0.45, fontSize: 22, bold: true, color: C.background1 });
  const G = [[C.accent3, [[0, 0], [0, 1], [0, 2], [1, 2]], 8.6, 1.0], [C.accent6, [[0, 0], [1, 0], [2, 0], [1, 1]], 10.4, 2.0], [C.accent2, [[0, 0], [1, 0], [2, 0], [3, 0]], 8.6, 6.0], [C.accent5, [[0, 0], [1, 0], [0, 1], [1, 1]], 11.0, 5.4], [C.accent4, [[0, 0], [1, 0], [1, 1], [2, 1]], 8.6, 4.8]];
  G.forEach(([c, cells, x, y], g) => cells.forEach(([a, b], i) => s.addShape(S.RECTANGLE, { x: x + a * 0.6, y: y + b * 0.6, w: 0.56, h: 0.56, fill: { color: c }, line: { color: c }, objectName: `Pièce ${g + 1}.${i + 1}` })));
  s.addNotes("Intervenant : Anir (environ 1 min).\n\nRésumer les trois choix, puis les limites sans attendre qu'on les demande : pas de niveaux de vitesse, plafond du score non testé, durées du filtre calculées et non mesurées.\n\nQuestions probables :\n- Pourquoi pas un processeur ? Le but était de concevoir la logique elle-même.\n- Pourquoi le chemin de données est-il si gros ? 200 cases en registres, toutes lisibles à la fois.\n- Qu'avez-vous repris du projet d'origine ? La structure, les pièces et une partie de la logique du jeu, sous licence GPL.\n- Que se passe-t-il sans manette ? SW15 en bas, le jeu utilise les boutons KEY.");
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
