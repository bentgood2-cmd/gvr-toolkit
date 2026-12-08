# Benchmarks

Four evaluation layers, from authored toy bugs to real open-source bugs. Numbers are
as produced in-session; re-running the scripts reproduces them.

## 1. QuixBugs (`quixbugs.py`, `me_as_model.py`, `sbfl.py`)

Classic single-line-ish bug benchmark.

- **Blind mutation generator**: ~22% fixed. Mutations are cheap but only reach bugs
  expressible as a single operator/constant edit.
- **Claude as code model** (`me_as_model.py`): 100% (27/27 after a one-iteration
  repair of `subsequences`, where the counterexample revealed an exclusive-vs-inclusive
  bound).
- **Fault localization** (`sbfl.py`, Ochiai): mixed — helped only when tests gave a
  pass/fail contrast; underperformed random on all-failing bugs. Reported as a
  negative, not buried.

**Honest conclusion:** the learned ranking (verifier/SBFL features) did **not**
reliably transfer across diverse bugs; the generator is the lever.

## 2. The three rungs (authored, increasingly hard oracles)

### Rung 1 — subtle algorithmic bugs (`hard.py` / `hard_fix.py`)
8 bugs: Dijkstra (visited-at-relax), Kahn topo (enqueue timing), LRU (get recency),
interval merge (touching), `lower_bound` (off-by-one), edit distance (missing
substitution), quickselect (partition bound / hang), union-find (one-hop find). Oracle:
differential vs an independent reference + invariants, smallest-first.
**Result: 8/8 fixed and verified** (each over hundreds of randomized inputs).

### Rung 2 — correct output, so the oracle is the hard part (`hard2.py` / `hard2_fix.py`)
Accidentally-quadratic `dedupe`/`pair_count` and a threading lost-update race. A
pass/fail oracle is blind to these. Oracles: log-log **scaling slope** and a
**stress-scheduled** invariant.
**Result: 3/3** — after the oracle itself was fixed twice (a path graph that never
filled the BFS queue; a GIL-safe local RMW that never raced). The bug was in the
verifier, not the code.

### Rung 3 — no reference possible / the oracle may be wrong (`rung3.py` / `rung3_fix.py`)
Metamorphic oracles: RLE `decode(encode(x))==x`; `variance` shift-invariance (catches
catastrophic cancellation with no true value); Floyd-Warshall metric axioms. Plus
**verify-the-verifier**: given several oracles for `median`, auto-flag the one that
rejects known-correct implementations.
**Result: 3/3 metamorphic + faulty oracle correctly identified.** Honest limit:
metamorphic relations are necessary, not sufficient.

## 3. `exactly_n` optimization (`optimize_exactly_n.py`, `opcount.py`)

A case study in *which oracle an optimization needs*:
- A correctness oracle is **blind** to a constant-factor optimization — every variant
  passes it.
- A **timed A/B** (correctness held fixed) showed the real win (~6× on the hot path)
  and rejected a slower first attempt of mine, teaching the right technique
  (offload the skip to `islice` at C speed).
- A **deterministic** oracle refuted my story: peak memory is O(1) for all variants
  (`ilen` streams via a `maxlen=1` deque), so the win is allocation churn, not peak —
  *irreducibly empirical*, not a clean invariant. The assertable contract that
  survived is **bounded consumption** (`opcount.py`), which catches a `sum()`-based
  rewrite that passes values but over-reads and would hang on infinite input.

## 4. Real bugs on `more-itertools` (`bench_oss.py`, `bench_oss2.py`, …)

BugsInPy-style: check out the **buggy parent** of a historical fix commit, overlay only
the fix's regression test (the oracle), confirm it fails, then fix *blind* with
Claude-as-generator against the maintainer's own test.

- **Reproduce yield:** 4/11 with v1 detection → **12/26** with v2 (`bench_oss2.py`,
  which runs touched test classes before/after overlay, catching *modified* tests, not
  just added ones).
- **Blind fixes, full-class verified (`reverify2.py`, `fixnew.py`):** `chunked_even`,
  `bucket`, `numeric_range.__reversed__`, `partial_product`+`gray_product`, `exactly_n`,
  `sliced`, `interleave_evenly`, `one`/`only` — **8/8 attempted**, each matching the
  maintainer's fix on the dimension the test checks (4 verbatim-equivalent).
- **Critical correction:** first-pass was reported as 5/5, but the harness ran one test
  node, not the full class. Full-class verification revealed the true rate was 3/5 —
  `chunked_even` diverged on negative `n`, and `partial_product` fixed one of two
  functions the commit touched. Both misses were the *harness under-verifying*, not the
  generation. Corrected to 8/8 once the oracle was complete.

**Honest scope:** this is one library, hand-mined, bugs already fixed upstream (that is
what gives the ground truth). It is "8/8 attempted on hand-mined bugs," **not** a
general fix rate — a real rate needs an established corpus (BugsInPy/Defects4J) the
sandbox can't provision.

## 5. Fuzzing HEAD for *open* bugs (`fuzz.py`, `fuzz2.py`, `fuzz3.py`)

Contract/differential/metamorphic fuzzing of `more-itertools 11.2.1`: ~18,000 seeds,
~25 checks, 160 doctests, `numeric_range` extremes vs builtin `range`.
**Result: zero bugs found.** Four candidate "bugs" all dissolved under scrutiny into
test errors (non-iterable input to `flatten`, a numeric predicate on strings) or
intended behavior (`range` overflows `len()` above `sys.maxsize` too). The null result
is reported as-is; no bug was manufactured.

## 6. The 0.2.0 study: six consequences of VP ≠ VNP (`experiments/vpvnp/`)

Hypotheses, metrics and add/don't-add rules were written before any run (`PREREG.md`).
Every number below comes from `results/*.json`; full write-up in `REPORT.md`.

| Claim | Measurement | Result | Verdict |
|---|---|---|---|
| C1 higher-order strength not predictable from first order | 12 functions, all 1 010 2nd-order and 4 566 3rd-order mutants enumerated | survivor recall 0.55 (95 % CI 0.35–0.73); 7/10 misses were equivalent rewrites | rule met; weak in substance |
| C2 report a bound | Clopper–Pearson, 1 000 resamples per cell | coverage 0.987 (min 0.955); zero-hit samples in up to 77 % of n=50 runs | supported |
| C3 signed relations pin, tallies don't | exact accepted sets over [−3,3]^d, 50 seeds/cell | Σr² ≡ per-point signed; Σr (signed aggregate) worst | **refuted**; invariance rule instead |
| C3 probe vs local gate | 200 instances; shipped physics domain | probe 200/200 vs local 0/200; physics: 11 rotations survive, local gate AUTO_MERGE | probe added |
| C4 impossibility certificates | 600 instances vs brute force | 0 false; 300/400 certified; rank-deficient in-span 0/100 | supported |
| C5 spec gate | 3 functions × 4 spec conditions + wrong reference | vacuous 3/3 (gate 1/3), weak sampler 3/3 (gate 1/3), weaker property 1/3 (gate 2/3), 0 false alarms | supported; my prediction was wrong |
| C6 proven floor ≠ cost | — | asymptotic bounds, unspecified constants | doc note only |
