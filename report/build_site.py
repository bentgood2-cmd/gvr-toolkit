"""Render the docs/ Markdown set into a single self-contained browsable index.html."""
import re, markdown
from pathlib import Path
HERE = Path(__file__).resolve().parent

ORDER = ['README', 'QUOTIENT', 'CHANGELOG', 'ARCHITECTURE', 'BENCHMARKS', 'CONTRIBUTION', 'FINDINGS', 'FILE-INDEX']
TITLES = {'README': 'Overview', 'QUOTIENT': 'The Quotient', 'CHANGELOG': 'Narrative', 'ARCHITECTURE': 'Architecture',
          'BENCHMARKS': 'Benchmarks', 'CONTRIBUTION': 'Contribution', 'FINDINGS': 'Findings',
          'FILE-INDEX': 'File Index'}
md = markdown.Markdown(extensions=['tables', 'fenced_code', 'toc'])

sections, nav = [], []
for stem in ORDER:
    raw = open(HERE / 'docs' / f'{stem}.md').read()
    raw = re.sub(r'\]\(([A-Z\-]+)\.md\)', lambda m: f'](#{m.group(1).lower()})', raw)  # cross-links -> anchors
    md.reset()
    html = md.convert(raw)
    sid = stem.lower()
    sections.append(f'<section id="{sid}">\n{html}\n</section>')
    nav.append(f'<a href="#{sid}">{TITLES[stem]}</a>')

CSS = """
:root{--fg:#1a1a1a;--muted:#555;--bg:#fcfcfa;--line:#e3e3df;--accent:#8a5a2b;--code:#f4f2ee}
*{box-sizing:border-box}
body{margin:0;font:16px/1.65 -apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;color:var(--fg);background:var(--bg)}
#wrap{display:flex;max-width:1100px;margin:0 auto}
nav{position:sticky;top:0;align-self:flex-start;width:210px;padding:28px 16px;height:100vh;border-right:1px solid var(--line);font-size:14px}
nav b{display:block;font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);margin-bottom:12px}
nav a{display:block;color:var(--fg);text-decoration:none;padding:6px 10px;border-radius:6px;margin-bottom:2px}
nav a:hover{background:var(--code);color:var(--accent)}
main{flex:1;min-width:0;padding:40px 48px 120px;max-width:800px}
section{border-bottom:1px solid var(--line);padding-bottom:40px;margin-bottom:40px}
h1{font-size:30px;margin:.2em 0 .6em;line-height:1.2}
h2{font-size:22px;margin-top:1.8em;border-bottom:1px solid var(--line);padding-bottom:.3em}
h3{font-size:17px;margin-top:1.5em}
a{color:var(--accent)}
code{background:var(--code);padding:.12em .4em;border-radius:4px;font:13.5px/1.5 'SF Mono',Menlo,Consolas,monospace}
pre{background:var(--code);padding:16px;border-radius:8px;overflow:auto;border:1px solid var(--line)}
pre code{background:none;padding:0}
table{border-collapse:collapse;width:100%;margin:1.2em 0;font-size:14.5px}
th,td{border:1px solid var(--line);padding:8px 11px;text-align:left;vertical-align:top}
th{background:var(--code)}
blockquote{border-left:3px solid var(--accent);margin:1em 0;padding:.2em 1em;color:var(--muted)}
@media(max-width:720px){#wrap{flex-direction:column}nav{position:static;width:auto;height:auto;border-right:none;border-bottom:1px solid var(--line)}main{padding:24px}}
"""

html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Generate → Verify → Repair — Documentation</title>
<style>{CSS}</style></head><body><div id="wrap">
<nav><b>Contents</b>{''.join(nav)}</nav>
<main>{''.join(sections)}</main>
</div></body></html>"""

open(HERE / 'docs' / 'index.html', 'w').write(html)
print(f"wrote docs/index.html ({len(html)} bytes, {len(sections)} sections)")
