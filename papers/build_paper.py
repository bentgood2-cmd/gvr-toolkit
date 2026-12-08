"""Render paper.md + figures into a single academic-style PDF (via Chrome headless)."""
import re, shutil, os, markdown
from pathlib import Path
HERE = Path(__file__).resolve().parent
BUILD = HERE / 'build'

os.makedirs(BUILD / "figs", exist_ok=True)
for f in ("quotient", "floor", "spectrum", "physics", "epi", "ethics", "vpvnp"):
    shutil.copy(HERE / "figs" / f"{f}.png", BUILD / "figs" / f"{f}.png")

src = open(HERE / "paper.md").read()
src = re.sub(r"<!--.*?-->", "", src, flags=re.S)
header, body = src.split("## 1. Introduction", 1)
body = "## 1. Introduction" + body

title = header.splitlines()[0].lstrip("# ").strip()
abstract_md = header.split("**Abstract.**", 1)[1].strip()

md = markdown.Markdown(extensions=["tables", "fenced_code"])
abstract_html = md.convert("**Abstract.** " + abstract_md); md.reset()
body_html = md.convert(body)

FIG1 = ('<figure><img src="figs/quotient.png" style="max-width:92%">'
        '<figcaption><b>Figure 1. One structure, two maps.</b> The candidate space <i>X</i> '
        'collapses under an equivalence ~ to a quotient of classes. Generation is a '
        '<i>section</i> — one representative per class — so the class count is a floor on what '
        'it must emit. Verification is a <i>labeling by invariants</i> — one value per class. '
        'The same quotient is read on the generator side as how few objects are genuinely '
        'distinct, and on the verifier side as how finely truth can be told apart.</figcaption></figure>')
FIG2 = ('<figure><div class="row">'
        '<img src="figs/floor.png"><img src="figs/spectrum.png"></div>'
        '<figcaption><b>Figure 2. The two floors meet.</b> (a) Generation floor: positional '
        'enumeration pays Bell(<i>n</i>), but the distinct multiset partitions collapse to <i>p</i>(<i>n</i>) in '
        'the all-equal case; enumerating representatives directly pays the floor, not the ceiling. '
        '(b) The oracle gradient as separability — how finely a domain\'s <i>computable</i> '
        'invariants separate the truth quotient. Code and physics have a reference (exact label); '
        'epidemiology\'s invariants merge distinct <i>R</i>₀; ethics has no truth label, only '
        'consistency; busy beaver\'s truth label exists but is not computably separable (hatched). '
        'Bar heights in (b) are schematic.'
        '</figcaption></figure>')
FIG3 = ('<figure><div class="row">'
        '<img src="figs/physics.png"><img src="figs/epi.png"><img src="figs/ethics.png"></div>'
        '<figcaption><b>Figure 3. Measured instances.</b> (a) Orbital-parameter recovery error vs '
        'observation noise (reference separates: exact, noise-limited). (b) Epidemiological '
        'forecasting under a partial oracle: a model fit to the early window (shaded) confidently '
        'forecasts a peak many times too large because the true process lies outside the model '
        'class. (c) With no ground truth, consistency invariants reject three of six candidate '
        'ethical frameworks.</figcaption></figure>')
FIG4 = ('<figure><img src="figs/vpvnp.png" style="max-width:100%">'
        '<figcaption><b>Figure 4. Testing the frame against VP ≠ VNP.</b> (a) Mean wrong candidates accepted '
        '(d = 4 coefficients, all of [−3, 3]<sup>4</sup> enumerated, 50 seeds) by five verifiers built from the same residuals: '
        'the unsigned sum of squares pins exactly as well as per-point signed equality, while the signed sum is the weakest — '
        'cancellation, not sign, is what merges classes. (b) Impossibility certificates for affine generators: no false '
        'certificate in 600 instances; the one blind spot, a rank-deficient basis with the target in span, is returned as '
        'undetermined. (c) Relation ablation and the candidate gate catch different specification defects (3 functions each).</figcaption></figure>')
body_html = body_html.replace("{FIG1}", FIG1).replace("{FIG2}", FIG2).replace("{FIG3}", FIG3).replace("{FIG4}", FIG4)

CSS = """
@page{size:A4;margin:20mm 18mm}
*{box-sizing:border-box}
body{font:10.6pt/1.5 Georgia,'Times New Roman',serif;color:#1a1a1a;margin:0;text-align:justify}
h1.title{font-size:19pt;text-align:center;line-height:1.25;margin:0 0 .5em;font-family:Georgia,serif}
.byline{text-align:center;font-size:11pt;margin-bottom:.3em}
.byline .aff{font-style:italic;color:#444;font-size:10pt}
.abstract{font-size:9.6pt;margin:1.1em 2.2em 1.6em;color:#222;line-height:1.45}
.abstract p{margin:0}
h2{font-size:12pt;margin:1.4em 0 .4em;font-weight:bold}
h3{font-size:10.6pt;margin:1.1em 0 .3em;font-weight:bold;font-style:italic}
p{margin:.5em 0}
a{color:#333;text-decoration:none}
code{font:9pt 'SF Mono',Consolas,monospace;background:#f3f1ec;padding:.05em .3em;border-radius:3px}
figure{margin:1.3em 0;text-align:center;page-break-inside:avoid}
figure img{max-width:100%;border:1px solid #eee;border-radius:4px}
.row{display:flex;gap:6px;justify-content:center;align-items:flex-start}
.row img{max-width:32%}
figcaption{font-size:8.8pt;color:#333;margin-top:.6em;text-align:justify;line-height:1.4}
table{border-collapse:collapse;width:100%;margin:1em 0;font-size:8.8pt;page-break-inside:avoid}
th,td{border:1px solid #ddd;padding:4px 7px;text-align:left;vertical-align:top}
th{background:#f3f1ec}
em{font-style:italic}
h2:has(+p), h2{page-break-after:avoid}
"""
html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>{CSS}</style></head><body>
<h1 class="title">{title}</h1>
<div class="byline"><b>Brett Goodwin</b><br><span class="aff">U-AIS Research Group</span></div>
<div class="abstract">{abstract_html}</div>
{body_html}
</body></html>"""
open(BUILD / "paper.html", "w").write(html)
print("wrote paper_build/paper.html", len(html), "bytes")
