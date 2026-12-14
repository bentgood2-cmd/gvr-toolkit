# Python API reference (0.5.4)

Everything below is exported from `lean_humanizer` (`from lean_humanizer import …`), except `drift`, which lives in `lean_humanizer.oracle`.

```python
from lean_humanizer import GenerateVerifyRepairEngine, ProofAlignmentVerifier, Lean4SubprocessChecker
checker = Lean4SubprocessChecker(project_dir="/path/to/mathlib4", timeout_sec=120)
engine = GenerateVerifyRepairEngine(verifier=ProofAlignmentVerifier(compiler=checker))
result = engine.run(open("Proof.lean").read(), theorem="my_theorem")
print(result.final_narrative, result.converged, result.kernel_verified, result.certificate_sha256)
```

## Engine

### `GenerateVerifyRepairEngine(backend=None, parser=None, verifier=None, max_repairs=5, second_kernel=None, second_kernel_policy="optional")`
| Parameter | Default | Meaning |
|---|---|---|
| `backend` | `RuleBasedHumanizerBackend()` | Any object with `generate_initial(spec)` and `repair(spec, segments, report)` (protocol `HumanizerBackend`) |
| `parser` | `Lean4ProofParser()` | |
| `verifier` | `ProofAlignmentVerifier()` (no Lean) | |
| `max_repairs` | 5 | Repair rounds after the first draft |
| `second_kernel` | `None` | A `SecondKernelChecker`; run only on proofs Lean verified |
| `second_kernel_policy` | `"optional"` | `"required"` withholds the certificate when the tools are missing |

`VERSION = "0.5.4"`.

**`run(lean_source: str, theorem: str | None = None) -> GVRResult`.** Parses, prepares goal states, runs the loop and the oracles, and returns the result. Raises `ValueError` for sources the parser refuses (no declaration, term-mode proof, malformed header, empty body, unknown `theorem`).

### `RuleBasedHumanizerBackend()`
The deterministic narrator. `render_step(step) -> HumanizedSegment`, `generate_initial(spec)`, `repair(spec, segments, report)`.

### `LocalLLMHumanizerBackend(endpoint="http://127.0.0.1:11434/api/chat", model="qwen2.5-coder:7b", api_style="ollama", timeout_sec=20.0, transport=None, fallback_after=2)`
| Parameter | Meaning |
|---|---|
| `endpoint` | Chat endpoint: Ollama `/api/chat` or OpenAI-compatible `/v1/chat/completions` |
| `api_style` | `"ollama"` (schema in `format`) or `"openai"` (`response_format: json_schema`) |
| `timeout_sec` | Per request |
| `transport` | `callable(url, payload, timeout) -> dict` replacing HTTP (for tests, proxies, other servers) |
| `fallback_after` | LLM repair attempts per run before the deterministic narrator takes over |

Attributes: `used_fallback` (bool, per run). The JSON schema is `lean_humanizer.llm_backend.JSON_SEGMENT_SCHEMA`.

## Verifier

### `ProofAlignmentVerifier(compiler=None, unresolved_names="error", claims="warn")`
| Parameter | Meaning |
|---|---|
| `compiler` | A Lean checker: `Lean4SubprocessChecker`, `RecordingCompiler`, `SnapshotCompiler`, or any object with `check_source` (and optionally `analyze_source`, `probe`, `resolve_names`) |
| `unresolved_names` | `"error"` or `"warn"`: unknown identifiers when Lean cannot resolve them |
| `claims` | `"warn"` or `"strict"`: severity of `UNVERIFIED_CLAIM` |

- **`prepare(spec) -> None`.** Runs the cached Lean analysis and sets `goals_before` / `goals_after` on each step.
- **`verify(spec, segments) -> VerificationReport`.** Runs every check.

## Lean checker

### `Lean4SubprocessChecker(lean_bin="lean", lake_bin="lake", project_dir=None, timeout_sec=30.0, strict_binary=False, allowed_axioms=STANDARD_AXIOMS, audit_axioms=True, max_probe_passes=4)`
| Parameter | Meaning |
|---|---|
| `project_dir` | Lake project; Lean runs as `lake env lean` there |
| `timeout_sec` | Per Lean launch. Mathlib files with heavy imports may need more than the default |
| `strict_binary` | No Lean binary → reject (`LEAN_BINARY_MISSING`) instead of skip |
| `allowed_axioms` | Default `{"propext", "Classical.choice", "Quot.sound"}` |
| `audit_axioms` | Turn the axiom audit off only for experiments |
| `max_probe_passes` | Probe re-runs after parse errors (minimum 2) |

| Method | Returns |
|---|---|
| `analyze_source(src, positions=None)` | `LeanCompilerCheckResult` with `tactics` (goal states at `positions`), `axioms` and `theorem_names` |
| `check_source(src)` | `LeanCompilerCheckResult` from a plain `lean` run plus `#print axioms` |
| `probe(src, probes, names, after_line=None)` | `({(id, line, col): set_of_tags}, {name: exists})`. `probes` are `(id, line, col, formula)`; a formula may be prefixed `@@HYP:name\x1ftype` or `@@TERM:term` |
| `resolve_names(src, names)` | `{name: bool}` |
| `is_available()` | `lean` or `lake` on PATH |

Attribute `launches`: Lean processes started (for benchmarking).

## Oracles (`lean_humanizer.oracle`)

### `SecondKernelChecker(lean_bin=None, project_dir=None, allowed_axioms=DEFAULT_AXIOMS, timeout_sec=900, leanexport_bin=None, nanoda_bin=None)`
- **`check(lean_source, theorem_names=None) -> SecondKernelResult`.** Runs the second kernel.
- **`available() -> bool`.** Whether the tools are installed.
- **`version() -> str`.** The checker's version.

Binaries default to the ones next to `lean`, else PATH.

### `SecondKernelResult`
`verdict` (`accepted` | `rejected` | `incomplete` | `timeout` | `unavailable`), `checker`, `declarations`, `targets`, `detail`, `seconds`; property `accepted`.

### `RecordingCompiler(inner, meta=None)`
Wraps a live checker and records its answers. `snapshot(extra=None) -> dict` returns a sealed deep copy. Every other attribute is passed through to `inner`.

### `SnapshotCompiler(snapshot: dict)`
Answers from a sealed snapshot. It raises `ValueError` on a wrong `format` or a broken seal. Attribute `misses: list[str]` lists the queries it could not answer.

### Functions
| Function | Purpose |
|---|---|
| `drift(live: dict, stored: dict) -> list[str]` | Human-readable differences between two snapshots |
| `seal(snapshot)` | Set the seal (`sha256`) |
| `check_seal(snapshot)` | Check the seal |
| `canonical(snapshot)` | The canonical JSON the seal covers |
| `export_theorem_names(ndjson)` | Names of the `thm` records in a lean4export file |

Constant: `SNAPSHOT_FORMAT = "lean-humanizer-oracle/1"`.

## Parser

### `Lean4ProofParser().parse(lean_source, theorem=None) -> TheoremSpec`
Module functions in `lean_humanizer.parser`:
- `declared_theorem_names(src)`;
- `find_unfinished(src) -> [(line, token)]`;
- `strip_comments(src)`;
- `split_top_level(text, sep)`.

## Data models (`lean_humanizer.models`, all dataclasses)

### `ProofStep`
`step_id` (`"S1"`…), `line_no`, `col`, `tactic` (head token), `raw` (step text), `introduced_symbols`, `referenced_symbols`, `goal_focus`, `branch_label` (e.g. `"| succ n ih"`), `is_terminal`, `goals_before`, `goals_after` (lists of Lean-printed goals, or `None` if not analysed).

### `TheoremSpec`
`name`, `signature`, `hypotheses`, `conclusion`, `steps`, `source_hash`, `raw_source`.

### `HumanizedSegment`
`step_id`, `tactic`, `prose`, `cited_symbols`. This is the narration format, for `--narrative-in` too:
```json
{"segments": [{"step_id": "S1", "tactic": "simp", "prose": "Simplify with `Nat.add_zero`; the goal becomes `n ≤ m + 1`.",
               "cited_symbols": ["Nat.add_zero"]}]}
```

### `VerificationFinding`
`code`, `severity` (`"ERROR"` | `"WARN"`), `step_id`, `message`, `repair_hint`.

### `VerificationReport`
| Field | Meaning |
|---|---|
| `passed` | No ERROR finding and full coverage |
| `coverage_score` | Fraction of steps with a segment |
| `hallucination_count` | Grounding and content errors counted |
| `order_violations` | Out-of-order segments |
| `findings` | List of `VerificationFinding` |
| `compiler_check` | The `LeanCompilerCheckResult` |
| `claims` | `{"supported", "refuted", "open", "misstated"}` counts |

### `LeanCompilerCheckResult`
`executed`, `passed`, `exit_code`, `stdout`, `stderr`, `diagnostics`, `axioms`, `tactics` (raw extractor records), `launches`, `theorem_names`.

### `GVRTraceStep`
`iteration`, `phase` (`"GENERATE+VERIFY"` | `"REPAIR+VERIFY"`), `passed`, `coverage_score`, `finding_codes`, `duration_ms`.

### `GVRResult`
| Field | Meaning |
|---|---|
| `theorem_name`, `version` | |
| `converged` | The final report passed (and no oracle withheld) |
| `iterations` | Repair rounds used |
| `final_narrative` | Header plus numbered segments |
| `segments`, `report`, `trace` | |
| `certificate_sha256` | Hash of the certificate payload |
| `kernel_verified` | Lean ran and accepted, and no oracle withheld |
| `second_kernel` | Dict of the `SecondKernelResult`, or the recorded verdict in a replay |
| `oracle_snapshot_sha256`, `oracle_snapshot` | When recording |
| `replayed` | The verdict came from a snapshot |
