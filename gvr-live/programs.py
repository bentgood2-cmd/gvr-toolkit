"""The six bundled QuixBugs programs (MIT, James Koppel): buggy source, trusted reference,
benchmark tests, an input generator for differential testing, and the mutation engine
used by the gate. References run in the server (trusted); candidates only in the sandbox."""
from __future__ import annotations
import ast, json, random
from pathlib import Path

HERE = Path(__file__).resolve().parent / "quixbugs"
NAMES = ["bitcount", "find_first_in_sorted", "get_factors", "max_sublist_sum", "lis", "to_base"]


def _split(text: str):
    """QuixBugs files put the spec in a docstring after the code: return (code, spec)."""
    i = text.find('\n"""')
    return (text[:i].strip() + "\n", text[i:].strip().strip('"').strip()) if i >= 0 else (text.strip() + "\n", "")


def _inputs(name: str, n: int) -> list:
    R = random.Random
    g = {
        "bitcount": lambda i: [R(i).randint(0, 2 ** 16)],
        "find_first_in_sorted": lambda i: [sorted(R(i).randint(0, 9) for _ in range(R(i + 7).randint(0, 10))), R(i + 3).randint(-1, 10)],
        "get_factors": lambda i: [R(i).randint(1, 3000)],
        "max_sublist_sum": lambda i: [[R(i * 31 + j).randint(-10, 10) for j in range(R(i).randint(0, 10))]],
        "lis": lambda i: [R(i).sample(range(-20, 20), R(i + 5).randint(0, 9))],
        "to_base": lambda i: [R(i).randint(1, 10 ** 6), R(i + 9).randint(2, 36)],
    }[name]
    return [g(i) for i in range(n)]


class Program:
    def __init__(self, name: str):
        self.name = name
        self.buggy, self.spec = _split((HERE / "buggy" / f"{name}.py").read_text())
        ref_src, _ = _split((HERE / "correct" / f"{name}.py").read_text())
        ns = {}; exec(compile(ref_src, f"ref:{name}", "exec"), ns)    # trusted: shipped with the benchmark
        self.reference = ns[name]
        rows = [json.loads(l) for l in (HERE / "tests" / f"{name}.json").read_text().splitlines() if l.strip()]
        self.tests = [(a, out) for a, out in rows]
        self.diff_inputs = _inputs(name, 300)

    def expected(self, inputs):
        return [self.reference(*[list(a) if isinstance(a, list) else a for a in args]) for args in inputs]


PROGRAMS = {n: Program(n) for n in NAMES}

# ---- AST mutation engine (same operators as experiments/vpvnp/corpus.py)
_CMP = {ast.Lt: (ast.LtE, ast.Gt), ast.LtE: (ast.Lt, ast.GtE), ast.Gt: (ast.GtE, ast.Lt),
        ast.GtE: (ast.Gt, ast.LtE), ast.Eq: (ast.NotEq,), ast.NotEq: (ast.Eq,)}
_BIN = {ast.Add: (ast.Sub,), ast.Sub: (ast.Add,), ast.Mult: (ast.Add,), ast.FloorDiv: (ast.Mult,),
        ast.Mod: (ast.FloorDiv,), ast.BitAnd: (ast.BitOr,), ast.BitXor: (ast.BitAnd,)}
_BOOL = {ast.And: ast.Or, ast.Or: ast.And}


def mutants(src: str) -> list:
    """All first-order mutants of ``src`` as (label, source)."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    out = []
    for i, node in enumerate(ast.walk(tree)):
        alts = []
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and type(node.ops[0]) in _CMP:
            alts = [("cmp", a) for a in _CMP[type(node.ops[0])]]
        elif isinstance(node, (ast.BinOp, ast.AugAssign)) and type(node.op) in _BIN:
            alts = [("bin", a) for a in _BIN[type(node.op)]]
        elif isinstance(node, ast.BoolOp):
            alts = [("bool", _BOOL[type(node.op)])]
        elif isinstance(node, ast.Constant) and type(node.value) is int:
            alts = [("const", node.value + 1), ("const", node.value - 1)]
        for kind, alt in alts:
            t = ast.parse(src); n = list(ast.walk(t))[i]
            if kind == "cmp": n.ops[0] = alt()
            elif kind in ("bin", "bool"): n.op = alt()
            else: n.value = alt
            out.append((f"{kind}@{i}", ast.unparse(t)))
    return out
