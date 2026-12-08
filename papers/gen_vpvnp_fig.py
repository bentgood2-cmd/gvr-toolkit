"""Figure for the 0.2.0 study (VP != VNP consequences), drawn from the raw results JSON.
Writes papers/figs/vpvnp.png and report/docs/figs/vpvnp.png."""
import json, os, shutil
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "gvr-toolkit" / "experiments" / "vpvnp" / "results"
plt.rcParams.update({"font.size": 9, "font.family": "serif", "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 200, "savefig.bbox": "tight"})
GREEN, AMBER, ORANGE, GREY, INK, BLUE = "#2f7d5b", "#c98a16", "#c4611f", "#b9b4ab", "#222", "#2f5d7d"

c3 = json.load(open(RES / "c3.json"))["part1"]
c4 = json.load(open(RES / "c4.json"))["summary"]["by_kind"]
c5 = json.load(open(RES / "c5.json"))["summary"]

fig, axs = plt.subplots(1, 3, figsize=(11.0, 3.0), gridspec_kw={"wspace": 0.42, "width_ratios": [1.35, 1, 1]})

# (a) wrong candidates accepted, d=4
ax = axs[0]
names = ["V_eq", "V_sq", "V_abs", "V_vote", "V_sum"]
labels = ["each r=0\n(signed)", "Σr²=0\n(unsigned)", "|f| match", "majority\nvote", "Σr=0\n(signed sum)"]
cols = [GREEN, GREEN, AMBER, AMBER, ORANGE]
for off, m, alpha in ((-0.2, 5, 0.55), (0.2, 8, 1.0)):
    ax.bar([i + off for i in range(5)], [c3[f"d4_m{m}"][n]["mean"] for n in names], 0.38,
           color=cols, alpha=alpha)
for i, n in enumerate(names):
    if c3["d4_m8"][n]["mean"] == 0 and c3["d4_m5"][n]["mean"] == 0:
        ax.text(i, 0.12, "0", ha="center", fontsize=8, color=GREEN)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=GREY, alpha=0.55, label="m = 5 points"), Patch(color=GREY, label="m = 8 points")],
          fontsize=7, frameon=False)
ax.set_xticks(range(5)); ax.set_xticklabels(labels, fontsize=7)
ax.set_ylabel("wrong candidates accepted (mean)")
ax.set_title("(a) Sign is not the variable (d = 4)", fontsize=9.5, color=INK)

# (b) certificates by class
ax = axs[1]
kinds = [("out_of_span", "out of\nspan"), ("outside_box", "outside\nbox"), ("fractional", "needs\nfraction"),
         ("rank_deficient_outside_box", "rank-def.\nin span")]
vals = [(c4[f"k3_{k}"]["certified"] + c4[f"k5_{k}"]["certified"]) /
        (c4[f"k3_{k}"]["impossible"] + c4[f"k5_{k}"]["impossible"]) for k, _ in kinds]
ax.bar(range(4), vals, 0.6, color=[GREEN, GREEN, GREEN, GREY])
for i, v in enumerate(vals):
    ax.text(i, v + 0.03, f"{v:.0%}", ha="center", fontsize=8)
ax.set_xticks(range(4)); ax.set_xticklabels([l for _, l in kinds], fontsize=7)
ax.set_ylim(0, 1.15); ax.set_ylabel("impossible instances certified")
ax.set_title("(b) Impossibility: 0 false of 600", fontsize=9.5, color=INK)

# (c) spec gate vs candidate gate
ax = axs[2]
cls = [("vacuous", "vacuous\nrelation", "spec_gate_localizes"), ("weak_sampler", "weak\nsampler", "spec_gate_flags"),
       ("weaker_property", "weaker\nproperty", "spec_gate_flags")]
ax.bar([i - 0.2 for i in range(3)], [c5[k]["cand_gate_detects"] for k, _, _ in cls], 0.38, color=BLUE, label="candidate gate")
ax.bar([i + 0.2 for i in range(3)], [c5[k][f] for k, _, f in cls], 0.38, color=AMBER, label="relation ablation")
ax.set_xticks(range(3)); ax.set_xticklabels([l for _, l, _ in cls], fontsize=7)
ax.set_ylim(0, 3.6); ax.set_yticks([0, 1, 2, 3]); ax.set_ylabel("defects caught (of 3)")
ax.set_title("(c) Complementary gates", fontsize=9.5, color=INK)
ax.legend(fontsize=7, frameon=False, loc="upper right")

out = ROOT / "papers" / "figs" / "vpvnp.png"
fig.savefig(out, facecolor="white"); plt.close(fig)
shutil.copy(out, ROOT / "report" / "docs" / "figs" / "vpvnp.png")
print("wrote", out)
