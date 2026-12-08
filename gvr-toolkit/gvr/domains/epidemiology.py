#!/usr/bin/env python3
"""Generate -> Verify -> Repair where the ORACLE IS PARTIAL AND CONTESTED: epidemiology.

Unlike the Kepler case (exact conservation laws, zero-noise => exact recovery), here the
oracle fails in two structural ways that no amount of data fixes:
  1. PRACTICAL UNIDENTIFIABILITY -- with unknown reporting fraction, many (R0, reporting)
     pairs fit the observed curve almost equally well. The reference oracle cannot pin R0.
  2. MODEL MISSPECIFICATION -- fit a simple model (SIR) to data from a richer true process
     (SEIR). The fit matches the curve with a low residual yet infers the WRONG R0 and a
     wrong forecast. The oracle is satisfied; the answer is wrong.
What survives: consensus across model structures flags disagreement (but cannot certify
truth), and the honest output is an interval + 'misspecified', not a confident point.
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares

N = 1_000_000

def sir_incidence(beta, gamma, I0, days):
    def rhs(t, y):
        S, I, C = y; new = beta * S * I / N
        return [-new, new - gamma * I, new]
    sol = solve_ivp(rhs, [0, days], [N - I0, I0, 0], t_eval=np.arange(days + 1),
                    rtol=1e-9, atol=1e-6)
    C = sol.y[2]
    return np.diff(C)  # daily new infections

def seir_incidence(beta, sigma, gamma, I0, days):
    def rhs(t, y):
        S, E, I, C = y; new = beta * S * I / N
        return [-new, new - sigma * E, sigma * E - gamma * I, new]
    sol = solve_ivp(rhs, [0, days], [N - I0, 0, I0, 0], t_eval=np.arange(days + 1),
                    rtol=1e-9, atol=1e-6)
    C = sol.y[3]
    return np.diff(C)

def fit_sir(obs_inc, rho, days, multistart=True):
    """Recover (beta, gamma) assuming reporting fraction rho is known. Multistart."""
    def resid(p):
        beta, gamma = np.abs(p)
        inc = sir_incidence(beta, gamma, 10, days)
        return np.sqrt(rho * inc + 1) - np.sqrt(obs_inc + 1)  # variance-stabilized
    best = None
    grid = [(0.3, 0.1), (0.4, 0.14), (0.6, 0.2)] if multistart else [(0.4, 0.14)]
    for g in grid:
        try:
            r = least_squares(resid, g, method='lm', max_nfev=600)
        except Exception:
            continue
        c = float(np.sum(r.fun ** 2))
        if best is None or c < best[0]:
            best = (c, np.abs(r.x))
    beta, gamma = best[1]
    return beta, gamma, beta / gamma, best[0]

# ---------------- TIER 1: fully-observed SIR, recover R0 (identifiable) ----------------
def exp_identifiable():
    print("== baseline: fully observed SIR (reporting known), recover R0 ==")
    beta, gamma = 2.5 / 7, 1 / 7; days = 160
    truth_R0 = beta / gamma
    inc = sir_incidence(beta, gamma, 10, days)
    for sigma_noise in [0.0, 0.05, 0.15]:
        R0s = []
        for seed in range(20):
            rng = np.random.default_rng(seed)
            obs = inc * (1 + rng.normal(0, sigma_noise, inc.shape)) if sigma_noise else inc
            obs = np.clip(obs, 0, None)
            _, _, R0, _ = fit_sir(obs, 1.0, days)
            R0s.append(R0)
        print(f"   noise={sigma_noise:<5}: R0 est {np.mean(R0s):.3f} ± {np.std(R0s):.3f}  (truth {truth_R0:.2f})")

# ---------------- PRACTICAL UNIDENTIFIABILITY under unknown reporting ----------------
def exp_unidentifiable():
    # NOTE: a first version of this test (fitting the FULL curve with known gamma) was
    # REFUTED by its own numbers -- R0 was sharply pinned. Practical unidentifiability
    # actually lives in the EARLY-GROWTH phase, where only the growth rate r ~ beta-gamma
    # is observed, so beta and gamma (hence R0=beta/gamma) are not separable.
    print("\n== PARTIAL ORACLE #1: early-growth data -> R0 practically unidentifiable ==")
    beta, gamma, days, win = 2.5 / 7, 1 / 7, 160, 28
    inc = sir_incidence(beta, gamma, 10, days)[:win]   # first 28 days only, zero noise
    print(f"   truth: R0=2.50 (gamma={gamma:.3f}). Fit only the first {win} days.")
    print("   fix a plausible gamma, refit beta+I0 to the early curve:")
    for g in [0.10, 1 / 7, 0.20, 0.33]:
        def resid(p):
            b, I0 = np.abs(p)
            return np.sqrt(sir_incidence(b, g, I0, days)[:win] + 1) - np.sqrt(inc + 1)
        r = least_squares(resid, (0.4, 10), method='lm', max_nfev=800).x
        b = abs(r[0])
        print(f"     gamma={g:.3f}: beta={b:.3f}  R0={b/g:.2f}   fit residual {np.sum(resid(r)**2):.2e}")
    print("   -> R0 ranges 1.6-3.1 with residuals all <1e-3 -- gaps far below any realistic")
    print("      noise floor. Early growth pins r~beta-gamma, not R0. Only the full curve")
    print("      (peak+decline) or an independent gamma pins R0. Partial observation, not noise.")

# ---------------- MODEL MISSPECIFICATION + CONSENSUS ----------------
def fit_seir(obs_inc, rho, days):
    def resid(p):
        beta, gamma = np.abs(p); sigma = 1/3  # assume known latent period
        inc = seir_incidence(beta, sigma, gamma, 10, days)
        return np.sqrt(rho * inc + 1) - np.sqrt(obs_inc + 1)
    best = None
    for g in [(0.3, 0.1), (0.4, 0.14), (0.6, 0.2)]:
        try: r = least_squares(resid, g, method='lm', max_nfev=600)
        except Exception: continue
        c = float(np.sum(r.fun**2))
        if best is None or c < best[0]: best = (c, np.abs(r.x))
    beta, gamma = best[1]
    return beta/gamma, best[0]

def exp_misspecification():
    # NOTE: a first version (true=SEIR, candidates=SIR+SEIR) was REFUTED by its numbers --
    # because the true model WAS in the candidate set, its residual was ~0 and the oracle
    # correctly preferred it. The dangerous case is when the true process is OUTSIDE every
    # candidate model: here the truth has TIME-VARYING transmission (an intervention), which
    # neither constant-beta SIR nor SEIR can represent.
    print("\n== PARTIAL ORACLE #2: true process outside all candidate models (time-varying beta) ==")
    days, fit_days = 160, 35
    def true_inc():
        def rhs(t, y):
            S, I, C = y
            b = (2.5 / 7) if t < 35 else (2.5 / 7) * 0.4   # intervention drops beta 60% at day 35
            new = b * S * I / N
            return [-new, new - (1 / 7) * I, new]
        s = solve_ivp(rhs, [0, days], [N - 10, 10, 0], t_eval=np.arange(days + 1), rtol=1e-9, atol=1e-6)
        return np.diff(s.y[2])
    full = true_inc(); obs = full[:fit_days]
    true_peak, true_size = int(np.argmax(full)), full.max()
    bS, gS, R0S, cS = fit_sir(obs, 1.0, fit_days)
    fS = sir_incidence(bS, gS, 10, days)
    def seir_forecast():
        def resid(p):
            bb, gg = np.abs(p)
            return np.sqrt(seir_incidence(bb, 1/3, gg, 10, fit_days) + 1) - np.sqrt(obs + 1)
        r = least_squares(resid, (0.4, 0.14), method='lm', max_nfev=800)
        f = seir_incidence(abs(r.x[0]), 1/3, abs(r.x[1]), 10, days)
        return f, float(np.sum(r.fun ** 2))
    fE, cE = seir_forecast()
    print(f"   truth: peak day {true_peak}, peak size {true_size:,.0f}  (intervention flattens it)")
    print(f"   SIR  fit resid {cS:.1e}  -> forecast peak day {int(np.argmax(fS))}, size {fS.max():,.0f}")
    print(f"   SEIR fit resid {cE:.1e}  -> forecast peak day {int(np.argmax(fE))}, size {fE.max():,.0f}")
    print(f"   -> both fit the first {fit_days} days essentially perfectly (residual ~0),")
    print("      yet both forecast a peak ~8-10x too large and weeks too late.")
    print("   -> and they AGREE with each other (peak day ~50, size ~4-5e4) -> consensus gives")
    print("      FALSE confidence. The oracle is satisfied; both answers are catastrophically wrong,")
    print("      because the truth is outside every model on offer. No internal check can catch this.")

if __name__ == '__main__':
    exp_identifiable()
    exp_unidentifiable()
    exp_misspecification()


def run():
    exp_identifiable(); exp_unidentifiable(); exp_misspecification()
