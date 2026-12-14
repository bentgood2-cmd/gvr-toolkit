"""0.5.1: oracles. An independent second kernel (leanexport + nanoda_bin) and a hash-pinned snapshot of Lean's answers
that can be replayed without Lean. Each test fails on 0.5.0 (no oracle module) and passes on 0.5.1."""
import copy, json, os, shutil, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from lean_humanizer import (GenerateVerifyRepairEngine, HumanizedSegment as H, Lean4SubprocessChecker,
                            ProofAlignmentVerifier, RecordingCompiler, SecondKernelChecker, SnapshotCompiler)
from lean_humanizer.oracle import drift, export_theorem_names, seal
LEAN = os.environ.get("LEAN_BIN") or shutil.which("lean")
SK = SecondKernelChecker(lean_bin=LEAN) if LEAN else None
HAVE_SK = bool(SK and SK.available())

SRC = ("theorem t1 (a b : Nat) (h : a = b) : a + 0 = b := by\n"
       "  rw [Nat.add_zero]\n"
       "  exact h\n")
TWO = ("namespace Foo\n"
       "theorem two_eq : 2 + 2 = 4 := by\n  decide\n"
       "theorem three_eq : 3 + 3 = 6 := by\n  decide\n"
       "end Foo\n")
CHEAT = "axiom lh_cheat : False\ntheorem lh_bad : 1 = 2 := by\n  exact lh_cheat.elim\n"


class Fixed:
    def __init__(self, segs): self.segs = segs
    def generate_initial(self, spec): return list(self.segs)
    def repair(self, spec, segs, rep): return segs


class FakeSK:
    def __init__(self, verdict): self.verdict = verdict
    def check(self, src, names=None):
        from lean_humanizer.oracle import SecondKernelResult
        return SecondKernelResult(self.verdict, checker="fake", detail="simulated")


class Offline(unittest.TestCase):
    def test_export_names_are_decoded(self):
        ex = "\n".join(['{"in":1,"str":{"pre":0,"str":"Foo"}}', '{"in":2,"str":{"pre":1,"str":"two_eq"}}',
                        '{"in":3,"num":{"i":7,"pre":2}}', '{"thm":{"all":[2],"levelParams":[],"name":2,"type":1,"value":1}}'])
        self.assertEqual(export_theorem_names(ex), ["Foo.two_eq"])

    def test_snapshot_seal_detects_any_edit(self):
        snap = seal({"format": "lean-humanizer-oracle/1", "sources": {"x": {"analyze": {}, "check": None, "atoms": {"a": ["goal"]}, "names": {}}}})
        SnapshotCompiler(copy.deepcopy(snap))  # intact: accepted
        bad = copy.deepcopy(snap); bad["sources"]["x"]["atoms"]["a"] = ["refuted"]
        with self.assertRaises(ValueError):
            SnapshotCompiler(bad)


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class Snapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rec = RecordingCompiler(Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300), meta={"lean": "test"})
        cls.live = GenerateVerifyRepairEngine(verifier=ProofAlignmentVerifier(compiler=cls.rec)).run(SRC)
        cls.snap = cls.live.oracle_snapshot

    def replay(self, segs, snap=None):
        sc = SnapshotCompiler(json.loads(json.dumps(snap or self.snap)))
        r = GenerateVerifyRepairEngine(backend=Fixed(segs), verifier=ProofAlignmentVerifier(compiler=sc), max_repairs=0).run(SRC)
        return r, sc

    def test_replay_of_the_same_narrative_reproduces_the_live_verdict(self):
        r, sc = self.replay(self.live.segments)
        self.assertEqual(sc.misses, [])
        self.assertTrue(r.replayed)
        self.assertEqual((r.converged, r.kernel_verified), (self.live.converged, self.live.kernel_verified))
        self.assertEqual(sorted(f.code for f in r.report.findings), sorted(f.code for f in self.live.report.findings))

    def test_replay_cannot_pass_what_lean_was_not_asked(self):
        segs = copy.deepcopy(self.live.segments); segs[0].prose += " Now `a + 0 = b + 1`."
        r, sc = self.replay(segs)
        self.assertFalse(r.converged)
        self.assertIn("ORACLE_INCOMPLETE", [f.code for f in r.report.findings])

    def test_snapshot_is_deterministic_and_pinned_in_the_certificate(self):
        rec2 = RecordingCompiler(Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300), meta={"lean": "test"})
        again = GenerateVerifyRepairEngine(verifier=ProofAlignmentVerifier(compiler=rec2)).run(SRC)
        self.assertEqual(again.oracle_snapshot_sha256, self.live.oracle_snapshot_sha256)
        self.assertEqual(again.certificate_sha256, self.live.certificate_sha256)

    def test_sealed_snapshot_is_not_changed_by_later_queries(self):  # found by the Tier F harness smoke test
        segs = copy.deepcopy(self.live.segments); segs[0].prose += " Now `a + 0 = b + 2`."
        spec = __import__("lean_humanizer").Lean4ProofParser().parse(SRC)
        v = ProofAlignmentVerifier(compiler=self.rec); v.prepare(spec); v.verify(spec, segs)  # new probes via recorder
        SnapshotCompiler(json.loads(json.dumps(self.snap)))  # seal still valid

    def test_drift_is_reported(self):
        stored = copy.deepcopy(self.snap)
        src = next(iter(stored["sources"].values()))
        key = next(iter(src["analyze"]))
        src["analyze"][key]["axioms"] = ["propext", "sorryAx"]
        seal(stored)
        self.assertTrue(any("axioms" in d for d in drift(self.snap, stored)))
        self.assertEqual(drift(self.snap, self.snap), [])


@unittest.skipUnless(HAVE_SK, "leanexport / nanoda_bin not installed")
class SecondKernel(unittest.TestCase):
    def test_genuine_proof_accepted(self):
        r = SK.check(TWO)
        self.assertEqual(r.verdict, "accepted", r.detail)
        self.assertEqual(sorted(r.targets), ["Foo.three_eq", "Foo.two_eq"])
        self.assertGreater(r.declarations, 0)

    def test_unpermitted_axiom_rejected(self):
        self.assertEqual(SK.check(CHEAT).verdict, "rejected")

    def test_missing_target_fails_closed(self):
        self.assertEqual(SK.check(TWO, ["Foo.no_such_theorem"]).verdict, "incomplete")

    def test_tampered_proof_term_rejected(self):
        """The property the oracle relies on: swap one theorem's proof for another's → the checker rejects."""
        with tempfile.TemporaryDirectory() as tmp:
            open(os.path.join(tmp, "M.lean"), "w").write(TWO)
            env = dict(os.environ, PATH=os.path.dirname(LEAN) + os.pathsep + os.environ.get("PATH", ""))
            lib = subprocess.run([LEAN, "--print-libdir"], capture_output=True, text=True).stdout.strip()
            subprocess.run([LEAN, f"--root={tmp}", "-o", os.path.join(tmp, "M.olean"), os.path.join(tmp, "M.lean")], check=True, env=env, cwd=tmp)
            env["LEAN_PATH"] = tmp + os.pathsep + lib
            ex = subprocess.run([SK.leanexport_bin, "M", "--", "Foo.two_eq", "Foo.three_eq"], capture_output=True, text=True, env=env, cwd=tmp).stdout
            lines = ex.splitlines()
            thm = [(i, json.loads(l)) for i, l in enumerate(lines) if l.startswith('{"thm"')]
            names = export_theorem_names(ex)
            (i2, t2) = thm[names.index("Foo.two_eq")]; (_, t3) = thm[names.index("Foo.three_eq")]
            t2["thm"]["value"] = t3["thm"]["value"]
            lines[i2] = json.dumps(t2, separators=(",", ":"))
            path = os.path.join(tmp, "x.ndjson"); open(path, "w").write("\n".join(lines) + "\n")
            cfg = os.path.join(tmp, "c.json")
            json.dump({"export_file_path": path, "use_stdin": False, "permitted_axioms": ["propext", "Classical.choice", "Quot.sound"],
                       "unpermitted_axiom_hard_error": False, "nat_extension": True, "string_extension": True,
                       "print_success_message": True}, open(cfg, "w"))
            self.assertNotEqual(subprocess.run([SK.nanoda_bin, cfg], capture_output=True, text=True).returncode, 0)

    def test_engine_reports_second_kernel(self):
        v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300))
        r = GenerateVerifyRepairEngine(verifier=v, second_kernel=SK).run(SRC)
        self.assertTrue(r.kernel_verified)
        self.assertEqual(r.second_kernel["verdict"], "accepted")


@unittest.skipUnless(LEAN, "Lean 4 not installed")
class Withholding(unittest.TestCase):
    def run_with(self, verdict, policy="optional"):
        v = ProofAlignmentVerifier(compiler=Lean4SubprocessChecker(lean_bin=LEAN, timeout_sec=300))
        return GenerateVerifyRepairEngine(verifier=v, second_kernel=FakeSK(verdict), second_kernel_policy=policy).run(SRC)

    def test_rejection_withholds_the_certificate(self):
        for verdict, code in (("rejected", "SECOND_KERNEL_REJECTED"), ("incomplete", "SECOND_KERNEL_INCOMPLETE"),
                              ("timeout", "SECOND_KERNEL_INCOMPLETE")):
            r = self.run_with(verdict)
            self.assertFalse(r.converged, verdict)
            self.assertFalse(r.kernel_verified, verdict)
            self.assertIn(code, [f.code for f in r.report.findings])

    def test_missing_tools_follow_policy(self):
        self.assertTrue(self.run_with("unavailable", "optional").kernel_verified)
        self.assertFalse(self.run_with("unavailable", "required").kernel_verified)


if __name__ == "__main__":
    unittest.main(verbosity=2)
