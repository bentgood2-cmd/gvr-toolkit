"""0.4.9: on Mathlib, linter warnings echo probe source (`trace "LHG0:ran"`); echoes must not count as runs."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import lean_humanizer.repl as R

ECHO = ('/tmp/x.lean:18:2: warning: Unused tactic linter: `(first\n'
        '  | (guard_target = (star A * A = 2); trace "LHG0:ran")\n'
        '  | skip)` does not change the goal.\n'
        '      clear lhs_0; trace "LHF0:ran")\n')


class TraceEcho(unittest.TestCase):
    def test_echoed_source_is_not_a_run(self):
        markers = R.ran_markers(ECHO) if hasattr(R, "ran_markers") else \
            {(m.group(1), int(m.group(2))) for m in R._PROBE_RE.finditer(ECHO)}
        self.assertEqual(markers, set())

    def test_real_trace_line_counts(self):
        out = ECHO + "LHF0:ran\nLHR3:ran\n"
        markers = R.ran_markers(out) if hasattr(R, "ran_markers") else \
            {(m.group(1), int(m.group(2))) for m in R._PROBE_RE.finditer(out)}
        self.assertEqual(markers, {("F", 0), ("R", 3)})


if __name__ == "__main__":
    unittest.main(verbosity=2)
