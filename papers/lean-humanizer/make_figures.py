"""Figures for lean-humanizer-paper.md, drawn from results.json (run compute_results.py first)."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "results.json")))
os.makedirs(os.path.join(HERE, "figs"), exist_ok=True)
BLUE, TEXT, TEXT2, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": TEXT2, "axes.labelcolor": TEXT,
                     "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False})
tiers = list("ABCDEFGH")
T = R["tiers"]


def interval_panel(ax, key, title, ylim, label_fmt, above=False):
    xs = range(len(tiers))
    for i, t in enumerate(tiers):
        v = T[t]["ops"]["M1"] if key == "M1" else T[t][key]
        lo, hi = v["ci"]
        ax.plot([i, i], [lo, hi], color=BLUE, lw=2, solid_capstyle="round", zorder=2)
        ax.plot(i, v["pct"], "o", ms=8, color=BLUE, mec="white", mew=2, zorder=3)
        if above:  # label over the interval's top, centred, so it cannot meet a neighbour
            ax.annotate(label_fmt(v), (i, hi), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=7, color=TEXT)
        else:
            ax.annotate(label_fmt(v), (i, v["pct"]), xytext=(7, -3), textcoords="offset points", ha="left", fontsize=7, color=TEXT)
    ax.set_xticks(list(xs)); ax.set_xticklabels([f"{t}\nv{T[t]['toolkit']}" for t in tiers], fontsize=7.5)
    ax.set_ylim(*ylim); ax.grid(axis="y", color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.set_title(title, fontsize=9.5, color=TEXT, loc="left")


fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 2.9), dpi=200)
interval_panel(a, "M1", "(a) Planted formula faults (M1) caught, %", (0, 112), lambda v: f"{v['pct']:.0f}")
a.set_ylabel("% of applicable theorems")
interval_panel(b, "false_reject", "(b) Honest narrations rejected, %", (0, 4.5), lambda v: f"{v['k']}/{v['n']}", above=True)
fig.text(0.5, -0.02, "Held-out tier and frozen toolkit version. Dots: observed rate; bars: Wilson 95% interval.", ha="center", fontsize=7.5, color=TEXT2)
fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "tiers.png"), bbox_inches="tight"); plt.close(fig)

pts = [p for t in "FGH" for p in T[t]["second_kernel_points"]]
fig, ax = plt.subplots(figsize=(5.2, 3.1), dpi=200)
ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=14, color=BLUE, edgecolor="white", linewidth=0.6, zorder=3)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Declarations in the exported dependency closure"); ax.set_ylabel("Second-kernel wall time, s")
ax.grid(color=GRID, lw=0.8, which="major"); ax.set_axisbelow(True)
med = sorted(p[1] for p in pts)[len(pts) // 2]
ax.axhline(med, color=TEXT2, lw=1, ls=(0, (3, 3)), zorder=1)
ax.annotate(f"median {med:.1f} s", (min(p[0] for p in pts), med), xytext=(4, 4), textcoords="offset points", fontsize=7.5, color=TEXT2)
ax.set_title(f"Independent re-check cost on {len(pts)} Mathlib theorems (Tiers F–H)", fontsize=9.5, color=TEXT, loc="left")
fig.tight_layout(); fig.savefig(os.path.join(HERE, "figs", "second_kernel.png"), bbox_inches="tight"); plt.close(fig)
print("figures written:", len(pts), "kernel points; median", round(med, 2))
