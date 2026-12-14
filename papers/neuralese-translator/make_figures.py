"""Figures for neuralese-translator-paper.md, drawn from results.json (run compute_results.py first).
Palette: reference categorical slots 1 (blue) and 2 (orange), validated (CVD ΔE 26.6); orange is below 3:1 contrast on white,
so every orange mark is direct-labelled and uses a distinct marker shape."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json")))
os.makedirs(os.path.join(HERE, "figs"), exist_ok=True)
BLUE, ORANGE, TEXT, TEXT2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT,
                     "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False})
RD = R["rounds"]


def dot(ax, x, v, color, marker="o", label=None, above=True, fmt=None):
    lo, hi = v["ci"]
    ax.plot([x, x], [lo, hi], color=color, lw=2, solid_capstyle="round", zorder=2)
    ax.plot(x, v["pct"], marker, ms=8 if marker == "o" else 7, color=color, mec="white", mew=2, zorder=3)
    if fmt:
        y, dy, va = (hi, 4, "bottom") if above else (lo, -4, "top")
        ax.annotate(fmt(v), (x, y), xytext=(0, dy), textcoords="offset points", ha="center", va=va, fontsize=7, color=TEXT)


# ---------- Figure 1: what the logit lens reads vs what GVR verifies, per confirmatory condition ----------
conds = [("M1\nA0", RD["A0"]["lens"], RD["A0"]["coverage"], RD["A0"]["precision"]),
         ("M2\nA1", RD["A1"]["lens_all"], RD["A1"]["coverage"], RD["A1"]["precision"]),
         ("M3\nA2", None, RD["A2"]["m3"]["coverage"], RD["A2"]["m3"]["precision"]),
         ("M4\nA3", None, RD["A3"]["coverage"], RD["A3"]["precision"]),
         ("M5\nA4", None, RD["A4"]["coverage"], RD["A4"]["precision"])]
for m in ("M2", "M3", "M4", "M5"):
    conds.append((f"{m}\nA5", None, RD["A5"]["models"][m]["new"]["coverage"], RD["A5"]["models"][m]["new"]["precision"]))
if "A6" in RD:
    conds.append(("M6\nA6", None, RD["A6"]["coverage"], RD["A6"]["precision"]))

fig, (a, b) = plt.subplots(1, 2, figsize=(7.6, 3.0), dpi=200, gridspec_kw=dict(width_ratios=[1, 1]))
for i, (lab, lens, cov, prec) in enumerate(conds):
    dot(a, i, cov, BLUE)
    dot(b, i, prec, BLUE, fmt=lambda v: f"{v['k']:,}/{v['n']:,}" if v['k'] != v['n'] else "all", above=False)
    if lens is not None:
        dot(a, i, lens, ORANGE, marker="s", fmt=lambda v: f"lens {v['pct']:.2f}%" if v['pct'] < 1 else f"lens {v['pct']:.0f}%", above=v_above if (v_above := lens["pct"] < 50) else False)
for ax, title, ylim in ((a, "(a) Coverage: steps glossed and verified, %", (-5, 112)), (b, "(b) Precision of accepted glosses, %", (98.6, 100.25))):
    ax.set_xticks(range(len(conds))); ax.set_xticklabels([c[0] for c in conds], fontsize=6.5)
    ax.set_ylim(*ylim); ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_title(title, fontsize=9, color=TEXT, loc="left")
a.plot([], [], "o", color=BLUE, mec="white", mew=2, ms=7, label="GVR coverage")
a.plot([], [], "s", color=ORANGE, mec="white", mew=2, ms=7, label="logit-lens top-1 accuracy")
a.legend(loc="center right", fontsize=7, frameon=False)
fig.text(0.5, -0.03, "Model and round (held-out set, run once). Markers: observed rate; bars: Wilson 95% interval. "
         "(b) labels: correct/accepted, 'all' = none wrong.", ha="center", fontsize=7, color=TEXT2)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "coverage_precision.png"), bbox_inches="tight"); plt.close(fig)

# ---------- Figure 2: old (substitution + intervention) vs new (transplant) verifier, same items (A5) ----------
M = RD["A5"]["models"]; ms = ["M2", "M3", "M4", "M5"]
fig, (a, b) = plt.subplots(1, 2, figsize=(7.6, 2.9), dpi=200)
for i, m in enumerate(ms):
    dot(a, i - 0.13, M[m]["old"]["faults"]["clean"], ORANGE, marker="s", fmt=lambda v: f"{v['pct']:.2f}")
    dot(a, i + 0.13, M[m]["new"]["faults"]["clean"], BLUE, fmt=lambda v: f"{v['pct']:.2f}")
    dot(b, i - 0.13, M[m]["old"]["coverage"], ORANGE, marker="s", fmt=lambda v: f"{v['pct']:.1f}", above=False)
    dot(b, i + 0.13, M[m]["new"]["coverage"], BLUE, fmt=lambda v: f"{v['pct']:.1f}")
a.set_title("(a) Correct glosses rejected, %", fontsize=9, color=TEXT, loc="left"); a.set_ylim(-0.4, 3.6)
b.set_title("(b) Coverage, %", fontsize=9, color=TEXT, loc="left"); b.set_ylim(95.5, 100.6)
for ax in (a, b):
    ax.set_xticks(range(len(ms))); ax.set_xticklabels(ms); ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
a.plot([], [], "s", color=ORANGE, mec="white", mew=2, ms=7, label="old: substitution + intervention")
a.plot([], [], "o", color=BLUE, mec="white", mew=2, ms=7, label="new: + transplant")
a.legend(loc="upper left", fontsize=7, frameon=False)
fig.text(0.5, -0.03, "Held-out set 6, same problems for both verifiers. Markers: observed rate; bars: Wilson 95% interval.",
         ha="center", fontsize=7, color=TEXT2)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "transplant.png"), bbox_inches="tight"); plt.close(fig)
print("figures written:", len(conds), "conditions")
