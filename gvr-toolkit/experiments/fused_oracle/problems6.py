"""Study 6: procedurally generated composite rigid bodies swinging in a vertical plane about a horizontal pivot
axis perpendicular to that plane. Twelve body templates, three questions each:
  I  : moment of inertia about the pivot axis
  T  : period of small oscillations about the stable equilibrium
  W  : maximum angular speed after release from rest with the centre of mass level with the pivot
References are assembled from parts (centre-of-mass position and own moment of inertia of each part, holes as
negative mass); verify6.py checks every one against direct numerical integration of the mass distribution.
Same format as problems3 (id, text, symbols, reference, constraint, limits)."""
import math
import sympy as sp
from problems3 import d, S, g, ACC, N, parse, FUNCS  # noqa: F401

M_, L_ = d(m=1), d(l=1)
def mass(w): return S(w, M_, (0.5, 5), (0.01, 100))
def leng(w, typ=(0.2, 2), full=(0.01, 10)): return S(w, L_, typ, full)
P = lambda *names: sp.symbols(" ".join(names), positive=True)
Mx, m, L, a, p, Md, Mr, R, r, dd, M1, M2, L1, L2, s, gg = P("M m L a p Md Mr R r dd M1 M2 L1 L2 s g")

def body(parts):
    """parts: list of (mass, (x, y) of its centre relative to the pivot, own I about its centre)."""
    Mt = sp.simplify(sum(q[0] for q in parts))
    I = sp.simplify(sum(q[2] + q[0] * (q[1][0]**2 + q[1][1]**2) for q in parts))
    cx = sum(q[0] * q[1][0] for q in parts) / Mt; cy = sum(q[0] * q[1][1] for q in parts) / Mt
    h = sp.simplify(sp.sqrt(sp.simplify(cx**2 + cy**2)))
    return Mt, I, h

def holed_disk(Mrem, R, r, dd, centre):
    """Uniform disk radius R with a hole of radius r centred dd from the disk centre (along +x);
    the remaining body has mass Mrem. Returns the full disk and the hole (negative) as parts."""
    sig = Mrem / (sp.pi * (R**2 - r**2))
    Mf, Mh = sig * sp.pi * R**2, sig * sp.pi * r**2
    cx, cy = centre
    return [(Mf, (cx, cy), Mf * R**2 / 2), (-Mh, (cx + dd, cy), -Mh * r**2 / 2)]

# name, statement of the body and pivot, symbols, parts, constraint (python on values), limits per question kind
T = [
 ("rod_bead", "A uniform rod of mass M and length L is pivoted about one end. A small bead of mass m is fixed to the rod at distance a from the pivot.",
  {"M": mass("rod mass"), "L": leng("rod length", (1.2, 2)), "m": mass("bead mass"), "a": leng("bead distance from pivot", (0.2, 1))},
  [(Mx, (L / 2, 0), Mx * L**2 / 12), (m, (a, 0), 0)], "a < L", [("m", 0)]),
 ("rod_offpivot_mass", "A uniform rod of mass M and length L is pivoted at a point a distance p from one end (p < L/2). A small mass m is fixed at the end farther from the pivot.",
  {"M": mass("rod mass"), "L": leng("rod length", (1, 2)), "p": leng("pivot distance from the near end", (0.05, 0.4)), "m": mass("end mass")},
  [(Mx, (L / 2 - p, 0), Mx * L**2 / 12), (m, (L - p, 0), 0)], "p < 0.45*L", [("m", 0), ("p", 0)]),
 ("rod_disk_bob", "A uniform rod of mass M and length L is pivoted about one end. A uniform disk of mass Md and radius R is rigidly welded, in the plane of swing, with its centre at the rod's far end.",
  {"M": mass("rod mass"), "L": leng("rod length"), "Md": mass("disk mass"), "R": leng("disk radius")},
  [(Mx, (L / 2, 0), Mx * L**2 / 12), (Md, (L, 0), Md * R**2 / 2)], None, [("R", 0), ("Md", 0)]),
 ("rod_ring_bob", "A uniform rod of mass M and length L is pivoted about one end. A thin ring of mass Mr and radius R is rigidly welded, in the plane of swing, with its centre at the rod's far end.",
  {"M": mass("rod mass"), "L": leng("rod length"), "Mr": mass("ring mass"), "R": leng("ring radius")},
  [(Mx, (L / 2, 0), Mx * L**2 / 12), (Mr, (L, 0), Mr * R**2)], None, [("R", 0), ("Mr", 0)]),
 ("rod_free_disk", "A uniform rod of mass M and length L is pivoted about one end. A uniform disk of mass Md and radius R is mounted at the rod's far end on a frictionless axle through its centre, so the disk can turn freely relative to the rod; it starts without spin.",
  {"M": mass("rod mass"), "L": leng("rod length"), "Md": mass("disk mass"), "R": leng("disk radius")},
  [(Mx, (L / 2, 0), Mx * L**2 / 12), (Md, (L, 0), 0)], None, [("Md", 0)]),
 ("holed_disk_centre", "A uniform disk of radius R has a circular hole of radius r cut out, centred a distance dd from the disk's centre; the remaining body has mass M. It is pivoted about the centre of the original disk.",
  {"M": mass("mass of the remaining body"), "R": leng("disk radius", (1.5, 3)), "r": leng("hole radius", (0.1, 0.5)), "dd": leng("hole centre offset", (0.2, 0.6))},
  holed_disk(Mx, R, r, dd, (0, 0)), "dd + r < 0.95*R and dd > 0.05*R", [("r", 0)]),
 ("holed_disk_rim", "A uniform disk of radius R has a circular hole of radius r cut out, centred a distance dd from the disk's centre; the remaining body has mass M. It is pivoted at the point on its rim diametrically opposite the hole (on the line through both centres, on the far side from the hole).",
  {"M": mass("mass of the remaining body"), "R": leng("disk radius", (1.5, 3)), "r": leng("hole radius", (0.1, 0.5)), "dd": leng("hole centre offset", (0.2, 0.6))},
  holed_disk(Mx, R, r, dd, (R, 0)), "dd + r < 0.95*R", [("r", 0)]),
 ("L_shape", "Two uniform rods are welded at a right angle to form an L. Rod 1 (mass M1, length L1) is pivoted at its free end; rod 2 (mass M2, length L2) is attached by one end to the other end of rod 1.",
  {"M1": mass("rod 1 mass"), "L1": leng("rod 1 length"), "M2": mass("rod 2 mass"), "L2": leng("rod 2 length")},
  [(M1, (L1 / 2, 0), M1 * L1**2 / 12), (M2, (L1, L2 / 2), M2 * L2**2 / 12)], None, [("M2", 0), ("L2", 0)]),
 ("T_shape", "Two uniform rods form a T. Rod 1 (mass M1, length L1) is pivoted at one end; rod 2 (mass M2, length L2) is welded by its midpoint to the other end of rod 1, perpendicular to it.",
  {"M1": mass("rod 1 mass"), "L1": leng("rod 1 length"), "M2": mass("rod 2 mass"), "L2": leng("rod 2 length")},
  [(M1, (L1 / 2, 0), M1 * L1**2 / 12), (M2, (L1, 0), M2 * L2**2 / 12)], None, [("M2", 0), ("L2", 0)]),
 ("plate_corner_mass", "A uniform square plate of mass M and side s is pivoted at one corner. A small mass m is fixed at the diagonally opposite corner.",
  {"M": mass("plate mass"), "s": leng("side"), "m": mass("corner mass")},
  [(Mx, (s / 2, s / 2), Mx * s**2 / 6), (m, (s, s), 0)], None, [("m", 0)]),
 ("half_disk_mass", "A uniform half-disk (semicircular plate) of mass M and radius R is pivoted at the midpoint of its straight edge. A small mass m is fixed at the midpoint of its curved edge.",
  {"M": mass("half-disk mass"), "R": leng("radius"), "m": mass("point mass")},
  [(Mx, (4 * R / (3 * sp.pi), 0), Mx * R**2 / 2 - Mx * (4 * R / (3 * sp.pi))**2), (m, (R, 0), 0)], None, [("m", 0)]),
 ("annulus_rim", "A uniform flat annulus (washer) of mass M, inner radius r and outer radius R is pivoted at a point on its outer edge.",
  {"M": mass("mass"), "R": leng("outer radius", (1, 2)), "r": leng("inner radius", (0.2, 0.8))},
  [(Mx, (R, 0), Mx * (R**2 + r**2) / 2)], "r < 0.95*R", [("r", 0)]),
]

Q = {"I": ("Moment of inertia of the body about the pivot axis.", []),
     "T": ("Period of small oscillations about the stable equilibrium, in gravity g.", ["g"]),
     "W": ("The body is released from rest with its centre of mass level with the pivot, in gravity g. Maximum angular speed it reaches.", ["g"])}
INTRO = "The body swings in a vertical plane about a fixed horizontal frictionless pivot axis perpendicular to that plane. "

def build():
    out = []
    k = 0
    for name, text, syms, parts, cons, lims in T:
        Mt, I, h = body(parts)
        for q in ("I", "T", "W"):
            k += 1
            qtext, extra = Q[q]
            sy = dict(syms)
            if "g" in extra: sy["g"] = g
            if q == "I": ref = I
            elif q == "T": ref = 2 * sp.pi * sp.sqrt(I / (Mt * gg * h))
            else: ref = sp.sqrt(2 * Mt * gg * h / I)
            ref = sp.simplify(ref)
            limits = []
            for par, tgt in lims:
                lim = sp.simplify(sp.limit(ref, sp.Symbol(par, positive=True), 0, "+"))
                if lim.is_finite and lim != 0 and not lim.has(sp.Symbol(par, positive=True)):
                    limits.append((par, 0, sp.sstr(lim)))
            out.append((f"B{k:02d}", INTRO + text + " " + qtext, sy, sp.sstr(ref), cons, limits, name, q))
    return out

P6 = build()
P = [x[:6] for x in P6]   # problems3-compatible tuples for the shared harness

def prompt():
    lines = []
    for pid, text, syms, *_ in P:
        sy = "; ".join(f"{k} = {v[0]}" for k, v in syms.items())
        lines.append(f"{pid}. {text}\n   Symbols: {sy}.")
    return "\n".join(lines)

if __name__ == "__main__":
    for x in P6: print(x[0], x[6], x[7], x[3], x[5])
