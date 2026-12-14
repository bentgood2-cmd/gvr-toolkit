import argparse
import json
import sys
from dataclasses import asdict
from .gvr import GenerateVerifyRepairEngine
from .llm_backend import LocalLLMHumanizerBackend
from .repl import Lean4SubprocessChecker
from .verifier import ProofAlignmentVerifier
from .models import HumanizedSegment
from .oracle import RecordingCompiler, SecondKernelChecker, SnapshotCompiler, drift


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="lean-humanizer",
        description="Lean Humanizer 0.5.4 — Generate-Verify-Repair Proof Translator",
    )
    parser.add_argument("input", help="Path to .lean file")
    parser.add_argument("--theorem", default=None, help="Name of the theorem to humanize (default: first in file)")
    parser.add_argument("--max-repairs", type=int, default=5, help="Max GVR repair iterations")
    parser.add_argument("--json", action="store_true", help="Emit full JSON trace & certificate")
    parser.add_argument("--check-lean", action="store_true", help="Run live Lean 4 / Lake subprocess check")
    parser.add_argument("--strict-lean", action="store_true", help="Fail if Lean 4 binary is missing from PATH")
    parser.add_argument("--lake-dir", default=None, help="Path to Lake project directory for `lake env lean`")
    parser.add_argument("--llm-endpoint", default=None, help="Local Ollama or llama.cpp chat endpoint URL")
    parser.add_argument("--llm-model", default="qwen2.5-coder:7b", help="Model tag for local LLM endpoint")
    parser.add_argument("--llm-style", choices=["ollama", "openai"], default="ollama", help="API payload format")
    parser.add_argument("--claims", choices=["warn", "strict"], default="warn",
                        help="Formula claims Lean can neither prove nor refute: warn (default) or block")
    parser.add_argument("--offline-names", choices=["error", "warn"], default="error",
                        help="Unknown identifiers when Lean cannot resolve them: error (default) or warn")
    parser.add_argument("--second-kernel", choices=["off", "optional", "required"], default="optional",
                        help="Re-check accepted proofs with an independent kernel (leanexport + nanoda_bin). "
                             "optional: skipped if the tools are missing; required: missing tools fail")
    parser.add_argument("--snapshot-out", default=None, help="Write the hash-pinned oracle snapshot (all Lean answers used)")
    parser.add_argument("--replay", default=None, help="Verify offline against an oracle snapshot instead of running Lean")
    parser.add_argument("--narrative-in", default=None,
                        help="Verify the segments of a previous --json result instead of generating a narrative")
    parser.add_argument("--drift-against", default=None,
                        help="Run live, then report every answer that differs from this stored snapshot (exit 2 on drift)")
    args = parser.parse_args(argv)

    with open(args.input, "r", encoding="utf-8") as fh:
        source = fh.read()

    live = args.check_lean or args.strict_lean or args.snapshot_out or args.drift_against
    compiler = Lean4SubprocessChecker(project_dir=args.lake_dir, strict_binary=args.strict_lean) if live else None
    second_kernel = None
    if args.replay:
        with open(args.replay, encoding="utf-8") as fh:
            compiler = SnapshotCompiler(json.load(fh))  # raises if the snapshot's hash does not match its content
    elif compiler is not None:
        compiler = RecordingCompiler(compiler, meta={"lean": _lean_version(compiler), "project_rev": _project_rev(args.lake_dir)})
        if args.second_kernel != "off":
            second_kernel = SecondKernelChecker(lean_bin=compiler.inner.lean_bin, project_dir=args.lake_dir)
    verifier = ProofAlignmentVerifier(compiler=compiler, claims=args.claims, unresolved_names=args.offline_names)
    backend = (
        LocalLLMHumanizerBackend(
            endpoint=args.llm_endpoint,
            model=args.llm_model,
            api_style=args.llm_style,
        )
        if args.llm_endpoint
        else None
    )

    if args.narrative_in:
        with open(args.narrative_in, encoding="utf-8") as fh:
            backend = _FixedBackend([HumanizedSegment(**s) for s in json.load(fh)["segments"]])
    engine = GenerateVerifyRepairEngine(
        backend=backend,
        verifier=verifier,
        max_repairs=0 if (args.narrative_in or args.replay) else args.max_repairs,
        second_kernel=second_kernel,
        second_kernel_policy="required" if args.second_kernel == "required" else "optional",
    )
    result = engine.run(source, theorem=args.theorem)
    cc = result.report.compiler_check
    if cc is None:
        kernel = "not-run"
    elif not cc.executed and cc.passed:
        kernel = "SKIPPED (no Lean binary; proof NOT kernel-checked)"
    elif cc.passed:
        kernel = f"verified axioms={cc.axioms}"
    else:
        kernel = "REJECTED " + ",".join(d for d in cc.diagnostics if d.isupper() or ":" in d)[:200]

    if args.snapshot_out and result.oracle_snapshot is not None:
        with open(args.snapshot_out, "w", encoding="utf-8") as fh:
            json.dump(result.oracle_snapshot, fh, ensure_ascii=False, indent=1, sort_keys=True)
    drifted: list = []
    if args.drift_against and result.oracle_snapshot is not None:
        with open(args.drift_against, encoding="utf-8") as fh:
            drifted = drift(result.oracle_snapshot, json.load(fh))
    sk = result.second_kernel
    if args.json:
        out = asdict(result)
        out.pop("oracle_snapshot", None)
        print(json.dumps(out, indent=2))
    else:
        print(result.final_narrative)
        print(f"\n[GVR] converged={result.converged} iterations={result.iterations} sha256={result.certificate_sha256[:16]}")
        print(f"[Lean] {kernel}")
        if result.report.claims:
            print(f"[Claims] {result.report.claims}")
        if sk is not None:
            print(f"[Second kernel] {sk.get('verdict')} ({sk.get('checker')}, {sk.get('declarations')} declarations)")
        if result.replayed:
            print(f"[Oracle] replayed offline from snapshot {compiler.snapshot['sha256'][:16]}")
        elif result.oracle_snapshot_sha256:
            print(f"[Oracle] snapshot {result.oracle_snapshot_sha256[:16]}" + (f" -> {args.snapshot_out}" if args.snapshot_out else ""))
        for d in drifted:
            print(f"  ORACLE_DRIFT: {d}")
        for f in result.report.findings:
            print(f"  {f.code} {f.step_id or ''}: {f.message}")

    ok = result.converged and (result.kernel_verified or not args.strict_lean)
    if drifted:
        return 2
    return 0 if ok else 1


class _FixedBackend:
    """Replays given segments (for --narrative-in): no generation, no repair."""
    def __init__(self, segments):
        self.segments = segments
    def generate_initial(self, spec):
        return list(self.segments)
    def repair(self, spec, segments, report):
        return segments


def _lean_version(checker) -> str:
    import subprocess
    try:
        return subprocess.run([checker.lean_bin, "--version"], capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return "?"


def _project_rev(lake_dir) -> str:
    import subprocess
    if not lake_dir:
        return ""
    try:
        return subprocess.run(["git", "-C", lake_dir, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


if __name__ == "__main__":
    sys.exit(main())
