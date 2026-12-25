"""Outils communs des PDF en français (blocs, machines à états, simulation).

Mise en page ReportLab, extraits de code avec leurs vrais numéros de ligne (lus dans
les fichiers du dépôt), tableaux, en-têtes de section. Voir build_all.sh.
"""
import os
import re
from xml.sax.saxutils import escape

import matplotlib
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, Image, KeepTogether, PageBreak, Paragraph,
                                Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))   # racine du dépôt
BRANCH = "step-13-gamepad"
COMMIT = "c9435a2"                                        # dernier commit qui change le code

# ---------------------------------------------------------------- polices
FONTS = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
pdfmetrics.registerFont(TTFont("Sans", os.path.join(FONTS, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("Sans-Bold", os.path.join(FONTS, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Sans-Oblique", os.path.join(FONTS, "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("Sans-BoldOblique", os.path.join(FONTS, "DejaVuSans-BoldOblique.ttf")))
pdfmetrics.registerFont(TTFont("Mono", os.path.join(FONTS, "DejaVuSansMono.ttf")))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-Bold",
                              italic="Sans-Oblique", boldItalic="Sans-BoldOblique")

INK = colors.HexColor("#222222")
MUTED = colors.HexColor("#5F6368")
CODE_FG = colors.HexColor("#8B1A1A")

# Familles de couleurs du schéma
FAMILY = {
    "ext":   (colors.HexColor("#FFFFFF"), colors.HexColor("#8A8A8A"), colors.HexColor("#333333")),
    "infra": (colors.HexColor("#F0EEE8"), colors.HexColor("#8A8578"), colors.HexColor("#3D3A33")),
    "mvc":   (colors.HexColor("#ECEBFB"), colors.HexColor("#6A5FD0"), colors.HexColor("#3B2F9E")),
    "video": (colors.HexColor("#E3F3EC"), colors.HexColor("#2E9B6E"), colors.HexColor("#17603F")),
    "tb":    (colors.HexColor("#FFF4E0"), colors.HexColor("#C07A10"), colors.HexColor("#8A5200")),
}

body = ParagraphStyle("body", fontName="Sans", fontSize=9.2, leading=13.2, textColor=INK,
                      spaceAfter=4)
small = ParagraphStyle("small", parent=body, fontSize=8.2, leading=11, textColor=MUTED)
h_sub = ParagraphStyle("hsub", parent=body, fontName="Sans-Bold", fontSize=10.2, leading=14,
                       spaceBefore=7, spaceAfter=3, textColor=INK)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=12, bulletIndent=2, spaceAfter=2.5)
cell = ParagraphStyle("cell", parent=body, fontSize=8.2, leading=10.8, spaceAfter=0)
cell_b = ParagraphStyle("cellb", parent=cell, fontName="Sans-Bold")
code_st = ParagraphStyle("code", fontName="Mono", fontSize=7.3, leading=9.2, textColor=INK)
cap = ParagraphStyle("cap", parent=small, fontSize=7.6, leading=9.5, spaceBefore=2, spaceAfter=1)
title_st = ParagraphStyle("title", parent=body, fontName="Sans-Bold", fontSize=21, leading=26,
                          textColor=colors.HexColor("#1F2A44"), spaceAfter=4)


def md(text):
    """`code`, **gras**, *italique* -> balises ReportLab."""
    out = []
    for part in re.split(r"(`[^`]+`)", text):
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append(f'<font face="Mono" size="8.4" color="#8B1A1A">{escape(part[1:-1])}</font>')
        else:
            s = escape(part)
            s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
            s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
            s = s.replace("&lt;br/&gt;", "<br/>")
            out.append(s)
    return "".join(out)


def P(text, style=body):
    return Paragraph(md(text), style)


def bullets(items):
    return [Paragraph(md(t), bullet, bulletText="•") for t in items]


def sub(text):
    return Paragraph(md(text), h_sub)


# ---------------------------------------------------------------- extraits
_cache = {}
MAX_CODE_CHARS = 106


def lines_of(fname):
    if fname not in _cache:
        with open(os.path.join(ROOT, fname), encoding="utf-8") as f:
            _cache[fname] = [l.rstrip("\n").replace("\t", "    ") for l in f]
    return _cache[fname]


def find(fname, regex, after=0):
    for i, l in enumerate(lines_of(fname)[after:], start=after):
        if re.search(regex, l):
            return i
    raise ValueError(f"{fname}: motif introuvable: {regex}")


def excerpt(fname, start_re, end_re, title=None, skip=None, extra=0):
    """Lignes de start_re à end_re (incluses), plus `extra` lignes. skip=(re_debut, re_fin)
    remplace un passage par une ligne '...'."""
    ls = lines_of(fname)
    a = find(fname, start_re)
    b = find(fname, end_re, a) + extra
    rows = list(range(a, b + 1))
    cut = None
    if skip:
        s0 = find(fname, skip[0], a)
        s1 = find(fname, skip[1], s0)
        cut = (s0, s1)
    width = len(str(b + 1))
    text = []
    for i in rows:
        if cut and cut[0] <= i <= cut[1]:
            if i == cut[0]:
                ind = len(ls[i]) - len(ls[i].lstrip())
                text.append(" " * (width + 2) + " " * ind + "...")
            continue
        line = ls[i]
        prefix = f"{i + 1:>{width}}  "
        limit = MAX_CODE_CHARS - len(prefix)
        if len(line) <= limit:
            text.append(prefix + line)
        else:
            # Coupe au dernier espace avant la limite; la suite est indentée sous le début.
            ind = " " * (len(line) - len(line.lstrip()) + 4)
            first = True
            while line:
                room = limit if first else limit - len(ind)
                if len(line) <= room:
                    piece, line = line, ""
                else:
                    cut_at = line.rfind(" ", 0, room)
                    cut_at = cut_at if cut_at > room // 2 else room
                    piece, line = line[:cut_at], line[cut_at:].lstrip()
                text.append((prefix if first else " " * len(prefix) + ind) + piece)
                first = False
    label = f"{fname}, lignes {a + 1} à {b + 1}" + (f" ({title})" if title else "")
    pre = Preformatted("\n".join(text), code_st)
    box = Table([[pre]], colWidths=[174 * mm])
    box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F6F7F9")),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#CDD3DA")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return KeepTogether([Paragraph(escape(label), cap), box, Spacer(1, 4)])


def table(header, rows, widths):
    data = [[Paragraph(md(h), cell_b) for h in header]]
    data += [[Paragraph(md(c), cell) for c in r] for r in rows]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EEF0F3")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CDD3DA")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return [t, Spacer(1, 5)]


def section_header(num, name, subtitle, owner, family, files):
    fill, edge, text = FAMILY[family]
    left = Paragraph(f'<font name="Sans-Bold" size="14" color="{text.hexval().replace("0x", "#")}">'
                     f"{num}. {escape(name)}</font><br/>"
                     f'<font name="Sans" size="8.6" color="#5F6368">{escape(subtitle)}</font>', body)
    right = Paragraph(f'<para alignment="right"><font name="Sans-Bold" size="9" '
                      f'color="{text.hexval().replace("0x", "#")}">{escape(owner)}</font><br/>'
                      f'<font name="Mono" size="7.6" color="#5F6368">{escape(files)}</font></para>', body)
    t = Table([[left, right]], colWidths=[112 * mm, 62 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), fill),
        ("BOX", (0, 0), (-1, -1), 1.1, edge),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return [t, Spacer(1, 6)]


def figure(path, width_mm=174, caption=None):
    im = Image(path)
    w, h = im.imageWidth, im.imageHeight
    im.drawWidth = width_mm * mm
    im.drawHeight = width_mm * mm * h / w
    out = [im]
    if caption:
        out.append(Paragraph(md(caption), cap))
    out.append(Spacer(1, 5))
    return [KeepTogether(out)]


def build(story, out, title):
    """Met en page et écrit le PDF. Un sous-titre ne reste jamais seul en bas de page :
    il est collé à l'élément qui le suit."""
    merged = []
    i = 0
    while i < len(story):
        f = story[i]
        if isinstance(f, Paragraph) and f.style is h_sub and i + 1 < len(story):
            nxt = story[i + 1]
            inner = list(nxt._content) if isinstance(nxt, KeepTogether) else [nxt]
            merged.append(KeepTogether([f] + inner))
            i += 2
        else:
            merged.append(f)
            i += 1

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Sans", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(18 * mm, 10 * mm, f"{title} · branche {BRANCH}")
        canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=15 * mm, bottomMargin=17 * mm,
                            title=title, author="Équipe Tetris DE2-70")
    doc.build(merged, onFirstPage=footer, onLaterPages=footer)
    print("ok", out)
