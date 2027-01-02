// Présentation PowerPoint du projet Tetris sur FPGA.
// Usage: node presentation.js <sortie.pptx> <dossier_figures>     (module npm : pptxgenjs)
// Les noms sont dans EQUIPE et ENCADRANT ci-dessous.
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const JSZip = require("jszip");

const [OUT, FIG] = process.argv.slice(2);
const EQUIPE = "Anir Bouzit   ·   Sarah Bandar Ali   ·   Mamadou Kabirou Dicko";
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
  manette: [C.accent2, [[0, 0], [1, 0], [2, 0], [3, 0]]], ctrl: [C.accent5, [[0, 0], [1, 0], [0, 1], [1, 1]]],
  data: [C.accent1, [[0, 0], [1, 0], [2, 0], [1, 1]]], vue: [C.accent4, [[1, 0], [2, 0], [0, 1], [1, 1]]],
  verif: [C.accent6, [[0, 0], [1, 0], [1, 1], [2, 1]]], annexe: [C.text2, [[0, 0], [1, 0], [2, 0], [0, 1]]],
};
const blocks = (color, cells, x, y, s) =>
  cells.map(([c, r]) => ({ rect: { x: x + c * s, y: y + r * s, w: s * 0.92, h: s * 0.92, fill: { color } } }));

const titleOpts = { name: "title", type: "title", x: 0.6, y: 0.4, w: 10.9, h: 0.85, fontSize: 32, bold: true, color: C.text2, align: "left", valign: "middle", margin: 0 };
for (const [k, [color, cells]] of Object.entries(PIECE)) {
  const cols = Math.max(...cells.map((c) => c[0])) + 1;
  pres.defineSlideMaster({
    title: "Contenu " + k, background: { color: C.background1 },
    objects: [...blocks(color, cells, 12.73 - cols * 0.24, 0.55, 0.24), { placeholder: { options: titleOpts, text: "Titre" } },
      { text: { text: k === "annexe" ? "Annexe" : "Tetris sur FPGA  ·  ENSA Oujda, GE2", options: { x: 0.6, y: 7.0, w: 4.5, h: 0.3, fontSize: 11, color: C.text1, margin: 0 } } }],
    slideNumber: { x: 12.13, y: 7.0, w: 0.6, h: 0.3, fontSize: 11, color: C.text1, align: "right" },
  });
}
pres.defineSlideMaster({
  title: "Sombre", background: { color: C.text2 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.8, y: 0.7, w: 7.0, h: 2.6, fontSize: 40, bold: true, color: C.background1, align: "left", valign: "top", margin: 0 }, text: "Titre" } }],
});

pres.defineSlideMaster({
  title: "Scénarios", background: { color: C.text2 },
  objects: [{ placeholder: { options: { name: "title", type: "title", x: 0.8, y: 0.7, w: 11.7, h: 1.0, fontSize: 40, bold: true, color: C.background1, align: "left", valign: "middle", margin: 0 }, text: "Titre" } }],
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
// Bande au bas des diapositives : « Pourquoi ? » dans la partie 1, « Quand ? » dans la partie 2.
// Couleurs communes des signaux : magenta = ordre, indigo = réponse, vert = image, cyan = rythme, orange = boutons.
function bande(s, label, phrase) {
  const c = label === "Quand ?" ? C.accent2 : C.accent1;
  s.addShape(S.RECTANGLE, { x: 4.1, y: 6.91, w: 1.4, h: 0.42, fill: { color: c }, line: { color: c }, objectName: label });
  text(s, label, { x: 4.1, y: 6.91, w: 1.4, h: 0.42, fontSize: 15, bold: true, color: label === "Quand ?" ? C.text2 : C.background1, align: "center", valign: "middle" });
  text(s, phrase, { x: 5.65, y: 6.91, w: 6.45, h: 0.42, fontSize: 15, bold: true, valign: "middle" });
}
function code(s, t, x, y, w, h, fontSize = 15) {
  card(s, x, y, w, h);
  text(s, t, { x: x + 0.2, y, w: w - 0.3, h, fontFace: "Courier New", fontSize, bold: true, color: C.accent1, valign: "middle" });
}
function fleche(s, x1, y1, x2, y2, color, nom, o = {}) {
  s.addShape(S.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), flipH: x2 < x1, flipV: y2 < y1,
    line: { color, width: 2.25, endArrowType: o.nu ? "none" : "triangle" }, objectName: "Flèche " + nom });
}

// ================================================================ Partie 1 : quoi et pourquoi
section("Partie 1 : quoi et pourquoi");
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
  s.addNotes("Intervenant : Anir (environ 30 s).\n\nDurée totale visée : environ 24 minutes, plus 3 minutes de démonstration et les questions.\n\nPrésenter l'équipe et le module, puis annoncer les deux parties. La première explique ce que nous avons construit, et pourquoi : le jeu, le projet de départ, puis chaque bloc. La seconde montre comment ces blocs travaillent ensemble, et quand : quatre scénarios de jeu, vus de l'intérieur avec un banc de test, puis rejoués sur la carte.\n\nL'image à droite sort du circuit lui-même, en simulation.");
}
{
  const s = slide("intro", "Que doit faire le circuit ? Appliquer six règles",
    "Intervenant : Anir (environ 1 min).\n\nPartir du jeu, que tout le monde connaît, et non de l'électronique. Chaque règle du jeu devient un travail pour le circuit, et chaque travail a un bloc.\n\nInsister : il n'y a ni processeur ni programme. Rien n'est exécuté ligne par ligne. Tous les blocs existent en même temps dans le FPGA et travaillent en parallèle.\n\nCette première partie présente les blocs un par un. À chaque fois : ce que c'est, et pourquoi nous l'avons fait ainsi.");
  image(s, "2_playing_c.png", "Partie en cours, image de simulation", 0.5, 1.5, 3.7, 5.0);
  table(s, ["Règle du jeu", "Travail du circuit", "Bloc"], [
    ["Les pièces tombent seules", "compter le temps", "Contrôleur"],
    ["Le joueur les déplace", "lire des boutons", "Manette"],
    ["Rien ne se traverse", "comparer la pièce au terrain", "Datapath"],
    ["Une ligne pleine disparaît", "tester 10 cases, décaler", "Contrôleur, Datapath"],
    ["La pièce suivante surprend", "tirer un nombre au hasard", "LFSR"],
    ["Tout se voit", "dessiner 60 images par seconde", "Vue et VGA"]], [2.95, 3.15, 2.18], { x: 4.45, y: 1.6, rowH: 0.62, fontSize: 16 });
  text(s, "Aucun programme : tous les blocs travaillent en même temps.", { x: 4.45, y: 6.15, w: 8.3, h: 0.45, fontSize: 18, bold: true, color: C.accent1, valign: "middle" });
  bande(s, "Pourquoi ?", "Sans processeur, chaque règle devient un circuit que l’on conçoit soi-même");
}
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
  bande(s, "Pourquoi ?", "Une autre carte, une vidéo trop lourde et des défauts de jeu à corriger");
}
{
  const s = slide("archi", "L’architecture : quatre blocs, un rôle chacun",
    "Intervenant : Sarah (environ 1 min).\n\nLire le schéma de gauche à droite. La manette lit, le contrôleur décide, le datapath mémorise, la vue dessine.\n\nLes couleurs restent les mêmes dans tout l'exposé. Magenta : un ordre. Indigo : une réponse. Vert : l'image. Cyan : le rythme.\n\nPoint important : entre le contrôleur et le datapath, il y a toujours deux sens. Le contrôleur donne des ordres, le datapath dit ce qui est possible. Entre la vue et le datapath aussi : la vue pose une question, le datapath répond.\n\nLes outils : le code est en VHDL-93, compilé par Quartus II 13.0 SP1, la dernière version qui accepte le Cyclone II, et simulé avec GHDL. Une branche Git par étape.\n\nNe pas détailler chaque signal : ils reviennent tous dans les scénarios de la seconde partie.");
  const X = [0.6, 3.28, 5.96, 8.64, 11.33], W = 1.4, Y = 2.6, H = 1.3;
  [["Manette", "lit", "Kabirou", C.accent2, C.text2], ["Contrôleur", "décide", "Sarah", C.accent5, C.background1], ["Datapath", "mémorise", "Anir", C.accent1, C.background1],
   ["Vue", "dessine", "Anir", C.accent4, C.background1], ["Écran", "affiche", "VGA", C.text2, C.background1]].forEach(([n, r, p, c, tc], i) => {
    s.addShape(S.ROUNDED_RECTANGLE, { x: X[i], y: Y, w: W, h: H, rectRadius: 0.08, fill: { color: c }, line: { color: c }, objectName: n });
    text(s, [{ text: n, options: { bold: true, fontSize: 18, breakLine: true } }, { text: r, options: { fontSize: 16, breakLine: true } }, { text: p, options: { fontSize: 13 } }], { x: X[i], y: Y, w: W, h: H, color: tc, align: "center", valign: "middle" });
  });
  const lab = (t, i, y, c) => text(s, t, { x: X[i] + W, y, w: X[i + 1] - X[i] - W, h: 0.5, fontSize: 13, bold: true, color: c, align: "center", valign: "middle" });
  const g = (i) => [X[i] + W + 0.05, X[i + 1] - 0.05];
  fleche(s, g(0)[0], 3.25, g(0)[1], 3.25, C.accent2, "boutons"); lab("BUTTON_*\nREPEAT_*", 0, 2.7, C.text1);
  fleche(s, g(1)[0], 3.0, g(1)[1], 3.0, C.accent5, "ordres"); lab("MOVE_*\nMERGE…", 1, 2.45, C.accent5);
  fleche(s, g(1)[1], 3.5, g(1)[0], 3.5, C.accent1, "réponses"); lab("CAN_*", 1, 3.5, C.accent1);
  fleche(s, g(2)[1], 3.0, g(2)[0], 3.0, C.accent4, "question"); lab("QUERY_CELL", 2, 2.5, C.accent4);
  fleche(s, g(2)[0], 3.5, g(2)[1], 3.5, C.accent4, "contenu"); lab("CELL_CONTENT", 2, 3.5, C.accent4);
  fleche(s, g(3)[0], 3.25, g(3)[1], 3.25, C.accent4, "couleur"); lab("COLOR", 3, 2.75, C.accent4);
  // contrôleur -> vue, par-dessus
  fleche(s, X[1] + 0.7, Y, X[1] + 0.7, 1.95, C.accent5, "panneau 1", { nu: true }); fleche(s, X[1] + 0.7, 1.95, X[3] + 0.7, 1.95, C.accent5, "panneau 2", { nu: true }); fleche(s, X[3] + 0.7, 1.95, X[3] + 0.7, Y - 0.03, C.accent5, "panneau 3");
  text(s, "NEXT_PIECE, SCORE, GAME_OVER, PAUSED", { x: X[1] + 0.75, y: 1.52, w: X[3] - X[1] - 0.1, h: 0.38, fontSize: 13, bold: true, color: C.accent5, align: "center", valign: "middle" });
  // blocs de service
  const petit = (t, u, x, w) => { card(s, x, 4.75, w, 0.85); text(s, [{ text: t, options: { bold: true, fontSize: 15, breakLine: true } }, { text: u, options: { fontSize: 13 } }], { x, y: 4.75, w, h: 0.85, align: "center", valign: "middle" }); };
  petit("LFSR", "tire les pièces", 0.95, 1.65); fleche(s, 2.6, 5.17, 3.55, 5.17, C.text1, "tirage 1", { nu: true }); fleche(s, 3.55, 5.17, 3.55, Y + H + 0.04, C.text1, "tirage 2");
  petit("timegen", "un pouls toutes les 10 ms", 3.85, 2.45); fleche(s, 4.3, 4.75, 4.3, Y + H + 0.04, C.accent3, "rythme");
  text(s, "TIME_10MS", { x: 4.4, y: 4.15, w: 1.4, h: 0.35, fontSize: 13, bold: true, color: C.text1, valign: "middle" });
  petit("VGA_Timing", "suit le balayage", 8.45, 1.85); fleche(s, 9.34, 4.75, 9.34, Y + H + 0.04, C.accent3, "position");
  text(s, "x, y", { x: 9.45, y: 4.15, w: 0.8, h: 0.35, fontSize: 13, bold: true, valign: "middle" });
  fleche(s, 10.3, 5.17, 12.03, 5.17, C.accent3, "synchro 1", { nu: true }); fleche(s, 12.03, 5.17, 12.03, Y + H + 0.04, C.accent3, "synchro 2");
  text(s, "HSYNC, VSYNC", { x: 10.4, y: 5.22, w: 1.7, h: 0.35, fontSize: 13, bold: true, valign: "middle" });
  [["ordre", C.accent5], ["réponse", C.accent1], ["image", C.accent4], ["rythme", C.accent3], ["boutons", C.accent2]].forEach(([t, c], i) => {
    s.addShape(S.RECTANGLE, { x: 0.6 + i * 1.5, y: 6.08, w: 0.26, h: 0.26, fill: { color: c }, line: { color: c }, objectName: "Légende " + t });
    text(s, t, { x: 0.95 + i * 1.5, y: 6.02, w: 1.1, h: 0.38, fontSize: 15, valign: "middle" });
  });
  text(s, [{ text: "Outils : ", options: { bold: true } }, { text: "VHDL-93, Quartus II 13.0 SP1 (synthèse), GHDL 6.0 (simulation), Git (une branche par étape)" }], { x: 0.6, y: 6.47, w: 12, h: 0.35, fontSize: 16, valign: "middle" });
  bande(s, "Pourquoi ?", "Un seul rôle par bloc : chacun s’écrit et se teste séparément");
}
{
  const s = slide("archi", "Tetris_DE2_70 relie les blocs et donne le rythme",
    "Intervenant : Kabirou (environ 1 min).\n\nLe top-level ne contient aucune règle du jeu. Il relie les broches aux blocs et prépare trois choses : un reset propre, le top de 10 ms et la validation pixel de 25 MHz.\n\nPoint à retenir : une seule horloge de 50 MHz. Un signal lent n'est pas une horloge, c'est une validation qui vaut 1 pendant un seul cycle et qui est testée dans le process. Diviser l'horloge créerait un second domaine, avec des transferts délicats.\n\nÀ gauche les entrées, à droite les sorties : 61 broches en tout. Les synchronisations sont retardées de 60 ns, comme la couleur dans le convertisseur ADV7123.\n\nNe pas lire toutes les lignes : montrer timegen en détail, citer les autres.");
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
  bande(s, "Pourquoi ?", "Une seule horloge : aucun passage risqué entre deux rythmes");
}
{
  const s = slide("manette", "La manette : huit boutons filtrés, lus par trois fils",
    "Intervenant : Kabirou (environ 1 min).\n\nUn contact mécanique rebondit pendant quelques millisecondes. À l'appui, le condensateur se vide vite par R2, en 0,12 ms. Au relâchement, il se recharge lentement par R1, en 9,3 ms : les rebonds n'ont pas le temps de repasser le seuil. Le 74HC14 transforme cette pente lente en un front net.\n\nLe 74HC165 copie ses huit entrées quand LOAD est à 0, puis les sort une par une à chaque front de CLK. Cinq fils en tout avec l'alimentation, prise sur le 3,3 V de la carte.\n\nLes durées du filtre affichées ici sont calculées avec les seuils typiques du composant ; la mesure est en annexe : 9,8 ms de constante de temps, pour 10 calculés.\n\nChaque circuit intégré a son condensateur de 100 nF entre 3,3 V et la masse, pour absorber les appels de courant.\n\nMontrer la broche 15 (CE), qui doit être à la masse.");
  image(s, "manette.png", "Schéma complet de la manette", 0.4, 1.35, 8.5, 5.4);
  card(s, 9.2, 1.45, 3.55, 1.6);
  stat(s, "0,12 ms", "calculé à l’appui : réponse immédiate", 9.42, 1.4, 3.2, C.accent2);
  card(s, 9.2, 3.2, 3.55, 1.6);
  stat(s, "9,3 ms", "calculé au relâchement : rebonds filtrés", 9.42, 3.15, 3.2);
  points(s, ["74HC14 : une pente lente devient un front net", "74HC165 : huit boutons, un seul fil DATA"], { x: 9.2, y: 5.05, w: 3.55, h: 1.7, fontSize: 17 });
  bande(s, "Pourquoi ?", "Un contact rebondit : sans filtre, un appui compterait plusieurs fois");
}
{
  const s = slide("manette", "Input_Unit : huit boutons lus sur un seul fil",
    "Intervenant : Kabirou (environ 1 min).\n\nImage à donner : huit personnes en file passent une par une par la même porte.\n\nD'abord, un bouton mécanique rebondit : pendant quelques millisecondes, il s'ouvre et se ferme plusieurs fois. Le filtre RC et le 74HC14 en font un signal propre.\n\nEnsuite, le 74HC165. LOAD photographie les huit boutons d'un coup. À chaque front de CLK, le bouton suivant se présente sur DATA. Le FPGA lit donc huit bits à la suite.\n\nLe chronogramme est une vraie mesure, prise à l'analyseur logique sur notre manette. Seul Gauche est appuyé, il est le premier de la file, donc DATA vaut 1 au début, puis 0.\n\nQuestion possible : pourquoi DATA remonte-t-il à la fin ? Les huit boutons sont déjà lus. Le FPGA ne regarde plus cette partie.\n\nQuestion probable : pourquoi ne pas brancher huit fils ? C'est possible, mais trois signaux suffisent, quel que soit le nombre de boutons ajoutés.\n\nLe bloc Auto_Repeat envoie ensuite REPEAT_LEFT : tout de suite, après 200 ms, puis toutes les 50 ms si le bouton reste tenu.\n\nLa diapositive suivante montre la même mesure pour les huit boutons.");
  image(s, "chrono_gauche.png", "Signaux mesurés à l’analyseur logique, avec Gauche appuyé", 0.4, 1.4, 8.4, 3.5);
  text(s, "Mesuré sur notre manette, bouton Gauche appuyé", { x: 4.3, y: 4.95, w: 4.5, h: 0.3, fontSize: 14, align: "right", valign: "middle" });
  [["1. Nettoyer", "le filtre efface les rebonds du contact"], ["2. Photographier", "LOAD copie les huit boutons d’un coup"], ["3. Faire défiler", "chaque front de CLK présente le bouton suivant"]].forEach(([a, b], i) => {
    card(s, 9.1, 1.5 + i * 1.25, 3.65, 1.12);
    text(s, [{ text: a, options: { bold: true, fontSize: 18, color: C.text2, breakLine: true } }, { text: b, options: { fontSize: 15 } }], { x: 9.28, y: 1.5 + i * 1.25, w: 3.35, h: 1.12, valign: "middle" });
  });
  [["Bouton", "peut rebondir"], ["Filtre, 74HC14", "signal propre"], ["74HC165", "8 bits à la suite"], ["Shift_Reader", "les remet en ordre"], ["Auto_Repeat", "répète si on tient"]].forEach(([a, b], i) => {
    const x = 0.6 + i * 2.45, fpga = i > 2;
    s.addShape(i < 4 ? S.PENTAGON : S.RECTANGLE, { x, y: 5.6, w: i < 4 ? 2.4 : 2.33, h: 0.95, fill: { color: fpga ? C.accent2 : C.text2 }, line: { color: C.background1 }, objectName: "Chaîne " + (i + 1) });
    text(s, [{ text: a, options: { bold: true, fontSize: 16, breakLine: true } }, { text: b, options: { fontSize: 14 } }], { x: x + 0.1, y: 5.6, w: 1.95, h: 0.95, color: fpga ? C.text2 : C.background1, align: "center", valign: "middle" });
  });
  text(s, "sur la manette", { x: 0.6, y: 5.24, w: 3, h: 0.3, fontSize: 14, bold: true, valign: "middle" });
  text(s, "dans le FPGA", { x: 7.95, y: 5.24, w: 3, h: 0.3, fontSize: 14, bold: true, valign: "middle" });
  bande(s, "Pourquoi ?", "Trois signaux suffisent, au lieu d’un fil par bouton");
}
{
  const s = slide("manette", "La manette réelle : chaque bouton arrive à sa place",
    "Intervenant : Kabirou (environ 30 s).\n\nNous avons mesuré la liaison sur la vraie manette, avec un analyseur logique. Chaque ligne rouge est une mesure, avec un seul bouton appuyé.\n\nOn lit une diagonale : chaque bouton met DATA à 1 dans son créneau de 2 µs et nulle part ailleurs. Gauche est lu le premier, la réserve la dernière.\n\nLes durées mesurées sont celles que nous avions programmées : 500 kHz, une lecture par milliseconde.\n\nAprès 16 µs, DATA remonte à 1. Le registre présente alors son entrée série, broche 10, qui n'est pas encore reliée à la masse. Le FPGA a déjà lu ses huit bits : c'est sans effet.");
  image(s, "releve_data.png", "DATA mesuré pour chacun des huit boutons", 0.4, 1.35, 8.3, 5.4);
  image(s, "analyseur_logique.png", "L’analyseur logique relié à la manette", 9.1, 1.45, 3.65, 2.4);
  stat(s, "500 kHz", "CLK, exactement la valeur prévue", 9.1, 3.85, 3.65, C.accent2);
  stat(s, "1 ms", "entre deux lectures des huit boutons", 9.1, 5.3, 3.65);
  bande(s, "Pourquoi ?", "Mesurer prouve que le montage réel suit le calcul");
}
{
  const s = slide("ctrl", "Le contrôleur : une machine à états dirige la partie",
    "Intervenant : Sarah (environ 1 min 15).\n\nPartir de « Partie en cours ». La pièce descend toutes les 500 ms. Quand elle ne peut plus, elle est posée, la suivante apparaît et passe par le test d'apparition.\n\nSi la pièce neuve est bloquée ou apparaît sur la pile, c'est la fin de partie. Un nouvel appui vide le terrain et relance.\n\nLa chute directe descend d'une ligne tous les deux cycles : au plus 0,8 microseconde pour tout le terrain.\n\nUne deuxième machine, non montrée ici, parcourt les lignes et compte les points. Nous la verrons travailler dans le scénario 3.");
  image(s, "r_fsm_jeu.png", "Machine à états du jeu", 0.4, 1.4, 9.2, 5.4);
  points(s, ["Chute : une ligne toutes les 500 ms, ou 100 ms avec « bas »", "Un seul ordre à la fois, avec une priorité fixe", "Un appui donne une seule rotation", "Une pièce neuve reste immobile jusqu’à son test", "100, 300, 500 ou 800 points pour 1 à 4 lignes"], { x: 9.85, y: 1.9, w: 2.9, h: 4.6, fontSize: 17 });
  bande(s, "Pourquoi ?", "Le même bouton n’a pas le même effet en jeu, en pause ou à la fin");
}
{
  const s = slide("ctrl", "Le LFSR : une pièce au hasard avec 16 bascules",
    "Intervenant : Sarah (environ 1 min).\n\nUn circuit fait toujours la même chose : le hasard n'existe pas pour lui. On le remplace par une suite si longue et si rapide que personne ne peut la prévoir.\n\nUn LFSR est un registre à décalage dont l'entrée est un OU exclusif de quelques bits. Avec les bons bits, ici 15, 13, 12 et 10 (les termes 16, 14, 13 et 11 du polynôme), il passe par 65 535 états avant de se répéter. L'état tout à zéro est interdit, car il ne changerait plus : le registre démarre donc à la valeur ACE1.\n\nTrois bits espacés donnent un nombre de 0 à 7. Il n'y a que sept pièces : la valeur 7 est refusée et on reprend au cycle suivant, 20 ns plus tard. Les sept formes ont donc la même chance.\n\nLe registre tourne sans arrêt à 50 MHz et n'est lu qu'au moment où une pièce apparaît. Comme ce moment dépend du joueur, la suite est imprévisible.\n\nDans le projet d'origine, un simple compteur allait de 0 à 5 : une pièce n'apparaissait jamais.");
  image(s, "lfsr.png", "Registre à décalage à rétroaction de 16 bits", 0.5, 1.45, 12.2, 3.2);
  stat(s, "65 535", "états avant de se répéter", 0.6, 4.75, 3.6, C.accent5);
  stat(s, "1 / 7", "pour chaque forme, mesuré en simulation", 4.6, 4.75, 3.7, C.accent5);
  points(s, ["Il change 50 millions de fois par seconde", "On le lit quand une pièce se pose : c’est le joueur qui crée le hasard", "Une pièce d’avance, pour l’afficher"], { x: 8.6, y: 4.95, w: 4.15, h: 1.85, fontSize: 17 });
  bande(s, "Pourquoi ?", "Le simple compteur d’origine ne donnait jamais la septième pièce");
}
{
  const s = slide("data", "tetris_package : sept pièces, sept constantes",
    "Intervenant : Anir (environ 1 min).\n\nLe paquetage tetris_package contient les types et les constantes partagés par tous les blocs : la taille du terrain, les formes, les sept pièces, le score et la police de caractères.\n\nUne pièce est un enregistrement : une forme et quatre positions. Le bloc 0 est toujours le pivot, marqué par un cercle.\n\nGrâce à cette convention, la rotation ne demande que des additions et des soustractions. Les quatre blocs tournés sont calculés en permanence, et la rotation est refusée si l'un d'eux sort du terrain ou touche un bloc. Dans le projet d'origine, ce contrôle n'existait pas.\n\nLe carré ne tourne pas : son pivot est un coin, tourner le décalerait.");
  image(s, "pieces.png", "Les sept pièces et leur pivot", 0.6, 1.35, 12.1, 2.25);
  card(s, 0.6, 3.85, 5.3, 2.9);
  text(s, "constant PIECE_T : piece_type := (\n  shape  => SHAPE_T,\n  blocks => (\n    (col => 1, row => 0),  -- pivot\n    (col => 0, row => 0),\n    (col => 2, row => 0),\n    (col => 1, row => 1)));", { x: 0.82, y: 3.85, w: 5.0, h: 2.9, fontFace: "Courier New", fontSize: 14, bold: true, color: C.accent1, valign: "middle" });
  image(s, "rotation.png", "Rotation d'une pièce autour du pivot", 6.2, 3.85, 6.55, 2.2);
  text(s, "Rotation : des additions seulement, et un contrôle des 4 blocs", { x: 6.2, y: 6.2, w: 6.55, h: 0.5, fontSize: 18, bold: true, valign: "middle" });
  bande(s, "Pourquoi ?", "Une seule définition, partagée par tous les blocs");
}
{
  const s = slide("data", "Le datapath : la pièce reste hors du terrain jusqu’à la pose",
    "Intervenant : Anir (environ 1 min 15).\n\nImage à donner : deux feuilles transparentes posées l'une sur l'autre. Sur la première, les pièces déjà posées. Sur la seconde, la pièce qui tombe.\n\nQuand la pièce bouge, on déplace seulement la seconde feuille : on change quatre positions. Le terrain ne change pas, donc il n'y a rien à effacer derrière la pièce.\n\nLa pièce ne rejoint le terrain qu'une fois, quand elle se pose. C'est l'ordre MERGE, que nous verrons dans le scénario 2.\n\nComment sait-on qu'elle peut bouger ? Les 200 cases sont des registres, lisibles toutes en même temps. Le circuit regarde les cases voisines des quatre blocs d'un seul coup, sans boucle dans le temps.\n\nEn bas, les deux sens de la conversation avec le contrôleur : des ordres qui durent un cycle, des réponses toujours prêtes.\n\nQuestion probable : qu'est-ce que cela coûte ? 86 % de la logique du circuit, mais aucune mémoire et une réponse immédiate.");
  image(s, "calques.png", "Le terrain et la pièce, deux calques superposés", 0.5, 1.4, 12.3, 3.05);
  [["Il reçoit des ordres, d’un cycle", "MOVE_LEFT, MOVE_RIGHT, MOVE_DOWN, ROTATE, NEW_PIECE, MERGE, REMOVE_ROW, CLEAR", C.accent5], ["Il répond en permanence", "CAN_MOVE_*, CAN_ROTATE, PIECE_OVERLAPS, ROW_IS_COMPLETE, et CELL_CONTENT pour la vue", C.accent1], ["200 cases en registres", "Toutes lisibles en même temps : une collision ou une ligne se vérifie en un seul cycle", C.text2]].forEach(([a, b, k], i) => {
    card(s, 0.6 + i * 4.1, 4.7, 3.93, 1.95);
    text(s, [{ text: a, options: { bold: true, fontSize: 18, color: k, breakLine: true } }, { text: b, options: { fontSize: 16 } }], { x: 0.8 + i * 4.1, y: 4.7, w: 3.55, h: 1.95, valign: "middle" });
  });
  bande(s, "Pourquoi ?", "Quand la pièce bouge, il n’y a rien à effacer");
}
{
  const s = slide("vue", "L’écran VGA : une image dessinée, jamais stockée",
    "Intervenant : Anir (environ 1 min 30).\n\nPrendre son temps ici : c'est souvent la partie la moins connue.\n\nUn écran VGA ne retient rien. Il se dessine comme on écrit une page : de gauche à droite, ligne après ligne, puis on recommence en haut. Cela environ 60 fois par seconde.\n\nCinq signaux suffisent. HSYNC dit « ligne suivante ». VSYNC dit « nouvelle page ». Rouge, vert et bleu sont trois tensions, produites par le convertisseur ADV7123 à partir de nos bits.\n\nLa zone grise autour de l'image est un temps de retour, comme la main qui revient au début de la ligne. Rien n'y est affiché. C'est pour cela que l'on compte 800 × 525 et non 640 × 480.\n\nVGA_Timing n'est donc que deux compteurs : où en est-on sur la ligne, et sur quelle ligne. Le paquetage vga_package définit le type couleur et neuf couleurs nommées.\n\nQuestion probable : où est stockée l'image ? Nulle part. Elle prendrait 3,7 Mbit et le FPGA n'en a que 1,15. Nous calculons la couleur au moment où l'écran en a besoin, toutes les 40 ns.");
  image(s, "balayage.png", "Balayage d'un écran VGA, ligne par ligne", 0.4, 1.35, 7.6, 5.4);
  [["HSYNC", "« ligne suivante », toutes les 32 µs", C.accent5], ["VSYNC", "« nouvelle image », toutes les 16,8 ms", C.accent3], ["Rouge, vert, bleu", "trois tensions : la couleur du pixel, changée toutes les 40 ns", C.accent4], ["vga_package", "une couleur = 12 bits, étendus à 30 pour le DAC", C.accent1]].forEach(([a, b, k], i) => {
    const y = 1.5 + i * 1.15;
    card(s, 8.3, y, 4.45, 1.02);
    text(s, [{ text: a, options: { bold: true, fontSize: 18, color: k === C.accent3 ? C.text1 : k, breakLine: true } }, { text: b, options: { fontSize: 15 } }], { x: 8.5, y, w: 4.1, h: 1.02, valign: "middle" });
  });
  text(s, [{ text: "L’écran ne retient rien : ", options: { bold: true, color: C.accent1 } }, { text: "chaque pixel est recalculé à son passage." }], { x: 8.3, y: 6.02, w: 4.45, h: 0.8, fontSize: 17, valign: "middle" });
  bande(s, "Pourquoi ?", "Une image prend 3,7 Mbit, et le FPGA n’en a que 1,15");
}
{
  const s = slide("vue", "La vue : une couleur pour chaque pixel",
    "Intervenant : Anir (environ 45 s).\n\nPour connaître la case d'un pixel il faudrait diviser par 20, ce qui coûte cher en logique. Mais le faisceau avance toujours d'un pixel : deux petits compteurs suffisent, un pour la position dans la case, un pour le numéro de case.\n\nLa vue demande le contenu de la case, puis choisit la couleur. Le panneau de droite fonctionne de la même façon. Un exemple chiffré arrive dans le scénario 1.\n\nDétail important : le convertisseur vidéo retarde la couleur de 60 ns. Nous retardons les synchronisations d'autant, sinon l'image serait décalée.");
  image(s, "ecran.png", "Organisation de l'écran du jeu", 0.5, 1.4, 8.8, 5.4);
  points(s, ["Deux compteurs par axe suivent le faisceau : 0 à 19 dans la case, puis le numéro de case", "Le terrain répond pendant le même pixel, en moins de 40 ns",
    "Synchronisations retardées de 60 ns, comme la couleur dans le convertisseur"], { x: 9.6, y: 1.8, w: 3.15, h: 4.8, fontSize: 17 });
  bande(s, "Pourquoi ?", "Compter suffit : une division à chaque pixel coûterait cher");
}
// ================================================================ Partie 2 : comment et quand
section("Partie 2 : comment et quand");
{
  const s = pres.addSlide({ masterName: "Scénarios", sectionTitle: part });
  s.addText("Le jeu en action : quatre scénarios", { placeholder: "title" });
  [["1", "J’appuie sur Gauche", "du bouton jusqu’à l’écran", "tb_Tetris_Gamepad", C.accent2], ["2", "Je n’appuie sur rien", "la pièce tombe, puis se pose", "tb_Tetris_Controller", C.accent3],
   ["3", "Une ligne est pleine", "elle disparaît, le score monte", "tb_Tetris_Controller_rows", C.accent6], ["4", "La pile touche le haut", "fin de partie, puis relance", "tb_Tetris_Game", C.accent4]].forEach(([n, a, b, t, k], i) => {
    const y = 2.55 + i * 0.95;
    s.addShape(S.RECTANGLE, { x: 0.8, y, w: 0.72, h: 0.72, fill: { color: k }, line: { color: k }, objectName: "Scénario " + n });
    text(s, n, { x: 0.8, y, w: 0.72, h: 0.72, fontSize: 24, bold: true, color: C.text2, align: "center", valign: "middle" });
    text(s, a, { x: 1.8, y, w: 3.7, h: 0.72, fontSize: 22, bold: true, color: C.background1, valign: "middle" });
    text(s, b, { x: 5.5, y, w: 3.8, h: 0.72, fontSize: 18, color: C.background1, valign: "middle" });
    text(s, t, { x: 9.3, y, w: 3.6, h: 0.72, fontSize: 15, bold: true, fontFace: "Courier New", color: C.background1, valign: "middle" });
  });
  text(s, "Ce qui se passe", { x: 5.5, y: 2.05, w: 3.6, h: 0.35, fontSize: 14, color: C.background1, valign: "middle" });
  text(s, "Banc de test qui le vérifie", { x: 9.3, y: 2.05, w: 3.6, h: 0.35, fontSize: 14, color: C.background1, valign: "middle" });
  text(s, "D’abord à l’intérieur du circuit, avec les bancs de test. Ensuite sur la carte, pendant la démonstration.", { x: 0.8, y: 6.5, w: 11.7, h: 0.5, fontSize: 18, bold: true, color: C.background1, valign: "middle" });
  s.addNotes("Intervenant : Kabirou (environ 15 s).\n\nTransition entre les deux parties. Nous savons maintenant ce que fait chaque bloc, et pourquoi. Voyons comment ils travaillent ensemble, et quand.\n\nAnnoncer les quatre scénarios sans les détailler. Chacun est vérifié par un banc de test ; les mêmes scénarios seront rejoués sur la carte à la fin.");
}
{
  const s = slide("verif", "Comment voir à l’intérieur ? Avec un banc de test",
    "Intervenant : Kabirou (environ 1 min 15).\n\nDans un FPGA, on ne voit pas les signaux. On teste donc le circuit avant, dans un simulateur, avec un banc de test.\n\nUn banc de test est aussi écrit en VHDL, mais il ne va pas dans le FPGA. Il fait trois choses, comme un professeur qui corrige : il donne un exercice, il connaît la bonne réponse, il compare.\n\nPrendre l'exemple : une pièce est contre le mur de gauche. La bonne réponse est CAN_MOVE_LEFT = 0. Le banc de test lit ce que dit le circuit. Si c'est différent, il écrit une erreur.\n\nL'exemple est celui du scénario 1, que nous allons suivre juste après.\n\nEn bas, deux résultats réels. Avec notre circuit : PASS. Puis nous avons retiré exprès le contrôle du mur : le banc de test le trouve tout de suite et dit où. C'est la preuve que le test sert à quelque chose.\n\nLe code affiché est simplifié ; le vrai est dans tb_Tetris_Datapath_moves.");
  const bo = (n, t, u, x, c, tc) => { s.addShape(S.ROUNDED_RECTANGLE, { x, y: 1.5, w: 3.45, h: 1.3, rectRadius: 0.08, fill: { color: c }, line: { color: c }, objectName: t }); text(s, [{ text: n + t, options: { bold: true, fontSize: 18, breakLine: true } }, { text: u, options: { fontSize: 15 } }], { x: x + 0.1, y: 1.5, w: 3.25, h: 1.3, color: tc, align: "center", valign: "middle" }); };
  bo("1. ", "Donner un exercice", "pièce contre le mur, on demande Gauche", 0.6, C.accent6, C.text2);
  bo("2. ", "Lire la réponse du circuit", "CAN_MOVE_LEFT = ?", 4.94, C.accent1, C.background1);
  bo("3. ", "Comparer avec la bonne", "elle doit valoir 0, sinon erreur", 9.28, C.accent6, C.text2);
  fleche(s, 4.08, 2.15, 4.9, 2.15, C.text1, "1"); fleche(s, 8.42, 2.15, 9.24, 2.15, C.text1, "2");
  code(s, "-- pièce contre le mur (simplifié)\nassert can_move_left = '0'\n  report \"CAN_MOVE_LEFT wrong\"\n  severity error;", 0.6, 3.1, 5.6, 1.75, 16);
  text(s, [{ text: "Le banc de test est du VHDL aussi, ", options: { bold: true } }, { text: "mais il reste dans le simulateur. Il joue le rôle du correcteur : il connaît la bonne réponse d’avance." }], { x: 6.55, y: 3.1, w: 6.2, h: 1.75, fontSize: 19, valign: "middle" });
  [["Notre circuit", "tb_Tetris_Datapath_moves: PASS", C.accent4], ["Erreur mise exprès : mur oublié", "error: CAN_MOVE_LEFT wrong for shape_l_r at (1,0)", C.accent2]].forEach(([a, b, k], i) => {
    const y = 5.1 + i * 0.86;
    s.addShape(S.RECTANGLE, { x: 0.6, y, w: 12.15, h: 0.74, fill: { color: C.text2 }, line: { color: C.text2 }, objectName: "Console " + (i + 1) });
    text(s, a, { x: 0.8, y, w: 3.6, h: 0.74, fontSize: 16, bold: true, color: C.background1, valign: "middle" });
    text(s, b, { x: 4.5, y, w: 8.1, h: 0.74, fontSize: 16, bold: true, fontFace: "Courier New", color: k === C.accent4 ? "6FE08F" : "FFB27A", valign: "middle" });
  });
  bande(s, "Quand ?", "Avant de charger le FPGA, et après chaque modification");
}
{
  const s = slide("archi", "À quel moment le circuit agit-il ?",
    "Intervenant : Kabirou (environ 45 s).\n\nL'horloge de la carte bat 50 millions de fois par seconde. À cette vitesse, une pièce traverserait le terrain en moins d'une microseconde.\n\nIl faut donc compter. Le bloc timegen compte 500 000 cycles et donne un pouls toutes les 10 ms. Le contrôleur compte ensuite ces pouls : 10 pour un mouvement tenu, 50 pour une chute.\n\nQuestion probable : pourquoi ne pas fabriquer une horloge lente ? Parce que deux horloges dans un circuit posent des problèmes quand un signal passe de l'une à l'autre. Nous gardons une seule horloge partout, et un rythme lent est un signal qui vaut 1 pendant un seul cycle. Le projet d'origine avait deux horloges et 36 passages signalés par Quartus.");
  card(s, 0.6, 1.55, 3.3, 3.75);
  text(s, "20 ns", { x: 0.6, y: 2.0, w: 3.3, h: 0.95, fontSize: 54, bold: true, color: C.accent3, align: "center", valign: "middle" });
  text(s, [{ text: "un battement de l’horloge", options: { bold: true, breakLine: true } }, { text: "50 millions par seconde, la même pour tout le circuit", options: {} }], { x: 0.85, y: 3.15, w: 2.8, h: 1.5, fontSize: 17, align: "center" });
  [["2 battements", "40 ns", "un pixel de l’écran", C.accent4], ["500 000 battements", "10 ms", "TIME_10MS, le pouls du jeu", C.accent3], ["10 pouls", "100 ms", "un pas quand on tient un bouton KEY", C.accent5], ["50 pouls", "500 ms", "la pièce descend d’une ligne", C.accent5]].forEach(([a, b, c, k], i) => {
    const y = 1.55 + i * 0.96;
    s.addShape(S.PENTAGON, { x: 4.15, y, w: 2.75, h: 0.84, fill: { color: C.text2 }, line: { color: C.text2 }, objectName: "Compte " + (i + 1) });
    text(s, a, { x: 4.25, y, w: 2.3, h: 0.84, fontSize: 17, bold: true, color: C.background1, align: "center", valign: "middle" });
    text(s, b, { x: 7.1, y, w: 1.7, h: 0.84, fontSize: 28, bold: true, color: k, valign: "middle" });
    text(s, c, { x: 8.85, y, w: 3.9, h: 0.84, fontSize: 18, valign: "middle" });
  });
  code(s, "if rising_edge(clock) then\n  if (TIME_10MS = '1') then", 0.6, 5.6, 4.5, 1.1, 16);
  text(s, [{ text: "Pourquoi pas une horloge lente ? ", options: { bold: true } }, { text: "Deux horloges se gênent. Ici, un rythme lent est un signal qui vaut 1 pendant un seul battement." }], { x: 5.4, y: 5.6, w: 7.35, h: 1.1, fontSize: 18, valign: "middle" });
  bande(s, "Quand ?", "À chaque pouls de 10 ms, compté sur l’horloge de 20 ns");
}
{
  const s = slide("manette", "Scénario 1 : j’appuie sur Gauche",
    "Intervenant : Kabirou (environ 1 min 15).\n\nC'est la diapositive la plus importante : tout le trajet d'un appui en une image, à travers les blocs de la première partie. Les deux suivantes montrent la question au datapath et l'arrivée à l'écran.\n\nLire les sept étapes en montrant du doigt. Puis montrer la barre du bas : au pire 28 ms entre l'appui et l'image, donc moins de deux images.\n\nCe qui surprend : la décision elle-même prend 100 ns. Presque tout le temps est de l'attente. On attend le prochain pouls de 10 ms, puis le prochain passage de l'écran.\n\nQuestion probable : pourquoi attendre le pouls ? Pour qu'un seul mouvement ait lieu à la fois et que le rythme reste régulier.\n\nLe calcul du pire cas : 0,12 + 1 + 10 + 16,8, soit environ 28 ms. La durée du filtre à l'appui est calculée.");
  const E = [["Appui", "le filtre efface les rebonds", "0,12 ms", C.accent2], ["Lecture", "huit boutons passent par un fil", "1 ms", C.accent2], ["Attente", "du prochain pouls du jeu", "10 ms", C.accent3], ["Question", "y a-t-il la place à gauche ?", "", C.accent1],
    ["Ordre", "MOVE_LEFT vaut 1 un seul cycle", "100 ns", C.accent5], ["Action", "la colonne de la pièce perd 1", "", C.accent1], ["Image", "l’écran repasse et redessine", "16,8 ms", C.accent4]];
  E.forEach(([a, b, c, k], i) => {
    const x = 0.6 + i * 1.745, w = 1.62;
    s.addShape(S.RECTANGLE, { x, y: 1.55, w, h: 0.62, fill: { color: k }, line: { color: k }, objectName: "Étape " + (i + 1) });
    text(s, (i + 1) + ". " + a, { x, y: 1.55, w, h: 0.62, fontSize: 17, bold: true, color: k === C.accent2 || k === C.accent3 ? C.text2 : C.background1, align: "center", valign: "middle" });
    s.addShape(S.RECTANGLE, { x, y: 2.17, w, h: 1.25, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: "Fond " + (i + 1) });
    text(s, b, { x: x + 0.08, y: 2.17, w: w - 0.16, h: 1.25, fontSize: 15, align: "center", valign: "middle" });
    if (c && i !== 4) text(s, c, { x, y: 3.5, w, h: 0.45, fontSize: 20, bold: true, align: "center", valign: "middle" });
  });
  s.addShape(S.LINE, { x: 0.6 + 3 * 1.745, y: 3.5, w: 3 * 1.745 - 0.125, h: 0, line: { color: C.text1, width: 1.5 }, objectName: "Accolade" });
  text(s, "100 ns", { x: 0.6 + 3 * 1.745, y: 3.53, w: 3 * 1.745 - 0.125, h: 0.45, fontSize: 20, bold: true, align: "center", valign: "middle" });
  text(s, "Au pire 28 ms, à l’échelle :", { x: 0.6, y: 4.3, w: 6, h: 0.4, fontSize: 18, bold: true, valign: "middle" });
  let x = 0.6; const L = 12.13, T = 27.92;
  [["", 1.12, C.accent2], ["attendre le pouls : jusqu’à 10 ms", 10, C.accent3], ["attendre le passage de l’écran : jusqu’à 16,8 ms", 16.8, C.accent4]].forEach(([t, d, k], i) => {
    const w = L * d / T;
    s.addShape(S.RECTANGLE, { x, y: 4.78, w, h: 0.62, fill: { color: k }, line: { color: C.background1, width: 1 }, objectName: "Durée " + (i + 1) });
    if (t) text(s, t, { x, y: 4.78, w, h: 0.62, fontSize: 16, bold: true, color: i === 1 ? C.text2 : C.background1, align: "center", valign: "middle" });
    x += w;
  });
  text(s, "filtre et lecture : 1,1 ms", { x: 0.6, y: 5.42, w: 3, h: 0.3, fontSize: 14, valign: "middle" });
  text(s, "La décision prend 100 ns, trop peu pour se voir sur cette barre. Le reste est de l’attente.", { x: 0.6, y: 5.95, w: 12.1, h: 0.5, fontSize: 20, bold: true, color: C.accent1, valign: "middle" });
  bande(s, "Quand ?", "28 ms au plus après l’appui, soit moins de deux images");
}
{
  const s = slide("ctrl", "Scénario 1 : demander avant de bouger",
    "Intervenant : Sarah (environ 1 min).\n\nLe contrôleur connaît les règles, mais pas le terrain. Le datapath connaît le terrain, mais pas les règles. Ils doivent donc se parler avant chaque mouvement.\n\nC'est l'étape « question, ordre » du trajet. Ces courbes viennent de la simulation de notre circuit, ce n'est pas un dessin. Une case de la grille vaut un cycle de 20 ns.\n\nÀ gauche : le pouls arrive, CAN_MOVE_LEFT vaut 1, le contrôleur envoie MOVE_LEFT pendant un cycle, et la colonne passe de 3 à 2.\n\nÀ droite : même pouls, même bouton, mais la pièce est déjà à la colonne 0. CAN_MOVE_LEFT vaut 0, aucun ordre ne part.\n\nPourquoi un seul cycle ? Parce que l'ordre veut dire « une colonne ». S'il durait deux cycles, la pièce avancerait de deux colonnes.\n\nIdée à retenir : une réponse est toujours prête, un ordre ne dure qu'un instant.");
  image(s, "ondes_gauche.png", "Signaux réels : mouvement accepté puis refusé contre le mur", 0.5, 1.4, 12.3, 3.55);
  [["Le contrôleur", "connaît les règles, pas le terrain. Il demande, puis ordonne.", C.accent5], ["Le datapath", "connaît le terrain, pas les règles. Sa réponse est toujours prête.", C.accent1], ["Un seul cycle", "un ordre veut dire « une colonne ». Deux cycles feraient deux colonnes.", C.text2]].forEach(([a, b, k], i) => {
    card(s, 0.6 + i * 4.1, 5.15, 3.93, 1.5);
    text(s, [{ text: a, options: { bold: true, fontSize: 18, color: k, breakLine: true } }, { text: b, options: { fontSize: 16 } }], { x: 0.8 + i * 4.1, y: 5.15, w: 3.55, h: 1.5, valign: "middle" });
  });
  bande(s, "Quand ?", "Au pouls suivant l’appui : un ordre de 20 ns, ou aucun");
}
{
  const s = slide("vue", "Scénario 1 : du pixel à la case",
    "Intervenant : Anir (environ 1 min).\n\nFaire le calcul avec la salle. Le pixel est en x = 75, y = 50. Le terrain commence à 8 pixels du bord et chaque case mesure 20 pixels.\n\n75 moins 8 font 67, divisé par 20 : 3. Colonne 3. 50 moins 8 font 42, divisé par 20 : 2. Ligne 2. La vue demande donc la case (3, 2). Le datapath répond : pleine, forme T. La vue envoie du jaune.\n\nTout cela doit tenir dans un pixel, soit 40 ns.\n\nQuestion probable : une division en 40 ns ? Non, c'est l'astuce. Le balayage avance toujours d'un pixel. Il suffit de deux petits compteurs : un de 0 à 19 dans la case, et un numéro de case qui avance quand le premier revient à 0.\n\nFin du scénario 1 : l'image suivante montre la pièce une colonne plus à gauche. Au pire, 28 ms après l'appui.");
  image(s, "pixel_case.png", "Du pixel (75, 50) à la case (3, 2)", 0.4, 1.35, 6.6, 5.4);
  [["1", "Où suis-je ?", "(75 − 8) ÷ 20 → colonne 3\n(50 − 8) ÷ 20 → ligne 2", C.accent3], ["2", "Qu’y a-t-il dans cette case ?", "QUERY_CELL = (3, 2)", C.accent4], ["3", "Pleine, forme T", "CELL_CONTENT", C.accent1], ["4", "Donc jaune", "COLOR = X\"FF0\"", C.accent4]].forEach(([n, a, b, k], i) => {
    const y = 1.5 + i * 0.98;
    s.addShape(S.RECTANGLE, { x: 7.35, y: y + 0.08, w: 0.62, h: 0.62, fill: { color: k }, line: { color: k }, objectName: "Étape " + n });
    text(s, n, { x: 7.35, y: y + 0.08, w: 0.62, h: 0.62, fontSize: 20, bold: true, color: k === C.accent3 ? C.text2 : C.background1, align: "center", valign: "middle" });
    text(s, [{ text: a, options: { bold: true, fontSize: 18, breakLine: true } }, { text: b, options: { fontSize: 15 } }], { x: 8.2, y, w: 4.5, h: 0.92, valign: "top" });
  });
  card(s, 7.35, 5.5, 5.4, 1.2);
  text(s, [{ text: "Une division en 40 ns ? Non. ", options: { bold: true } }, { text: "Le balayage avance d’un pixel à la fois : un compteur de 0 à 19 et un numéro de case suffisent." }], { x: 7.55, y: 5.5, w: 5.0, h: 1.2, fontSize: 16, valign: "middle" });
  bande(s, "Quand ?", "Toutes les 40 ns, pour chaque pixel de l’écran");
}
{
  const s = slide("ctrl", "Scénario 2 : je n’appuie sur rien",
    "Intervenant : Sarah (environ 1 min).\n\nLe jeu continue tout seul.\n\nToutes les 500 ms, le contrôleur pose la même question : la pièce peut-elle descendre ? CAN_MOVE_DOWN répond.\n\nTant que la réponse est oui, il envoie MOVE_DOWN et on recommence. C'est la boucle du haut.\n\nQuand la réponse est non, la pièce est arrivée. Le contrôleur envoie deux ordres dans le même cycle : MERGE, la pièce rejoint le terrain, et NEW_PIECE, la suivante apparaît en haut. Puis il cherche les lignes pleines et vérifie que la nouvelle pièce a la place.\n\nQuestion probable : MERGE et NEW_PIECE en même temps, n'est-ce pas risqué ? Non : au front d'horloge, le terrain copie l'ancienne position pendant que le registre de la pièce reçoit la nouvelle.");
  const bo = (t, u, x, y, w, c, tc, h = 1.15) => { s.addShape(S.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: c }, line: { color: c }, objectName: t }); text(s, [{ text: t, options: { bold: true, fontSize: 18, breakLine: true } }, { text: u, options: { fontSize: 15 } }], { x: x + 0.08, y, w: w - 0.16, h, color: tc, align: "center", valign: "middle" }); };
  const et = (t, x, y, w, c = C.text1, al = "center") => text(s, t, { x, y, w, h: 0.38, fontSize: 16, bold: true, color: c, align: al, valign: "middle" });
  bo("50 pouls", "500 ms sont passées", 0.6, 2.35, 2.35, C.accent3, C.text2);
  bo("CAN_MOVE_DOWN ?", "peut-elle descendre ?", 4.0, 2.35, 2.9, C.accent1, C.background1);
  bo("MOVE_DOWN", "une ligne plus bas", 8.25, 2.35, 2.6, C.accent5, C.background1);
  fleche(s, 2.95, 2.92, 3.97, 2.92, C.text1, "a"); fleche(s, 6.9, 2.92, 8.22, 2.92, C.text1, "oui"); et("oui", 6.95, 2.5, 1.2);
  fleche(s, 9.55, 2.35, 9.55, 1.75, C.text1, "r1", { nu: true }); fleche(s, 9.55, 1.75, 1.78, 1.75, C.text1, "r2", { nu: true }); fleche(s, 1.78, 1.75, 1.78, 2.32, C.text1, "r3"); et("on attend le pouls suivant", 3.6, 1.35, 4.2);
  fleche(s, 5.45, 3.5, 5.45, 4.42, C.text1, "non"); et("non : elle est arrivée", 5.6, 3.75, 3, C.text1, "left");
  bo("MERGE", "elle rejoint le terrain", 0.6, 4.45, 2.75, C.accent5, C.background1); bo("NEW_PIECE", "la suivante apparaît", 4.05, 4.45, 2.8, C.accent5, C.background1);
  bo("Lignes pleines ?", "effacer, compter les points", 7.55, 4.45, 2.6, C.accent1, C.background1); bo("La place ?", "sinon, fin de partie", 10.85, 4.45, 1.9, C.accent1, C.background1);
  et("+", 3.35, 4.83, 0.7); fleche(s, 6.85, 5.02, 7.52, 5.02, C.text1, "b"); fleche(s, 10.15, 5.02, 10.82, 5.02, C.text1, "c");
  text(s, "MERGE et NEW_PIECE partent dans le même cycle : le terrain copie l’ancienne position pendant que la pièce reçoit la nouvelle.", { x: 0.6, y: 5.85, w: 12.1, h: 0.8, fontSize: 18, valign: "middle" });
  bande(s, "Quand ?", "Toutes les 500 ms, ou toutes les 100 ms avec « bas »");
}
{
  const s = slide("ctrl", "Scénario 3 : une ligne est pleine",
    "Intervenant : Sarah (environ 1 min 15).\n\nCourbes réelles, tirées de la simulation. Suivre de gauche à droite.\n\nCAN_MOVE_DOWN vaut 0 : la pièce ne peut plus descendre. MERGE la pose. Le contrôleur donne alors un numéro de ligne, ROW_INDEX, en partant du bas : 19, 18, 17. Pour chaque numéro, le datapath répond si les dix cases sont pleines.\n\nLa ligne 16 est pleine. Le contrôleur envoie REMOVE_ROW pendant un cycle. Toutes les lignes au-dessus descendent d'un cran, en même temps.\n\nPourquoi le numéro reste-t-il à 16 ? Parce qu'une autre ligne vient d'y descendre : il faut la vérifier elle aussi. Sinon on oublierait des lignes quand il y en a plusieurs.\n\nArrivé en haut, le score passe à 100. Le tout a pris 24 cycles, soit moins d'une demi-microseconde. L'œil ne voit qu'une ligne qui disparaît.\n\nLes points : 100, 300, 500 ou 800 pour 1, 2, 3 ou 4 lignes.");
  image(s, "ondes_lignes.png", "Signaux réels : pose, recherche des lignes, effacement, score", 0.4, 1.3, 12.5, 3.75);
  image(s, "ligne.png", "Une ligne pleine disparaît, celles du dessus descendent", 0.5, 5.15, 4.9, 1.6);
  points(s, ["La recherche part du bas : lignes 19, 18, 17, puis 16, qui est pleine", "Le numéro reste à 16 : une autre ligne vient d’y descendre", "Arrivé en haut, le score passe à 100 : 300, 500 ou 800 pour 2, 3 ou 4 lignes"], { x: 5.75, y: 5.2, w: 7.0, h: 1.55, fontSize: 17 });
  bande(s, "Quand ?", "Juste après la pose : 24 cycles, moins d’une demi-microseconde");
}
{
  const s = slide("ctrl", "Scénario 4 : la pile touche le haut",
    "Intervenant : Kabirou (environ 45 s).\n\nLa photo est celle de notre moniteur : la pile occupe les vingt lignes.\n\nSuivre les cinq étapes. Une pièce neuve apparaît. Le datapath répond aussitôt : elle est sur des blocs, PIECE_OVERLAPS vaut 1, ou elle ne peut pas descendre, CAN_MOVE_DOWN vaut 0. Au pouls suivant, le contrôleur passe dans l'état de fin de partie. La vue dessine une bordure blanche. La pièce qui chevauche la pile n'est pas dessinée, pour que la pile reste visible.\n\nUn nouvel appui envoie CLEAR, qui vide les 200 cases en un cycle, puis NEW_PIECE.\n\nQuestion probable : et si le joueur tenait déjà un bouton ? Il doit le relâcher et appuyer de nouveau, sinon la partie repartirait sans qu'on voie la fin.");
  [["Une pièce neuve apparaît", "NEW_PIECE", C.accent5], ["Le datapath répond : pas de place", "PIECE_OVERLAPS = 1, ou CAN_MOVE_DOWN = 0", C.accent1], ["Le contrôleur arrête la partie", "ST_GAME_OVER", C.accent5], ["La vue dessine la bordure en blanc", "GAME_OVER = 1", C.accent4], ["Un nouvel appui vide les 200 cases", "CLEAR, puis NEW_PIECE", C.accent5]].forEach(([a, b, k], i) => {
    const y = 1.5 + i * 1.05;
    card(s, 0.6, y, 7.0, 0.92);
    s.addShape(S.RECTANGLE, { x: 0.6, y, w: 0.92, h: 0.92, fill: { color: k }, line: { color: k }, objectName: "Étape " + (i + 1) });
    text(s, String(i + 1), { x: 0.6, y, w: 0.92, h: 0.92, fontSize: 26, bold: true, color: C.background1, align: "center", valign: "middle" });
    text(s, [{ text: a, options: { bold: true, fontSize: 19, breakLine: true } }, { text: b, options: { fontSize: 15, fontFace: "Courier New", bold: true, color: k } }], { x: 1.75, y, w: 5.75, h: 0.92, valign: "middle" });
  });
  image(s, "ecran_game_over.png", "Photo du moniteur : fin de partie sur la carte", 8.1, 1.5, 4.65, 4.75);
  text(s, "Photo de notre écran : les vingt lignes sont occupées", { x: 8.1, y: 6.3, w: 4.65, h: 0.35, fontSize: 14, align: "center", valign: "middle" });
  bande(s, "Quand ?", "10 ms au plus après l’apparition de la pièce");
}
{
  const s = slide("verif", "Et toutes les autres situations ? 200 parties automatiques",
    "Intervenant : Anir (environ 45 s).\n\nNous venons de voir quatre scénarios. Le jeu en contient des milliers : impossible de tous les vérifier à la main. C'est pourquoi les tests sont automatiques. Chaque banc de test se corrige lui-même. Nous en avons quatorze, et une seule commande, sim/run_all.sh, les lance tous en une minute environ. Après chaque modification, nous la relançons : si nous avons cassé quelque chose, nous le savons aussitôt.\n\nLe plus exigeant joue des parties entières. Un joueur simulé appuie sur les boutons, et un vérificateur rejoue chaque ordre sur un modèle écrit indépendamment.\n\n100 parties avec les boutons de la carte, 100 avec la manette. Aucun écart.\n\nNous avons aussi introduit des erreurs volontaires pour vérifier que les tests les détectent.");
  image(s, "r_parties.png", "Principe du test par parties aléatoires", 0.5, 1.35, 8.1, 3.85);
  stat(s, "14", "bancs de test, une seule commande, environ une minute", 8.8, 1.4, 3.9);
  stat(s, "9,3 millions", "de cycles comparés un par un au modèle", 8.8, 3.05, 3.9, C.accent1);
  stat(s, "0", "écart constaté", 8.8, 4.7, 3.9, C.accent4);
  points(s, ["Un joueur simulé joue 200 parties entières, sans nous", "Un modèle écrit à part rejoue chaque ordre et compare tout"], { x: 0.6, y: 5.2, w: 7.8, h: 0.85, fontSize: 17 });
  s.addShape(S.RECTANGLE, { x: 0.6, y: 6.2, w: 7.9, h: 0.58, fill: { color: C.text2 }, line: { color: C.text2 }, objectName: "Console" });
  text(s, [{ text: "bash sim/run_all.sh", options: { color: C.background1 } }, { text: "  ->  All testbenches passed", options: { color: "6FE08F" } }], { x: 0.8, y: 6.2, w: 7.6, h: 0.58, fontFace: "Courier New", fontSize: 15, bold: true, valign: "middle" });
  bande(s, "Quand ?", "Après chaque modification : une commande, environ une minute");
}
{
  const s = slide("verif", "Qu’est-ce que les tests ont trouvé ?",
    "Intervenant : Sarah (environ 45 s).\n\nDire franchement que notre circuit avait des erreurs : c'est normal, et c'est à cela que servent les tests.\n\nLa simulation trouve ce que l'œil ne peut pas voir. Exemple : avec « bas » maintenu, gauche et droite ne marchaient plus, car les deux minuteries tombaient sur le même cycle.\n\nLa carte trouve ce que personne n'avait pensé à tester. Exemple : la pièce tournait plusieurs fois par appui. La simulation disait que tout allait bien, car c'était ce que nous avions demandé.\n\nChaque erreur trouvée sur la carte a ensuite reçu son test.\n\nLe résultat final : 9 % du FPGA, 68 MHz possibles pour 50 demandés. Le détail par bloc est en annexe.");
  table(s, ["Trouvé par", "Ce qui n’allait pas", "Correction"], [
    ["Simulation", "« bas » maintenu bloquait les autres mouvements", "décalage de deux cycles"],
    ["Simulation", "de fausses fins de partie", "pièce neuve immobile avant son test"],
    ["Carte", "plusieurs rotations pour un seul appui", "une rotation par appui"],
    ["Carte", "une pièce neuve écrasait la pile", "fin de partie, pièce non dessinée"],
    ["Oscilloscope", "manette muette", "broche 15 reliée à la masse"]], [2.3, 5.3, 4.55], { y: 1.5, rowH: 0.58, fontSize: 17 });
  stat(s, "9 %", "du FPGA utilisé, sans aucune mémoire", 0.6, 5.15, 3.8, C.accent2);
  stat(s, "68 MHz", "possibles, 50 MHz demandés", 4.75, 5.15, 3.8);
  text(s, "La simulation trouve ce que l’œil ne voit pas. La carte trouve ce que personne n’avait pensé à tester.", { x: 8.7, y: 5.3, w: 4.05, h: 1.4, fontSize: 18, bold: true, valign: "middle" });
}
// ================================================================ Démonstration et conclusion
section("Démonstration et conclusion");
{
  const s = slide("intro", "Démonstration",
    "Intervenant : toute l'équipe (environ 3 min). Une personne joue, une autre commente.\n\nAvant de commencer : SW17 et SW16 en bas. SW15 en haut pour la manette, en bas pour les boutons KEY. Ne pas laisser SW15 en haut sans manette branchée.\n\nNommer les scénarios et les signaux pendant que l'on joue : « scénario 1, voilà MOVE_LEFT », « scénario 2, voilà MERGE », « scénario 3, voilà REMOVE_ROW ».\n\nDéroulé proposé :\n1. SW16 en haut : mire de test, puis en bas : le jeu.\n2. Scénario 1 : déplacer et tourner une pièce, puis la pousser contre un mur.\n3. Scénarios 2 et 3 : ne rien toucher, puis remplir une ligne.\n4. Garder une pièce, chute directe, pause et reprise.\n5. Scénario 4 : monter la pile avec Drop, fin de partie, relance.\n\nPlan de secours si la manette ne répond pas : SW15 en bas et boutons KEY. Si l'écran ne marche pas : images de simulation du dossier docs/img/screens. Une vidéo filmée la veille est la meilleure sécurité.");
  const E = [["1", "Mire de test", "la chaîne VGA seule, sans le jeu"], ["2", "Scénario 1", "gauche, droite, rotation, contre un mur"], ["3", "Scénarios 2 et 3", "laisser tomber, remplir une ligne"], ["4", "Garder, lâcher, pause", "Hold, Drop, Start"], ["5", "Scénario 4", "fin de partie, bordure blanche, relance"]];
  E.forEach(([n, a, b], i) => {
    const y = 1.55 + i * 1.05;
    s.addShape(S.RECTANGLE, { x: 0.6, y: y + 0.08, w: 0.66, h: 0.66, fill: { color: [C.accent5, C.accent2, C.accent3, C.accent6, C.accent4][i] }, line: { color: C.background1 }, objectName: "Bloc " + n });
    text(s, n, { x: 0.6, y: y + 0.08, w: 0.66, h: 0.66, fontSize: 22, bold: true, color: C.text2, align: "center", valign: "middle" });
    text(s, [{ text: a, options: { bold: true, fontSize: 20, breakLine: true } }, { text: b, options: { fontSize: 16 } }], { x: 1.5, y, w: 4.2, h: 0.82, valign: "middle" });
  });
  image(s, "ecran_partie.png", "Photo du moniteur : partie en pause sur la carte", 7.2, 1.5, 5.0, 4.95);
  text(s, "Le jeu sur la carte DE2-70, photo de l’écran", { x: 7.2, y: 6.5, w: 5.0, h: 0.35, fontSize: 14, align: "center", valign: "middle" });
}
{
  const s = pres.addSlide({ masterName: "Sombre", sectionTitle: part });
  s.addText("Un jeu complet, vérifié et jouable sur la carte", { placeholder: "title" });
  points(s, ["Demander, répondre, ordonner : les blocs se parlent par de courts signaux", "Une seule horloge, des rythmes comptés, une image jamais stockée", "Des tests qui se corrigent eux-mêmes"],
    { x: 0.8, y: 2.6, w: 6.6, h: 2.2, fontSize: 20, color: C.background1 });
  text(s, "Limites et suite", { x: 0.8, y: 5.05, w: 6, h: 0.4, fontSize: 20, bold: true, color: C.accent2 });
  text(s, "Niveaux de vitesse, rotation inverse sur le huitième bouton, son, ombre de la pièce, mode deux joueurs", { x: 0.8, y: 5.5, w: 6.6, h: 0.9, fontSize: 18, color: C.background1 });
  text(s, "Merci. Vos questions ?", { x: 0.8, y: 6.6, w: 6, h: 0.45, fontSize: 22, bold: true, color: C.background1 });
  const G = [[C.accent3, [[0, 0], [0, 1], [0, 2], [1, 2]], 8.6, 1.0], [C.accent6, [[0, 0], [1, 0], [2, 0], [1, 1]], 10.4, 2.0], [C.accent2, [[0, 0], [1, 0], [2, 0], [3, 0]], 8.6, 6.0], [C.accent5, [[0, 0], [1, 0], [0, 1], [1, 1]], 11.0, 5.4], [C.accent4, [[0, 0], [1, 0], [1, 1], [2, 1]], 8.6, 4.8]];
  G.forEach(([c, cells, x, y], g) => cells.forEach(([a, b], i) => s.addShape(S.RECTANGLE, { x: x + a * 0.6, y: y + b * 0.6, w: 0.56, h: 0.56, fill: { color: c }, line: { color: c }, objectName: `Pièce ${g + 1}.${i + 1}` })));
  s.addNotes("Intervenant : Anir (environ 45 s).\n\nRésumer les deux parties en deux phrases : quatre blocs, chacun avec un seul rôle et une raison d'être ; ensemble, ils répondent à un appui en 28 ms au plus et font vivre le jeu tout seuls. Puis donner les limites sans attendre qu'on les demande : pas de niveaux de vitesse, plafond du score non testé, rebonds eux-mêmes non observés à l'oscilloscope.\n\nQuestions probables :\n- Pourquoi pas un processeur ? Le but était de concevoir la logique elle-même.\n- Pourquoi le chemin de données est-il si gros ? 200 cases en registres, toutes lisibles à la fois.\n- Qu'avez-vous repris du projet d'origine ? La structure, les pièces et une partie de la logique du jeu, sous licence GPL.\n- Que se passe-t-il sans manette ? SW15 en bas, le jeu utilise les boutons KEY.\n\nLes diapositives suivantes sont des annexes, à ouvrir seulement pour répondre à une question.");
}
// ================================================================ Annexes
section("Annexes");
{
  const s = slide("annexe", "La manette réelle : huit boutons et trois circuits",
    "Annexe : à montrer seulement si on demande à voir le montage.\n\nÀ gauche, les huit boutons dans l'ordre de lecture, de D7 (Gauche) à D0 (Réserve). Au-dessus de chaque bouton, son condensateur orange et ses résistances. SW15 est en haut : le jeu lit la manette.\n\nÀ droite, l'arrière : les trois circuits intégrés sous les fils, un condensateur de 100 nF près de chacun, et les trois résistances de 220 ohms sur CLK, LOAD et DATA.\n\nCinq fils seulement vont vers la carte : 3,3 V, masse, DATA, CLK et LOAD.");
  image(s, "photo_boutons.png", "Les huit boutons de la manette, avec leurs noms", 0.5, 1.45, 6.1, 3.5);
  image(s, "photo_arriere.png", "Arrière du montage : circuits intégrés, condensateurs et liaison VGA", 6.75, 1.45, 6.1, 3.5);
  points(s, ["De gauche à droite : l’ordre de lecture, de D7 à D0", "Un filtre RC par bouton", "SW15 en haut : le jeu lit la manette"], { x: 0.6, y: 5.1, w: 5.9, h: 1.6, fontSize: 18 });
  points(s, ["Un condensateur de 100 nF par circuit intégré", "220 Ω sur CLK, LOAD et DATA", "Cinq fils vers la carte, alimentation comprise"], { x: 6.85, y: 5.1, w: 5.9, h: 1.6, fontSize: 18 });
}
{
  const s = slide("annexe", "Le filtre se comporte comme prévu",
    "Annexe : à montrer seulement si on demande « avez-vous mesuré le filtre ? ».\n\nÀ gauche, l'oscilloscope pendant neuf appuis sur le bouton de réserve. En jaune, le condensateur : il se vide d'un coup à l'appui et se recharge lentement au relâchement. En cyan, la sortie du 74HC14 : inversée, avec une seule transition visible par geste.\n\nÀ droite, les neuf charges superposées à la courbe calculée. Constante de temps mesurée : 9,8 ms, pour 10 calculés. Le 74HC14 bascule 8 à 14 ms après le relâchement, 11,6 en moyenne, pour 9,3 calculés. Un point de la capture vaut environ 3 ms, et le seuil réel est un peu au-dessus de 2 V.\n\nÊtre honnête si on demande : à cette échelle, l'oscilloscope prend un échantillon toutes les 2 ms. On ne voit donc pas les rebonds eux-mêmes.");
  image(s, "scope_rc_brut.png", "Oscilloscope : condensateur et sortie du 74HC14 pendant neuf appuis", 0.5, 1.45, 6.1, 3.0);
  image(s, "rc_mesure.png", "Charge du condensateur : mesure et calcul superposés", 6.75, 1.45, 6.1, 3.0);
  stat(s, "9,8 ms", "constante de temps mesurée, 10 ms calculés", 0.6, 4.75, 3.9, C.accent2);
  stat(s, "11,6 ms", "du relâchement à la bascule, 9,3 ms calculés", 4.75, 4.75, 3.9);
  text(s, "Une transition visible par geste à la sortie du 74HC14.", { x: 8.9, y: 4.95, w: 3.85, h: 1.3, fontSize: 18, bold: true, valign: "middle" });
}
{
  const s = slide("annexe", "La panne : une seule broche non reliée",
    "Annexe : à montrer seulement si on demande « comment avez-vous trouvé la panne ? ».\n\nRaconter la démarche. Au premier essai, la manette ne répondait pas.\n\n(a) et (b) : CLK et LOAD sont conformes au calcul, donc le FPGA et le brochage sont bons.\n(c) : DATA reste à 1 pendant tout l'appui. Le registre charge mais ne décale pas.\nLa broche 15, CE, n'était pas à la masse : le circuit ignorait l'horloge.\n(d) : après correction, seul le quatrième bit vaut 1 quand on appuie sur Drop, comme prévu par le chronogramme.\n\nLeçon : le VHDL était correct depuis le début.");
  image(s, "oscillo.png", "Quatre captures d'oscilloscope de la manette", 0.5, 1.4, 8.4, 5.4);
  const D = [["(a) (b)", "CLK et LOAD conformes : le FPGA est hors de cause"], ["(c)", "DATA recopie un bouton : le registre ne décale pas"], ["Cause", "broche 15 (CE) non reliée à la masse"], ["(d)", "Réparé : Drop est lu à sa place, entre 6 et 8 µs"]];
  D.forEach(([k, t], i) => {
    const y = 1.6 + i * 1.28;
    card(s, 9.2, y, 3.55, 1.12);
    text(s, k, { x: 9.38, y, w: 0.85, h: 1.12, fontSize: 16, bold: true, color: i === 2 ? C.accent2 : C.accent1, valign: "middle" });
    text(s, t, { x: 10.25, y, w: 2.4, h: 1.12, fontSize: 15, valign: "middle" });
  });
}
{
  const s = slide("annexe", "VGA_Timing : un pixel toutes les 40 ns, sans mémoire",
    "Annexe : à montrer seulement si on demande « d'où viennent les 800 × 525 ? ».\n\nVGA_Timing contient deux compteurs : 800 pixels par ligne et 525 lignes par image. Seuls 640 × 480 sont visibles ; le reste sert au retour du balayage et aux synchronisations.\n\nUne image de 640 par 480 en 12 bits demande 3,7 Mbit. Le FPGA n'en contient que 1,15. Le projet d'origine dessinait dans une mémoire externe. Nous calculons la couleur au moment où l'écran demande le pixel : aucune mémoire n'est nécessaire.\n\nLe paquetage vga_package définit le type couleur, 12 bits, et neuf constantes. Le top-level étend chaque canal de 4 à 10 bits pour le convertisseur ADV7123.\n\nLa fonction qui associe une couleur à chaque forme, Lookup_color, est dans tetris_package.");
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
  const s = slide("annexe", "Le circuit occupe 9 % du FPGA et tient 68 MHz",
    "Annexe : à montrer seulement si on demande « quelle place prend chaque bloc ? ».\n\n6 282 éléments logiques sur 68 416. Aucune mémoire, aucune PLL.\n\nLe chemin de données représente 86 % de la logique : c'est le prix d'un terrain dans des registres, où les 200 cases sont accessibles en même temps.\n\nLa fréquence maximale est de 68,2 MHz pour 50 demandés. Le chemin le plus long est le contrôle des collisions : partir de la position de la pièce, lire les cases sous ses quatre blocs et, si elle est bloquée, préparer la pièce suivante, le tout en un cycle.");
  s.addChart(pres.charts.BAR, [{ name: "Fonctions logiques", labels: ["Chemin de données", "Vue", "Contrôleur", "Input_Unit", "Top-level", "VGA_Timing"], values: [5343, 361, 345, 80, 61, 44] }], {
    x: 0.5, y: 1.4, w: 7.4, h: 5.3, barDir: "bar", chartColors: [C.accent1], barGapWidthPct: 45, showTitle: true, title: "Fonctions logiques par module (total : 6 234)", titleFontSize: 16,
    titleFontFace: "+mn-lt", titleColor: C.text1, showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 14, dataLabelFontFace: "+mn-lt", dataLabelColor: C.text1, dataLabelFormatCode: "# ##0",
    catAxisOrientation: "maxMin", catAxisLabelFontSize: 14, catAxisLabelFontFace: "+mn-lt", catAxisLabelColor: C.text1, valAxisHidden: true, valAxisMaxVal: 6000, valGridLine: { style: "none" }, catGridLine: { style: "none" },
    catAxisLineShow: false, valAxisLineShow: false, showLegend: false, altText: "Diagramme en barres des fonctions logiques par module" });
  stat(s, "6 282", "éléments logiques sur 68 416", 8.5, 1.45, 4.2, C.accent2);
  stat(s, "68,2 MHz", "au maximum, pour 50 MHz demandés", 8.5, 3.2, 4.2);
  stat(s, "5,3 ns", "de marge sur le chemin le plus long", 8.5, 4.95, 4.2);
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
