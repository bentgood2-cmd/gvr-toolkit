"""Oracles that back up Lean's answers (v0.5.1).

1. ``SecondKernelChecker`` re-checks an accepted proof with an independent type checker: the file is compiled to an
   .olean, the dependency closure of its theorems is exported with ``leanexport`` (lean4export) and checked by
   ``nanoda_bin`` (a Lean 4 kernel written in Rust, https://github.com/ammkrn/nanoda_lib). Fails closed.
2. ``RecordingCompiler`` / ``SnapshotCompiler``: a hash-pinned snapshot of every answer Lean gave the verifier
   (goal states, kernel + axiom audit, formula/hypothesis probes, name resolution). Replaying it needs no Lean.
   A query the snapshot cannot answer is recorded as a miss; the verifier then fails with ``ORACLE_INCOMPLETE``,
   so an offline replay never passes something live Lean was not asked about.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from .models import LeanCompilerCheckResult
from .parser import declared_theorem_names

SNAPSHOT_FORMAT = "lean-humanizer-oracle/1"
DEFAULT_AXIOMS = ("propext", "Classical.choice", "Quot.sound")


# ----------------------------------------------------------------------------------------------- second kernel
@dataclass
class SecondKernelResult:
    verdict: str  # accepted | rejected | incomplete | timeout | unavailable
    checker: str = ""
    declarations: int = 0
    targets: List[str] = field(default_factory=list)
    detail: str = ""
    seconds: float = 0.0

    @property
    def accepted(self) -> bool:
        return self.verdict == "accepted"


_CHECKED_RE = re.compile(r"Checked (\d+) declarations with no typechecker errors")


def export_theorem_names(ndjson_text: str) -> List[str]:
    """Names of the `thm` declarations in a lean4export (format 3) file."""
    names: Dict[int, str] = {0: ""}
    thms: List[int] = []
    for line in ndjson_text.splitlines():
        if line.startswith('{"in":'):
            o = json.loads(line)
            if "str" in o:
                pre = names.get(o["str"]["pre"], "")
                names[o["in"]] = (pre + "." if pre else "") + o["str"]["str"]
            elif "num" in o:
                pre = names.get(o["num"]["pre"], "")
                names[o["in"]] = (pre + "." if pre else "") + str(o["num"]["i"])
        elif line.startswith('{"thm":'):
            thms.append(json.loads(line)["thm"]["name"])
    return [names.get(i, "?") for i in thms]


class SecondKernelChecker:
    """Independent re-check of an accepted proof: lean -o → leanexport → nanoda_bin."""

    def __init__(self, lean_bin: Optional[str] = None, project_dir: Optional[str] = None,
                 allowed_axioms: Iterable[str] = DEFAULT_AXIOMS, timeout_sec: int = 900,
                 leanexport_bin: Optional[str] = None, nanoda_bin: Optional[str] = None):
        self.lean_bin = lean_bin or shutil.which("lean") or "lean"
        bindir = os.path.dirname(os.path.abspath(self.lean_bin)) if os.path.sep in self.lean_bin else ""
        def find(name, given):
            if given:
                return given
            cand = os.path.join(bindir, name) if bindir else ""
            return cand if cand and os.path.exists(cand) else shutil.which(name)
        self.leanexport_bin = find("leanexport", leanexport_bin)
        self.nanoda_bin = find("nanoda_bin", nanoda_bin)
        self.lake_bin = find("lake", None)
        self.project_dir = project_dir
        self.allowed_axioms = list(allowed_axioms)
        self.timeout_sec = timeout_sec
        self._lean_path: Optional[str] = None

    def available(self) -> bool:
        return bool(self.leanexport_bin and self.nanoda_bin and (shutil.which(self.lean_bin) or os.path.exists(self.lean_bin)))

    def _env(self) -> Dict[str, str]:
        env = dict(os.environ)
        bindir = os.path.dirname(os.path.abspath(shutil.which(self.lean_bin) or self.lean_bin))
        env["PATH"] = bindir + os.pathsep + env.get("PATH", "")  # leanexport spawns `lean`
        return env

    def _base_lean_path(self) -> str:
        if self._lean_path is None:
            if self.project_dir and self.lake_bin:
                out = subprocess.run([self.lake_bin, "env", "printenv", "LEAN_PATH"], cwd=self.project_dir,
                                     capture_output=True, text=True, timeout=300, env=self._env())
                self._lean_path = out.stdout.strip()
            else:
                out = subprocess.run([self.lean_bin, "--print-libdir"], capture_output=True, text=True, timeout=60,
                                     env=self._env())
                self._lean_path = out.stdout.strip()
        return self._lean_path

    def version(self) -> str:
        try:
            out = subprocess.run([self.nanoda_bin, "--help"], capture_output=True, text=True, timeout=30)
            m = re.search(r"nanoda_bin\s+([\d.]+)", out.stdout + out.stderr)
            return "nanoda_bin " + (m.group(1) if m else "?")
        except (OSError, subprocess.TimeoutExpired):
            return "nanoda_bin ?"

    def check(self, lean_source: str, theorem_names: Optional[List[str]] = None) -> SecondKernelResult:
        import time
        t0 = time.perf_counter()
        if not self.available():
            return SecondKernelResult("unavailable", detail="leanexport/nanoda_bin not found")
        targets = list(dict.fromkeys(theorem_names or declared_theorem_names(lean_source)))
        if not targets:
            return SecondKernelResult("incomplete", detail="no theorem names to check")
        res = SecondKernelResult("incomplete", checker=self.version(), targets=targets)
        with tempfile.TemporaryDirectory(prefix="lh_oracle_") as tmp:
            mod = "LhOracle"
            src = os.path.join(tmp, mod + ".lean")
            with open(src, "w", encoding="utf-8") as fh:
                fh.write(lean_source)
            lp = self._base_lean_path()
            env = self._env()
            env["LEAN_PATH"] = lp
            try:
                comp = subprocess.run([self.lean_bin, f"--root={tmp}", "-o", os.path.join(tmp, mod + ".olean"), src],
                                      capture_output=True, text=True, timeout=self.timeout_sec, env=env, cwd=tmp)
                if comp.returncode != 0 or not os.path.exists(os.path.join(tmp, mod + ".olean")):
                    res.detail = "compile failed: " + (comp.stdout + comp.stderr)[-300:]
                    return self._done(res, t0)
                env["LEAN_PATH"] = tmp + os.pathsep + lp
                export_path = os.path.join(tmp, "export.ndjson")
                with open(export_path, "w", encoding="utf-8") as out:
                    ex = subprocess.run([self.leanexport_bin, mod, "--", *targets], stdout=out, stderr=subprocess.PIPE,
                                        text=True, timeout=self.timeout_sec, env=env, cwd=tmp)
                if ex.returncode != 0:
                    res.detail = "export failed: " + ex.stderr[-300:]
                    return self._done(res, t0)
                with open(export_path, encoding="utf-8") as fh:
                    exported = set(export_theorem_names(fh.read()))
                missing = [t for t in targets if t not in exported]
                if missing:
                    res.detail = f"export lacks {missing[:3]}"
                    return self._done(res, t0)
                cfg = os.path.join(tmp, "nanoda.json")
                with open(cfg, "w") as fh:
                    json.dump({"export_file_path": export_path, "use_stdin": False,
                               "permitted_axioms": self.allowed_axioms, "unpermitted_axiom_hard_error": False,
                               "nat_extension": True, "string_extension": True, "print_success_message": True}, fh)
                ck = subprocess.run([self.nanoda_bin, cfg], capture_output=True, text=True, timeout=self.timeout_sec)
            except subprocess.TimeoutExpired:
                res.verdict, res.detail = "timeout", f"> {self.timeout_sec}s"
                return self._done(res, t0)
            except OSError as e:
                res.verdict, res.detail = "unavailable", str(e)
                return self._done(res, t0)
            out = ck.stdout + ck.stderr
            m = _CHECKED_RE.search(out)
            if ck.returncode == 0 and m and int(m.group(1)) > 0:
                res.verdict, res.declarations = "accepted", int(m.group(1))
            elif ck.returncode == 0:
                res.verdict, res.detail = "incomplete", "checker reported no declarations: " + out[-200:]
            else:
                res.verdict, res.detail = "rejected", out.strip()[-300:]
        return self._done(res, t0)

    @staticmethod
    def _done(res: SecondKernelResult, t0: float) -> SecondKernelResult:
        import time
        res.seconds = round(time.perf_counter() - t0, 3)
        return res


# --------------------------------------------------------------------------------------------------- snapshot
def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _stable(res: LeanCompilerCheckResult) -> Dict[str, Any]:
    d = asdict(res)
    d["launches"] = 0  # process counts and timings vary run to run; answers must not
    return d


def _atom(formula: str, line: int, col: int) -> str:
    return json.dumps([formula, line, col], ensure_ascii=False)


def _pos_key(positions) -> str:
    return "null" if positions is None else json.dumps([list(p) for p in positions])


def canonical(snapshot: Dict[str, Any]) -> str:
    body = {k: v for k, v in snapshot.items() if k != "sha256"}
    return json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def seal(snapshot: Dict[str, Any]) -> Dict[str, Any]:
    snapshot["sha256"] = _sha(canonical(snapshot))
    return snapshot


def check_seal(snapshot: Dict[str, Any]) -> bool:
    return snapshot.get("sha256") == _sha(canonical(snapshot))


class RecordingCompiler:
    """Wraps a live Lean checker and records every answer it gives (for a snapshot)."""

    def __init__(self, inner, meta: Optional[Dict[str, Any]] = None):
        self.inner = inner
        self.meta = dict(meta or {})
        self.sources: Dict[str, Dict[str, Any]] = {}

    def __getattr__(self, name):  # anything not recorded (e.g. is_available) goes straight through
        return getattr(self.inner, name)

    def _src(self, source: str) -> Dict[str, Any]:
        return self.sources.setdefault(_sha(source), {"analyze": {}, "check": None, "atoms": {}, "names": {}})

    def analyze_source(self, source: str, positions=None) -> LeanCompilerCheckResult:
        res = self.inner.analyze_source(source, positions=positions)
        self._src(source)["analyze"][_pos_key(positions)] = _stable(res)
        return res

    def check_source(self, source: str) -> LeanCompilerCheckResult:
        res = self.inner.check_source(source)
        self._src(source)["check"] = _stable(res)
        return res

    def probe(self, source: str, probes, names, after_line=None):
        results, resolved = self.inner.probe(source, probes, names, after_line=after_line)
        rec = self._src(source)
        for cid, line, col, formula in probes:
            if (cid, line, col) in results:
                rec["atoms"].setdefault(_atom(formula, line, col), sorted(results[(cid, line, col)]))
        for n, ok in (resolved or {}).items():
            rec["names"][json.dumps([n, after_line])] = bool(ok)
        return results, resolved

    def resolve_names(self, source: str, names):
        return self.probe(source, [], names)[1]

    def snapshot(self, extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        snap = {"format": SNAPSHOT_FORMAT, **self.meta, **(extra or {}),
                "sources": {k: v for k, v in sorted(self.sources.items())}}
        # Deep copy: later queries through this recorder must not change a snapshot already sealed.
        return seal(json.loads(json.dumps(snap, ensure_ascii=False)))


class SnapshotCompiler:
    """Answers the verifier's Lean queries from a sealed snapshot, without Lean. Unanswerable queries are misses."""

    def __init__(self, snapshot: Dict[str, Any]):
        if snapshot.get("format") != SNAPSHOT_FORMAT:
            raise ValueError(f"not an oracle snapshot (format={snapshot.get('format')!r})")
        if not check_seal(snapshot):
            raise ValueError("oracle snapshot hash does not match its content (tampered or corrupted)")
        self.snapshot = snapshot
        self.misses: List[str] = []

    def is_available(self) -> bool:
        return True

    def _src(self, source: str) -> Optional[Dict[str, Any]]:
        rec = self.snapshot["sources"].get(_sha(source))
        if rec is None:
            self.misses.append("source:" + _sha(source)[:12])
        return rec

    @staticmethod
    def _result(d: Dict[str, Any]) -> LeanCompilerCheckResult:
        return LeanCompilerCheckResult(**d)

    def analyze_source(self, source: str, positions=None) -> LeanCompilerCheckResult:
        rec = self._src(source)
        if rec is not None:
            d = rec["analyze"].get(_pos_key(positions))
            if d is None and rec["analyze"]:
                d = next(iter(rec["analyze"].values())) if positions is None else None
            if d is not None:
                return self._result(d)
            if rec.get("check"):
                return self._result(rec["check"])
        self.misses.append("analyze")
        return LeanCompilerCheckResult(executed=False, passed=False, exit_code=1, diagnostics=["ORACLE_INCOMPLETE"])

    def check_source(self, source: str) -> LeanCompilerCheckResult:
        rec = self._src(source)
        if rec is not None and (rec.get("check") or rec["analyze"]):
            return self._result(rec.get("check") or next(iter(rec["analyze"].values())))
        self.misses.append("check")
        return LeanCompilerCheckResult(executed=False, passed=False, exit_code=1, diagnostics=["ORACLE_INCOMPLETE"])

    def probe(self, source: str, probes, names, after_line=None):
        rec = self._src(source) or {"atoms": {}, "names": {}}
        results: Dict[Tuple[int, int, int], set] = {}
        for cid, line, col, formula in probes:
            tags = rec["atoms"].get(_atom(formula, line, col))
            if tags is None:
                self.misses.append("probe:" + formula[:60])
                continue
            results.setdefault((cid, line, col), set()).update(tags)
        resolved: Dict[str, bool] = {}
        for n in names:
            v = rec["names"].get(json.dumps([n, after_line]))
            if v is None:
                self.misses.append("name:" + n)
                resolved[n] = False
            else:
                resolved[n] = v
        return results, resolved

    def resolve_names(self, source: str, names):
        return self.probe(source, [], names)[1]


def drift(live: Dict[str, Any], stored: Dict[str, Any]) -> List[str]:
    """Answers that differ between two snapshots of the same source (e.g. after a Lean/Mathlib upgrade)."""
    out: List[str] = []
    for meta in ("lean", "toolkit", "project_rev"):
        if live.get(meta) != stored.get(meta):
            out.append(f"{meta}: {stored.get(meta)!r} -> {live.get(meta)!r}")
    for sh, a in live.get("sources", {}).items():
        b = stored.get("sources", {}).get(sh)
        if b is None:
            out.append(f"source {sh[:12]} not in stored snapshot")
            continue
        for key in set(a["analyze"]) & set(b["analyze"]):
            ra, rb = a["analyze"][key], b["analyze"][key]
            for fld in ("passed", "axioms", "tactics"):
                if ra.get(fld) != rb.get(fld):
                    out.append(f"analyze.{fld} differs")
        for kind in ("atoms", "names"):
            for k in set(a[kind]) & set(b[kind]):
                if a[kind][k] != b[kind][k]:
                    out.append(f"{kind[:-1]} {k[:80]}: {b[kind][k]} -> {a[kind][k]}")
    return out
