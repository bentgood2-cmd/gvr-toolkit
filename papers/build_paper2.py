"""Render paper2.md + the two charts into an academic PDF (Chrome headless)."""
import re, shutil, os, markdown
from pathlib import Path
HERE = Path(__file__).resolve().parent
BUILD = HERE / 'build2'

os.makedirs(BUILD / "figs", exist_ok=True)
for f in ("bell", "speedup"):
    shutil.copy(HERE.parent / "report" / "docs" / "figs" / f"{f}.png", BUILD / "figs" / f"{f}.png")

src = open(HERE / "paper2.md").read()
src = re.sub(r"<!--.*?-->", "", src, flags=re.S)
header, body = src.split("## 1. Introduction", 1)
body = "## 1. Introduction" + body
title = header.splitlines()[0].lstrip("# ").strip()
abstract_md = header.split("**Abstract.**", 1)[1].strip()

md = markdown.Markdown(extensions=["tables", "fenced_code"])
abstract_html = md.convert("**Abstract.** " + abstract_md); md.reset()
body_html = md.convert(body)

FIG1 = ('<figure><img src="figs/bell.png" style="max-width:70%">'
        '<figcaption><b>Figure 1. Work avoided.</b> Deduplicating the positional stream '
        'generates Bell(<i>n</i>) partitions to keep only ~<i>p</i>(<i>n</i>) distinct ones; '
        'at <i>n</i>=12 that is 4.2M generated for 77 kept (log scale).</figcaption></figure>')
FIG2 = ('<figure><img src="figs/speedup.png" style="max-width:74%">'
        '<figcaption><b>Figure 2. Output-sensitive speedup.</b> Direct generator vs '
        'generate-and-filter on all-equal inputs [0]*<i>n</i> (log scale). The ratio grows '
        'with <i>n</i>, exceeding 10<sup>4</sup> at <i>n</i>=12 (12.3 s vs &lt;1 ms).</figcaption></figure>')
body_html = body_html.replace("{FIG1}", FIG1).replace("{FIG2}", FIG2)

CSS = """
@page{size:A4;margin:20mm 18mm}
*{box-sizing:border-box}
body{font:10.6pt/1.5 Georgia,'Times New Roman',serif;color:#1a1a1a;margin:0;text-align:justify}
h1.title{font-size:18pt;text-align:center;line-height:1.25;margin:0 0 .5em}
.byline{text-align:center;font-size:11pt;margin-bottom:.3em}
.byline .aff{font-style:italic;color:#444;font-size:10pt}
.abstract{font-size:9.6pt;margin:1.1em 2em 1.6em;color:#222;line-height:1.45}
.abstract p{margin:0}
h2{font-size:12pt;margin:1.4em 0 .4em;font-weight:bold}
h3{font-size:10.6pt;margin:1.1em 0 .3em;font-weight:bold;font-style:italic}
p{margin:.5em 0}
a{color:#333;text-decoration:none}
code{font:8.6pt 'SF Mono',Consolas,monospace;background:#f3f1ec;padding:.05em .3em;border-radius:3px}
pre{background:#f6f4ef;border:1px solid #e6e2db;border-radius:5px;padding:9px 11px;font-size:8.4pt;overflow:hidden;white-space:pre-wrap;page-break-inside:avoid}
pre code{background:none;padding:0}
figure{margin:1.3em 0;text-align:center;page-break-inside:avoid}
figure img{border:1px solid #eee;border-radius:4px}
figcaption{font-size:8.8pt;color:#333;margin-top:.6em;text-align:justify;line-height:1.4}
em,i{font-style:italic}
h2{page-break-after:avoid}
"""
html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>{CSS}</style></head><body>
<h1 class="title">{title}</h1>
<div class="byline"><b>Brett Goodwin</b><br><span class="aff">U-AIS Research Group</span></div>
<div class="abstract">{abstract_html}</div>
{body_html}
</body></html>"""
open(BUILD / "paper2.html", "w").write(html)
print("wrote paper2_build/paper2.html", len(html), "bytes")
