#!/usr/bin/env python3
"""One-off: prepend an accurate module docstring to each workspace file that lacks
one. Idempotent (skips files that already have a module docstring)."""
import ast, io, tokenize

DOCS = {
 'bench_fix.py': "Apply the first batch of blind fixes to the reproduced more-itertools bugs and\nverify each against its regression test, then print upstream's actual fix for comparison.",
 'calib.py': "Confidence calibration and self-knowledge for the self-learning net: bisection on a\nconfidence exponent, expected calibration error (ECE), and a 'knows vs is' check per band.",
 'code_patcher.py': "Patch representation/application helpers for the repair agent: turn a proposed edit\ninto a concrete diff against a source file and apply it.",
 'codegen.py': "Toy discrete-diffusion (mask-predict) code generator with verifier-guided decoding and\nan interpreter oracle: generate a whole program at once, then check it against the oracle.",
 'engine.py': "The universal Engine: a generate->verify->repair loop over a (generator, oracle)\ninterface, with ArithDomain and PatchDomain adapters. First general form of the loop.",
 'fixnew.py': "Blind fixes for newly-reproduced more-itertools bugs (sliced, interleave_evenly,\none/only), each verified against its full test class.",
 'me_as_model.py': "Claude-authored fixes for the QuixBugs programs (the FIX dict), achieving 100% after a\none-iteration repair guided by the failing counterexample.",
 'multidomain.py': "Multi-domain transfer study: how far a signal learned in one domain carries to others,\nand when selection beats random (only when the informative signal is rare and data suffices).",
 'overfit.py': "Overfitting defense, part 1: anchor tests (require >=2-3 real tests before accepting a\npatch) and the measured precision/coverage frontier.",
 'overfit2.py': "Overfitting defense, part 2: a consensus 'strange loop' where candidate patches vote and\ncredibility re-weights the vote.",
 'overfit3.py': "Overfitting defense, part 3: combining anchor tests and consensus, with the\nabstain-and-escalate option when confidence is low.",
 'overfit_policy.py': "The abstain-and-escalate policy: accept/abstain/escalate by a confidence gate\n(gate 0.5 -> ~97% auto-fixed at ~98% precision on the measured set).",
 'polyglot.py': "Cross-language program repair across an initial 3 languages with real toolchains,\nvia the universal (generator, oracle) interface.",
 'polyglot2.py': "Cross-language repair extended to 10 languages, testing how much the verify-repair\nloop depends on language-specific vs shared structure.",
 'polyglot3.py': "Cross-language repair across 13 languages with leave-one-language-out verifier\ntransfer: edit-type features do NOT reliably transfer across diverse bugs (honest negative).",
 'proto.py': "Active-learning prototype: baseline comparison of selection vs random sampling.",
 'proto2.py': "Active-learning prototype, iteration 2.",
 'proto_active.py': "Active-learning study using gradient-alignment / surprise (curiosity) fitness to pick\nthe most informative next example.",
 'proto_conv.py': "Convergence study for the active-learning loop: when and how fast selection converges.",
 'proto_opt.py': "Small optimization prototype for the learning loop.",
 'proto_train.py': "Minimal training-loop prototype for the active-learning experiments.",
 'quixbugs.py': "QuixBugs repair harness: load(), passes(), sites(), mutants(), feature extraction, and\nan AST mutation generator (operators/constants/variable swaps) that fixes ~22% of bugs.",
 'ref.py': "Shared reference implementations / helpers used by the prototype experiments.",
 'repair_test.py': "Test scaffolding for the automated repair agent.",
 'reverify.py': "Re-verify the blind fixes against their FULL test classes (not a single node) -- the\ncheck that corrected the reported 5/5 to the true 3/5.",
 'reverify2.py': "Re-verify the corrected fixes against full test classes: 5/5 pass once each fix is\ncomplete (chunked_even raises on negative n; gray_product fixed alongside partial_product).",
 'rigor.py': "Full-rigor evaluation sweep (exceeded the background time limit; superseded by rigor2.py).",
 'rigor2.py': "Leaner full-rigor evaluation sweep replacing rigor.py.",
 'sbfl.py': "Spectrum-based fault localization (Ochiai). Mixed result: helps only with pass/fail test\ncontrast, underperforms random on all-failing bugs (reported as a negative).",
 'stress.py': "Two-edit-bug stress test: bugs whose fix requires more than one change, to probe where\nthe single-edit mutation generator breaks down.",
 'surface.py': "Surface the buggy function and failing test(s) for each newly-reproduced more-itertools\nbug, so the generator can diagnose it blind.",
 'verify2.py': "objdump/capstone verification harness for the machine-code net (handles multi-line\ninstruction wrapping via --insn-width; cross-checks register parsing against capstone).",
 'verify3.py': "objdump/capstone verification harness, iteration 3.",
 'verify4.py': "objdump/capstone verification harness, iteration 4.",
 'x86sem.py': "x86-64 instruction-semantics reference used to validate what the self-learning net\ninferred about its own instructions.",
}

def insert_point(src):
    # after a shebang and any leading encoding/comment lines, before first real token
    lines = src.splitlines(keepends=True)
    i = 0
    if lines and lines[i].startswith('#!'):
        i += 1
    return i, lines

done = []
for fn, doc in DOCS.items():
    path = f'/home/claude/{fn}'
    try:
        src = open(path).read()
    except FileNotFoundError:
        continue
    if ast.get_docstring(ast.parse(src)) is not None:
        continue  # already has one
    i, lines = insert_point(src)
    block = '"""' + doc + '"""\n'
    if i < len(lines) and lines[i].strip():
        block += '\n'
    lines.insert(i, block)
    open(path, 'w').write(''.join(lines))
    # sanity: still parses, docstring now present
    assert ast.get_docstring(ast.parse(open(path).read())) is not None, fn
    done.append(fn)

print(f"added module docstrings to {len(done)} files")
# report any still missing across the workspace
import glob
missing = [p.split('/')[-1] for p in glob.glob('/home/claude/*.py')
           if ast.get_docstring(ast.parse(open(p).read())) is None]
print("still missing:", sorted(missing) if missing else "none")
