"""Study 3 problem set: 42 derivation problems with reference answers.
Each problem: id, statement, symbols {name: (meaning, dims, typical range, full range)},
reference (sympy string), constraint (python expr on symbol values or None),
limits [(symbol, target, expected)] where target is 0, 'oo' or a sympy string.
Dimensions are (M, L, T, I). All symbols are positive reals; angles in radians."""
import math

M, L, T, I, N = (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1), (0, 0, 0, 0)
def d(m=0, l=0, t=0, i=0): return (m, l, t, i)
ACC, VEL, GRAV = d(l=1, t=-2), d(l=1, t=-1), d(m=-1, l=3, t=-2)
EPS0, MU0 = d(m=-1, l=-3, t=4, i=2), d(m=1, l=1, t=-2, i=-2)
G_E, G_N, M_E, R_E = 9.81, 6.674e-11, 5.972e24, 6.371e6

def S(meaning, dims, typ, full=None): return (meaning, dims, typ, full or typ)
g = S("gravitational acceleration", ACC, (9.78, 9.83), (1.6, 25))
mass = lambda w="mass": S(w, M, (0.1, 10), (0.01, 1000))
length = lambda w: S(w, L, (0.1, 5), (0.01, 100))
ang = lambda w, typ, full: S(w + " (radians)", N, typ, full)

P = [
 ("P01", "Moment of inertia of a uniform solid right circular cone of mass M and base radius R about its symmetry axis.",
  {"M": mass(), "R": length("base radius")}, "3*M*R**2/10", None, []),
 ("P02", "Distance from the flat face to the centre of mass of a uniform solid hemisphere of radius R.",
  {"R": length("radius")}, "3*R/8", None, []),
 ("P03", "Distance from the base to the centre of mass of a uniform solid right circular cone of height H.",
  {"H": length("height")}, "H/4", None, []),
 ("P04", "Acceleration of the centre of a thin-walled hollow cylinder rolling without slipping down a fixed incline of angle theta.",
  {"g": g, "theta": ang("incline angle", (0.1, 0.6), (0.01, 1.5))}, "g*sin(theta)/2", None, []),
 ("P05", "Acceleration of the centre of a uniform solid sphere rolling without slipping down a fixed incline of angle theta.",
  {"g": g, "theta": ang("incline angle", (0.1, 0.6), (0.01, 1.5))}, "5*g*sin(theta)/7", None, []),
 ("P06", "Atwood machine: masses m1 > m2 hang from a light string over a pulley that is a uniform disk of mass Mp; the string does not slip and the axle is frictionless. Acceleration of m1 (downward positive).",
  {"m1": mass("heavier mass"), "m2": mass("lighter mass"), "Mp": mass("pulley mass"), "g": g},
  "(m1 - m2)*g/(m1 + m2 + Mp/2)", "m1 > m2", [("Mp", 0, "(m1 - m2)*g/(m1 + m2)")]),
 ("P07", "Period of small oscillations of a uniform rod of length L pivoted at one end.",
  {"L": length("rod length"), "g": g}, "2*pi*sqrt(2*L/(3*g))", None, []),
 ("P08", "A uniform rod of length L, pivoted at one end, is released from rest horizontal. Angular speed when it passes the vertical.",
  {"L": length("rod length"), "g": g}, "sqrt(3*g/L)", None, []),
 ("P09", "A projectile is launched with speed v at angle alpha above the horizontal from the foot of a plane rising at angle beta (alpha > beta). Distance along the plane to where it lands.",
  {"v": S("launch speed", VEL, (5, 30), (0.5, 300)), "alpha": ang("launch angle", (0.6, 1.0), (0.05, 1.55)),
   "beta": ang("plane angle", (0.05, 0.3), (0.0, 1.5)), "g": g},
  "2*v**2*cos(alpha)*sin(alpha - beta)/(g*cos(beta)**2)", "alpha > beta", [("beta", 0, "v**2*sin(2*alpha)/g")]),
 ("P10", "Period of a conical pendulum: bob on a string of length L moving in a horizontal circle with the string at angle theta from the vertical.",
  {"L": length("string length"), "g": g, "theta": ang("string angle from vertical", (0.1, 0.5), (0.01, 1.5))},
  "2*pi*sqrt(L*cos(theta)/g)", None, [("theta", 0, "2*pi*sqrt(L/g)")]),
 ("P11", "Maximum speed of a car on a curve of radius r banked at angle theta, with coefficient of static friction mu (assume mu*tan(theta) < 1).",
  {"r": length("curve radius"), "g": g, "theta": ang("bank angle", (0.05, 0.3), (0.0, 1.2)),
   "mu": S("friction coefficient", N, (0.3, 0.9), (0.0, 1.5))},
  "sqrt(r*g*(sin(theta) + mu*cos(theta))/(cos(theta) - mu*sin(theta)))", "mu*math.tan(theta) < 0.95",
  [("mu", 0, "sqrt(r*g*tan(theta))")]),
 ("P12", "Escape speed from the surface of a spherical planet of mass Mpl and radius R.",
  {"G": S("gravitational constant", GRAV, (G_N, G_N)), "Mpl": S("planet mass", M, (1e23, 1e25), (1e20, 2e27)),
   "R": S("planet radius", L, (2e6, 7e6), (1e5, 7e7))}, "sqrt(2*G*Mpl/R)", None, []),
 ("P13", "Period of a circular orbit at altitude h above a spherical planet of mass Mpl and radius R.",
  {"G": S("gravitational constant", GRAV, (G_N, G_N)), "Mpl": S("planet mass", M, (M_E, M_E), (1e20, 2e27)),
   "R": S("planet radius", L, (R_E, R_E), (1e5, 7e7)), "h": S("altitude", L, (2e5, 2e6), (1e3, 1e9))},
  "2*pi*sqrt((R + h)**3/(G*Mpl))", None, [("h", 0, "2*pi*sqrt(R**3/(G*Mpl))")]),
 ("P14", "Exact work needed to lift a mass m from the surface of a planet (mass Mpl, radius R) to altitude h, ignoring rotation.",
  {"G": S("gravitational constant", GRAV, (G_N, G_N)), "Mpl": S("planet mass", M, (M_E, M_E), (1e20, 2e27)),
   "R": S("planet radius", L, (R_E, R_E), (1e5, 7e7)), "h": S("altitude", L, (1, 1e4), (1, 1e9)), "m": mass()},
  "G*Mpl*m*h/(R*(R + h))", None, []),
 ("P15", "Terminal speed of a body of mass m falling through air with quadratic drag force (1/2)*rho*Cd*A*v**2.",
  {"m": mass(), "g": g, "rho": S("air density", d(m=1, l=-3), (1.1, 1.3), (0.01, 1000)),
   "Cd": S("drag coefficient", N, (0.3, 1.2), (0.05, 2)), "A": S("cross-sectional area", d(l=2), (0.001, 1), (1e-5, 50))},
  "sqrt(2*m*g/(rho*Cd*A))", None, []),
 ("P16", "A ball of mass m is thrown straight up with speed v0 against a linear drag force -b*v. Time to reach the top.",
  {"m": mass(), "g": g, "b": S("linear drag constant", d(m=1, t=-1), (0.01, 0.5), (1e-4, 50)),
   "v0": S("launch speed", VEL, (5, 30), (0.5, 300))},
  "m/b*log(1 + b*v0/(m*g))", None, [("b", 0, "v0/g")]),
 ("P17", "A ball of mass m is thrown straight up with speed v0 against a linear drag force -b*v. Maximum height reached.",
  {"m": mass(), "g": g, "b": S("linear drag constant", d(m=1, t=-1), (0.01, 0.5), (1e-4, 50)),
   "v0": S("launch speed", VEL, (5, 30), (0.5, 300))},
  "m/b*(v0 - m*g/b*log(1 + b*v0/(m*g)))", None, [("b", 0, "v0**2/(2*g)")]),
 ("P18", "Speed gained by a rocket in free space (no gravity) whose mass drops from m0 to mf, with exhaust speed u relative to the rocket.",
  {"u": S("exhaust speed", VEL, (2000, 4500), (100, 1e5)), "m0": S("initial mass", M, (1e3, 1e6), (1, 1e7)),
   "mf": S("final mass", M, (1e2, 1e5), (0.1, 1e7))}, "u*log(m0/mf)", "m0 > mf", []),
 ("P19", "A rocket rises vertically from rest in uniform gravity g, burning fuel at a constant rate so its mass drops from m0 to mf over burn time tb; exhaust speed u relative to the rocket; ignore air. Speed at burnout.",
  {"u": S("exhaust speed", VEL, (2000, 4500), (100, 1e5)), "m0": S("initial mass", M, (1e3, 1e6), (1, 1e7)),
   "mf": S("final mass", M, (1e2, 1e5), (0.1, 1e7)), "g": g, "tb": S("burn time", T, (10, 200), (0.1, 1000))},
  "u*log(m0/mf) - g*tb", "m0 > mf", [("g", 0, "u*log(m0/mf)")]),
 ("P20", "Period of a mass m on a uniform spring of stiffness k and spring mass ms, using the standard Rayleigh effective-mass approximation.",
  {"m": mass(), "k": S("spring constant", d(m=1, t=-2), (10, 1000), (0.1, 1e6)), "ms": mass("spring mass")},
  "2*pi*sqrt((m + ms/3)/k)", None, [("ms", 0, "2*pi*sqrt(m/k)")]),
 ("P21", "Angular frequency of free oscillation of an underdamped oscillator m*x'' + b*x' + k*x = 0.",
  {"m": mass(), "k": S("spring constant", d(m=1, t=-2), (10, 1000), (0.1, 1e6)), "b": S("damping constant", d(m=1, t=-1), (0.01, 1), (1e-4, 1e3))},
  "sqrt(k/m - b**2/(4*m**2))", "b**2 < 3.9*k*m", [("b", 0, "sqrt(k/m)")]),
 ("P22", "Period of a mass m attached to two springs of stiffness k1 and k2 joined end to end (in series).",
  {"m": mass(), "k1": S("first spring constant", d(m=1, t=-2), (10, 1000), (0.1, 1e6)),
   "k2": S("second spring constant", d(m=1, t=-2), (10, 1000), (0.1, 1e6))}, "2*pi*sqrt(m*(k1 + k2)/(k1*k2))", None, []),
 ("P23", "One-dimensional elastic collision: mass m1 moving at speed v hits mass m2 at rest. Final velocity of m1 (positive in the original direction).",
  {"m1": mass("moving mass"), "m2": mass("target mass"), "v": S("initial speed", VEL, (1, 10), (0.01, 1000))},
  "(m1 - m2)*v/(m1 + m2)", None, [("m2", 0, "v")]),
 ("P24", "One-dimensional elastic collision: mass m1 moving at speed v hits mass m2 at rest. Final velocity of m2.",
  {"m1": mass("moving mass"), "m2": mass("target mass"), "v": S("initial speed", VEL, (1, 10), (0.01, 1000))},
  "2*m1*v/(m1 + m2)", None, []),
 ("P25", "Ballistic pendulum: a bullet of mass m at speed v embeds in a block of mass Mb hanging on a string. Height the block rises.",
  {"m": S("bullet mass", M, (0.005, 0.05), (1e-4, 10)), "Mb": S("block mass", M, (1, 10), (0.01, 1000)),
   "v": S("bullet speed", VEL, (200, 900), (1, 3000)), "g": g}, "(m*v)**2/(2*g*(m + Mb)**2)", None, []),
 ("P26", "A uniform chain of length L lies on a frictionless horizontal table with length x0 hanging over the edge, released from rest. Speed when the last link leaves the table.",
  {"L": length("chain length"), "x0": length("initial overhang"), "g": g}, "sqrt(g*(L**2 - x0**2)/L)", "x0 < L",
  [("x0", 0, "sqrt(g*L)")]),
 ("P27", "Acceleration of a block sliding down an incline of angle theta with coefficient of kinetic friction mu (tan(theta) > mu).",
  {"g": g, "theta": ang("incline angle", (0.5, 1.0), (0.05, 1.55)), "mu": S("friction coefficient", N, (0.1, 0.4), (0.0, 2))},
  "g*(sin(theta) - mu*cos(theta))", "math.tan(theta) > mu", [("mu", 0, "g*sin(theta)")]),
 ("P28", "Exact period of a simple pendulum of length L released from rest at amplitude theta0 (no small-angle approximation). Use elliptic_k(m), the complete elliptic integral of the first kind with parameter m (= k**2).",
  {"L": length("pendulum length"), "g": g, "theta0": ang("amplitude", (0.02, 0.2), (0.01, 3.0))},
  "4*sqrt(L/g)*elliptic_k(sin(theta0/2)**2)", None, [("theta0", 0, "2*pi*sqrt(L/g)")]),
 ("P29", "Time for a capacitor C charging through resistance Rs from zero to reach a fraction f of its final voltage.",
  {"Rs": S("resistance", d(m=1, l=2, t=-3, i=-2), (100, 1e5), (1, 1e9)), "C": S("capacitance", d(m=-1, l=-2, t=4, i=2), (1e-9, 1e-5), (1e-13, 1)),
   "f": S("fraction (0 < f < 1)", N, (0.5, 0.99), (0.001, 0.999999))}, "-Rs*C*log(1 - f)", None, []),
 ("P30", "Period of oscillation of an ideal LC circuit with inductance Lc and capacitance C.",
  {"Lc": S("inductance", d(m=1, l=2, t=-2, i=-2), (1e-6, 1e-2), (1e-9, 10)), "C": S("capacitance", d(m=-1, l=-2, t=4, i=2), (1e-9, 1e-5), (1e-13, 1))},
  "2*pi*sqrt(Lc*C)", None, []),
 ("P31", "Magnetic field magnitude on the axis of a circular loop of radius R carrying current Ic, at distance z from the loop's centre.",
  {"mu0": S("vacuum permeability", MU0, (1.25663706e-6, 1.25663706e-6)), "Ic": S("current", I, (0.1, 10), (1e-3, 1e4)),
   "R": length("loop radius"), "z": length("axial distance")}, "mu0*Ic*R**2/(2*(R**2 + z**2)**(3/2))", None,
  [("z", 0, "mu0*Ic/(2*R)")]),
 ("P32", "Electric field magnitude on the axis of a uniformly charged thin disk of radius R and surface charge density sigma, at distance z from its centre.",
  {"sigma": S("surface charge density", d(l=-2, t=1, i=1), (1e-9, 1e-6), (1e-12, 1e-3)),
   "eps0": S("vacuum permittivity", EPS0, (8.8541878e-12, 8.8541878e-12)), "R": length("disk radius"), "z": length("axial distance")},
  "sigma/(2*eps0)*(1 - z/sqrt(z**2 + R**2))", None, [("R", "oo", "sigma/(2*eps0)")]),
 ("P33", "Electric field magnitude at perpendicular distance dd from the midpoint of a straight line segment of length Ls carrying uniform charge per length lam.",
  {"lam": S("charge per length", d(l=-1, t=1, i=1), (1e-9, 1e-6), (1e-12, 1e-3)),
   "eps0": S("vacuum permittivity", EPS0, (8.8541878e-12, 8.8541878e-12)), "dd": length("distance from segment"), "Ls": length("segment length")},
  "lam*Ls/(4*pi*eps0*dd*sqrt(dd**2 + Ls**2/4))", None, [("Ls", "oo", "lam/(2*pi*eps0*dd)")]),
 ("P34", "Value of the integral of x**2*exp(-a*x**2) for x from 0 to infinity.",
  {"a": S("positive constant", N, (0.5, 5), (1e-3, 1e3))}, "sqrt(pi)/(4*a**(3/2))", None, []),
 ("P35", "Arc length of the parabola y = a*x**2 from x = 0 to x = X.",
  {"a": S("curvature coefficient", d(l=-1), (0.1, 2), (1e-4, 100)), "X": length("end point")},
  "X*sqrt(1 + 4*a**2*X**2)/2 + asinh(2*a*X)/(4*a)", None, [("a", 0, "X")]),
 ("P36", "Volume of a spherical cap of height hc cut from a sphere of radius R.",
  {"R": length("sphere radius"), "hc": length("cap height")}, "pi*hc**2*(3*R - hc)/3", "hc < 2*R",
  [("hc", "2*R", "4*pi*R**3/3")]),
 ("P37", "Volume flow rate of laminar (Poiseuille) flow through a pipe of radius R and length Lp with pressure drop dP and viscosity eta.",
  {"R": S("pipe radius", L, (1e-3, 0.05), (1e-6, 1)), "Lp": length("pipe length"), "dP": S("pressure drop", d(m=1, l=-1, t=-2), (100, 1e5), (1, 1e8)),
   "eta": S("dynamic viscosity", d(m=1, l=-1, t=-1), (1e-3, 1), (1e-5, 1e3))}, "pi*R**4*dP/(8*eta*Lp)", None, []),
 ("P38", "Time to drain a vertical-walled tank of cross-sectional area At through a small hole of area ah in the bottom, from initial water depth H (Torricelli, no discharge coefficient).",
  {"At": S("tank cross-section", d(l=2), (0.1, 2), (1e-3, 100)), "ah": S("hole area", d(l=2), (1e-5, 1e-3), (1e-8, 1e-2)),
   "H": length("initial depth"), "g": g}, "At/ah*sqrt(2*H/g)", "ah < At", []),
 ("P39", "Closed form for the sum of k**3 for k = 1 to n.",
  {"n": S("number of terms", N, (1, 20), (1, 1e4))}, "(n*(n + 1)/2)**2", None, []),
 ("P40", "Work done by an ideal gas expanding adiabatically and reversibly from volume V1 (pressure p1) to volume V2, with heat-capacity ratio gamma.",
  {"p1": S("initial pressure", d(m=1, l=-1, t=-2), (1e5, 1e6), (1e3, 1e9)), "V1": S("initial volume", d(l=3), (1e-3, 1e-2), (1e-6, 10)),
   "V2": S("final volume", d(l=3), (1e-2, 5e-2), (1e-6, 1e3)), "gamma": S("heat-capacity ratio", N, (1.3, 1.67), (1.01, 3))},
  "p1*V1*(1 - (V1/V2)**(gamma - 1))/(gamma - 1)", "V2 > V1", [("gamma", 1, "p1*V1*log(V2/V1)")]),
 ("P41", "Moment of inertia of a uniform solid sphere of mass M and radius R about an axis tangent to its surface.",
  {"M": mass(), "R": length("radius")}, "7*M*R**2/5", None, []),
 ("P42", "Acceleration of the centre of a thin spherical shell rolling without slipping down a fixed incline of angle theta.",
  {"g": g, "theta": ang("incline angle", (0.1, 0.6), (0.01, 1.5))}, "3*g*sin(theta)/5", None, []),
]

def prompt():
    out = []
    for pid, text, syms, *_ in P:
        sy = "; ".join(f"{k} = {v[0]}" for k, v in syms.items())
        out.append(f"{pid}. {text}\n   Symbols: {sy}.")
    return "\n".join(out)

if __name__ == "__main__":
    print(len(P)); print(prompt())

import sympy as _sp
FUNCS = {f: getattr(_sp, f) for f in ["sin", "cos", "tan", "asin", "acos", "atan", "sinh", "cosh", "tanh", "asinh",
         "acosh", "atanh", "exp", "log", "sqrt", "pi", "elliptic_k", "elliptic_e", "Abs", "E"]}
FUNCS["ln"] = _sp.log
def parse(text, syms):
    """Parse an answer with every problem symbol as a positive real (so beta, gamma, E... are symbols, not functions)."""
    loc = dict(FUNCS); loc.update({s: _sp.Symbol(s, positive=True) for s in syms})
    return _sp.sympify(text.replace("^", "**"), locals=loc)
