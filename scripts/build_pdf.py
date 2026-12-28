#!/usr/bin/env python3
"""Build paper/paper.pdf from paper.tex without a TeX engine.
Tectonic bundle download returned HTTP 403 in this environment and
no pdflatex is installed, so this renders the same text (parsed
from paper.tex) with matplotlib. Layout is plain; content is the
paper's. Rebuild with pdflatex/tectonic when available."""
import os, re, textwrap
import matplotlib
matplotlib.use("Agg")
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt

EST = os.path.expanduser("~/workspace/p176-establishment")
tex = open(os.path.join(EST, "paper/paper.tex")).read()
body = tex.split(r"\begin{document}", 1)[1].rsplit(r"\end{document}", 1)[0]
body = body.replace(r"\maketitle", "")
# table -> plain lines; bibliography -> references
def _tab(m):
    rows=[]
    for row in m.group(1).split(r"\\"):
        cells=[c.strip() for c in row.split("&")]
        if any(cells): rows.append(" | ".join(cells))
    return "\n\n## TABLE\n" + "\n".join(rows) + "\n"
body = re.sub(r"\\begin\{tabular\}\{[^}]*\}(.*?)\\end\{tabular\}", _tab, body, flags=re.S)
body = re.sub(r"\\caption\{", "Caption: ", body)
body = re.sub(r"\\begin\{thebibliography\}\{[^}]*\}", "\n\n## References\n", body)
body = body.replace(r"\end{thebibliography}", "")
body = re.sub(r"\\bibitem\{[^}]*\}", "\n- ", body)
body = re.sub(r"\\begin\{table\}(\[[^]]*\])?", "", body).replace(r"\end{table}", "")
body = body.replace(r"\centering", "")
body = re.sub(r"\\section\{([^}]*)\}", r"\n\n## \1\n", body)
body = re.sub(r"\\begin\{abstract\}", "\n## Abstract\n", body)
body = body.replace(r"\end{abstract}", "")
# math mode and escapes: $...$ -> contents, \% -> %, \_ -> _, {,} -> ,
body = re.sub(r"\$([^$]*)\$", r"\1", body)
body = body.replace(r"\%", "%").replace(r"\_", "_").replace("{,}", ",")
body = re.sub(r"\\texttt\{([^}]*)\}", r"\1", body)
body = re.sub(r"\\[a-zA-Z]+", "", body)
body = body.replace("{", "").replace("}", "").replace("\\", "")
body = body.replace("--case-insensitive", "\u2011loose-provides").replace("--", "-").replace("~", " ")
body = re.sub(r"\n{3,}", "\n\n", body).strip()

lines = ["Integrations That Cannot Activate:",
         "Dead Optional and Incompatibility Dependencies in Factorio 2.1 Mods",
         "P176 silent-contract study - 27 December 2026", ""]
for para in body.split("\n\n"):
    if "|" in para and "\n" in para:
        for ln in para.splitlines():
            ln=ln.strip()
            if ln.startswith("## "): lines += ["", ln[3:].upper(), ""]
            elif ln: lines.append(ln)
        lines.append("")
        continue
    para = " ".join(para.split())
    if para.startswith("## "):
        lines += ["", para[3:].upper(), ""]
    elif para:
        lines += textwrap.wrap(para, 92) + [""]

out = os.path.join(EST, "paper/paper.pdf")
with PdfPages(out) as pdf:
    for i in range(0, len(lines), 52):
        fig = plt.figure(figsize=(8.27, 11.69))
        fig.text(0.08, 0.95, "\n".join(lines[i:i+52]), va="top", ha="left",
                 family="serif", fontsize=9.5, linespacing=1.45)
        plt.axis("off"); pdf.savefig(fig); plt.close(fig)
print(out, os.path.getsize(out), "bytes,", (len(lines)+51)//52, "pages")
