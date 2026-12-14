import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from typing import Dict, Iterable, List, Optional, Protocol, Tuple
from .models import LeanCompilerCheckResult
from .parser import declared_theorem_names, find_unfinished


# Lean's three standard axioms (see Lean reference manual, "Validating a Lean Proof").
STANDARD_AXIOMS = frozenset({"propext", "Classical.choice", "Quot.sound"})

# Names may themselves contain primes (`em'` prints as `'em''`), so match lazily up to the message text.
_AXIOMS_RE = re.compile(r"'(.+?)' depends on axioms:\s*\[(.*?)\]", re.DOTALL)
_NO_AXIOMS_RE = re.compile(r"'(.+?)' does not depend on any axioms")
# A trace counts only as a whole output line. Linters (e.g. Mathlib's unused-tactic linter) echo the probe's
# *source*, which contains `trace "LHG0:ran"` in quotes; matching that echo read never-run probes as run.
_PROBE_RE = re.compile(r"^LH([GFRTY])(\d+):ran\s*$", re.M)


def ran_markers(output: str):
    """{(kind, k)} for probe traces that actually executed."""
    return {(m.group(1), int(m.group(2))) for m in _PROBE_RE.finditer(output)}
_NATIVE_CACHE: Dict[Optional[str], Optional[str]] = {}  # lean binary -> built native extractor (per process)
EXTRACTOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lean", "lh_extract.lean")

# Every alternative must close its goal (`done`): a tactic that leaves goals behind makes Lean *log* an
# error and admit the `have`, which would read as success. Verified against Lean 4.36.0.
SUPPORT_TACTIC = "first | (assumption; done) | (rfl; done) | (decide; done) | (omega; done) | (simp_all; done)"
REFUTE_TACTIC = "first | (decide; done) | (omega; done) | (simp_all; done)"


def _probe_parts(k: int, formula: str):
    """Probe parts for claim k. Every part is wrapped in `first | … | skip` so it can never abort the tactic
    block, and traces a token when it actually ran. Verdicts need that positive evidence:
      goal    — `guard_target` succeeded (trace);
      fact    — the `have` ran (trace) and no error was logged inside its span (nested `by` failures are
                logged, not thrown);
      refuted — likewise for `¬ formula`;
      term    — a term (e.g. `h.symm`) elaborated in context (trace).
    Without the traces, a probe skipped by an earlier abort would read as success. Verified on Lean 4.36.0.
    """
    if formula.startswith("@@HYP:"):
        h, typ = formula[len("@@HYP:"):].split("\x1f", 1)
        return [("hyp", f'(first | (guard_hyp {h} : ({typ}); trace "LHY{k}:ran") | skip)')]
    if formula.startswith("@@TERM:"):
        term = formula[len("@@TERM:"):]
        return [("term", f'(first | (have lht_{k} := ({term}); clear lht_{k}; trace "LHT{k}:ran") | skip)')]
    return [
        ("goal", f'(first | (guard_target = ({formula}); trace "LHG{k}:ran") | skip)'),
        ("fact", f'(first | (have lhs_{k} : ({formula}) := (by {SUPPORT_TACTIC}); clear lhs_{k}; trace "LHF{k}:ran") | skip)'),
        ("refuted", f'(first | (have lhr_{k} : ¬ ({formula}) := (by {REFUTE_TACTIC}); clear lhr_{k}; trace "LHR{k}:ran") | skip)'),
    ]


class LeanCompilerProtocol(Protocol):
    def check_source(self, lean_source: str) -> LeanCompilerCheckResult:
        ...


class Lean4SubprocessChecker:
    """
    Live Lean 4 compiler / Lake hook.

    Runs `lake env lean <tmp.lean>` (when `project_dir` is given) or `lean <tmp.lean>`, then:
      * rejects non-zero exit codes (elaboration / kernel errors),
      * rejects `declaration uses 'sorry'` warnings,
      * appends `#print axioms <name>` for every declared theorem and rejects any axiom outside
        `allowed_axioms` (default: propext, Classical.choice, Quot.sound) — this catches `sorryAx`,
        user-declared `axiom`s, and `native_decide` (its auxiliary `_native` axioms).

    Threat model: this is an *honest-mode* check. Malicious meta-code can defeat `#print axioms`;
    for adversarial proofs use lean4checker / comparator.
    """

    def __init__(
        self,
        lean_bin: str = "lean",
        lake_bin: str = "lake",
        project_dir: Optional[str] = None,
        timeout_sec: float = 30.0,
        strict_binary: bool = False,
        allowed_axioms: Iterable[str] = STANDARD_AXIOMS,
        audit_axioms: bool = True,
        max_probe_passes: int = 4,
    ):
        self.lean_bin = lean_bin
        self.lake_bin = lake_bin
        self.project_dir = project_dir
        self.timeout_sec = timeout_sec
        self.strict_binary = strict_binary
        self.allowed_axioms = frozenset(allowed_axioms)
        self.audit_axioms = audit_axioms
        self.launches = 0  # Lean processes started by this checker (for benchmarking)
        self.max_probe_passes = max(2, max_probe_passes)

    def _run(self, path: str, extra: Optional[List[str]] = None) -> subprocess.CompletedProcess:
        lean_args = (extra or []) + [path]
        if self.project_dir and shutil.which(self.lake_bin):
            cmd, cwd = [self.lake_bin, "env", self.lean_bin] + lean_args, self.project_dir
        else:
            cmd, cwd = [self.lean_bin] + lean_args, None
        self.launches += 1
        env = dict(os.environ)
        lean_path = shutil.which(self.lean_bin)
        if lean_path:  # the extractor's `findSysroot` shells out to a bare `lean`
            env["PATH"] = os.path.dirname(os.path.abspath(lean_path)) + os.pathsep + env.get("PATH", "")
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=self.timeout_sec, env=env)

    def _run_args(self, lean_args: List[str]) -> subprocess.CompletedProcess:
        if self.project_dir and shutil.which(self.lake_bin):
            cmd, cwd = [self.lake_bin, "env", self.lean_bin] + lean_args, self.project_dir
        else:
            cmd, cwd = [self.lean_bin] + lean_args, None
        self.launches += 1
        env = dict(os.environ)
        lean_path = shutil.which(self.lean_bin)
        if lean_path:
            env["PATH"] = os.path.dirname(os.path.abspath(lean_path)) + os.pathsep + env.get("PATH", "")
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=self.timeout_sec, env=env)

    def _run_exe(self, exe: str, path: str, extra: Optional[List[str]] = None) -> subprocess.CompletedProcess:
        lean_path = shutil.which(self.lean_bin)
        env = dict(os.environ)
        if lean_path:
            env["PATH"] = os.path.dirname(os.path.abspath(lean_path)) + os.pathsep + env.get("PATH", "")
        if self.project_dir and shutil.which(self.lake_bin):
            cmd, cwd = [self.lake_bin, "env", exe, path] + (extra or []), self.project_dir
        else:
            cmd, cwd = [exe, path] + (extra or []), None
        self.launches += 1
        return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=self.timeout_sec, env=env)

    def _with_tmp(self, text: str, fn):
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", suffix=".lean", encoding="utf-8", delete=False) as tmp:
                tmp.write(text)
                tmp_path = tmp.name
            return fn(tmp_path)
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)

    def _native_extractor(self) -> Optional[str]:
        """Build the extractor as a native binary once per toolchain (≈5× faster than `lean --run`).

        Cached under $XDG_CACHE_HOME/lean_humanizer keyed by `lean --version` + extractor hash. Linked with
        -rdynamic (Lake's `supportInterpreter`), which elaborating Lean code from a binary requires.
        Returns None if the toolchain has no `leanc` or the build fails; callers then use `lean --run`.
        """
        lean = shutil.which(self.lean_bin)
        if lean in _NATIVE_CACHE:
            return _NATIVE_CACHE[lean]
        _NATIVE_CACHE[lean] = None
        leanc = os.path.join(os.path.dirname(os.path.abspath(lean)), "leanc") if lean else None
        if not lean or not leanc or not os.path.exists(leanc):
            return None
        try:
            ver = subprocess.run([lean, "--version"], capture_output=True, text=True, timeout=30).stdout.strip()
            src = open(EXTRACTOR, "rb").read()
            key = hashlib.sha256(ver.encode() + src).hexdigest()[:16]
            cache = os.path.join(os.environ.get("XDG_CACHE_HOME", os.path.expanduser("~/.cache")), "lean_humanizer", key)
            exe = os.path.join(cache, "lh_extract")
            if not os.path.exists(exe):
                os.makedirs(cache, exist_ok=True)
                shutil.copy(EXTRACTOR, os.path.join(cache, "lh_extract.lean"))
                env = dict(os.environ, PATH=os.path.dirname(os.path.abspath(lean)) + os.pathsep + os.environ.get("PATH", ""))
                subprocess.run([lean, "-c", "lh_extract.c", "lh_extract.lean"], cwd=cache, env=env,
                               check=True, capture_output=True, timeout=600)
                subprocess.run([leanc, "-rdynamic", "-o", "lh_extract.tmp", "lh_extract.c"], cwd=cache, env=env,
                               check=True, capture_output=True, timeout=600)
                os.replace(os.path.join(cache, "lh_extract.tmp"), exe)
            _NATIVE_CACHE[lean] = exe
        except (OSError, subprocess.SubprocessError):
            _NATIVE_CACHE[lean] = None
        return _NATIVE_CACHE[lean]

    def analyze_source(self, lean_source: str, positions: Optional[List[Tuple[int, int]]] = None) -> LeanCompilerCheckResult:
        """One Lean run: type-check + axiom audit + per-tactic goal states (via the bundled extractor).

        Falls back to `check_source` if the extractor cannot run, so correctness never depends on it.
        """
        if find_unfinished(lean_source) or self._resolve_command("<tmp>") is None or not os.path.exists(EXTRACTOR):
            return self.check_source(lean_source)
        names = declared_theorem_names(lean_source) if self.audit_axioms else []
        audited = lean_source  # the extractor reports every theorem's axioms from the environment itself
        try:
            native = self._native_extractor()
            pos_args = [f"{l}:{c}" for l, c in (positions or [])]
            if native:
                proc = self._with_tmp(audited, lambda p: self._run_exe(native, p, pos_args))
            else:
                proc = self._with_tmp(audited, lambda p: self._run_args(["--run", EXTRACTOR, p] + pos_args))
        except subprocess.TimeoutExpired:
            return LeanCompilerCheckResult(executed=True, passed=False, exit_code=124,
                                           stderr=f"Lean 4 analysis exceeded timeout ({self.timeout_sec}s).",
                                           diagnostics=["LEAN_TIMEOUT"], launches=self.launches)
        except OSError:
            return self.check_source(lean_source)
        tactics, messages, axiom_recs = [], [], []
        for line in proc.stdout.splitlines():
            try:
                obj = json.loads(line)
            except ValueError:
                continue
            kind = obj.get("kind")
            (tactics if kind == "tactic" else axiom_recs if kind == "axioms" else messages).append(obj)
        if proc.returncode != 0 or not (tactics or messages):
            return self.check_source(lean_source)  # extractor failed: plain check decides
        errors = [m for m in messages if m["severity"] == "error"]
        text = "\n".join(m["text"] for m in messages)
        diagnostics = [f"{m['line']}:{m['col']}: {m['severity']}: {m['text'].splitlines()[0]}"
                       for m in messages if m["severity"] in ("error", "warning")]
        passed = not errors
        if "declaration uses 'sorry'" in text:
            passed = False
            diagnostics.append("UNFINISHED_PROOF_SORRY")
        axioms = None
        if self.audit_axioms and (names or axiom_recs):
            axioms = sorted({a for r in axiom_recs for a in r["axioms"]})
            for ax in axioms:
                if ax not in self.allowed_axioms:
                    passed = False
                    diagnostics.append(f"NONSTANDARD_AXIOM:{ax}")
            if not errors and names and not axiom_recs:
                passed = False  # fail closed: theorems declared but no audit records
                diagnostics.append("AXIOM_AUDIT_MISSING")
        return LeanCompilerCheckResult(
            executed=True, passed=passed, exit_code=1 if errors else 0,
            stdout="\n".join(m["text"] for m in messages if m["severity"] == "info"),
            stderr="\n".join(m["text"] for m in errors), diagnostics=diagnostics, axioms=axioms,
            tactics=tactics, launches=self.launches,
            theorem_names=sorted({r["name"] for r in axiom_recs}) or None,
        )

    def _audit(self, out: str, names: List[str], passed: bool, diagnostics: List[str], compiled_ok: bool):
        axioms, reported = [], set()
        for m in _AXIOMS_RE.finditer(out):
            reported.add(m.group(1))
            axioms.extend(a.strip() for a in m.group(2).replace("\n", " ").split(",") if a.strip())
        reported.update(m.group(1) for m in _NO_AXIOMS_RE.finditer(out))
        axioms = sorted(set(axioms))
        for ax in axioms:
            if ax not in self.allowed_axioms:
                passed = False
                diagnostics.append(f"NONSTANDARD_AXIOM:{ax}")
        if compiled_ok:
            short = {r.split(".")[-1] for r in reported}
            for n in names:
                if n not in reported and n.split(".")[-1] not in short:
                    passed = False
                    diagnostics.append(f"AXIOM_AUDIT_MISSING:{n}")
        return passed, axioms

    def probe(self, lean_source: str, probes: List[Tuple[int, int, int, str]], names: Iterable[str],
              after_line: Optional[int] = None):
        """Run probes. A probe whose text fails to *parse* aborts the rest of the tactic block, so every other
        result of that run is void: drop the unparseable claims and re-run, until a run parses cleanly. Lean
        reports only the first parse error per block, so one retry is not enough (Tier E HELD false reject).
        If runs are exhausted, every remaining claim gets no verdict ("none")."""
        dropped: set = set()
        keep = list(probes)
        resolved: Dict[str, bool] = {}
        for _ in range(self.max_probe_passes):
            results, res, bad_ids = self._probe_once(lean_source, keep, names, after_line)
            resolved = res or resolved
            if not bad_ids:
                break
            dropped |= bad_ids
            keep = [p for p in keep if p[0] not in bad_ids]
        else:
            dropped |= {p[0] for p in keep}
            results = {}
        for p in probes:
            if p[0] in dropped:
                results.setdefault((p[0], p[1], p[2]), set()).add("none")
        return results, resolved

    def _probe_once(self, lean_source: str, probes: List[Tuple[int, int, int, str]], names: Iterable[str],
                    after_line: Optional[int] = None):
        """One Lean run that evaluates formula probes in place and resolves identifiers.

        probes: (claim_id, line, col, formula) — inserted just before the tactic at (line, col).
        Returns ({(claim_id, line, col): result}, {name: exists}); ({}, {}) if Lean cannot run.
        """
        names = [n for n in dict.fromkeys(names) if re.fullmatch(r"[^\W\d][\w'!?]*(?:\.[\w'!?]+)*", n)]
        if (not probes and not names) or self._resolve_command("<tmp>") is None:
            return {}, {}, set()
        lines = lean_source.rstrip("\n").split("\n")
        by_line: Dict[int, Dict[int, List[int]]] = {}
        for k, (cid, line, col, formula) in enumerate(probes):
            by_line.setdefault(line, {}).setdefault(col, []).append(k)
        out: List[str] = []
        spans: Dict[int, Dict[str, Tuple[int, int, int]]] = {}  # k -> tag -> (out_line, start, end)

        def emit(prefix_len: int, ks: List[int], out_line: int):
            text, pos = "", prefix_len
            for k in ks:
                for tag, part in _probe_parts(k, probes[k][3]):
                    if text:
                        text += "; "
                        pos += 2
                    spans.setdefault(k, {})[tag] = (out_line, pos, pos + len(part))
                    text += part
                    pos += len(part)
            return text

        # `#check` probes go right after the proof body (inside its namespaces/opens) when after_line is given.
        check_at = None
        if after_line is not None and names:
            check_at = len(lines) + 1
            for j in range(after_line + 1, len(lines) + 1):
                if lines[j - 1].strip() and not lines[j - 1][0].isspace():
                    check_at = j
                    break
        first_check = None
        for idx, line in enumerate(lines, start=1):
            if idx == check_at:
                first_check = len(out) + 1
                out.extend(f"#check @{n}" for n in names)
            cols = by_line.get(idx, {})
            inline = {}
            for col in sorted(cols):
                if line[:col].strip() == "":  # step starts its line: probe on a new line above, same indent
                    out.append(" " * col + emit(col, cols[col], len(out) + 1))
                else:
                    inline[col] = cols[col]
            new, shift = line, 0
            for col in sorted(inline):
                blob = emit(col + shift, inline[col], len(out) + 1) + "; "
                new = new[:col + shift] + blob + new[col + shift:]
                shift += len(blob)
            out.append(new)
        body = "\n".join(out) + "\n\n"
        if first_check is None:
            first_check = body.count("\n") + 1
            body += "".join(f"#check @{n}\n" for n in names)
        try:
            proc = self._with_tmp(body, self._run)
        except (subprocess.TimeoutExpired, OSError):
            return {}, {}, set()
        out_text = proc.stdout + proc.stderr
        errs_full = [(int(m.group(1)), int(m.group(2)), m.group(3)) for m in re.finditer(r":(\d+):(\d+): error[^:]*: ?(.*)", out_text)]
        errors = [(l, c) for l, c, _ in errs_full]
        parse_errs = [(l, c) for l, c, t in errs_full if "unexpected" in t or re.search(r"\bexpected\b", t)]
        # Attribute each parse error to the probe whose text contains it; only an error outside every probe
        # (rare) condemns all probes on its line. Co-located good probes then survive the retry.
        def _hit(v, l, c):
            return v[0] == l and v[1] <= c <= v[2]
        bad_k = {k for k in spans if any(_hit(v, l, c) for v in spans[k].values() for l, c in parse_errs)}
        loose = {l for l, c in parse_errs if not any(_hit(v, l, c) for k in spans for v in spans[k].values())}
        bad_k |= {k for k in spans if any(v[0] in loose for v in spans[k].values())}
        ran = ran_markers(out_text)
        results: Dict[Tuple[int, int, int], set] = {}
        for k, (cid, line, col, _) in enumerate(probes):
            got = set()
            if k in bad_k:
                results.setdefault((cid, line, col), set()).add("none")  # unparseable probe: no verdict
                continue
            if "hyp" in spans[k]:
                results.setdefault((cid, line, col), set()).add("hyp_ok" if ("Y", k) in ran else "hyp_bad")
                continue
            if "term" in spans[k]:
                results.setdefault((cid, line, col), set()).add("term_ok" if ("T", k) in ran else "term_bad")
                continue
            if ("G", k) in ran:
                got.add("goal")
            for tag, mark in (("fact", "F"), ("refuted", "R")):
                ol, st, en = spans[k][tag]
                if (mark, k) in ran and not any(el == ol and st <= ec < en for el, ec in errors):
                    got.add(tag)
            results.setdefault((cid, line, col), set()).update(got or {"none"})
        bad_lines = {el for el, _ in errors}
        resolved = {n: (first_check + i) not in bad_lines for i, n in enumerate(names)}
        bad_ids = {probes[k][0] for k in bad_k}
        return results, resolved, bad_ids

    def is_available(self) -> bool:
        return shutil.which(self.lean_bin) is not None or shutil.which(self.lake_bin) is not None

    def _resolve_command(self, path: str) -> Optional[List[str]]:
        has_lake = shutil.which(self.lake_bin) is not None
        has_lean = shutil.which(self.lean_bin) is not None
        if self.project_dir and has_lake:
            return [self.lake_bin, "env", self.lean_bin, path]
        if has_lean:
            return [self.lean_bin, path]
        return None

    def resolve_names(self, lean_source: str, names: Iterable[str]) -> Dict[str, bool]:
        """Ask Lean whether each name is a constant in the source's environment (same imports)."""
        return self.probe(lean_source, [], names)[1]

    def check_source(self, lean_source: str) -> LeanCompilerCheckResult:
        # Fast static guard: token-level, comment-aware (no false hits on `sorry_free`, `readmit`, comments).
        hits = find_unfinished(lean_source)
        if hits:
            where = ", ".join(f"line {ln}: {tok}" for ln, tok in hits)
            return LeanCompilerCheckResult(
                executed=False, passed=False, exit_code=2,
                stderr=f"Proof contains forbidden placeholder ({where}).",
                diagnostics=["UNFINISHED_PROOF_SORRY"],
            )

        probe_cmd = self._resolve_command("<tmp>")
        if probe_cmd is None:
            if self.strict_binary:
                return LeanCompilerCheckResult(
                    executed=False, passed=False, exit_code=127,
                    stderr="No usable Lean 4 binary (need `lean` in PATH, or `lake` plus project_dir) while strict_binary=True.",
                    diagnostics=["LEAN_BINARY_MISSING"],
                )
            return LeanCompilerCheckResult(
                executed=False, passed=True, exit_code=0,
                stdout="Skipped live Lean 4 kernel check (no usable lean/lake binary).",
                diagnostics=["LEAN_BINARY_SKIPPED"],
            )

        names = declared_theorem_names(lean_source) if self.audit_axioms else []
        audited = lean_source
        if names:
            audited = lean_source.rstrip("\n") + "\n\n" + "\n".join(f"set_option pp.fullNames true in\n#print axioms {n}" for n in names) + "\n"

        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", suffix=".lean", encoding="utf-8", delete=False) as tmp:
                tmp.write(audited)
                tmp_path = tmp.name
            proc = self._run(tmp_path)
        except subprocess.TimeoutExpired:
            return LeanCompilerCheckResult(
                executed=True, passed=False, exit_code=124,
                stderr=f"Lean 4 type-checking exceeded timeout ({self.timeout_sec}s).",
                diagnostics=["LEAN_TIMEOUT"],
            )
        except OSError as exc:
            return LeanCompilerCheckResult(
                executed=False, passed=False, exit_code=126,
                stderr=f"Failed to launch Lean: {exc}", diagnostics=["LEAN_EXEC_FAILED"],
            )
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.remove(tmp_path)

        out = proc.stdout + "\n" + proc.stderr
        diagnostics = [ln.strip() for ln in out.splitlines() if "error" in ln.lower() or "warning:" in ln.lower()]
        passed = proc.returncode == 0

        if "declaration uses 'sorry'" in out:
            passed = False
            diagnostics.append("UNFINISHED_PROOF_SORRY")

        axioms: Optional[List[str]] = None
        if names:
            passed, axioms = self._audit(out, names, passed, diagnostics, compiled_ok=proc.returncode == 0)

        return LeanCompilerCheckResult(
            executed=True, passed=passed, exit_code=proc.returncode,
            stdout=proc.stdout.strip(), stderr=proc.stderr.strip(),
            diagnostics=diagnostics, axioms=axioms, launches=self.launches,
        )
