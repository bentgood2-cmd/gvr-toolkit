"""Render lean-humanizer-paper.md + figures into an A4 academic PDF (Chrome headless).

Run compute_results.py and make_figures.py first. Modelled on papers/build_paper2.py.
"""
import os
import re
import shutil
import subprocess
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
os.makedirs(BUILD / "figs", exist_ok=True)
for f in ("tiers", "second_kernel"):
    shutil.copy(HERE / "figs" / f"{f}.png", BUILD / "figs" / f"{f}.png")

src = open(HERE / "lean-humanizer-paper.md", encoding="utf-8").read()
src = re.sub(r"<!--.*?-->", "", src, flags=re.S)
header, body = src.split("## 1. Introduction", 1)
body = "## 1. Introduction" + body
lines = header.strip().splitlines()
title = lines[0].lstrip("# ").strip()
dateline = lines[2].strip()
abstract_md = header.split("**Abstract.**", 1)[1].strip()

LIST_RE = re.compile(r"^\s*(?:[-*]|\d+\.)\s")


def normalize_lists(text: str) -> str:
    """Python-Markdown needs a blank line before a list and 4-space nesting; the source uses CommonMark habits."""
    out, fenced, prev = [], False, ""
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and line.strip():
            n = len(line) - len(line.lstrip(" "))
            if 1 <= n <= 3:
                line = "    " + line.lstrip(" ")
            elif 5 <= n <= 7:
                line = "        " + line.lstrip(" ")
            if LIST_RE.match(line) and prev.strip() and not LIST_RE.match(prev) and not prev.startswith("    "):
                out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


abstract_md, body = normalize_lists(abstract_md), normalize_lists(body)
md = markdown.Markdown(extensions=["tables", "fenced_code"])
abstract_html = md.convert("**Abstract.** " + abstract_md)
md.reset()
body_html = md.convert(body)

FIG1 = ('<figure><img src="figs/tiers.png" style="max-width:100%">'
        '<figcaption><b>Figure 1.</b> Held-out results per tier and frozen toolkit version (dots: observed rate; bars: '
        'Wilson 95 % interval). <b>(a)</b> Planted formula errors (M1) caught as errors at the injected step. The rise '
        'at C is the near-miss check; the shortfall at C that falsified P-C6 was the linter-echo soundness defect, '
        'fixed in D. <b>(b)</b> Honest deterministic explanations rejected at iteration 0.</figcaption></figure>')
FIG2 = ('<figure><img src="figs/second_kernel.png" style="max-width:78%">'
        '<figcaption><b>Figure 2.</b> Wall time of the independent second kernel (compile, export, nanoda check) '
        'against the number of declarations in the exported dependency closure, for the 487 Mathlib theorems of '
        'Tiers F–H (log–log). Every proof was accepted. Dashed line: median.</figcaption></figure>')
body_html = re.sub(r"<p><em>(Table \d+\..*?)</em></p>", r'<p class="cap"><em>\1</em></p>', body_html)
body_html = body_html.replace("<h2>References</h2>", '<h2>References</h2><div class="refs">') + "</div>"
body_html = body_html.replace("<p>{FIG1}</p>", FIG1).replace("<p>{FIG2}</p>", FIG2)
assert "{FIG" not in body_html

CSS = """
@page{size:A4;margin:19mm 17mm}
*{box-sizing:border-box}
body{font:10.4pt/1.48 Georgia,'Times New Roman',serif;color:#1a1a1a;margin:0;text-align:justify;hyphens:auto}
h1.title{font-size:17pt;text-align:center;line-height:1.25;margin:0 0 .45em}
.byline{text-align:center;font-size:10.5pt;margin-bottom:.3em;color:#333}
.abstract{font-size:9.5pt;margin:1em 1.6em 1.4em;color:#222;line-height:1.45}
.abstract p{margin:0}
h2{font-size:12pt;margin:1.35em 0 .4em;font-weight:bold;page-break-after:avoid}
h3{font-size:10.4pt;margin:1em 0 .3em;font-weight:bold;font-style:italic;page-break-after:avoid}
p{margin:.45em 0}
ol,ul{margin:.35em 0 .45em 1.2em;padding-left:.6em}
li{margin:.12em 0}
a{color:#333;text-decoration:none}
code{font:8.4pt 'DejaVu Sans Mono',Consolas,monospace;background:#f3f1ec;padding:.05em .25em;border-radius:3px}
pre{background:#f6f4ef;border:1px solid #e6e2db;border-radius:5px;padding:8px 10px;font-size:7.6pt;overflow:hidden;white-space:pre-wrap;page-break-inside:avoid}
pre code{background:none;padding:0;font-size:7.6pt}
table{border-collapse:collapse;margin:.8em auto .3em;font-size:8.6pt;page-break-inside:avoid;text-align:left}
th,td{border-bottom:1px solid #ddd;padding:3px 7px;vertical-align:top}
th{border-bottom:1.5px solid #555;font-weight:bold}
table code{font-size:7.8pt}
p.cap{font-size:8.8pt;color:#333;text-align:center;margin:.1em 0 .9em}
.refs p{text-align:left;font-size:9pt;margin:.3em 0;padding-left:1.6em;text-indent:-1.6em;word-break:break-word}
figure{margin:1.2em 0;text-align:center;page-break-inside:avoid}
figcaption{font-size:8.7pt;color:#333;margin-top:.5em;text-align:justify;line-height:1.4}
"""
html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>{CSS}</style></head><body>
<h1 class="title">{title}</h1>
<div class="byline">{dateline}</div>
<div class="abstract">{abstract_html}</div>
{body_html}
</body></html>"""
out_html = BUILD / "lean-humanizer-paper.html"
open(out_html, "w", encoding="utf-8").write(html)

chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
pdf = HERE / "lean-humanizer-paper.pdf"
subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf}", out_html.as_uri()], check=True, capture_output=True, timeout=180)
print("wrote", pdf, pdf.stat().st_size, "bytes")
