#!/usr/bin/env python3
"""Generate -> Verify -> Repair, applied to EXPERIMENTAL PHYSICS with the same rigor.

Domain: recover the parameters of a 2D gravitational (Kepler) two-body orbit from
noisy position observations, and validate trajectories.

The tiers map exactly onto the code work:
  - GENERATOR  : propose orbital parameters (GM, initial velocity).
  - REFERENCE  : differential oracle = simulate the candidate, compare to observed
                 positions (external data is ground truth).
  - METAMORPHIC: conservation of energy E and angular momentum L -- laws the true
                 trajectory MUST obey, needing no reference.
  - CONSENSUS  : independent integrators (Euler / leapfrog / RK4) cross-check the
                 dynamics oracle itself ("who verifies the verifier").
  - REPAIR     : least-squares fit minimizing the reference residual.

And the honest limits are tested, not asserted:
  * metamorphic conservation is NECESSARY, NOT SUFFICIENT (false-passes constructed);
  * a self-consistency oracle is BLIND to a globally-wrong constant;
  * an integrator that conserves energy can still have the wrong trajectory.
"""
import numpy as np
from scipy.optimize import least_squares

# ---------------- dynamics (normalized units, GM~1, orbit scale~1) ----------------
def accel(state, GM):
    x, y, vx, vy = state
    r3 = (x * x + y * y) ** 1.5
    return np.array([vx, vy, -GM * x / r3, -GM * y / r3])

def rk4_step(s, GM, dt):
    k1 = accel(s, GM); k2 = accel(s + 0.5 * dt * k1, GM)
    k3 = accel(s + 0.5 * dt * k2, GM); k4 = accel(s + dt * k3, GM)
    return s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)

def euler_step(s, GM, dt):
    return s + dt * accel(s, GM)

def leapfrog_step(s, GM, dt):  # symplectic (kick-drift-kick)
    x, y, vx, vy = s
    ax, ay = accel(s, GM)[2:]
    vx += 0.5 * dt * ax; vy += 0.5 * dt * ay
    x += dt * vx; y += dt * vy
    ax2, ay2 = accel(np.array([x, y, vx, vy]), GM)[2:]
    vx += 0.5 * dt * ax2; vy += 0.5 * dt * ay2
    return np.array([x, y, vx, vy])

def integrate(s0, GM, dt, n, step=rk4_step):
    out = np.empty((n + 1, 4)); out[0] = s0; s = s0.copy()
    for i in range(1, n + 1):
        s = step(s, GM, dt); out[i] = s
    return out

def energy(traj, GM):
    x, y, vx, vy = traj.T
    return 0.5 * (vx * vx + vy * vy) - GM / np.sqrt(x * x + y * y)

def angmom(traj):
    x, y, vx, vy = traj.T
    return x * vy - y * vx

# ---------------- the "experiment": truth + noisy observations ----------------
GM_TRUE = 1.0
S0_TRUE = np.array([1.0, 0.0, 0.0, 1.1])          # mildly elliptical
DT, NSTEP = 0.01, 600                              # ~1 orbit, fine reference step

def observe(seed, sigma):
    traj = integrate(S0_TRUE, GM_TRUE, DT, NSTEP, rk4_step)
    idx = np.arange(0, NSTEP + 1, 20)              # sparse samples
    pos = traj[idx, :2].copy()
    rng = np.random.default_rng(seed)
    return idx, pos + rng.normal(0, sigma, pos.shape)

# ---------------- REFERENCE/DIFFERENTIAL tier: recover [GM, vy0] ----------------
def recover(idx, obs):
    # The Kepler inverse problem is strongly non-convex, so a single local fit from a
    # far guess can land in a junk minimum. Multistart and keep the lowest residual.
    def resid(p):
        GM, vy0 = p
        s0 = np.array([1.0, 0.0, 0.0, vy0])
        traj = integrate(s0, GM, DT, NSTEP, rk4_step)
        return (traj[idx, :2] - obs).ravel()
    best = None
    for g0 in (0.6, 1.0, 1.5):
        for g1 in (0.9, 1.1, 1.3):
            try:
                r = least_squares(resid, (g0, g1), method='lm', max_nfev=400)
            except Exception:
                continue
            c = float(np.sum(r.fun ** 2))
            if best is None or c < best[0]:
                best = (c, r.x)
    return best[1]  # [GM, vy0]

def exp_reference():
    print("== TIER 1  reference/differential: recover [GM, vy0] from noisy positions ==")
    print(f"   truth: GM={GM_TRUE}, vy0={S0_TRUE[3]}")
    for sigma in [0.0, 1e-3, 1e-2, 5e-2]:
        gm_err, vy_err = [], []
        for seed in range(30):
            idx, obs = observe(seed, sigma)
            GM, vy0 = recover(idx, obs)
            gm_err.append(abs(GM - GM_TRUE) / GM_TRUE)
            vy_err.append(abs(vy0 - S0_TRUE[3]) / S0_TRUE[3])
        print(f"   noise sigma={sigma:<6}: GM rel-err {np.mean(gm_err):.2e} ± {np.std(gm_err):.1e}"
              f"   vy0 rel-err {np.mean(vy_err):.2e} ± {np.std(vy_err):.1e}")

# ---------------- METAMORPHIC tier + its limits ----------------
def exp_metamorphic():
    print("\n== TIER 2  metamorphic: conservation validates WITHOUT a reference ==")
    traj = integrate(S0_TRUE, GM_TRUE, DT, NSTEP, rk4_step)
    E, L = energy(traj, GM_TRUE), angmom(traj)
    print(f"   true orbit: dE/E = {np.ptp(E)/abs(E[0]):.2e}   dL/L = {np.ptp(L)/abs(L[0]):.2e}  (both ~0: passes)")

    # LIMIT 1 -- necessary, not sufficient: a different orbit with the SAME E and L.
    # Rotating the whole orbit by 90 deg preserves E and L exactly but is a different trajectory.
    s0_rot = np.array([0.0, 1.0, -1.1, 0.0])       # S0_TRUE rotated 90 deg
    rot = integrate(s0_rot, GM_TRUE, DT, NSTEP, rk4_step)
    dE = abs(energy(rot, GM_TRUE)[0] - E[0]) / abs(E[0])
    dL = abs(angmom(rot)[0] - L[0]) / abs(L[0])
    rmse = np.sqrt(np.mean((rot[:, :2] - traj[:, :2]) ** 2))
    print(f"   LIMIT: rotated orbit has SAME E (Δ={dE:.1e}) and SAME L (Δ={dL:.1e}),")
    print(f"          yet trajectory RMSE vs truth = {rmse:.3f}  -> conservation FALSE-PASSES a wrong orbit.")

    # LIMIT 2 -- blind to a globally-wrong constant: wrong GM still self-conserves.
    GM_wrong = 1.5
    tw = integrate(S0_TRUE, GM_wrong, DT, NSTEP, rk4_step)
    dEw = np.ptp(energy(tw, GM_wrong)) / abs(energy(tw, GM_wrong)[0])
    print(f"   LIMIT: a trajectory run with WRONG GM={GM_wrong} still conserves ITS OWN energy"
          f" (dE/E={dEw:.2e}),")
    print(f"          so the conservation oracle cannot detect the wrong constant. Only external data can.")

# ---------------- CONSENSUS tier: verify the verifier (the integrator) ----------------
def exp_consensus():
    print("\n== TIER 3  consensus: independent integrators cross-check the dynamics oracle ==")
    # Coarse step over many orbits -- the regime where the integrators actually diverge.
    dt, long_n = 0.05, 8000  # ~45 orbits
    ref = integrate(S0_TRUE, GM_TRUE, dt / 20, long_n * 20, rk4_step)[::20]
    for name, step in [('euler', euler_step), ('leapfrog', leapfrog_step), ('rk4', rk4_step)]:
        tr = integrate(S0_TRUE, GM_TRUE, dt, long_n, step)
        E = energy(tr, GM_TRUE)
        drift = np.max(np.abs(E - E[0])) / abs(E[0])
        traj_err = np.sqrt(np.mean((tr[:, :2] - ref[:, :2]) ** 2))
        print(f"   {name:9}: max energy drift {drift:.2e}   trajectory RMSE vs fine-ref {traj_err:.4f}")
    print("   -> Euler's energy drift flags it as the untrustworthy oracle (would bias any fit).")
    print("   -> leapfrog's energy stays bounded (~1e-4) yet its trajectory RMSE is ~0.1:")
    print("      'passes conservation' != 'correct trajectory' (reinforces TIER-2 limit).")

# ---------------- COVERAGE analog: oracle strength = sensitivity ----------------
def exp_sensitivity():
    print("\n== COVERAGE analog: how sharply does each oracle pin GM? (perturb GM by ±2%) ==")
    idx, obs = observe(0, 1e-3)
    base = np.array([1.0, 0.0, 0.0, S0_TRUE[3]])
    for dGM in (-0.02, 0.02):
        GM = GM_TRUE * (1 + dGM)
        tr = integrate(base, GM, DT, NSTEP, rk4_step)
        ref_obj = np.sqrt(np.mean((tr[idx, :2] - obs) ** 2))      # external-data oracle
        cons_obj = np.ptp(energy(tr, GM)) / abs(energy(tr, GM)[0])  # self-consistency oracle
        print(f"   GM {GM:.3f} ({dGM:+.0%}): reference objective = {ref_obj:.3e}   "
              f"conservation objective = {cons_obj:.2e}")
    tr0 = integrate(base, GM_TRUE, DT, NSTEP, rk4_step)
    print(f"   GM {GM_TRUE:.3f} (truth): reference objective = "
          f"{np.sqrt(np.mean((tr0[idx,:2]-obs)**2)):.3e}")
    print("   -> reference objective moves sharply with GM (pins it); conservation barely moves")
    print("      (blind to the constant). Oracle strength = sensitivity, exactly as in the code gate.")

if __name__ == '__main__':
    exp_reference()
    exp_metamorphic()
    exp_consensus()
    exp_sensitivity()


def run():
    exp_reference(); exp_metamorphic(); exp_consensus(); exp_sensitivity()
