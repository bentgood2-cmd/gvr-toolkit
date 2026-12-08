"""Figures for the quotient-spine paper, from measured results + exact combinatorics."""
import os, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle, Rectangle
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

os.makedirs(HERE / "figs", exist_ok=True)
plt.rcParams.update({"font.size": 10, "font.family": "serif", "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 200, "savefig.bbox": "tight"})
GREEN, AMBER, ORANGE, GREY, INK = "#2f7d5b", "#c98a16", "#c4611f", "#b9b4ab", "#222"
BLUE = "#2f5d7d"

def save(fig, n): fig.savefig(HERE / "figs" / f"{n}.png", facecolor="white"); plt.close(fig)

# ======================================================================
# Fig 1: the quotient schematic -- one structure, two maps out of it
# ======================================================================
fig, ax = plt.subplots(figsize=(6.8, 2.9))
ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")
classcol = [GREEN, AMBER, BLUE]

# --- left: candidate space X, points colored by class ---
ax.add_patch(Rectangle((0.2, 0.6), 2.6, 3.8, fill=False, ec=GREY, lw=1.4))
ax.text(1.5, 4.6, "candidate space  $X$", ha="center", fontsize=9, color=INK)
rng = np.random.default_rng(3)
pts = {0: [(0.8,1.3),(1.3,1.8),(0.9,2.4),(1.5,1.2)],
       1: [(2.1,1.5),(2.4,2.3),(1.9,3.1),(2.3,3.6)],
       2: [(1.0,3.4),(1.4,3.9),(0.7,3.0)]}
for c, ps in pts.items():
    for (x, y) in ps:
        ax.add_patch(Circle((x, y), 0.12, color=classcol[c]))

# --- middle: quotient X/~ as three class-tokens ---
cx = 5.0
ax.text(cx, 4.6, "quotient  $X/\\!\\sim$", ha="center", fontsize=9, color=INK)
cys = [1.4, 2.5, 3.6]
for c, y in zip(range(3), cys):
    ax.add_patch(Circle((cx, y), 0.28, color=classcol[c]))
    ax.text(cx, y, f"$[{c+1}]$", ha="center", va="center", color="white", fontsize=8, fontweight="bold")
# collapse arrow
ax.add_patch(FancyArrowPatch((2.95, 2.5), (cx-0.5, 2.5), arrowstyle="-|>",
             mutation_scale=14, color=GREY, lw=1.3))
ax.text((2.95+cx-0.5)/2, 2.8, "quotient by $\\sim$", ha="center", fontsize=7.5, color=GREY, style="italic")

# --- right/top: generation = section (one representative per class) ---
gx = 8.7
ax.text(gx, 4.6, "generation", ha="center", fontsize=9, color=GREEN, fontweight="bold")
for c, y in zip(range(3), [3.9, 3.4, 2.9]):
    ax.add_patch(Circle((gx, y), 0.12, color=classcol[c]))
ax.add_patch(FancyArrowPatch((cx+0.5, 3.3), (gx-0.45, 3.4), arrowstyle="-|>",
             mutation_scale=13, color=GREEN, lw=1.3))
ax.text((cx+gx)/2+0.1, 3.75, "section: one rep /class", ha="center", fontsize=7, color=GREEN, style="italic")
ax.text(gx, 2.55, "floor $=|X/\\!\\sim|$", ha="center", fontsize=7.5, color=GREEN)

# --- right/bottom: verification = labeling by invariants ---
ax.text(gx, 1.95, "verification", ha="center", fontsize=9, color=ORANGE, fontweight="bold")
for c, y, lab in zip(range(3), [1.5, 1.0, 0.5], ["$v{=}a$","$v{=}b$","$v{=}c$"]):
    ax.text(gx, y, lab, ha="center", va="center", fontsize=7.5, color=classcol[c])
ax.add_patch(FancyArrowPatch((cx+0.5, 1.7), (gx-0.55, 1.2), arrowstyle="-|>",
             mutation_scale=13, color=ORANGE, lw=1.3))
ax.text((cx+gx)/2+0.1, 1.15, "invariant: one label /class", ha="center", fontsize=7, color=ORANGE, style="italic")
ax.set_title("One equivalence structure; generation and verification are two maps out of its quotient",
             fontsize=9.5, color=INK)
save(fig, "quotient")

# ======================================================================
# Fig 2a: generation floor -- Bell(n) ceiling vs p(n) floor (exact)
# ======================================================================
def bell(N):
    row = [1]
    bells = [1]
    for _ in range(N):
        nr = [row[-1]]
        for x in row:
            nr.append(nr[-1] + x)
        row = nr
        bells.append(row[0])
    return bells
def pf(N):
    p = [1] + [0]*N
    for k in range(1, N+1):
        for s in range(k, N+1):
            p[s] += p[s-k]
    return p
ns = np.arange(1, 13)
B = np.array(bell(12))[1:13]
P = np.array(pf(12))[1:13]
fig, ax = plt.subplots(figsize=(3.5, 2.8))
ax.semilogy(ns, B, "o-", color=GREY, lw=1.8, label="Bell($n$)  ceiling")
ax.semilogy(ns, P, "s-", color=GREEN, lw=1.8, label="$p(n)$  floor")
ax.fill_between(ns, P, B, color=GREEN, alpha=0.08)
ax.set_xlabel("$n$"); ax.set_ylabel("count (log)")
ax.set_title("(a) generation floor:\nBell($n$) $\\to$ $p(n)$", fontsize=9)
ax.legend(frameon=False, fontsize=7.5); ax.grid(alpha=0.25, which="both")
save(fig, "floor")

# ======================================================================
# Fig 2b: separability spectrum -- how finely computable invariants
#          separate the truth quotient, across the gradient
# ======================================================================
doms = ["code", "physics", "epi", "ethics", "busy\nbeaver"]
sep = [1.0, 1.0, 0.42, 0.0, 0.0]          # computable separation of truth
cols = [GREEN, GREEN, AMBER, ORANGE, "#7a2f2f"]
notes = ["reference\n= label", "reference\n(cons. only\npartial)", "merges\n$R_0$", "no label\n(reject only)", "label exists,\nnot computable"]
fig, ax = plt.subplots(figsize=(3.6, 2.8))
x = np.arange(5)
bars = ax.bar(x, [s if s > 0 else 0.06 for s in sep], color=cols, width=0.68,
              edgecolor="white")
# mark the two zero/absent cases distinctly
bars[3].set_hatch("////"); bars[3].set_alpha(0.55)
bars[4].set_hatch("xxxx"); bars[4].set_alpha(0.75)
for xi, s, nt in zip(x, sep, notes):
    ax.text(xi, (s if s > 0 else 0.06) + 0.04, nt, ha="center", va="bottom", fontsize=6.3, color=INK)
ax.set_xticks(x); ax.set_xticklabels(doms, fontsize=7.5)
ax.set_ylim(0, 1.25); ax.set_yticks([0, 0.5, 1.0])
ax.set_ylabel("computable separation\nof truth quotient", fontsize=8)
ax.set_title("(b) oracle gradient = separability", fontsize=9)
ax.grid(alpha=0.2, axis="y")
save(fig, "spectrum")

# ======================================================================
# Fig 3a: physics parameter recovery error vs observation noise (measured)
# ======================================================================
sig = np.array([1e-3, 1e-2, 5e-2]); gm = np.array([2.41e-4, 2.41e-3, 1.21e-2]); vy = np.array([1.37e-4, 1.37e-3, 6.85e-3])
fig, ax = plt.subplots(figsize=(3.5, 2.8))
ax.loglog(sig, gm, "o-", color=GREEN, lw=1.8, label="GM")
ax.loglog(sig, vy, "s-", color=AMBER, lw=1.8, label="v$_{y0}$")
ax.set_xlabel("observation noise $\\sigma$"); ax.set_ylabel("relative recovery error")
ax.set_title("(a) complete oracle: exact,\nnoise-limited recovery", fontsize=9)
ax.legend(frameon=False, fontsize=8); ax.grid(alpha=0.25, which="both")
save(fig, "physics")

# ======================================================================
# Fig 3b: epidemiology misspecification (true process outside model class)
# ======================================================================
N = 1_000_000
def inc_tv(days=160):
    def rhs(t, y):
        S, I, C = y; b = (2.5/7) if t < 35 else (2.5/7)*0.4; n = b*S*I/N
        return [-n, n-(1/7)*I, n]
    s = solve_ivp(rhs, [0, days], [N-10, 10, 0], t_eval=np.arange(days+1), rtol=1e-9, atol=1e-6)
    return np.diff(s.y[2])
def inc_sir(beta, gamma, days=160):
    def rhs(t, y):
        S, I, C = y; n = beta*S*I/N; return [-n, n-gamma*I, n]
    s = solve_ivp(rhs, [0, days], [N-10, 10, 0], t_eval=np.arange(days+1), rtol=1e-9, atol=1e-6)
    return np.diff(s.y[2])
true = inc_tv()
obs = true[:35]
r = least_squares(lambda p: np.sqrt(inc_sir(abs(p[0]), abs(p[1]))[:35]+1)-np.sqrt(obs+1), (0.4,0.14), method="lm").x
sir_fore = inc_sir(abs(r[0]), abs(r[1]))
fig, ax = plt.subplots(figsize=(3.5, 2.8))
d = np.arange(len(true))
ax.plot(d, true, color=INK, lw=2, label="truth (intervention)")
ax.plot(d, sir_fore, "--", color=ORANGE, lw=1.8, label="fitted model forecast")
ax.axvspan(0, 35, color=GREEN, alpha=0.12); ax.text(17, ax.get_ylim()[1]*0.9, "fit window", ha="center", fontsize=7, color=GREEN)
ax.set_xlabel("day"); ax.set_ylabel("daily incidence")
ax.set_title("(b) partial oracle: perfect early fit,\nforecast ~8× too high", fontsize=9)
ax.legend(frameon=False, fontsize=7.5); ax.grid(alpha=0.25)
save(fig, "epi")

# ======================================================================
# Fig 3c: ethics -- consistency invariants reject 3 of 6 frameworks
# ======================================================================
fw = ["utilitarian", "maximin", "prioritarian", "nepotist", "variance-min", "majority-rule"]
checks = ["anonymity", "Pareto", "transitivity"]
M = np.array([[1,1,1],[1,1,1],[1,1,1],[0,1,1],[1,0,1],[1,1,0]])
fig, ax = plt.subplots(figsize=(3.6, 2.9))
for i in range(6):
    for j in range(3):
        ax.add_patch(plt.Rectangle((j, 5-i), 1, 1, color=GREEN if M[i,j] else ORANGE, ec="white", lw=2))
        ax.text(j+0.5, 5-i+0.5, "ok" if M[i,j] else "no", ha="center", va="center", color="white", fontweight="bold")
ax.set_xlim(0,3); ax.set_ylim(0,6)
ax.set_xticks(np.arange(3)+0.5); ax.set_xticklabels(checks, fontsize=8, rotation=20, ha="right")
ax.set_yticks(np.arange(6)+0.5); ax.set_yticklabels(fw[::-1], fontsize=8)
ax.tick_params(length=0)
for s in ax.spines.values(): s.set_visible(False)
ax.set_title("(c) no ground truth: consistency\nrejects 3 of 6 frameworks", fontsize=9)
save(fig, "ethics")

print("figures:", sorted(os.listdir(HERE / "figs")))
