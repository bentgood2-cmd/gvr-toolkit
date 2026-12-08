"""Compile the docs/ Markdown + generated charts into one print-ready HTML for Chrome->PDF."""
import re, markdown, datetime

ORDER = ['README', 'CHANGELOG', 'ARCHITECTURE', 'BENCHMARKS', 'CONTRIBUTION', 'FINDINGS', 'FILE-INDEX']
md = markdown.Markdown(extensions=['tables', 'fenced_code'])

def fig(name, cap):
    return f'<figure><img src="figs/{name}.png" alt="{cap}"><figcaption>{cap}</figcaption></figure>'

# charts to append into specific sections
FIGS = {
 'BENCHMARKS': [fig('quixbugs', 'Figure 1. On QuixBugs the generator sets the ceiling: blind mutation ~22%, Claude-as-model 100%.'),
                fig('exactly_n', 'Figure 2. exactly_n optimization on count-heavy input; my second attempt (mine2) matches upstream via the C-offload skip.'),
                fig('realbug', 'Figure 3. Real-bug benchmark: v2 detection roughly tripled the reproduced set, and full-class verification corrected a reported 5/5 to the true 3/5, then 8/8 once fixes were complete.')],
 'CONTRIBUTION': [fig('speedup', 'Figure 4. distinct=True: the direct multiset generator vs generate-and-filter (log scale); ~15,000× at [0]*12.'),
                  fig('bell', 'Figure 5. Why it matters — the filter generates Bell(n) partitions to keep only ~p(n) distinct ones.')],
 'FINDINGS': [fig('verifier_bugs', 'Figure 6. Nearly every real finding came from catching a verifier bug — most of them mine.')],
}

sections = []
for stem in ORDER:
    raw = open(f'/home/claude/docs/{stem}.md').read()
    raw = re.sub(r'\]\(([A-Z\-]+)\.md\)', lambda m: f'](#{m.group(1).lower()})', raw)
    md.reset()
    html = md.convert(raw)
    extra = ''.join(FIGS.get(stem, []))
    sections.append(f'<section id="{stem.lower()}">\n{html}\n{extra}\n</section>')

today = datetime.date.today().strftime('%B %d, %Y')
CSS = """
@page{size:A4;margin:17mm 15mm}
*{box-sizing:border-box}
body{font:11pt/1.55 -apple-system,'Segoe UI',Helvetica,Arial,sans-serif;color:#1a1a1a;margin:0}
h1{font-size:21pt;line-height:1.15;margin:.1em 0 .5em;color:#111}
h2{font-size:15pt;margin:1.3em 0 .5em;border-bottom:1px solid #ddd;padding-bottom:.25em;color:#8a5a2b}
h3{font-size:12.5pt;margin:1.1em 0 .4em}
a{color:#8a5a2b;text-decoration:none}
code{background:#f4f2ee;padding:.1em .35em;border-radius:3px;font:9.5pt 'SF Mono',Menlo,Consolas,monospace}
pre{background:#f4f2ee;padding:11px 13px;border-radius:6px;border:1px solid #e3e3df;overflow:hidden;font-size:9pt;page-break-inside:avoid;white-space:pre-wrap;word-break:break-word}
pre code{background:none;padding:0;font-size:9pt}
table{border-collapse:collapse;width:100%;margin:1em 0;font-size:9.5pt;page-break-inside:avoid}
th,td{border:1px solid #ddd;padding:5px 8px;text-align:left;vertical-align:top}
th{background:#f4f2ee}
blockquote{border-left:3px solid #8a5a2b;margin:1em 0;padding:.1em 1em;color:#555}
figure{margin:1.4em 0;page-break-inside:avoid;text-align:center}
figure img{max-width:100%;border:1px solid #eee;border-radius:6px}
figcaption{font-size:9pt;color:#555;margin-top:.5em;text-align:left;font-style:italic}
section{page-break-before:always}
section#readme{page-break-before:avoid}
h2,h3{page-break-after:avoid}
#cover{height:247mm;display:flex;flex-direction:column;justify-content:center;page-break-after:always}
#cover .t{font-size:30pt;font-weight:700;line-height:1.1;color:#111}
#cover .s{font-size:14pt;color:#8a5a2b;margin-top:.6em}
#cover .m{font-size:10.5pt;color:#555;margin-top:2.2em;max-width:150mm}
#cover .d{font-size:10pt;color:#888;margin-top:1.4em}
ul,ol{padding-left:1.3em}
li{margin:.2em 0}
"""
html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Generate to Verify to Repair</title><style>{CSS}</style></head><body>
<div id="cover">
  <div class="t">Generate&nbsp;→&nbsp;Verify&nbsp;→&nbsp;Repair</div>
  <div class="s">From machine-code self-modeling to a real open-source contribution</div>
  <div class="m">A research codebase tracing one idea end to end: a program can reliably improve
  code only when it can check the result against a real oracle — and the oracle, not the
  generator, is the hard part. This report compiles the architecture, benchmarks, the
  more-itertools contribution, and the honest findings, with charts from the measured results.</div>
  <div class="d">{today}</div>
</div>
{''.join(sections)}
</body></html>"""
open('/home/claude/docs/index_print.html', 'w').write(html)
print('wrote docs/index_print.html', len(html), 'bytes')
