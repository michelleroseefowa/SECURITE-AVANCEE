import os
import re

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.section import WD_ORIENT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVRABLE = os.path.join(ROOT, "livrable")


def add_inline(par, text):
    tokens = re.split(r"(\*\*.+?\*\*|`[^`]+`)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            run = par.add_run(tok[2:-2])
            run.bold = True
        elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
            run = par.add_run(tok[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
        else:
            par.add_run(tok)


def convert(src):
    dst = src.replace(".md", ".docx")
    doc_dir = os.path.dirname(src)
    doc = Document()
    for sec in doc.sections:
        sec.left_margin = Inches(0.7)
        sec.right_margin = Inches(0.7)
        sec.top_margin = Inches(0.7)
        sec.bottom_margin = Inches(0.7)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    lines = open(src, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]

        if line.startswith("```"):
            i += 1
            block = []
            while i < len(lines) and not lines[i].startswith("```"):
                block.append(lines[i])
                i += 1
            p = doc.add_paragraph()
            for n, code_line in enumerate(block):
                run = p.add_run(code_line)
                run.font.name = "Consolas"
                run.font.size = Pt(8.5)
                if n < len(block) - 1:
                    run.add_break()
            i += 1
            continue

        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            text = line[level:].strip()
            doc.add_heading(text, level=min(level, 3))
            i += 1
            continue

        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            cells = [r for r in cells if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            if cells:
                ncols = len(cells[0])
                table = doc.add_table(rows=len(cells), cols=ncols)
                table.style = "Table Grid"
                table.autofit = True
                for ri, row in enumerate(cells):
                    for ci, val in enumerate(row[:ncols]):
                        cell_par = table.cell(ri, ci).paragraphs[0]
                        add_inline(cell_par, val)
                        for run in cell_par.runs:
                            run.font.size = Pt(8.5 if ncols <= 5 else (7.5 if ncols <= 9 else 6.5))
                            if ri == 0:
                                run.bold = True
            continue

        img = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", line)
        if img:
            path = os.path.join(doc_dir, img.group(2))
            if os.path.exists(path):
                doc.add_picture(path, width=Inches(6.2))
            i += 1
            continue

        if line.startswith("> "):
            p = doc.add_paragraph()
            run = p.add_run(line[2:])
            run.italic = True
            run.font.size = Pt(9.5)
            i += 1
            continue

        if line.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            add_inline(p, line[2:])
            i += 1
            continue

        if not line.strip():
            i += 1
            continue

        p = doc.add_paragraph()
        text = line
        if text.startswith("*") and text.endswith("*") and not text.startswith("**"):
            run = p.add_run(text.strip("*"))
            run.italic = True
            run.font.size = Pt(9.5)
        else:
            add_inline(p, text)
        i += 1

    doc.save(dst)
    print("written", dst)


for dirpath, _, files in os.walk(LIVRABLE):
    for name in sorted(files):
        if name.endswith(".md") and name != "README.md":
            convert(os.path.join(dirpath, name))
