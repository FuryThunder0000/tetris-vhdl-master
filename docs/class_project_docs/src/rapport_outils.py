"""Mise en page du rapport : styles, numérotation, tables, figures, équations, extraits de code.

Le contenu (rapport.py) est exécuté deux fois : la première passe attribue les numéros,
la seconde les utilise dans les renvois (ref("cle")).
"""
import os
import re
from xml.sax.saxutils import escape

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
F = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
for n, f in (("Serif", "STIXGeneral"), ("Serif-B", "STIXGeneralBol"), ("Serif-I", "STIXGeneralItalic"),
             ("Serif-BI", "STIXGeneralBolIta"), ("Mono", "DejaVuSansMono")):
    pdfmetrics.registerFont(TTFont(n, os.path.join(F, f + ".ttf")))
pdfmetrics.registerFontFamily("Serif", normal="Serif", bold="Serif-B", italic="Serif-I", boldItalic="Serif-BI")

INK = colors.HexColor("#1E1E24")
HEAD = colors.HexColor("#2A2170")
MUTED = colors.HexColor("#5B6072")
RULE = colors.HexColor("#C9CCD6")
CODE = "#7A1F14"
W = 160 * mm

body = ParagraphStyle("body", fontName="Serif", fontSize=11.3, leading=15.6, textColor=INK, alignment=TA_JUSTIFY,
                      spaceAfter=6, allowWidows=0, allowOrphans=0)
left = ParagraphStyle("left", parent=body, alignment=TA_LEFT)
bul = ParagraphStyle("bul", parent=body, leftIndent=14, bulletIndent=3, spaceAfter=3)
h1 = ParagraphStyle("h1", parent=left, fontName="Serif-B", fontSize=23, leading=28, textColor=HEAD, spaceAfter=16)
h1k = ParagraphStyle("h1k", parent=left, fontSize=13, leading=17, textColor=MUTED, spaceBefore=22, spaceAfter=2)
h2 = ParagraphStyle("h2", parent=left, fontName="Serif-B", fontSize=15, leading=19, textColor=HEAD, spaceBefore=12, spaceAfter=5, keepWithNext=1)
h3 = ParagraphStyle("h3", parent=left, fontName="Serif-B", fontSize=12, leading=16, spaceBefore=7, spaceAfter=3, keepWithNext=1)
cap = ParagraphStyle("cap", parent=body, fontSize=9.8, leading=12.6, alignment=TA_CENTER, textColor=INK, spaceBefore=4, spaceAfter=10)
cell = ParagraphStyle("cell", parent=left, fontSize=9.6, leading=12, spaceAfter=0)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Serif-B")
code_st = ParagraphStyle("code", fontName="Mono", fontSize=7.4, leading=9.5, textColor=INK)
toc0 = ParagraphStyle("toc0", parent=left, fontName="Serif-B", fontSize=11.3, leading=15, spaceBefore=5, spaceAfter=0)
toc1 = ParagraphStyle("toc1", parent=left, fontSize=10.8, leading=14, leftIndent=12, spaceAfter=0)
toc_f = ParagraphStyle("tocf", parent=left, fontSize=10.6, leading=14, leftIndent=0, spaceAfter=1)

NB = "\u00a0"


def typo(s):
    """Espaces insécables : ponctuation française, milliers, unités."""
    s = s.replace("'", "’")
    s = re.sub(r" ([:;?!»])", NB + r"\1", s)
    s = s.replace("« ", "«" + NB)
    s = re.sub(r"(?<=\d) (?=\d{3}(?!\d))", NB, s)
    s = re.sub(r"(?<=\d) (?=(ms|µs|ns|V|MHz|kHz|Hz|LE|%|kΩ|Ω|nF|mA|bits?|pixels|lignes|cases|cycles|broches|registres)\b|%)", NB, s)
    return s


def md(t):
    out = []
    for part in re.split(r"(`[^`]+`)", t):
        if len(part) > 1 and part[0] == part[-1] == "`":
            out.append(f'<font face="Mono" size="{{S}}" color="{CODE}">{escape(part[1:-1])}</font>')
        else:
            s = typo(escape(part))
            s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
            s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
            s = s.replace("&lt;br/&gt;", "<br/>")
            s = s.replace("§", "<super>").replace("¤", "</super>")   # exposants
            out.append(s)
    return "".join(out)


def para(t, st=body):
    return Paragraph(md(t).replace("{S}", f"{st.fontSize * 0.80:.1f}"), st)


class Toc(TableOfContents):
    def __init__(self, kind, **kw):
        super().__init__(**kw)
        self._notifyKind = kind


class Titre(Paragraph):
    """Titre inscrit dans une table (kind) et dans les signets du PDF."""

    def __init__(self, html, st, kind=None, level=0, text="", chapter=None):
        super().__init__(html, st)
        self.kind, self.level, self.text, self.chapter = kind, level, text, chapter


class Doc:
    def __init__(self, fig_dir):
        self.fig_dir = fig_dir
        self.nums = {}
        self.missing = set()

    # ---------------------------------------------------------- numérotation
    def start(self):
        self.s = []
        self.chap, self.sec, self.sub = 0, 0, 0
        self.app = False
        self.cnt = {"Figure": 0, "Tableau": 0, "Extrait": 0, "eq": 0}

    def cid(self):
        return chr(64 + self.chap) if self.app else str(self.chap)

    def num(self, kind, key):
        self.cnt[kind] += 1
        n = f"{self.cid()}.{self.cnt[kind]}"
        self.nums[key] = n
        return n

    def ref(self, key):
        if key not in self.nums:
            self.missing.add(key)
        return self.nums.get(key, "?")

    # ---------------------------------------------------------- texte
    def add(self, *f):
        self.s.extend(f)

    def P(self, *ts):
        for t in ts:
            self.add(para(t))

    def B(self, items):
        for t in items:
            self.add(Paragraph(md(t).replace("{S}", "9.0"), bul, bulletText="•"))
        self.add(Spacer(1, 4))

    def chapter(self, title, numbered=True, appendix=False):
        if appendix and not self.app:
            self.app, self.chap = True, 0
        self.add(PageBreak())
        self.sec = 0
        if numbered:
            self.chap += 1
            for k in self.cnt:
                self.cnt[k] = 0
            kind = "Annexe" if self.app else "Chapitre"
            self.add(Paragraph(f"{kind} {self.cid()}", h1k))
            lab = f"{kind} {self.cid()} – {title}"
        else:
            self.add(Spacer(1, 22))
            lab = title
        self.add(Titre(md(title), h1, "TOCEntry", 0, md(lab), lab))

    def section(self, title, need=34):
        self.sec += 1
        self.sub = 0
        n = f"{self.cid()}.{self.sec}"
        self.add(CondPageBreak(need * mm), Titre(f"{n}&nbsp;&nbsp;{md(title).replace('{S}', '12')}", h2, "TOCEntry", 1,
                                               f"{n}&nbsp;&nbsp;{md(title).replace('{S}', '8.8')}"))

    def h3(self, title):
        self.add(CondPageBreak(26 * mm), para(title, h3))

    # ---------------------------------------------------------- figures, tableaux, équations, code
    def caption(self, kind, key, text):
        n = self.num(kind, key)
        toc = {"Figure": "FigEntry", "Tableau": "TabEntry"}.get(kind)
        plain = md(text).replace("{S}", "8.4")
        return Titre(f"<b>{kind}&nbsp;{n}</b> – {plain}", cap, toc, 0, f"{n}&nbsp;&nbsp;{plain}")

    def img(self, path, width):
        im = Image(path)
        im.drawHeight = width * im.imageHeight / im.imageWidth
        im.drawWidth = width
        im.hAlign = "CENTER"
        return im

    def figure(self, key, name, text, width=None):
        p = os.path.join(self.fig_dir, name)
        if width is None:                       # taille naturelle : 300 points par pouce
            width = min(160, Image(p).imageWidth / 300 * 25.4)
        self.add(KeepTogether([Spacer(1, 4), self.img(p, width * mm), self.caption("Figure", key, text)]))

    def images(self, key, paths, text, width=150, gap=4):
        w = (width - gap * (len(paths) - 1)) / len(paths) * mm
        t = Table([[self.img(p, w) for p in paths]], colWidths=[w + gap * mm] * len(paths))
        t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
        self.add(KeepTogether([Spacer(1, 4), t, self.caption("Figure", key, text)]))

    def table(self, key, text, header, rows, widths, align=None):
        k = W / (sum(widths) * mm)
        data = [[para(h, cellb) for h in header]] + [[para(c, cell) for c in r] for r in rows]
        t = Table(data, colWidths=[w * mm * k for w in widths], repeatRows=1)
        t.setStyle(TableStyle([
            ("LINEABOVE", (0, 0), (-1, 0), 1.1, INK), ("LINEBELOW", (0, 0), (-1, 0), 0.6, INK),
            ("LINEBELOW", (0, -1), (-1, -1), 1.1, INK), ("LINEBELOW", (0, 1), (-1, -2), 0.3, RULE),
            ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 2.6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2)]))
        c = self.caption("Tableau", key, text)
        c.style = ParagraphStyle("capt", parent=cap, spaceBefore=6, spaceAfter=4)
        if len(rows) <= 12:
            self.add(KeepTogether([c, t]), Spacer(1, 10))
        else:
            self.add(CondPageBreak(60 * mm), c, t, Spacer(1, 10))

    def eq(self, key, tex):
        n = self.num("eq", key)
        p = os.path.join(self.fig_dir, "eq_" + re.sub(r"\W", "_", key) + ".png")
        with plt.rc_context({"mathtext.fontset": "stix", "font.family": "STIXGeneral"}):
            fg = plt.figure(figsize=(0.1, 0.1))
            fg.text(0, 0, f"${tex}$", fontsize=12, color="#1E1E24")
            fg.savefig(p, dpi=600, bbox_inches="tight", pad_inches=0.02, transparent=False, facecolor="white")
            plt.close(fg)
        im = Image(p)
        im.drawWidth, im.drawHeight = im.imageWidth * 72 / 600, im.imageHeight * 72 / 600
        t = Table([["", im, para(f"({n})", ParagraphStyle("eqn", parent=left, alignment=2, spaceAfter=0))]],
                  colWidths=[16 * mm, W - 32 * mm, 16 * mm])
        t.setStyle(TableStyle([("ALIGN", (1, 0), (1, 0), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
        self.add(t, Spacer(1, 6))

    def code(self, key, fname, start, end, text, extra=0):
        ls = [l.rstrip("\n").rstrip().replace("\t", "    ") for l in open(os.path.join(ROOT, fname), encoding="utf-8")]
        a = next(i for i, l in enumerate(ls) if re.search(start, l))
        b = next(i for i, l in enumerate(ls) if i >= a and re.search(end, l)) + extra
        sel = ls[a:b + 1]
        ind = min(len(l) - len(l.lstrip()) for l in sel if l.strip())
        out = []
        for i, l in enumerate(sel, a + 1):
            l = l[ind:]
            assert len(l) <= 94, (fname, i, len(l))
            out.append(f"{i:>4}  {l}")
        t = Table([[Preformatted("\n".join(out), code_st)]], colWidths=[W])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F6F6F9")), ("BOX", (0, 0), (-1, -1), 0.4, RULE),
                               ("LEFTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 4),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        self.add(KeepTogether([Spacer(1, 3), t, self.caption("Extrait", key, text + f" (`{fname}`, lignes {a + 1} à {b + 1})")]))


ROMAN = ["", "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii"]


class Rapport(BaseDocTemplate):
    def __init__(self, out, title, author, header):
        super().__init__(out, pagesize=A4, title=title, author=author, leftMargin=25 * mm, rightMargin=25 * mm,
                         topMargin=26 * mm, bottomMargin=24 * mm)
        self.header, self.front, self.key = header, 0, 0
        fr = Frame(self.leftMargin, self.bottomMargin, W, A4[1] - self.topMargin - self.bottomMargin, id="f",
                   leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("cover", [fr]), PageTemplate("front", [fr], onPageEnd=self.deco),
                               PageTemplate("main", [fr], onPageEnd=self.deco)])

    def label(self, page):
        return ROMAN[page - 1] if not self.front or page <= self.front else str(page - self.front)

    def beforeDocument(self):
        self.chapter, self.fresh = "", False
        self.key = 0

    def deco(self, c, doc):
        c.saveState()
        c.setFont("Serif", 9.5)
        c.setFillColor(MUTED)
        c.drawCentredString(A4[0] / 2, 13 * mm, self.label(doc.page))
        if not self.fresh and self.chapter:
            y = A4[1] - 17 * mm
            c.setFont("Serif-I", 9.5)
            c.drawString(25 * mm, y, self.chapter)
            c.drawRightString(A4[0] - 25 * mm, y, self.header)
            c.setStrokeColor(RULE)
            c.setLineWidth(0.5)
            c.line(25 * mm, y - 2 * mm, A4[0] - 25 * mm, y - 2 * mm)
        c.restoreState()
        self.fresh = False

    def afterFlowable(self, f):
        if isinstance(f, Titre):
            if f.chapter is not None:
                self.chapter, self.fresh = f.chapter, True
            if f.kind:
                self.key += 1
                k = f"k{self.key}"
                self.canv.bookmarkPage(k)
                if f.kind == "TOCEntry":
                    txt = re.sub(r"<[^>]+>", "", f.text).replace("&nbsp;", " ").replace("&amp;", "&")
                    self.canv.addOutlineEntry(txt, k, f.level, closed=f.level == 0)
                self.notify(f.kind, (f.level, f.text, self.page, k))
