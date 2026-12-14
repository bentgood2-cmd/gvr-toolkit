import re
from collections import Counter
from typing import Dict, List, Optional, Set, Tuple
from .models import (
    TheoremSpec,
    HumanizedSegment,
    LeanCompilerCheckResult,
    VerificationFinding,
    VerificationReport,
)
from .parser import IDENT_RE, KNOWN_TACTICS, QUAL_IDENT_RE, STOP_IDENTIFIERS, UNFINISHED_RE, split_top_level
from .repl import LeanCompilerProtocol


FORBIDDEN_PHRASES = [
    "clearly obvious",
    "by magic",
    "intuitively trivial",
    "without loss of generality",
    "it is easy to see",
    "obviously",
    "left as an exercise",
    "trivially true",
]

# Findings that no rewrite of the narrative can fix: the Lean source itself is at fault.
SOURCE_LEVEL_CODES = {"LEAN_KERNEL_REJECTED", "UNFINISHED_PROOF"}

_CODE_SPAN_RE = re.compile(r"`([^`]+)`")

# ---- Formula claims ---------------------------------------------------------------------------------
_RELATIONS = ["≠", "≤", "≥", "↔", "∧", "∨", "¬", "∣", "=", "<", ">"]
_MATH_TOKEN_RE = re.compile(r"\s*(::|\+\+|[+\-*/^%()\[\]∣]|≠|≤|≥|↔|∧|∨|¬|=|<|>|\d+|[^\W\d][\w'.]*)")
_LOGICAL_CONSTS = {"True", "False", "max", "min", "succ", "length"}
_FUNCTIONAL_OPS = ("<;>", "<*>", "<$>", "<&>", ">>=", "=<<", ">=>", "<|>", "|>", "<|", "<*", "*>", "->", "<-", "|>.")
_IS_EQ_RE = re.compile(r"`([^`]+)`\s+(?:is|equals)\s+`([^`]+)`")


# Heads that make a code span a quote of tactic code rather than a formula.
_TACTIC_HEADS = KNOWN_TACTICS | {"wlog", "lift", "choose", "rcases", "simp_all", "simp_rw", "simpa", "rwa", "convert",
                                 "filter_upwards", "interval_cases", "fin_cases", "induction", "match", "nontriviality",
                                 "positivity", "nlinarith", "linarith", "norm_num", "omega", "aesop", "grind", "tauto",
                                 "algebraize", "replace", "trans", "symm", "exacts", "rename_i", "subst_vars"}


def _tactic_head(t: str) -> str:
    h = t.strip().split()[0] if t.strip() else ""
    return h.rstrip("!?")


def _is_formula_text(t: str) -> bool:
    t = t.strip()
    if not t or ":=" in t or "=>" in t:
        return False
    if _tactic_head(t) in _TACTIC_HEADS:
        return False  # quoted tactic code (`wlog hx : 0 ≤ x`), checked as code, not as a formula
    if any(op in t for op in _FUNCTIONAL_OPS):
        return False  # `<*>`, `<$>`, `>>=` … are functions, not relations
    head = t.split()[0]
    if head in STOP_IDENTIFIERS:
        return False
    return any(r in t for r in _RELATIONS)


def extract_claims(prose: str, operands: Set[str]) -> List[str]:
    """Propositions the prose asserts: formulas in code spans, `X` is `Y`, and inline formulas in plain text.

    Plain-text formulas are grown outward from a relation symbol over math tokens and identifiers that
    belong to the theorem (`operands`), so English words end them.
    """
    claims: List[str] = []
    for a, b in _IS_EQ_RE.findall(prose):
        if not _is_formula_text(a) and not _is_formula_text(b):
            claims.append(f"({a}) = ({b})")
    for span in _CODE_SPAN_RE.findall(prose):
        m = re.match(r"^[^\W\d][\w']*\s*:\s*(.+)$", span)
        body = m.group(1) if m else span
        if _is_formula_text(body):
            claims.append(body.strip())
    plain = _CODE_SPAN_RE.sub(" ; ", prose)
    toks, pos = [], 0
    while pos < len(plain):
        m = _MATH_TOKEN_RE.match(plain, pos)
        if not m:
            toks.append(None); pos += 1; continue
        tok = m.group(1)
        word = re.fullmatch(r"[^\W\d][\w'.]*", tok)
        if word:
            tok = tok.rstrip(".")
            ok = tok in operands or tok in _LOGICAL_CONSTS
            toks.append(tok if ok else None)
        else:
            toks.append(tok)
        pos = m.end()
    i = 0
    while i < len(toks):
        if toks[i] in _RELATIONS:
            lo = i
            while lo > 0 and toks[lo - 1] is not None:
                lo -= 1
            hi = i
            while hi + 1 < len(toks) and toks[hi + 1] is not None:
                hi += 1
            seq = toks[lo:hi + 1]
            while seq and seq[0] in ("+", "-", "*", "/", "^", "%", ")", "∣", "::", "++"):
                seq = seq[1:]
            while seq and seq[-1] in ("+", "-", "*", "/", "^", "%", "(", "∣", "::", "++", "¬"):
                seq = seq[:-1]
            text = " ".join(seq).replace("( ", "(").replace(" )", ")")
            rel_ok = any(r in seq for r in _RELATIONS)
            sides_ok = len([t for t in seq if t not in _RELATIONS]) >= 1 and seq and seq[-1] not in _RELATIONS
            if rel_ok and sides_ok and text.count("(") == text.count(")") and (seq[0] != "¬" or len(seq) > 1):
                if not (len(seq) >= 2 and seq[0] in _RELATIONS and seq[0] != "¬"):
                    claims.append(text)
            i = hi + 1
        else:
            i += 1
    return list(dict.fromkeys(c for c in claims if c))


_TOK_RE = re.compile(r"[^\W\d][\w'!?.]*|\d+|\S")
_REL_FLIPS = {frozenset(p) for p in (("=", "≠"), ("≤", ">"), ("<", "≥"), ("≤", "<"), ("≥", ">"), ("∧", "∨"), ("↔", "→"))}


def near_miss(claim: str, printed: Set[str]) -> Optional[str]:
    """A printed formula that `claim` matches except for one flipped relation or one changed numeral."""
    ct = _TOK_RE.findall(claim)
    for p in printed:
        pt = _TOK_RE.findall(p)
        if len(pt) != len(ct):
            continue
        diff = [(a, b) for a, b in zip(ct, pt) if a != b]
        if len(diff) == 1:
            a, b = diff[0]
            if (a.isdigit() and b.isdigit()) or frozenset((a, b)) in _REL_FLIPS:
                return p
    return None


def _state_printed(*steps) -> Set[str]:
    """Raw (un-normalised) printed hypothesis types and targets around a step."""
    out: Set[str] = set()
    for st in steps:
        if st is None:
            continue
        for goals in (st.goals_before or [], st.goals_after or []):
            for g in goals:
                for line in g.split("\n"):
                    if line.startswith("⊢"):
                        out.add(line[1:].strip())
                    elif " : " in line and not line.startswith(("case ", " ")):
                        out.add(line.split(" : ", 1)[1].strip())
    return out


_AFTER_RE = re.compile(r"(?:becomes|become|into|leaving|leaves|left with|now|to get|reduces to|reducing it to|giving|turning it into)"
                       r"(?:\s+(?:the|a|an))?(?:\s+(?:new|remaining|resulting|current|main|only))?(?:\s+goals?)?"
                       r"(?:\s+(?:is|as|of))?\W{0,4}$", re.I)
_BACKWARD_RE = re.compile(r"\b(?:backwards?|right[- ]to[- ]left|in reverse|reversed|back (?:into|to))\b", re.I)
_FORWARD_RE = re.compile(r"\b(?:forwards?|left[- ]to[- ]right)\b", re.I)
_RW_TACTICS = {"rw", "rewrite", "erw", "rwa", "nth_rewrite", "nth_rw", "simp_rw"}


def rewrite_items(raw: str) -> List[Tuple[bool, str]]:
    """(is_reversed, lemma) for each item of the rewrite list of a `rw [...]`-family step."""
    m = re.search(r"\[(.*)\]", raw)
    if not m:
        return []
    out = []
    for item in split_top_level(m.group(1), ","):
        item = item.strip()
        rev = item.startswith(("←", "<-"))
        out.append((rev, item.lstrip("←<- ").split()[0] if item.lstrip("←<- ") else ""))
    return out
_CLOSE_RE = re.compile(r"\b(?:closes|closing|finishes|finishing|completes|completing|discharges|settles)\b[^.;]{0,30}?\b(?:goal|proof|it)\b"
                       r"|\b(?:goal|proof)\s+(?:closes|is closed|is complete|is done)\b", re.I)
_BINDER_RE = re.compile(r"[∃∀λΣΠ∑∏⋃⋂⨆⨅]|\bfun\b")
_HYP_STOP = re.compile(r",\s|;|:\s|\s[—–]\s|\.\s|\.$|\s(?:since|because|which|so|by|from|via|using|and then|then|after|means|meaning)\s")


def after_claims(prose: str) -> List[str]:
    """Formulas the prose presents as the step's RESULT: a code span right after 'becomes', 'into', 'leaving', ..."""
    out = []
    for m in _CODE_SPAN_RE.finditer(prose):
        if _AFTER_RE.search(prose[max(0, m.start() - 40):m.start()]):
            out.append(m.group(1))
    return out


def hyp_claims(prose: str, names: Set[str], known: Optional[Set[str]] = None) -> List[Tuple[str, str]]:
    """(name, type) pairs the prose asserts: `h : T`, h : T (plain), or 'h states/says T'.
    known: identifiers of this proof and its goal states. Unquoted text is judged only if every word in it is
    one of them; English after a formula ("n < 3 holds trivially") would otherwise be elaborated as Lean."""
    out = []
    for m in _CODE_SPAN_RE.finditer(prose):
        mm = re.match(r"^\s*([^\W\d][\w'!?]*)\s*:(?![=:])\s*(.+)$", m.group(1))  # not `x :: l`, not `h := e`
        if mm and mm.group(1) in names:
            out.append((mm.group(1), mm.group(2).split(" := ", 1)[0].strip()))  # `d : T := v`: the type is T
    inside = [(m.start(), m.end()) for m in _CODE_SPAN_RE.finditer(prose)]
    for m in re.finditer(r"(?<![\w'.`])([^\W\d][\w'!?]*)\s*(?::(?![=:])|\bstates\b|\bsays\b|\basserts\b)\s*(`?)", prose):
        name, tick = m.group(1), m.group(2)
        if name not in names or any(a <= m.start() < b for a, b in inside):
            continue  # code inside spans (`calc n = m := …`) is quoted Lean, not a description
        rest = prose[m.end():]
        if tick:  # `h : `T`` form
            end = rest.find("`")
            typ = (rest[:end] if end >= 0 else "").split(" := ", 1)[0]
        else:
            typ = rest
            for stop in _HYP_STOP.finditer(rest):
                pre = rest[:stop.start()]
                # `∃ x, P` / `∀ a b, P`: a comma that closes a binder is part of the formula, not the sentence
                if stop.group(0).startswith(",") and len(_BINDER_RE.findall(pre)) > pre.count(","):
                    continue
                typ = pre
                break
        typ = typ.strip().rstrip(".")
        # A quoted type (`h : \`T\``) is unambiguous; unquoted prose must at least look like a proposition.
        if typ and (tick or any(r in typ for r in _RELATIONS + ["∈", "∉", "⊆", "∃", "∀", "→", "≫"])):
            if not tick and known is not None and any(
                    w not in known for w in QUAL_IDENT_RE.findall(typ) if not w.isdigit()):
                continue  # unquoted text with words that are not Lean names here: not a formula we can judge
            out.append((name, typ))
    return list(dict.fromkeys(out))


def _ctx_types(goals) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for g in goals or []:
        for ln in g.split("\n"):
            if " : " in ln and not ln.startswith(("⊢", "case ", " ")):
                ns, typ = ln.split(" : ", 1)
                for n in ns.split():
                    out[n] = typ.split(" := ", 1)[0].strip()  # `d : T := v` (let-bound): the type is T
    return out


def _targets(goals) -> List[str]:
    return [g.split("⊢", 1)[1].strip() for g in (goals or []) if "⊢" in g]


def _ws(t: str) -> str:
    return re.sub(r"\s+", " ", t).strip()


def _norm(t: str) -> str:
    t = re.sub(r"\s+", "", t)
    while t.startswith("(") and t.endswith(")") and t.count("(") == t.count(")"):
        t = t[1:-1]
    return t


def _state_props(*steps) -> Set[str]:
    """Normalised hypothesis types and targets from Lean's printed goal states around a step."""
    out: Set[str] = set()
    for st in steps:
        if st is None:
            continue
        for goals in (st.goals_before or [], st.goals_after or []):
            for g in goals:
                for line in g.split("\n"):
                    if line.startswith("⊢"):
                        out.add(_norm(line[1:]))
                    elif " : " in line and not line.startswith("case "):
                        out.add(_norm(line.split(" : ", 1)[1]))
    return out


# ---- Named results ----------------------------------------------------------------------------------
_NAMED_KW = r"(?:theorem|lemma|law|principle|property|inequality|axiom|conjecture)\b"
_W = r"[\w’'–-]"
_NAMED_RE = re.compile("|".join([
    r"\bthe\s+((?:" + _W + r"+\s+){1,5}?)" + _NAMED_KW + r"(?:\s+of\s+(?:" + _W + r"+\s*){1,3})?",
    r"\b([A-Z]" + _W + r"+(?:'s|’s))\s+(?:" + _W + r"+\s+){0,2}" + _NAMED_KW,
    r"\b" + _NAMED_KW + r"\s+of\s+((?:" + _W + r"+\s*){1,3})",
]))
# A named principle is grounded only by tactics/lemmas that actually embody it (checked on the step's context).
_GROUNDED_PRINCIPLES = [
    (re.compile(r"excluded middle|tertium", re.I), re.compile(r"by_cases|Classical|\bem\b|by_contra|Decidable")),
    (re.compile(r"transitiv", re.I), re.compile(r"\bcalc\b|trans|lt_of|le_of|\bomega\b|linarith")),
    (re.compile(r"de ?morgan", re.I), re.compile(r"not_or|not_and|push_neg|\bsimp")),
    (re.compile(r"distributiv", re.I), re.compile(r"mul_add|add_mul|distrib|\bring\b|\bomega\b|\bsimp")),
    (re.compile(r"commutativ", re.I), re.compile(r"comm|\bring\b|\bomega\b|\bsimp|ac_rfl")),
    (re.compile(r"associativ", re.I), re.compile(r"assoc|\bring\b|\bomega\b|\bsimp")),
    (re.compile(r"cancell?ation", re.I), re.compile(r"cancel|\bomega\b|linarith")),
    (re.compile(r"extensionality", re.I), re.compile(r"\bext\b|funext|propext")),
    (re.compile(r"reflexiv", re.I), re.compile(r"\brfl\b|refl|\bomega\b|\bsimp|decide")),
    (re.compile(r"symmetr", re.I), re.compile(r"symm|\bomega\b|\bsimp")),
    (re.compile(r"induction", re.I), re.compile(r"induction|\.rec\b")),
]
# Lean-looking identifiers outside code spans: `Namespace.name` (capitalised namespace) or snake_case.
_PLAIN_LEAN_IDENT_RE = re.compile(r"(?<![\w.`'!?])(?:[A-Z][\w'!?]*(?:\.[\w'!?]+)+|[^\W\d_][\w'!?]*_[\w'.!?]*[\w'!?])(?![\w`'!?])")

# Method claims in prose that commit to a specific proof technique, and the tactics/lemmas that justify them.
_METHOD_CLAIMS = [
    (re.compile(r"\binduction\b", re.I), lambda raw: re.search(r"\binduction'?\b|\.rec\b|\.strong", raw)),
    (re.compile(r"\bcontradiction\b|\babsurd", re.I),
     lambda raw: re.search(r"\bby_contra|\bcontradiction\b|\babsurd\b|\bexfalso\b|False\.elim|\.elim\b|\bomega\b|\bsimp", raw)),
    (re.compile(r"\bcommutativ", re.I), lambda raw: "comm" in raw or re.search(r"\bring\b|\bomega\b|\bsimp|\bac_rfl\b", raw)),
    (re.compile(r"\bcase[- ]split|\bcase analysis\b", re.I),
     lambda raw: re.search(r"\bcases'?\b|\brcases\b|\bby_cases\b|\bobtain\b|\bmatch\b|\bsplit\b|\binduction", raw)),
    (re.compile(r"\bleft disjunct\b", re.I), lambda raw: "Or.inr" not in raw or "Or.inl" in raw),
    (re.compile(r"\bright disjunct\b", re.I), lambda raw: "Or.inl" not in raw or "Or.inr" in raw),
]


def mentions(prose: str, symbol: str) -> bool:
    """Whole-identifier mention test (so binder `h` is not satisfied by the 'h' in 'the')."""
    return re.search(r"(?<![\w'.])" + re.escape(symbol) + r"(?![\w'!?])", prose) is not None


class ProofAlignmentVerifier:
    """Structural, symbol-grounding, scope, and optional live Lean 4 kernel verifier."""

    def __init__(self, compiler: Optional[LeanCompilerProtocol] = None, unresolved_names: str = "error",
                 claims: str = "warn"):
        """unresolved_names: 'error' | 'warn' — how to treat unknown identifiers when Lean cannot resolve them.
        claims: 'warn' | 'strict' — whether formula claims Lean can neither prove nor refute block convergence."""
        self.compiler = compiler
        self.unresolved_names = unresolved_names
        self.claims_mode = claims
        self._probe_cache: Dict[tuple, set] = {}
        self._compiler_cache: Dict[str, LeanCompilerCheckResult] = {}
        self._resolve_cache: Dict[str, bool] = {}

    def _resolve(self, source: str, names: Set[str]) -> Dict[str, bool]:
        """Kernel lookup for identifiers the proof does not use. Unknown → False (conservative)."""
        if not names or self.compiler is None or not hasattr(self.compiler, "resolve_names"):
            return {}
        todo = sorted(n for n in names if (source, n) not in self._resolve_cache)
        if todo:
            for n, ok in self.compiler.resolve_names(source, todo).items():
                self._resolve_cache[(source, n)] = ok
        return {n: self._resolve_cache.get((source, n), False) for n in names}

    def _compile(self, source: str, positions=None) -> LeanCompilerCheckResult:
        # Source never changes across GVR repair iterations: run Lean once per source.
        if source in self._compiler_cache and (positions is None or self._compiler_cache[source] is not None):
            return self._compiler_cache[source]
        analyze = getattr(self.compiler, "analyze_source", None)
        if analyze:
            try:
                res = analyze(source, positions=positions)
            except TypeError:  # checker without position support
                res = analyze(source)
        else:
            res = self.compiler.check_source(source)
        self._compiler_cache[source] = res
        return res

    def prepare(self, spec: TheoremSpec) -> None:
        """Run the (cached) Lean analysis and attach real goal states to each parsed step."""
        if self.compiler is None:
            return
        res = self._compile(spec.raw_source, positions=sorted({(s.line_no, s.col) for s in spec.steps}))
        if not res.tactics:
            return
        by_pos: Dict[tuple, list] = {}
        for t in res.tactics:
            kind = t.get("stx", "")
            if kind in ("null", "by", "Lean.Parser.Term.byTactic") or "tacticSeq" in kind or "seq1" in kind.lower():
                continue
            by_pos.setdefault((t["start"]["line"], t["start"]["col"]), []).append(t)
        for i, s in enumerate(spec.steps):
            cands = by_pos.get((s.line_no, s.col))
            if not cands:
                continue
            best = max(cands, key=lambda t: (t["end"]["line"], t["end"]["col"]))
            s.goals_before = best["goalsBefore"]
            nxt = spec.steps[i + 1] if i + 1 < len(spec.steps) else None
            spans_next = nxt is not None and (best["end"]["line"], best["end"]["col"]) > (nxt.line_no, nxt.col)
            # A tactic whose syntax contains later steps (e.g. `induction … with | arms`) has no own after-state.
            s.goals_after = None if spans_next else best["goalsAfter"]

    def _probe(self, source: str, probes, names, after_line: Optional[int] = None):
        key_p = tuple(probes)
        key = (source, key_p, tuple(sorted(names)), after_line)
        if key not in self._probe_cache:
            probe = getattr(self.compiler, "probe", None)
            if probe is None:
                resolved = getattr(self.compiler, "resolve_names", None)
                self._probe_cache[key] = ({}, resolved(source, names) if resolved and names else {})
            else:
                try:
                    self._probe_cache[key] = probe(source, list(probes), names, after_line=after_line)
                except TypeError:  # checker without context-aware resolution
                    self._probe_cache[key] = probe(source, list(probes), names)
        return self._probe_cache[key]

    def verify(self, spec: TheoremSpec, segments: List[HumanizedSegment]) -> VerificationReport:
        findings: List[VerificationFinding] = []

        def err(code, sid, msg, hint, severity="ERROR"):
            findings.append(VerificationFinding(code=code, severity=severity, step_id=sid, message=msg, repair_hint=hint))

        # 0a. Static unfinished-proof gate (always on, compiler or not)
        for s in spec.steps:
            m = UNFINISHED_RE.search(s.raw)
            if m:
                err("UNFINISHED_PROOF", s.step_id,
                    f"Step {s.step_id} uses `{m.group(1)}`; the proof is incomplete.",
                    "Replace the placeholder with a real tactic proof; the narrative cannot fix this.")

        # 0b. Optional live Lean 4 kernel check
        compiler_result = None
        if self.compiler is not None:
            compiler_result = self._compile(spec.raw_source)
            if not compiler_result.passed:
                err("LEAN_KERNEL_REJECTED", None,
                    f"Lean 4 check failed (exit={compiler_result.exit_code}): "
                    f"{compiler_result.stderr or compiler_result.stdout} {compiler_result.diagnostics}",
                    "Fix underlying Lean 4 proof errors before humanization.")

        expected_ids = [s.step_id for s in spec.steps]
        actual_ids = [seg.step_id for seg in segments]
        expected_set = set(expected_ids)

        # 1. Coverage, orphans, duplicates
        for sid in expected_ids:
            if sid not in actual_ids:
                err("MISSING_STEP", sid, f"Proof step {sid} is omitted from humanized explanation.",
                    f"Insert grounded explanation segment for step {sid}.")
        for sid in actual_ids:
            if sid not in expected_set:
                err("ORPHAN_SEGMENT", sid, f"Segment {sid} does not correspond to any tactic in theorem '{spec.name}'.",
                    f"Remove ungrounded segment {sid}.")
        for sid, n in Counter(actual_ids).items():
            if n > 1 and sid in expected_set:
                err("DUPLICATE_SEGMENT", sid, f"Step {sid} is narrated {n} times.",
                    f"Keep exactly one segment for {sid}.")

        # 2. Monotonic order
        order_violations = 0
        positions = {sid: i for i, sid in enumerate(expected_ids)}
        last = -1
        for sid in actual_ids:
            if sid not in positions:
                continue
            if positions[sid] < last:
                order_violations += 1
                err("ORDER_VIOLATION", sid, f"Step {sid} appears out of proof dependency order.",
                    "Reorder segments to match top-to-bottom tactic execution.")
            last = max(last, positions[sid])

        # 3. Symbol universe + scope (first step that introduces each local)
        signature_syms: Set[str] = set()
        for hyp in spec.hypotheses:
            signature_syms.update(QUAL_IDENT_RE.findall(hyp))
        signature_syms.update(QUAL_IDENT_RE.findall(spec.conclusion))
        first_intro: Dict[str, int] = {}
        allowed: Set[str] = set(signature_syms)
        for i, s in enumerate(spec.steps):
            for sym in s.introduced_symbols:
                first_intro.setdefault(sym, i)
            allowed.update(s.introduced_symbols)
            allowed.update(s.referenced_symbols)
        raw_tokens: Set[str] = set()
        for s in spec.steps:
            raw_tokens.update(QUAL_IDENT_RE.findall(s.raw))
            if s.branch_label:
                raw_tokens.update(QUAL_IDENT_RE.findall(s.branch_label))

        # Identifiers named in prose that the proof does not use: ask the kernel whether they exist at all.
        state_tokens: Set[str] = set()
        for s in spec.steps:
            for goals in (s.goals_before or [], s.goals_after or []):
                for g in goals:
                    state_tokens.update(QUAL_IDENT_RE.findall(g))
        # Projection heads must be genuine locals (context variables / hypotheses), never types or namespaces.
        local_names: Set[str] = set()
        for s in spec.steps:
            local_names.update(s.introduced_symbols)
            for goals in (s.goals_before or [], s.goals_after or []):
                for g in goals:
                    for ln in g.split("\n"):
                        if " : " in ln and not ln.startswith(("⊢", "case ", " ")):
                            local_names.update(n.rstrip("✝¹²³⁴⁵⁶⁷⁸⁹⁰") for n in ln.split(" : ", 1)[0].split())
        for hyp in spec.hypotheses:
            inner = hyp.strip("()[]{}⦃⦄")
            if ":" in inner:
                local_names.update(inner.split(":", 1)[0].split())
        grounded_heads = local_names

        dotted_tails = {t.split(".", 1)[1] for t in raw_tokens if "." in t}  # `hf.foo_bar` calls X.foo_bar
        dotted_tails |= {t.rsplit(".", 1)[1] for t in raw_tokens if "." in t}

        def unknown(tok):
            if tok in allowed or tok in raw_tokens or tok in STOP_IDENTIFIERS or tok in state_tokens:
                return False  # names Lean itself printed for this proof are real by construction
            if tok in dotted_tails:
                return False  # the lemma a dot-notation call in the proof resolves to (Tier E HELD false reject)
            return True

        def local_projection(tok):
            return "." in tok and tok.split(".")[0] in grounded_heads  # `l₁.length`, `h.symm`, `hf.apply_eq`
        candidates: Set[str] = set()
        for seg in segments:
            p = seg.prose or ""
            for span in _CODE_SPAN_RE.findall(p):
                candidates.update(t for t in QUAL_IDENT_RE.findall(span) if unknown(t))
            candidates.update(t.rstrip(".") for t in _PLAIN_LEAN_IDENT_RE.findall(_CODE_SPAN_RE.sub(" ", p))
                              if unknown(t.rstrip(".")))
        # Formula claims → in-place Lean probes before the step and before the next step.
        operands = (set(allowed) | raw_tokens) - STOP_IDENTIFIERS - {"with", "at", "using", "only", "fun", "by"}
        claim_map: Dict[str, List[str]] = {}
        fast_supported: Set[int] = set()
        misstated: Dict[int, str] = {}
        elided: Set[int] = set()
        probes = []
        if self.compiler is not None:
            idx_of = {s.step_id: i for i, s in enumerate(spec.steps)}
            cid = 0
            for seg in segments:
                if seg.step_id not in idx_of:
                    continue
                i = idx_of[seg.step_id]
                around = (spec.steps[i], spec.steps[i + 1] if i + 1 < len(spec.steps) else None)
                for c in extract_claims(seg.prose or "", operands):
                    cid += 1
                    claim_map.setdefault(seg.step_id, []).append((cid, c))
                    if _norm(c) in _state_props(*around):
                        fast_supported.add(cid)  # literally a goal or hypothesis Lean printed: no probe needed
                        continue
                    nm = near_miss(c, _state_printed(*around))
                    if nm is not None:
                        misstated[cid] = nm  # one relation/numeral away from what Lean printed; Lean still decides
                    if "⋯" in c:
                        elided.add(cid)  # Lean elided a proof term: not re-parseable, cannot be probed
                        continue
                    for j in (i, i + 1):
                        if j < len(spec.steps):
                            st = spec.steps[j]
                            probes.append((cid, st.line_no, st.col, c))
        # Projections of locals cannot be `#check`ed globally: elaborate them as terms at the step instead.
        term_probe_ids: Dict[str, int] = {}
        if self.compiler is not None:
            idx_of2 = {s.step_id: i for i, s in enumerate(spec.steps)}
            for seg in segments:
                if seg.step_id not in idx_of2:
                    continue
                i = idx_of2[seg.step_id]
                p = seg.prose or ""
                toks = [t for span in _CODE_SPAN_RE.findall(p) for t in QUAL_IDENT_RE.findall(span)]
                toks += [t.rstrip(".") for t in _PLAIN_LEAN_IDENT_RE.findall(_CODE_SPAN_RE.sub(" ", p))]
                for t in toks:
                    if unknown(t) and local_projection(t):
                        tid = term_probe_ids.setdefault(t, 100000 + len(term_probe_ids))
                        for j in (i, i + 1):
                            if j < len(spec.steps):
                                probes.append((tid, spec.steps[j].line_no, spec.steps[j].col, "@@TERM:" + t))
                        candidates.discard(t)
        # Hypothesis descriptions (`h : T`): textual match against Lean's context first, else `guard_hyp`.
        hyp_checks: Dict[Tuple[str, str, str], Optional[bool]] = {}
        hyp_probe_ids: Dict[Tuple[str, str, str], int] = {}
        hyp_fallback: Dict[Tuple[str, str, str], bool] = {}
        idx_of3 = {s.step_id: i for i, s in enumerate(spec.steps)}
        for seg in segments:
            if seg.step_id not in idx_of3:
                continue
            i = idx_of3[seg.step_id]
            cur = spec.steps[i]
            # The next step shows this step's after-state only if it continues the same goal (not a sibling branch).
            nx = spec.steps[i + 1] if i + 1 < len(spec.steps) else None
            nxt = [nx] if (nx is not None and nx.goals_before and cur.goals_after
                           and nx.goals_before[0] == cur.goals_after[0]) else []
            label_names = set(IDENT_RE.findall(cur.branch_label or ""))
            for name, typ in hyp_claims(seg.prose or "", local_names, local_names | state_tokens | raw_tokens | set(allowed)):
                # A name the step's tactic introduces means the NEW binding (it may shadow an older `h`): after-state
                # only. A name bound by the arm label (`| add_two n ih1 ih2 =>`) already exists before the step.
                fresh = name in cur.introduced_symbols and name not in label_names
                where = nxt if fresh else [cur] + nxt
                ctxs = [_ctx_types(st.goals_before) for st in where] + [_ctx_types(cur.goals_after)]
                present = [c[name] for c in ctxs if name in c]
                if not present:
                    continue  # not in context here: scoping checks handle it
                key = (seg.step_id, name, typ)
                others = {_norm(t) for c in ctxs for n, t in c.items() if n != name and n.rstrip("✝") != name}
                hyp_fallback[key] = _norm(typ) in others and _norm(typ) not in {_norm(p) for p in present}
                if any(_norm(p) == _norm(typ) for p in present):
                    hyp_checks[key] = True
                elif "⋯" in typ or self.compiler is None:
                    hyp_checks[key] = False if ("⋯" in typ or hyp_fallback[key]) else None
                else:
                    hyp_checks[key] = None
                    pid = 200000 + len(hyp_probe_ids)
                    hyp_probe_ids[key] = pid
                    for st in where:
                        probes.append((pid, st.line_no, st.col, "@@HYP:" + name + "\x1f" + typ))
        probe_results, exists_in_env = ({}, {})
        if self.compiler is not None and (probes or candidates):
            last_line = max(s.line_no for s in spec.steps)
            probe_results, exists_in_env = self._probe(spec.raw_source, tuple(probes), frozenset(candidates), last_line)
        claim_verdicts: Dict[int, str] = {}
        for sid, lst in claim_map.items():
            for cid, c in lst:
                if cid in fast_supported:
                    claim_verdicts[cid] = "supported"
                    continue
                if cid in elided:
                    claim_verdicts[cid] = "misstated" if cid in misstated else "open"
                    continue
                outcomes = [v for (pc, _, _), v in probe_results.items() if pc == cid]
                supported = any(("goal" in v) or ("fact" in v and "refuted" not in v) for v in outcomes)
                vacuous = any("fact" in v and "refuted" in v for v in outcomes)
                refuted = any("refuted" in v and "fact" not in v and "goal" not in v for v in outcomes)
                # A vacuous context (Lean proves everything) is no evidence: it cannot excuse a misquote.
                claim_verdicts[cid] = ("supported" if supported or (vacuous and cid not in misstated) else
                                       "misstated" if cid in misstated else
                                       "refuted" if refuted else "open" if outcomes else "unchecked")
        claims_summary = {k: list(claim_verdicts.values()).count(k) for k in ("supported", "refuted", "open", "misstated")}
        for key, pid in hyp_probe_ids.items():
            outs = [v for (pc, _, _), v in probe_results.items() if pc == pid]
            hyp_checks[key] = True if any("hyp_ok" in v for v in outs) else (False if any("hyp_bad" in v for v in outs) else None)
            if hyp_checks[key] is None and hyp_fallback.get(key):
                hyp_checks[key] = False  # Lean could not read the claimed type, and it is another hypothesis's printed type
        exists_in_env = dict(exists_in_env)
        for t, tid in term_probe_ids.items():
            outs = [v for (pc, _, _), v in probe_results.items() if pc == tid]
            exists_in_env[t] = any("term_ok" in v for v in outs)
        lean_names_checked = bool(exists_in_env) or (self.compiler is not None and not candidates)

        proof_text = " ⏐ ".join(_ws(s.raw) for s in spec.steps)
        state_text = " ⏐ ".join(_ws(g) for s in spec.steps for gs in (s.goals_before or [], s.goals_after or []) for g in gs)

        # Branch context: a step inside a `| arm =>` inherits the tactic that opened the arm.
        context_raw: Dict[str, str] = {}
        opener = ""
        for s in spec.steps:
            if not s.branch_label:
                opener = s.raw
                context_raw[s.step_id] = s.raw
            else:
                context_raw[s.step_id] = s.raw + " " + opener

        # 4. Per-segment checks
        hallucination_count = 0
        has_wlog = any(s.tactic == "wlog" for s in spec.steps)
        step_map = {s.step_id: (i, s) for i, s in enumerate(spec.steps)}

        for seg in segments:
            if seg.step_id not in step_map:
                continue
            idx, step = step_map[seg.step_id]
            prose = seg.prose or ""

            if len(prose.strip()) < 8:
                err("EMPTY_PROSE", seg.step_id, f"Segment {seg.step_id} lacks meaningful mathematical prose.",
                    f"Generate descriptive explanation for tactic '{step.raw}'.")

            for sym in seg.cited_symbols:
                if sym not in allowed and not any(a.startswith(sym + ".") for a in allowed):
                    hallucination_count += 1
                    err("HALLUCINATED_SYMBOL", seg.step_id,
                        f"Cited identifier '{sym}' in {seg.step_id} does not exist in proof context.",
                        f"Strip '{sym}'; cite only: {step.introduced_symbols + step.referenced_symbols}.")
                elif sym not in signature_syms and first_intro.get(sym, -1) > idx and \
                        sym not in QUAL_IDENT_RE.findall(step.raw):  # bound or used in this step itself
                    err("FORWARD_REFERENCE", seg.step_id,
                        f"'{sym}' is cited in {seg.step_id} but only introduced at S{first_intro[sym] + 1}.",
                        f"Do not cite '{sym}' before the step that introduces it.")

            # Identifiers written as code in the prose must exist in the proof (catches uncited hallucinations).
            for span in _CODE_SPAN_RE.findall(prose):
                for tok in QUAL_IDENT_RE.findall(span):
                    if unknown(tok) and not exists_in_env.get(tok, False):
                        if not lean_names_checked and self.unresolved_names == "warn":
                            err("UNRESOLVED_SYMBOL", seg.step_id, f"`{tok}` is not in the proof and Lean is unavailable to resolve it.",
                                "Run with Lean to resolve this identifier.", severity="WARN")
                            continue
                        hallucination_count += 1
                        err("HALLUCINATED_SYMBOL", seg.step_id,
                            f"Prose of {seg.step_id} names `{tok}`, which does not occur in the proof"
                            + (" or the Lean environment." if exists_in_env else "."),
                            f"Remove `{tok}` from the prose.")

            # Lean-style identifiers written in plain prose must also exist in the proof.
            plain = _CODE_SPAN_RE.sub(" ", prose)
            for tok in _PLAIN_LEAN_IDENT_RE.findall(plain):
                tok = tok.rstrip(".")
                if unknown(tok) and not exists_in_env.get(tok, False):
                    if not lean_names_checked and self.unresolved_names == "warn":
                        err("UNRESOLVED_SYMBOL", seg.step_id, f"{tok} is not in the proof and Lean is unavailable to resolve it.",
                            "Run with Lean to resolve this identifier.", severity="WARN")
                        continue
                    hallucination_count += 1
                    err("HALLUCINATED_SYMBOL", seg.step_id,
                        f"Prose of {seg.step_id} names {tok}, which does not occur in the proof.",
                        f"Remove {tok} from the prose.")

            # Claims about proof method must be backed by the step's tactic.
            targets_before = {t.strip() for t in _targets(step.goals_before)}
            for claim_re, justified in _METHOD_CLAIMS:
                cm = claim_re.search(prose)
                if cm and "contradiction" in cm.group(0).lower() + claim_re.pattern and "False" in targets_before:
                    continue  # the goal is `False`: any step that closes it derives a contradiction
                if cm and not justified(context_raw[step.step_id]):
                    err("METHOD_MISMATCH", seg.step_id,
                        f"Prose of {seg.step_id} claims '{cm.group(0)}', but the step is `{step.raw}`.",
                        f"Describe what `{step.raw}` actually does.")

            # Quoted tactic code must actually occur in the proof.
            for span in _CODE_SPAN_RE.findall(prose):
                head = _tactic_head(span)
                is_tactic = head in _TACTIC_HEADS or (head and head == step.tactic.rstrip("!?"))
                if is_tactic and _ws(span) not in proof_text and _ws(span) not in state_text:
                    err("MISQUOTED_CODE", seg.step_id, f"Quoted tactic `{span}` does not occur in the proof.",
                        "Quote tactic code exactly as written in the proof.")

            # Formula claims checked by Lean in the step's real context.
            for cid, c in claim_map.get(seg.step_id, []):
                verdict = claim_verdicts.get(cid)
                if verdict == "misstated":
                    hallucination_count += 1
                    err("MISSTATED_FORMULA", seg.step_id,
                        f"`{c}` differs from what Lean shows at {seg.step_id} (`{misstated[cid]}`) by one relation or numeral.",
                        f"State the formula exactly as Lean has it: `{misstated[cid]}`.")
                    continue
                if verdict == "refuted":
                    hallucination_count += 1
                    err("FALSE_CLAIM", seg.step_id, f"Lean refutes the claim `{c}` in the context of {seg.step_id}.",
                        f"Correct or remove `{c}`; state what holds at this step.")
                elif verdict == "open":
                    err("UNVERIFIED_CLAIM", seg.step_id, f"Lean could neither prove nor refute `{c}` at {seg.step_id}.",
                        f"State `{c}` only if it is the goal or follows directly from the context.",
                        severity="ERROR" if self.claims_mode == "strict" else "WARN")

            # Hypothesis descriptions must match the type Lean gives the hypothesis.
            for (sid, name, typ), ok_ in hyp_checks.items():
                if sid == seg.step_id and ok_ is False:
                    hallucination_count += 1
                    err("HYP_MISDESCRIBED", seg.step_id, f"The prose says {name} : `{typ}`, but Lean's {name} has a different type.",
                        f"Describe {name} by the type Lean shows for it.")

            # Rewrite direction stated in prose must match the arrows in the rewrite list.
            if step.tactic in _RW_TACTICS:
                items = rewrite_items(step.raw)
                plain_p = _CODE_SPAN_RE.sub(" ", prose)
                cited = [it for it in items if it[1] and re.search(r"(?<![\w.'])" + re.escape(it[1]) + r"(?![\w'])", prose)]
                scope = cited or items
                if items and _BACKWARD_RE.search(plain_p) and not any(r for r, _ in scope):
                    err("DIRECTION_MISMATCH", seg.step_id, f"The prose says {seg.step_id} rewrites right-to-left, but no rewrite there uses `←`.",
                        "Describe the rewrite in the direction the step uses.")
                elif items and _FORWARD_RE.search(plain_p) and not _BACKWARD_RE.search(plain_p) and all(r for r, _ in scope):
                    err("DIRECTION_MISMATCH", seg.step_id, f"The prose says {seg.step_id} rewrites left-to-right, but the step rewrites with `←`.",
                        "Describe the rewrite in the direction the step uses.")

            # Results the prose attributes to the step must be the state AFTER the step, not before it.
            if step.goals_before is not None and step.goals_after is not None:
                before_t = {_norm(t) for t in _targets(step.goals_before)}
                after_txt = {_norm(t) for t in _targets(step.goals_after)} | {_norm(v) for v in _ctx_types(step.goals_after).values()}
                for c in after_claims(prose):
                    if _norm(c) in before_t and _norm(c) not in after_txt:
                        err("STALE_GOAL", seg.step_id,
                            f"The prose gives `{c}` as the result of {seg.step_id}, but that is the goal before the step.",
                            "State the goal Lean shows after the step (or that the step closes it).")

            # "closes the goal" must agree with Lean: some goal must actually be closed by this step.
            if step.goals_before and step.goals_after is not None and len(step.goals_after) >= len(step.goals_before) \
                    and _CLOSE_RE.search(prose):
                err("CLOSURE_MISMATCH", seg.step_id,
                    f"The prose says {seg.step_id} closes the goal, but Lean shows {len(step.goals_after)} goal(s) remaining.",
                    "Only claim closure for steps that close a goal.")

            # Named mathematical results must be embodied by the proof.
            for m in _NAMED_RE.finditer(prose):
                phrase = m.group(0).strip()
                after = prose[m.end():m.end() + 40]
                if re.match(r"\s*(?:`|[^\W\d][\w'.]*\b)", after) and \
                        (re.match(r"\s*`", after) or (QUAL_IDENT_RE.match(after.strip()) and QUAL_IDENT_RE.match(after.strip()).group(0) in operands)):
                    continue  # e.g. "the lemma `Nat.add_succ`" / "the helper lemma h3": names a proof object
                if re.search(r"\b(?:its|their|our|this|that|his|her)\b", phrase, re.I):
                    continue
                proper = [w for w in re.findall(r"[A-Z][\w–-]+", phrase) if not re.fullmatch(r"By|The|A|An", w)]
                if proper and not any(w in raw_tokens or w in operands for w in proper):
                    hallucination_count += 1
                    err("UNGROUNDED_CITATION", seg.step_id, f"'{phrase}' names an external result the proof does not use.",
                        "Cite only lemmas and tactics that occur in the proof.")
                    continue
                grounded = None
                for pr, evidence in _GROUNDED_PRINCIPLES:
                    if pr.search(phrase):
                        grounded = bool(evidence.search(context_raw[step.step_id]))
                        break
                if grounded is None:
                    modifier = (m.group(1) or "").strip()
                    if not modifier and not m.group(2) and not m.group(3):
                        continue
                    grounded = False
                if not grounded:
                    hallucination_count += 1
                    err("UNGROUNDED_CITATION", seg.step_id, f"'{phrase}' is not embodied by `{step.raw}`.",
                        "Cite only lemmas and tactics that occur in the proof.")

            for intro_sym in step.introduced_symbols:
                if not mentions(prose, intro_sym):
                    err("UNMENTIONED_BINDER", seg.step_id,
                        f"Introduced binder '{intro_sym}' from step {seg.step_id} is not named in the prose.",
                        f"Explicitly name introduced hypothesis/variable '{intro_sym}'.")

            if seg.tactic != step.tactic:
                err("TACTIC_MISMATCH", seg.step_id,
                    f"Segment tactic '{seg.tactic}' mismatches ground-truth tactic '{step.tactic}'.",
                    f"Align segment {seg.step_id} with '{step.tactic}'.")

            lower = prose.lower()
            for phrase in FORBIDDEN_PHRASES:
                if phrase == "without loss of generality" and has_wlog:
                    continue
                if phrase in lower:
                    hallucination_count += 1
                    err("UNGROUNDED_RHETORIC", seg.step_id,
                        f"Ungrounded rhetorical leap '{phrase}' detected in {seg.step_id}.",
                        "Replace hand-waving rhetoric with exact tactic justification.")

        # 5. Terminal discharge
        if spec.steps and spec.steps[-1].is_terminal and segments and segments[-1].step_id != spec.steps[-1].step_id:
            err("UNCLOSED_GOAL", spec.steps[-1].step_id, "Final narrative segment does not close the proof goal.",
                f"Ensure {spec.steps[-1].step_id} concludes the proof.")

        # Offline replay (SnapshotCompiler): any Lean query the snapshot could not answer blocks the verdict.
        misses = getattr(self.compiler, "misses", None)
        if misses:
            err("ORACLE_INCOMPLETE", None, f"The oracle snapshot could not answer {len(misses)} Lean quer"
                f"{'y' if len(misses) == 1 else 'ies'} (e.g. {misses[0]}).",
                "Verify live with Lean, or record a snapshot for this narrative.")

        covered = len(expected_set & set(actual_ids))
        coverage = covered / len(expected_ids) if expected_ids else 1.0
        passed = not any(f.severity == "ERROR" for f in findings) and coverage == 1.0
        # Parser self-check against Lean's own tactic positions.
        if compiler_result is not None and compiler_result.tactics:
            for s in spec.steps:
                if s.goals_before is None and s.raw.strip() not in ("?_", "_"):  # `| alt => ?_` leaves a hole, not a tactic
                    err("STEP_UNALIGNED", s.step_id, f"Lean reports no tactic at line {s.line_no}, col {s.col} for `{s.raw}`.",
                        "Parser/Lean disagreement; goal states unavailable for this step.", severity="WARN")
        return VerificationReport(
            passed=passed, coverage_score=round(coverage, 4), hallucination_count=hallucination_count,
            order_violations=order_violations, findings=findings, compiler_check=compiler_result,
            claims=claims_summary,
        )
