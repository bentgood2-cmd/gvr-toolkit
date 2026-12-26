"""Fill the generated blocks of neuralese-translator-paper.md from results.json, then render an A4 PDF (Chrome headless).

Generated blocks sit between <!-- KEY:BEGIN --> and <!-- KEY:END --> markers (or a bare <!-- KEY --> before the first run),
so tables and the prediction appendix are never typed by hand and rebuilding is idempotent.
Run compute_results.py and make_figures.py first. Modelled on papers/lean-humanizer/build_paper.py.
"""
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / "results.json"))
RD = R["rounds"]
MD = HERE / "neuralese-translator-paper.md"


def pct(v, d=2):
    return "—" if v is None else (f"{v['pct']:.{d}f}".rstrip("0").rstrip(".") if v["pct"] not in (0, 100) else f"{int(v['pct'])}")


def kn(v):
    return f"{v['k']:,}/{v['n']:,}"


def cell(v):
    return "—" if v is None else f"{pct(v)}% ({kn(v)})"


def table2():
    rows = [("A0", "M1", "given (chain)", RD["A0"]["lens"], RD["A0"]["coverage"], RD["A0"]["precision"], RD["A0"]["faults"]["random"], RD["A0"]["faults"]["clean"]),
            ("A1", "M2", "given (chain)", RD["A1"]["lens_all"], RD["A1"]["coverage"], RD["A1"]["precision"], RD["A1"]["faults"]["random"], RD["A1"]["faults"]["clean"]),
            ("A2", "M3", "discovered", None, RD["A2"]["m3"]["coverage"], RD["A2"]["m3"]["precision"], RD["A2"]["m3"]["faults"]["random"], RD["A2"]["m3"]["faults"]["clean"]),
            ("A2", "M2", "discovered", None, RD["A2"]["m2"]["coverage"], RD["A2"]["m2"]["precision"], RD["A2"]["m2"]["faults"]["random"], RD["A2"]["m2"]["faults"]["clean"]),
            ("A3", "M4", "grown (table)", None, RD["A3"]["coverage"], RD["A3"]["precision"], RD["A3"]["faults"]["random"], RD["A3"]["faults"]["clean"]),
            ("A4", "M5", "interchange", None, RD["A4"]["coverage"], RD["A4"]["precision"], RD["A4"]["faults"]["random"], RD["A4"]["faults"]["clean"])]
    for m in ("M2", "M3", "M4", "M5"):
        x = RD["A5"]["models"][m]["new"]
        rows.append(("A5", m, "as A1–A4 + transplant", None, x["coverage"], x["precision"], x["faults"]["random"], x["faults"]["clean"]))
    if "A6" in RD:
        a = RD["A6"]
        rows.append(("A6", "M6", "recursive interchange", None, a["coverage"], a["precision"], a["faults"]["random"], a["faults"]["clean"]))
    out = ["| Round | Model | Vocabulary | Logit lens top-1 | Coverage | Precision | Random faults rejected | Correct glosses rejected |",
           "|---|---|---|---|---|---|---|---|"]
    for rd, m, voc, lens, cov, prec, rnd, cln in rows:
        out.append(f"| {rd} | {m} | {voc} | {cell(lens)} | {cell(cov)} | {cell(prec)} | {pct(rnd)}% | {pct(cln)}% |")
    out.append("")
    out.append("*Table 2. Confirmatory translation results (held-out set of each round, run once; correctly answered problems). "
               "Coverage and precision as counts; fault rates over every step of every correctly answered problem. "
               "Verifier: substitution + prediction + intervention in A0; causal-only (substitution + intervention) in A1–A4; "
               "with transplant from A5. Lens accuracy was recorded only in A0–A1.*")
    return "\n".join(out)


def table3():
    M = RD["A5"]["models"]
    out = ["| Model | Verifier | Coverage | Precision | Correct glosses rejected | Random faults rejected | Off-by-one rejected |",
           "|---|---|---|---|---|---|---|"]
    for m in ("M2", "M3", "M4", "M5"):
        for v, name in (("old", "old"), ("new", "**new**")):
            x = M[m][v]
            out.append(f"| {m} | {name} | {cell(x['coverage'])} | {cell(x['precision'])} | {pct(x['faults']['clean'])}% | "
                       f"{pct(x['faults']['random'])}% | {pct(x['faults']['off_by_one'])}% |")
    out.append("")
    out.append("*Table 3. Old verifier (substitution + intervention) and new verifier (+ transplant) on the same held-out problems "
               "(held-out set 6, run once).*")
    return "\n".join(out)


FIG1 = ("![Figure 1](figs/coverage_precision.png)\n\n"
        "*Figure 1. (a) Coverage of GVR against the accuracy of the unverified logit lens, per model and round. On M2 the lens "
        "reads at chance while GVR still glosses almost every step. (b) Precision of accepted glosses; labels give correct/accepted "
        "where any gloss was wrong. Markers: observed rate; bars: Wilson 95% interval.*")
FIG2 = ("![Figure 2](figs/transplant.png)\n\n"
        "*Figure 2. The transplant test on the same held-out problems. (a) Correct glosses rejected; (b) coverage. "
        "Markers: observed rate; bars: Wilson 95% interval.*")


def tally():
    t = R["tally"]
    by = {}
    for p in R["predictions"]:
        by.setdefault(p["round"], [0, 0])[0 if p["verdict"] == "confirmed" else 1] += 1
    parts = ", ".join(f"{rd} {c}/{c + f}" for rd, (c, f) in by.items())
    fals = [p["id"] for p in R["predictions"] if p["verdict"] == "falsified"]
    return (f"Of {t['total']} pre-registered predictions, {t['confirmed']} were confirmed and {t['falsified']} falsified "
            f"(confirmed/total per round: {parts}). Falsified: {', '.join(fals) or 'none'}. "
            "Every verdict is computed from the raw results by a predicate written to match the pre-registration text.")


def short(o):
    if isinstance(o, dict) and {"k", "n", "pct"} <= set(o):
        return f"{kn(o)} ({pct(o)}%)"
    if isinstance(o, dict):
        return "; ".join(f"{k}: {short(v)}" for k, v in o.items())
    if isinstance(o, list):
        return ", ".join(short(v) for v in o)
    if isinstance(o, float):
        return f"{o:g}"
    return str(o).replace("|", "/")


def appendix_a():
    out = ["| ID | Round | Prediction | Observed | Verdict |", "|---|---|---|---|---|"]
    for p in R["predictions"]:
        obs = short(p["observed"])
        if len(obs) > 260:
            obs = obs[:257] + "…"
        out.append(f"| {p['id']} | {p['round']} | {p['text']} | {obs} | {p['verdict']} |")
    return "\n".join(out)


BLOCKS = dict(TABLE2=table2, TABLE3=table3, FIG1=lambda: FIG1, FIG2=lambda: FIG2, TALLY=tally, APPENDIX_A=appendix_a)


def fill(src):
    for key, fn in BLOCKS.items():
        block = f"<!-- {key}:BEGIN -->\n{fn()}\n<!-- {key}:END -->"
        if f"<!-- {key}:BEGIN -->" in src:
            src = re.sub(rf"<!-- {key}:BEGIN -->.*?<!-- {key}:END -->", lambda _: block, src, flags=re.S)
        else:
            src = src.replace(f"<!-- {key} -->", block)
    return src


src = fill(open(MD, encoding="utf-8").read())
open(MD, "w", encoding="utf-8").write(src)


# ---------- generated blocks in the project docs ----------
def headline():
    a5 = RD["A5"]; t = R["tally"]
    fr = [a5["models"][m]["new"]["faults"]["clean"]["pct"] for m in a5["models"]]
    s = (f"With the final verifier, {a5['accepted_new_total']:,} of {a5['accepted_new_total']:,} accepted glosses on four models were "
         f"correct, every planted wrong gloss was rejected, and {min(fr):g}–{max(fr):g}% of correct glosses were rejected. ")
    if "A6" in RD:
        a6 = RD["A6"]
        s += (f"On a chain of three arbitrary random tables (M6), recursive interchange read every latent and translation reached "
              f"{pct(a6['precision'])}% precision at {pct(a6['coverage'])}% coverage. ")
    if "A7" in RD:
        a7 = RD["A7"]
        s += (f"On the released CODI-Llama-3.2-1B (GSM8k), thoughts read a reference intermediate in {pct(a7['decodable_among_correct'])}% of "
              f"correctly answered problems, but {a7['single']['ok']['k']} of {a7['glosses']} such readings passed causal verification when one thought "
              f"was swapped and {pct(a7['carriers_res']['ok'])}% when every thought showing the value was swapped. ")
    if "A8" in RD:
        a8 = RD["A8"]
        s += (f"Patching latents from a minimally edited twin of the same problem instead reached the predicted answer for "
              f"{pct(a8['t_carriers']['implied'])}% of readings (all carriers) and {pct(a8['t_single']['implied'])}% (one thought): CODI uses those values, "
              f"stores them redundantly, and encodes them in a problem-dependent way. ")
    if "A9" in RD:
        a9 = RD["A9"]
        s += (f"A gold-free translator, verifying each gloss by twins inside its own problem, accepted {a9['accepted']} glosses on "
              f"{pct(a9['problems_with_accepted'])}% of correctly answered problems; {pct(a9['concept_precision'])}% of the scorable ones match a reference "
              f"solution step under the same edit. ")
    if "A10" in RD:
        b = RD["A10"]
        s += (f"Shared twins with invariance tests raised that to {pct(b['problems_tierC'])}% for causally verified glosses, all "
              f"{b['concept_precision_tierC']['n']} scorable ones matching a reference step, with {pct(b['identified'])}% identified up to algebraic equivalence. ")
    if "A11" in RD:
        b = RD["A11"]
        s += (f"Editing each occurrence of a number separately then identified {b['identified']['k']} of {b['identified']['n']} gloss units on a fresh set, but only "
              f"{pct(b['concept_precision_tierC'])}% of causally verified glosses matched a reference step; every miss we inspected was a valid route the reference does not take. ")
    if "A12" in RD:
        b = RD["A12"]
        s += (f"A replication on a fresh set restored reference-step precision to {b['concept_precision_tierC']['k']}/{b['concept_precision_tierC']['n']} with every unit identified; a route-validity judge "
              f"(false-positive rate {pct(b['route_control'])}% on refuted candidates) found all {b['route_misses']['n']} of its misses valid, too few to test. ")
    if "A13" in RD:
        b = RD["A13"]
        s += (f"Unchanged, the translator transferred to CODI-GPT2: {b['identified']['k']}/{b['identified']['n']} units identified, causal glosses on "
              f"{pct(b['problems_tierC'])}% of correct problems, and {b['route_misses']['k']} of {b['route_misses']['n']} reference misses route-valid against a control rate of "
              f"{pct(b['route_control'])}%. ")
    if "A14" in RD:
        b = RD["A14"]
        s += (f"Run on every problem without the gold-answer gate, it became a monitor: answers were right {pct(b['acc_with_unit'])}% of the time when it verified a thought "
              f"and {pct(b['acc_without_unit'])}% otherwise, and {pct(b['route_tierC_incorrect'])}% of the thoughts it verified on wrong answers were valid partial results. ")
    if "A15" in RD:
        b = RD["A15"]
        s += (f"With negative evidence the monitor's AUROC rose to {b['auroc_v2']:.2f}, and at equal reference-solution length a verified thought multiplied "
              f"the odds of a correct answer by {b['mh_verified_steps']['OR']:.1f} (95% CI {b['mh_verified_steps']['ci'][0]:.1f}–{b['mh_verified_steps']['ci'][1]:.1f}). ")
    if "A16" in RD:
        b, c = RD["A16"]["gpt2"], RD["A16"]["llama"]
        s += (f"On SVAMP, which has distractor numbers, {pct(b['distractor_units_wrong'])}% of the thoughts verified on CODI-GPT2's wrong answers used a number "
              f"the question never needed, against {pct(b['distractor_units_right'])}% on right answers ({pct(c['distractor_units_wrong'])}% against {pct(c['distractor_units_right'])}% on CODI-Llama). ")
    if "A17" in RD:
        b = RD["A17"]
        s += (f"A gold-free unit check for those numbers did not transfer to fresh problems (mismatches on {pct(b['mismatch_wrong'])}% of verified units on wrong answers "
              f"against {pct(b['mismatch_right'])}% on right ones). ")
    if "A18" in RD:
        b = RD["A18"]
        s += (f"Repaired with a dependency parser, it pointed the right way ({pct(b['mismatch_wrong'])}% against {pct(b['mismatch_right'])}%) but flagged too few thoughts to confirm. ")
    if "A19" in RD:
        b = RD["A19"]
        s += (f"With a WordNet category lexicon added, on the last fresh set it flagged {pct(b['mismatch_wrong'])}% of verified units on wrong answers and "
              f"{pct(b['mismatch_right'])}% on right ones. ")
    if "A20" in RD:
        b = RD["A20"]
        s += (f"An inserted irrelevant sentence flipped {pct(b['flip_rate'])}% of CODI-GPT2's solved GSM8k problems to wrong answers; its verified thoughts often took up "
              f"the inserted number, but the signals separated flipped from intact answers only weakly. ")
    if "A21" in RD:
        b = RD["A21"]
        s += (f"On a third released model trained by a different method (Coconut), the frozen translator identified {b['identified']['k']}/{b['identified']['n']} gloss units and "
              f"rejected every decoy, but the gold-free monitor did not transfer (AUROC {b['auroc_v2']:.2f}). ")
    if "A22" in RD:
        b = RD["A22"]
        s += (f"A monitor built for Coconut from positive evidence held on fresh problems: at equal solution length an explained thought multiplied the odds of a "
              f"correct answer by {b['mh_c1_steps']['OR']:.1f}, and with one lens feature its AUROC was {b['auroc_c2']:.2f}. ")
    if "A23" in RD:
        b = RD["A23"]
        s += (f"Run unchanged on SVAMP, out of distribution, that monitor held (AUROC {b['auroc_c2']:.2f} against {b['auroc_difficulty_occ']:.2f} for difficulty), and "
              f"{pct(b['distractor_wrong'])}% of Coconut's verified thoughts on wrong answers used a needless number, against {pct(b['distractor_right'])}% on right ones. ")
    if "A24" in RD:
        b = RD["A24"]; gr = b["gsm8k"]["repair_rf"]
        s += (f"On Coconut's last fresh problems the monitor held on both datasets, but answers could not be repaired from the thoughts: the right answer was in a thought "
              f"on only {pct(b['gsm8k']['gold_in_thoughts_wrong'])}% (GSM8k) and {pct(b['svamp']['gold_in_thoughts_wrong'])}% (SVAMP) of wrong answers, and answering with a verified "
              f"thought value broke {gr['r2w']} GSM8k answers and fixed {gr['w2r']}. ")
    if "A25" in RD:
        c_, d_ = RD["A25"]["coconut"], RD["A25"]["codi_gpt2"]
        s += (f"On fresh GSM-Plus text, answering only when the monitor found support raised accuracy from {pct(c_['accuracy'])}% to {pct(c_['acc_answered'])}% for Coconut "
              f"and from {pct(d_['accuracy'])}% to {pct(d_['acc_answered'])}% for CODI-GPT2 (on {pct(d_['coverage'])}% of items), but neither monitor flagged unanswerable questions. ")
    if "A26" in RD:
        b = RD["A26"]
        s += (f"Two toy models whose thoughts were made nearly isotropic with LeJEPA's SIGReg, one also with its lens trained to chance, were translated with "
              f"{b['m7']['precision']['k']:,} of {b['m7']['precision']['n']:,} and {b['m8']['precision']['k']:,} of {b['m8']['precision']['n']:,} accepted glosses correct; "
              f"a linear probe still read their thoughts, so isotropy hides nothing. ")
    if "A27" in RD:
        U = RD["A27"]["pooled"]["uniq"]
        s += (f"A26's one false acceptance came from a transplant decided by a single unlucky host; a uniqueness rule removes it, and on all eight toy models it matched the transplant verifier exactly "
              f"({U['correct']:,} of {U['acc']:,} accepted glosses correct). The two other scored errors since A26 were thoughts the model left uncomputed because a later multiplication by 0 erased them. ")
    if "A28" in RD:
        b = RD["A28"]
        s += (f"A fourth released model, CoLaR, trained by compressing written reasoning into latents, was translated with every gloss unit identified ({b['identified']['k']}/{b['identified']['n']}) "
              f"and every decoy rejected, and Coconut's monitor transferred to it (within-stratum AUROC {b['strat_c2']:.2f} against {b['strat_v2']:.2f} for CODI's); "
              f"only {pct(b['concept_precision_tierC'])}% of its verified glosses matched a reference result, because its thoughts also hold the question's numbers. ")
    if "A29" in RD:
        b = RD["A29"]
        s += (f"On SVAMP, CoLaR's verified thoughts on wrong answers used a needless number {pct(b['distractor_wrong'])}% of the time against {pct(b['distractor_right'])}% on right ones, "
              f"so the distractor finding holds on all four released models; an operand-aware concept measure reached {pct(b['concept_operand_aware'])}%, and selective answering gave "
              f"{pct(b['acc_answered'])}% accuracy against {pct(b['acc_abstained'])}% when abstaining. ")
    if "A30" in RD:
        b = RD["A30"]
        s += (f"Prompted to compress more reasoning into each thought, CoLaR lost accuracy ({pct(b['accuracy'])}% against {pct(b['speed2']['accuracy'])}%) and lens readability, but every gloss "
              f"unit was still identified and every decoy rejected; two predictions revised on a too-small development sample failed. ")
    if "A31" in RD:
        b = RD["A31"]
        s += (f"On CoLaR as well, the monitor did not flag unanswerable questions (AUROC {b['auroc_answerable_vs_ct']:.2f}), while selective answering on fresh GSM-Plus text gave "
              f"{pct(b['acc_answered'])}% accuracy against {pct(b['acc_abstained'])}% when abstaining. ")
    fals = ", ".join(p_["id"] for p_ in R["predictions"] if p_["verdict"] == "falsified")
    s += f"{t['confirmed']} of {t['total']} pre-registered predictions held; the {t['falsified']} falsified ones ({fals}) are reported as such."
    return s


def rounds_table():
    by = {}
    for p_ in R["predictions"]:
        by.setdefault(p_["round"], [0, 0])[0] += p_["verdict"] == "confirmed"; by[p_["round"]][1] += 1
    rows = [("A0", "M1", RD["A0"]["coverage"], RD["A0"]["precision"], RD["A0"]["faults"]["random"], RD["A0"]["faults"]["clean"]),
            ("A1", "M2", RD["A1"]["coverage"], RD["A1"]["precision"], RD["A1"]["faults"]["random"], RD["A1"]["faults"]["clean"]),
            ("A2", "M3", RD["A2"]["m3"]["coverage"], RD["A2"]["m3"]["precision"], RD["A2"]["m3"]["faults"]["random"], RD["A2"]["m3"]["faults"]["clean"]),
            ("A3", "M4", RD["A3"]["coverage"], RD["A3"]["precision"], RD["A3"]["faults"]["random"], RD["A3"]["faults"]["clean"]),
            ("A4", "M5", RD["A4"]["coverage"], RD["A4"]["precision"], RD["A4"]["faults"]["random"], RD["A4"]["faults"]["clean"])]
    for m in ("M2", "M3", "M4", "M5"):
        x = RD["A5"]["models"][m]["new"]; rows.append(("A5", m, x["coverage"], x["precision"], x["faults"]["random"], x["faults"]["clean"]))
    if "A6" in RD:
        a = RD["A6"]; rows.append(("A6", "M6", a["coverage"], a["precision"], a["faults"]["random"], a["faults"]["clean"]))
    if "A26" in RD:
        for m, tag in (("M7", "m7"), ("M8", "m8")):
            a = RD["A26"][tag]; rows.append(("A26", m, a["coverage"], a["precision"], a["faults"]["random"], a["faults"]["clean"]))
    out = ["| Round | Model | Coverage | Precision | Wrong glosses caught (random) | Correct glosses rejected | Predictions held |",
           "|---|---|---|---|---|---|---|"]
    seen = set()
    for rd, m, cov, prec, rnd, cln in rows:
        ph = f"{by[rd][0]}/{by[rd][1]}" if rd in by and rd not in seen else ""
        seen.add(rd)
        out.append(f"| {rd} | {m} | {cell(cov)} | {cell(prec)} | {pct(rnd)}% | {pct(cln)}% | {ph} |")
    return "\n".join(out)


ND = Path(os.environ.get("NEURALESE_DIR", HERE.parent.parent / "neuralese-translator"))
for path, blocks in ((ND / "README.md", dict(HEADLINE=headline, RESULTS=rounds_table)),
                     (ND / "docs" / "EVALUATION.md", dict(HEADLINE=headline, ROUNDS=rounds_table))):
    if path.exists():
        t_ = open(path, encoding="utf-8").read()
        for key, fn in blocks.items():
            t_ = re.sub(rf"<!-- {key}:BEGIN -->.*?<!-- {key}:END -->", lambda _: f"<!-- {key}:BEGIN -->\n{fn()}\n<!-- {key}:END -->", t_, flags=re.S)
        open(path, "w", encoding="utf-8").write(t_)
        print("filled", path)

# ---------- render ----------
BUILD = HERE / "build"
os.makedirs(BUILD / "figs", exist_ok=True)
for f in os.listdir(HERE / "figs"):
    shutil.copy(HERE / "figs" / f, BUILD / "figs" / f)
body_src = re.sub(r"<!--.*?-->", "", src, flags=re.S)
header, body = body_src.split("## 1. Introduction", 1)
body = "## 1. Introduction" + body
lines = header.strip().splitlines()
title = lines[0].lstrip("# ").strip()
dateline = lines[2].strip()
abstract_md = header.split("**Abstract.**", 1)[1].strip()
LIST_RE = re.compile(r"^\s*(?:[-*]|\d+\.)\s")


def normalize_lists(text):
    out, fenced, prev = [], False, ""
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and line.strip():
            n = len(line) - len(line.lstrip(" "))
            if 1 <= n <= 3:
                line = "    " + line.lstrip(" ")
            if LIST_RE.match(line) and prev.strip() and not LIST_RE.match(prev) and not prev.startswith("    "):
                out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


md = markdown.Markdown(extensions=["tables", "fenced_code"])
abstract_html = md.convert("**Abstract.** " + normalize_lists(abstract_md)); md.reset()
body_html = md.convert(normalize_lists(body))
body_html = re.sub(r"<p><em>((?:Table|Figure) \d+\..*?)</em></p>", r'<p class="cap"><em>\1</em></p>', body_html, flags=re.S)
body_html = re.sub(r'<p><img alt="(Figure \d+)" src="([^"]+)" /></p>', r'<figure><img src="\2" style="max-width:100%"></figure>', body_html)
body_html = body_html.replace("<h2>References</h2>", '<h2>References</h2><div class="refs">')
body_html = body_html.replace("<h2>Appendix A.", '</div><h2>Appendix A.', 1)

CSS = """
@page{size:A4;margin:19mm 17mm}
*{box-sizing:border-box}
body{font:10.4pt/1.48 Georgia,'Times New Roman',serif;color:#1a1a1a;margin:0;text-align:justify;hyphens:auto}
h1.title{font-size:17pt;text-align:center;line-height:1.25;margin:0 0 .45em}
.byline{text-align:center;font-size:10.5pt;margin-bottom:.3em;color:#333}
.abstract{font-size:9.5pt;margin:1em 1.6em 1.4em;color:#222;line-height:1.45}
.abstract p{margin:.3em 0}
h2{font-size:12pt;margin:1.35em 0 .4em;font-weight:bold;page-break-after:avoid}
h3{font-size:10.4pt;margin:1em 0 .3em;font-weight:bold;font-style:italic;page-break-after:avoid}
p{margin:.45em 0}
ol,ul{margin:.35em 0 .45em 1.2em;padding-left:.6em}
li{margin:.12em 0}
a{color:#333;text-decoration:none}
code{font:8.4pt 'DejaVu Sans Mono',Consolas,monospace;background:#f3f1ec;padding:.05em .25em;border-radius:3px}
table{border-collapse:collapse;margin:.8em auto .3em;font-size:8pt;page-break-inside:avoid;text-align:left}
th,td{border-bottom:1px solid #ddd;padding:3px 6px;vertical-align:top;hyphens:none;text-align:left}
td:last-child,th:last-child{white-space:nowrap}
th{border-bottom:1.5px solid #555;font-weight:bold}
table code{font-size:7.4pt}
p.cap{font-size:8.6pt;color:#333;text-align:justify;margin:.2em 0 .9em}
.refs p{text-align:left;font-size:9pt;margin:.3em 0;padding-left:1.6em;text-indent:-1.6em;word-break:break-word}
figure{margin:1.1em 0 .2em;text-align:center;page-break-inside:avoid}
"""
html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>
<style>{CSS}</style></head><body>
<h1 class="title">{title}</h1>
<div class="byline">{dateline}</div>
<div class="abstract">{abstract_html}</div>
{body_html}
</body></html>"""
out_html = BUILD / "neuralese-translator-paper.html"
open(out_html, "w", encoding="utf-8").write(html)
chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
pdf = HERE / "neuralese-translator-paper.pdf"
subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                f"--print-to-pdf={pdf}", out_html.as_uri()], check=True, capture_output=True, timeout=180)
print("wrote", pdf, pdf.stat().st_size, "bytes")
