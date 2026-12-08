"""Builds Study 8 checker prompts (one file per study) and the item index."""
import json
import study7 as S7, study3 as H
HEAD = """You are a physics checker working WITHOUT the answers. Below are problems, each followed by one or more
parameters. For each item (problem id and parameter), give the leading behaviour of the problem's answer as
that parameter tends to zero with all other symbols held fixed: an expression f in the problem's symbols such
that answer / f tends to 1. Prefer the simplest form, usually the answer of the simpler problem left when that
parameter vanishes. If the answer itself tends to zero or infinity, f may contain the parameter. If you cannot
determine it, write UNKNOWN.

Rules:
- Use no tools other than the single Read of this file. Do not run code.
- Expressions in Python/sympy syntax (** for powers; pi, sqrt, sin, cos, tan, asin, acos, atan, asinh, exp,
  log allowed), using only the problem's listed symbols. All symbols are positive reals; angles in radians.
- Your final message must be ONLY a JSON object mapping "<id>|<parameter>" to the expression string or
  "UNKNOWN", covering every item below, e.g. {"P01|M": "...", "P01|R": "UNKNOWN"}.

"""
items = {}
for tag in ('S3', 'S4', 'S6'):
    lines = [HEAD]
    for pr in S7.load():
        if pr['study'] != tag:
            continue
        S = S7.strategies(pr, H.lam(pr['ref'], pr['names']))
        pars = [lab.split('->')[0] for lab, _ in S['S2']]
        if not pars:
            continue
        mod = __import__({'S3': 'problems3', 'S4': 'problems4', 'S6': 'problems6'}[tag])
        text = {p[0]: p[1] for p in mod.P}[pr['pid']]
        syms = '; '.join(f"{s} = {pr['syms'][s][0]}" for s in pr['names'])
        lines.append(f"{pr['pid']}. {text}\n   Symbols: {syms}.\n   Parameters to take to zero: {', '.join(pars)}\n")
        for q in pars:
            items[f"{tag}:{pr['pid']}|{q}"] = dict(study=tag, pid=pr['pid'], param=q)
    open(f'/home/claude/study8_prompts/checker_{tag}.txt', 'w').write('\n'.join(lines))
json.dump(items, open('study8_items.json', 'w'), indent=1)
print(len(items), 'items')
