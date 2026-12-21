import os

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIVRABLE = os.path.join(ROOT, "livrable")

css = """
@page { size: A4; margin: 18mm 20mm; }
body { font-family: 'Cambria', 'Georgia', serif; font-size: 11pt; color: #1a1a1a; line-height: 1.45; }
h1 { font-size: 17pt; font-weight: bold; border-bottom: 1pt solid #1a1a1a; padding-bottom: 3pt; margin-bottom: 10pt; }
h2 { font-size: 13pt; font-weight: bold; margin-top: 16pt; }
h3 { font-size: 11.5pt; font-weight: bold; font-style: italic; margin-top: 12pt; }
p { text-align: justify; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-family: 'Calibri', sans-serif; font-size: 9pt; }
th, td { border: 0.75pt solid #666; padding: 3pt 5pt; text-align: left; vertical-align: top; background: #fff; }
th { font-weight: bold; }
code { font-family: Consolas, monospace; font-size: 9pt; }
pre { border: 0.75pt solid #999; padding: 6pt; white-space: pre-wrap; font-size: 9pt; font-family: Consolas, monospace; }
img { max-width: 100%; border: 0.75pt solid #999; margin-top: 6pt; }
em { color: #333; }
blockquote { border-left: 2pt solid #999; margin-left: 0; padding-left: 8pt; color: #333; }
"""

for dirpath, _, files in os.walk(LIVRABLE):
    for name in sorted(files):
        if not name.endswith(".md") or name == "README.md":
            continue
        src = os.path.join(dirpath, name)
        dst = src.replace(".md", ".html")
        text = open(src, encoding="utf-8").read()
        body = markdown.markdown(text, extensions=["tables", "fenced_code"])
        doc = (
            "<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'>"
            "<title>" + name[:-3] + "</title><style>" + css
            + "</style></head><body>" + body + "</body></html>"
        )
        open(dst, "w", encoding="utf-8").write(doc)
        print("written", dst)
