# experiments/

The complete raw research archive — every artifact produced while developing the
framework, preserved verbatim. These are standalone scripts, not an import target; run
them directly. For an annotated guide to every file, see [../docs/FILE-INDEX.md](../docs/FILE-INDEX.md).

Highlights:
- `selfnet*.asm` — neural nets written directly in x86-64 machine code that read and
  learn their own instructions.
- `polyglot*.py` — program repair across 13 languages.
- `quixbugs.py`, `me_as_model.py`, `sbfl.py` — the QuixBugs benchmark.
- `hard*.py`, `rung3*.py`, `agent*.py`, `coverage_gate.py`, `triage.py`, `probes.py` —
  the three difficulty rungs and the unified agent + gate + triage (distilled into
  `gvr/core.py` and `gvr/gate.py`).
- `bench_oss*.py`, `reverify2.py`, `fixnew.py`, `fuzz*.py`, `msp.py`,
  `*.patch` — the real `more-itertools` work, including the mergeable `#616` patch.
- `physics.py`, `epi.py`, `ethics.py` — the cross-domain studies (packaged copies live
  in `gvr/domains/`).
- `gen_charts.py`, `build_pdf.py` — the compiled report pipeline.
- `vpvnp/` — the 0.2.0 study: six consequences of VP ≠ VNP, each tested against a rule
  written before the run (`PREREG.md`, `REPORT.md`, scripts, `results/*.json`), plus the
  companion SAT-symmetry study (`symmetry_sat.py`).
