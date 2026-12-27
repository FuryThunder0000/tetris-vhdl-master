"""Render the project brief (CLAUDE.md) as a PDF.

Usage: python brief.py <brief.md> <status.md> <output.pdf>
The brief is rendered as it is; the status page follows it on a new page.
Handles the Markdown used in the brief: #/##/### headings, paragraphs,
bullet and numbered lists (nested by indentation), fenced code blocks,
inline `code` and **bold**.
"""
import re
import sys
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, ListFlowable, ListItem, PageBreak, Paragraph,
                                Preformatted, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

ACCENT = colors.HexColor("#1F4E79")
CODE_BG = colors.HexColor("#F3F5F7")
CODE_FG = colors.HexColor("#8B1A1A")

ss = getSampleStyleSheet()
body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=10,
                      leading=14, spaceAfter=5, alignment=TA_LEFT)
h1 = ParagraphStyle("h1", parent=body, fontName="Helvetica-Bold", fontSize=17, leading=22,
                    textColor=ACCENT, spaceBefore=0, spaceAfter=10)
h2 = ParagraphStyle("h2", parent=body, fontName="Helvetica-Bold", fontSize=13.5, leading=18,
                    textColor=ACCENT, spaceBefore=12, spaceAfter=6)
h3 = ParagraphStyle("h3", parent=body, fontName="Helvetica-Bold", fontSize=11.5, leading=15,
                    textColor=colors.black, spaceBefore=9, spaceAfter=4)
item = ParagraphStyle("item", parent=body, spaceAfter=2)
code = ParagraphStyle("code", fontName="Courier", fontSize=9, leading=11.5)


def inline(text: str) -> str:
    """Escape XML, then turn `code` and **bold** into ReportLab markup."""
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for p in parts:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append(f'<font face="Courier" color="#8B1A1A">{escape(p[1:-1])}</font>')
        else:
            s = escape(p)
            s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
            out.append(s)
    return "".join(out)


def parse(lines):
    """Yield blocks: ('h', level, text), ('p', text), ('code', text),
    ('list', [(indent, kind, number, text), ...])."""
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip("\n")
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            buf = []
            i += 1
            while i < n and not lines[i].startswith("```"):
                buf.append(lines[i].rstrip("\n"))
                i += 1
            i += 1
            yield ("code", "\n".join(buf))
            continue
        m = re.match(r"^(#{1,3})\s+(.*)", line)
        if m:
            yield ("h", len(m.group(1)), m.group(2))
            i += 1
            continue
        if re.match(r"^\s*(-|\d+\.)\s+", line):
            items = []
            while i < n and lines[i].strip():
                l = lines[i].rstrip("\n")
                m = re.match(r"^(\s*)(-|(\d+)\.)\s+(.*)", l)
                if m:
                    kind = "num" if m.group(3) else "bullet"
                    items.append([len(m.group(1)), kind, m.group(3), m.group(4)])
                else:  # continuation line of the previous item
                    items[-1][3] += " " + l.strip()
                i += 1
            yield ("list", items)
            continue
        buf = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not re.match(r"^(#|```|\s*(-|\d+\.)\s)", lines[i]):
            buf.append(lines[i].strip())
            i += 1
        yield ("p", " ".join(buf))


def build_list(items, start=0, indent=None):
    """Turn flat (indent, kind, number, text) items into nested ListFlowables."""
    if indent is None:
        indent = items[start][0]
    kind = items[start][1]
    entries = []
    i = start
    while i < len(items) and items[i][0] >= indent:
        ind, k, num, text = items[i]
        if ind > indent:
            sub, i = build_list(items, i, ind)
            entries[-1].append(sub)
            continue
        entries.append([Paragraph(inline(text), item)])
        i += 1
    flow_items = [ListItem(e if len(e) > 1 else e[0], leftIndent=16) for e in entries]
    if kind == "num":
        first = int(items[start][2])
        lf = ListFlowable(flow_items, bulletType="1", start=first, bulletFontSize=10, bulletFormat="%s.",
                          leftIndent=16, bulletFontName="Helvetica")
    else:
        lf = ListFlowable(flow_items, bulletType="bullet", start="•", leftIndent=14,
                          bulletFontSize=9, bulletOffsetY=-1)
    return lf, i


def code_block(text):
    pre = Preformatted(text, code)
    t = Table([[pre]], colWidths=[None])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#C9D1D9")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(doc.leftMargin, 12 * mm, "Tetris-VHDL: migration brief (DE2-70, pixel-scan video)")
    canvas.drawRightString(A4[0] - doc.rightMargin, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()


def render(src):
    lines = open(src, encoding="utf-8").readlines()
    story = []
    pending_heading = None
    for block in parse(lines):
        kind = block[0]
        if kind == "h":
            style = {1: h1, 2: h2, 3: h3}[block[1]]
            pending_heading = Paragraph(inline(block[2]), style)
            continue
        if kind == "p":
            flow = Paragraph(inline(block[1]), body)
        elif kind == "code":
            flow = code_block(block[1])
        else:
            flow, _ = build_list(block[1])
        if pending_heading is not None:
            story.append(KeepTogether([pending_heading, flow]) if kind != "list"
                         else pending_heading)
            if kind == "list":
                story.append(flow)
            pending_heading = None
        else:
            story.append(flow)
        story.append(Spacer(1, 2))
    if pending_heading is not None:
        story.append(pending_heading)
    return story


def main(brief, status, dst):
    story = render(brief) + [PageBreak()] + render(status)
    doc = SimpleDocTemplate(dst, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=18 * mm, bottomMargin=20 * mm,
                            title="Tetris-VHDL migration brief", author="Anir")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
