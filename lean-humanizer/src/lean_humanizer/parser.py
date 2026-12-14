import hashlib
import re
from dataclasses import dataclass
from typing import List, Optional, Tuple
from .models import ProofStep, TheoremSpec


TERMINAL_TACTICS = {
    "rfl", "exact", "exacts", "assumption", "contradiction", "omega",
    "linarith", "nlinarith", "polyrith", "ring", "norm_num", "decide",
    "aesop", "trivial", "tauto", "simp_all", "done", "simpa", "rwa",
    "positivity", "exact_mod_cast", "linear_combination",
}

KNOWN_TACTICS = TERMINAL_TACTICS | {
    "intro", "intros", "rintro", "have", "let", "set", "obtain", "rcases",
    "cases", "cases'", "induction", "induction'", "rw", "rewrite", "erw",
    "nth_rewrite", "nth_rw", "simp", "dsimp", "field_simp", "apply", "refine",
    "refine'", "constructor", "left", "right", "use", "exists", "calc",
    "by_cases", "by_contra", "push_neg", "contrapose", "ext", "funext",
    "congr", "split", "specialize", "generalize", "clear", "subst", "unfold",
    "change", "show", "suffices", "exfalso", "absurd", "gcongr", "norm_cast",
    "push_cast", "case", "next",
}

STOP_IDENTIFIERS = KNOWN_TACTICS | {
    "theorem", "lemma", "example", "by", "at", "with", "using", "only",
    "fun", "match", "if", "then", "else", "in", "forall", "generalizing",
    "Type", "Prop", "Sort", "Nat", "Int", "Real", "Bool",
    "True", "False", "And", "Or", "Not", "Iff", "Eq", "sorry", "admit",
}

CONSTRUCTOR_TAGS = {"zero", "succ", "nil", "cons", "inl", "inr", "true", "false", "mk", "intro"}

# Lean identifiers: unicode letters / `_` first, then letters, digits, `_`, `'`, `!`, `?`.
IDENT_RE = re.compile(r"[^\W\d][\w'!?]*")
QUAL_IDENT_RE = re.compile(r"[^\W\d][\w'!?]*(?:\.[\w'!?]+)*")
UNFINISHED_RE = re.compile(r"(?<![\w.'])(sorry|admit)(?![\w'!?])")

DECL_RE = re.compile(
    r"^(?P<indent>[ \t]*)(?:@\[[^\]]*\]\s*)?"
    r"(?:(?:private|protected|noncomputable|nonrec|partial|unsafe)\s+)*"
    r"(?P<kw>theorem|lemma|example)\b(?P<rest>.*)$"
)
ARM_RE = re.compile(r"^(?P<kw>\||case\s|next\b)\s*(?P<label>[^=]*?)\s*=>\s*(?P<rest>.*)$")
ALT_ONLY_RE = re.compile(r"^\|\s*(?P<label>[^=]*?)\s*$")  # `| pat` sharing the next arm's right-hand side
BULLET_RE = re.compile(r"^(?:·|\.(?=\s))\s*")


def strip_comments(text: str) -> str:
    """Remove `--` line comments and (nested) `/- -/` block comments, preserving line count."""
    out: List[str] = []
    i, n, depth = 0, len(text), 0
    in_str = False
    while i < n:
        ch = text[i]
        two = text[i:i + 2]
        if depth == 0 and in_str:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                out.append(text[i + 1]); i += 2; continue
            if ch == '"':
                in_str = False
            i += 1
            continue
        if two == "/-":
            depth += 1; i += 2; continue
        if depth > 0:
            if two == "-/":
                depth -= 1; i += 2; continue
            if ch == "\n":
                out.append("\n")
            i += 1
            continue
        if two == "--":
            while i < n and text[i] != "\n":
                i += 1
            continue
        if ch == '"':
            in_str = True
        out.append(ch)
        i += 1
    return "".join(out)


def find_unfinished(lean_source: str) -> List[Tuple[int, str]]:
    """Token-level `sorry` / `admit` detection on comment-stripped source. Returns (line_no, token)."""
    hits = []
    for ln, line in enumerate(strip_comments(lean_source).splitlines(), start=1):
        for m in UNFINISHED_RE.finditer(line):
            hits.append((ln, m.group(1)))
    return hits


def declared_theorem_names(lean_source: str) -> List[str]:
    """Fully-qualified names of `theorem`/`lemma` declarations (namespace-aware). `example`s are unnamed."""
    names: List[str] = []
    scopes: List[Tuple[str, str]] = []  # (kind, name)
    for line in strip_comments(lean_source).splitlines():
        s = line.strip()
        m_ns = re.match(r"^namespace\s+(\S+)", s)
        if m_ns:
            scopes.append(("namespace", m_ns.group(1)))
            continue
        m_sec = re.match(r"^(?:@\[[^\]]*\]\s*)?(?:noncomputable\s+|public\s+)*section\b\s*(\S*)", s)
        if m_sec:
            scopes.append(("section", m_sec.group(1)))
            continue
        m_end = re.match(r"^end\b\s*(\S*)", s)
        if m_end and scopes:
            scopes.pop()
            continue
        m = DECL_RE.match(line)
        if m and m.group("kw") != "example":
            nm = re.match(r"\s+([^\s(\[{:⦃]+)", m.group("rest"))
            if nm:
                name = nm.group(1)
                if name.startswith("_root_."):
                    names.append(name[len("_root_."):])
                else:
                    prefix = [n for k, n in scopes if k == "namespace"]
                    names.append(".".join(prefix + [name]))
    return names


def split_top_level_offsets(text: str, sep: str = ";") -> List[Tuple[int, str]]:
    """Split on `;` outside brackets (never inside `<;>`), returning (offset, piece) pairs."""
    parts, depth, start, i = [], 0, 0, 0
    while i < len(text):
        ch = text[i]
        if text.startswith("<;>", i):
            i += 3; continue
        if ch in "([{⟨":
            depth += 1
        elif ch in ")]}⟩":
            depth = max(0, depth - 1)
        elif ch == sep and depth == 0:
            parts.append((start, text[start:i])); start = i + 1
        i += 1
    parts.append((start, text[start:]))
    out = []
    for off, piece in parts:
        stripped = piece.strip()
        if stripped:
            out.append((off + len(piece) - len(piece.lstrip()), stripped))
    return out


def split_top_level(text: str, sep: str = ";") -> List[str]:
    """Split on `;` outside brackets, never splitting the `<;>` combinator."""
    return [p for _, p in split_top_level_offsets(text, sep)]


def _clean_idents(text: str, qualified: bool = True) -> List[str]:
    rx = QUAL_IDENT_RE if qualified else IDENT_RE
    return [t for t in rx.findall(text) if t != "_" and t not in STOP_IDENTIFIERS and t not in CONSTRUCTOR_TAGS]


def _pattern_binders(pattern: str) -> List[str]:
    """Names bound by an rcases/rintro/obtain pattern like `⟨x, hx | hy⟩` or `(h : p)`."""
    pattern = re.sub(r":[^()⟨⟩,|]*", " ", pattern)  # drop type ascriptions
    return [t for t in IDENT_RE.findall(pattern) if t not in {"_", "rfl", "-"} and t not in STOP_IDENTIFIERS]


@dataclass
class _Line:
    line_no: int
    col: int
    text: str


class Lean4ProofParser:
    """Deterministic structural parser for Lean 4 tactic proofs (calc, case arms, bullets, `<;>`, rcases patterns)."""

    def parse(self, lean_source: str, theorem: Optional[str] = None) -> TheoremSpec:
        cleaned = strip_comments(lean_source)
        if not cleaned.strip():
            raise ValueError("Empty Lean 4 source provided.")
        lines = cleaned.split("\n")

        decl_idx = self._find_decl(lines, theorem)
        decl_indent = len(DECL_RE.match(lines[decl_idx]).group("indent").expandtabs())

        # Accumulate header until `:= by`
        header_parts: List[str] = []
        body_first: Optional[_Line] = None
        body_start = None
        depth = 0  # bracket depth carried across header lines: `:=` inside a binder is an auto-param default
        for idx in range(decl_idx, len(lines)):
            line = lines[idx]
            if idx > decl_idx and line.strip() and DECL_RE.match(line):
                break
            m, top_assign = None, False
            for pos, ch in enumerate(line):
                if ch in "([{⦃⟨":
                    depth += 1
                elif ch in ")]}⦄⟩":
                    depth = max(0, depth - 1)
                elif depth == 0 and line.startswith(":=", pos):
                    top_assign = True
                    m = re.compile(r":=\s*by\b").match(line, pos)
                    break
            if m:
                header_parts.append(line[:m.start()])
                rest = line[m.end():]
                if rest.strip():
                    col = len(rest) - len(rest.lstrip()) + m.end()
                    body_first = _Line(idx + 1, col, rest.strip())
                body_start = idx + 1
                break
            if top_assign:
                raise ValueError("Only tactic-mode proofs (`:= by`) are supported; found a term-mode proof.")
            header_parts.append(line)
        if body_start is None:
            raise ValueError("Missing ':= by' tactic block header in Lean 4 theorem.")

        header_text = " ".join(p.strip() for p in header_parts)
        m = DECL_RE.match(header_text)
        kw, rest = m.group("kw"), m.group("rest")
        if kw == "example":
            name, signature = "example", rest.strip()
        else:
            nm = re.match(r"\s+([^\s(\[{:⦃]+)\s*(.*)$", rest, re.DOTALL)
            if not nm:
                raise ValueError(f"Malformed Lean 4 theorem header: {header_text!r}")
            name, signature = nm.group(1), nm.group(2).strip()
        hypotheses, conclusion = self._split_signature(signature)

        body: List[_Line] = [body_first] if body_first else []
        for idx in range(body_start, len(lines)):
            raw = lines[idx].expandtabs()
            if not raw.strip():
                continue
            indent = len(raw) - len(raw.lstrip(" "))
            if indent <= decl_indent:
                break  # dedent → end of this declaration's tactic block
            body.append(_Line(idx + 1, indent, raw.strip()))

        entries = self._group_tactic_lines(body)
        if not entries:
            raise ValueError(f"Theorem '{name}' contains an empty tactic proof body.")
        steps: List[ProofStep] = []
        prev_key = None
        for i, (ln, stmt, label, arm_key, col) in enumerate(entries, 1):
            # A case arm binds its variables once: on the first step inside that arm.
            st = self._parse_step(f"S{i}", ln, stmt, label, binds_label=arm_key != prev_key)
            if st.branch_label and st.branch_label.startswith("@next "):
                st.branch_label = st.branch_label[len("@next "):]  # shown as before (the label only)
            st.col = col
            steps.append(st)
            prev_key = arm_key

        decl_block = "\n".join(lines[decl_idx:(body[-1].line_no if body else body_start)])
        source_hash = hashlib.sha256(decl_block.strip().encode("utf-8")).hexdigest()
        return TheoremSpec(
            name=name, signature=signature, hypotheses=hypotheses, conclusion=conclusion,
            steps=steps, source_hash=source_hash, raw_source=lean_source,
        )

    def _find_decl(self, lines: List[str], theorem: Optional[str]) -> int:
        found = []
        for idx, line in enumerate(lines):
            m = DECL_RE.match(line)
            if not m:
                continue
            if m.group("kw") == "example":
                nm = "example"
            else:
                g = re.match(r"\s+([^\s(\[{:⦃]+)", m.group("rest"))
                nm = g.group(1) if g else ""
            found.append((idx, nm))
        if not found:
            raise ValueError("No `theorem`, `lemma`, or `example` declaration found.")
        if theorem is None:
            return found[0][0]
        for idx, nm in found:
            if nm == theorem or nm.split(".")[-1] == theorem:
                return idx
        raise ValueError(f"Theorem {theorem!r} not found; available: {[n for _, n in found]}")

    def _split_signature(self, signature: str) -> Tuple[List[str], str]:
        depth = 0
        colon_idx = None
        for i, ch in enumerate(signature):
            if ch in "([{⦃⟨":
                depth += 1
            elif ch in ")]}⦄⟩":
                depth = max(0, depth - 1)
            elif ch == ":" and depth == 0 and signature[i + 1:i + 2] != "=":
                colon_idx = i
                break
        if colon_idx is None:
            return [], signature.strip()
        binders_str = signature[:colon_idx]
        conclusion = signature[colon_idx + 1:].strip()
        # Balanced top-level binder groups (handles nested parens inside a binder type)
        hypotheses, depth, start = [], 0, None
        for i, ch in enumerate(binders_str):
            if ch in "([{⦃":
                if depth == 0:
                    start = i
                depth += 1
            elif ch in ")]}⦄":
                depth -= 1
                if depth == 0 and start is not None:
                    hypotheses.append(binders_str[start:i + 1])
                    start = None
        return hypotheses, conclusion

    def _group_tactic_lines(self, body: List[_Line]) -> List[Tuple[int, str, Optional[str], Optional[int], int]]:
        """Group physical lines into tactic steps by column, tracking `| arm =>` / `case` / `next` branches and bullets."""
        entries: List[Tuple[int, str, Optional[str]]] = []
        cur: Optional[dict] = None
        arms: List[Tuple[int, str, int]] = []  # (column, label, arm_id)
        arm_counter = 0

        def flush():
            nonlocal cur
            if cur:
                entries.append((cur["line"], " ".join(cur["parts"]), cur["label"], cur["key"], cur["col"]))
                cur = None

        def unfinished(parts) -> bool:
            # A term still open (`[a, b,` / `{ x := …` across lines) or a definition whose body is on the next
            # line (`let f : T :=`) continues on the next line, whatever its column (Tier H STEP_UNALIGNED).
            joined = " ".join(parts)
            depth = sum(joined.count(c) for c in "([{⟨") - sum(joined.count(c) for c in ")]}⟩")
            return depth > 0 or joined.rstrip().endswith(":=")

        for ln in body:
            text, col = ln.text, ln.col
            if cur and (col > cur["col"] or text.startswith("<;>") or unfinished(cur["parts"])
                        or (cur["parts"][0].startswith("calc") and text.startswith("_"))):
                cur["parts"].append(text)
                continue
            flush()
            while arms and arms[-1][0] >= col:
                arms.pop()
            alt = ALT_ONLY_RE.match(text)
            if alt and "=>" not in text:
                arm_counter += 1
                arms.append((col, alt.group("label").strip(), arm_counter))  # pattern alternative, no step
                continue
            while True:
                am = ARM_RE.match(text)
                if am:
                    arm_counter += 1
                    lab = am.group("label").strip()
                    arms.append((col, ("@next " + lab) if am.group("kw").startswith("next") else lab, arm_counter))
                    rest = am.group("rest").strip()
                    if not rest:
                        text = ""
                        break
                    col += len(text) - len(rest)
                    text = rest
                    continue
                bm = BULLET_RE.match(text)
                if bm and bm.end() > 0:
                    col += bm.end()
                    text = text[bm.end():]
                    continue
                break
            if not text:
                continue
            label = arms[-1][1] if arms else None
            key = arms[-1][2] if arms else None
            pieces = split_top_level_offsets(text)
            for off, p in pieces[:-1]:
                entries.append((ln.line_no, p, label, key, col + off))
            off, last = pieces[-1]
            cur = {"line": ln.line_no, "col": col + off, "parts": [last], "label": label, "key": key}
        flush()
        return entries

    def _parse_step(
        self, step_id: str, line_no: int, stmt: str,
        branch_label: Optional[str] = None, binds_label: bool = True,
    ) -> ProofStep:
        tokens = stmt.split()
        head = tokens[0].rstrip(",") if tokens else "unknown"
        tactic = head
        args = stmt[len(head):].strip()

        introduced: List[str] = []
        referenced: List[str] = []
        goal_focus: Optional[str] = None

        if branch_label and binds_label:
            # `| ctor x y =>` / `case tag x =>`: the head is a constructor/case tag, not a binder. A lone token
            # (`| none =>`, `| x =>`) is ambiguous, so it is grounded but not required. `next x y =>` binds all.
            lab = branch_label
            is_next = lab.startswith("@next ")
            lab = lab[len("@next "):] if is_next else lab
            toks = [t for t in IDENT_RE.findall(lab) if t != "_" and t not in STOP_IDENTIFIERS and t not in CONSTRUCTOR_TAGS]
            head = re.match(r"^\s*([^\W\d][\w'!?.]*)\s+(?=[\w(⟨_@])", lab)
            if not is_next and head and toks and toks[0] == head.group(1):
                referenced.append(toks[0]); toks = toks[1:]
            elif not is_next and len(IDENT_RE.findall(lab)) == 1 and toks:
                referenced += toks; toks = []
            introduced += toks

        if tactic in {"intro", "intros", "rintro"}:
            introduced += _pattern_binders(args)

        elif tactic in {"have", "suffices", "let", "set"}:
            goal_focus = stmt
            lhs, _, rhs = args.partition(":=")
            if not rhs and tactic in {"have", "suffices"}:
                bm = re.search(r"(?:^|\s)(by|from)\s", lhs)  # `suffices T by tac` / `suffices h : T from e`
                if bm:
                    lhs, rhs = lhs[:bm.start()], lhs[bm.end():]
            if lhs.lstrip().startswith("⟨"):
                introduced += _pattern_binders(lhs)
            else:
                nm = re.match(r"^([^\W\d][\w'!?]*)\s*(?=$|:|\(|\{|\[|⦃)", lhs.strip())  # `suffices n + 0 = n` names nothing
                if nm and nm.group(1) not in STOP_IDENTIFIERS:
                    introduced.append(nm.group(1))
                elif tactic in {"have", "suffices"}:  # `have : T`, `have := e`, `suffices T by …` all bind `this`
                    introduced.append("this")
            if tactic == "set":
                wm = re.search(r"\bwith\s+←?\s*([^\W\d][\w']*)", stmt)
                if wm:
                    introduced.append(wm.group(1))
                    rhs = rhs.split(" with ")[0]
            referenced += _clean_idents(rhs)
        elif tactic == "obtain":
            lhs, _, rhs = args.partition(":=")
            pat = lhs.split(" : ")[0]
            introduced += _pattern_binders(pat)
            referenced += _clean_idents(rhs)
        elif tactic == "rcases":
            target, _, pat = args.partition(" with ")
            referenced += _clean_idents(target)
            introduced += _pattern_binders(pat)
        elif tactic in {"induction", "cases", "cases'", "induction'"}:
            target, _, withpart = args.partition(" with")
            target = target.split(" generalizing ")[0].split(" using ")[0]
            referenced += _clean_idents(target)
            # inline alternatives `with | tag x y => …`: the tag names a case, only the rest are binders
            for alt in withpart.split("|"):
                alt = alt.split("=>")[0]
                toks = [t for t in IDENT_RE.findall(alt) if t != "_" and t not in STOP_IDENTIFIERS and t not in CONSTRUCTOR_TAGS]
                raw_toks = IDENT_RE.findall(alt)
                if "|" in withpart and raw_toks and toks and toks[0] == raw_toks[0]:
                    referenced.append(toks[0]); toks = toks[1:]
                introduced += toks
        elif tactic in {"by_cases", "by_contra", "by_contra!"}:
            nm = re.match(r"^([^\W\d][\w']*)\s*(?::|$)", args)
            if nm and nm.group(1) not in STOP_IDENTIFIERS:
                introduced.append(nm.group(1))
                referenced += _clean_idents(args[nm.end():])
            else:
                referenced += _clean_idents(args)
        elif tactic in {"rw", "rewrite", "erw", "rwa", "nth_rewrite", "nth_rw",
                        "simp", "simpa", "simp_all", "dsimp", "field_simp", "simp?"}:
            for grp in re.findall(r"\[(.*?)\]", stmt):
                referenced += _clean_idents(grp)
            at_m = re.search(r"\bat\s+(.+?)(?:\s+using\b|$)", stmt)
            if at_m:
                referenced += _clean_idents(at_m.group(1).replace("⊢", ""))
            us = re.search(r"\busing\s+(.+)$", stmt)
            if us:
                referenced += _clean_idents(us.group(1))
        elif tactic == "match":
            mh = re.match(r"^([^\W\d][\w']*)\s*:", args)
            if mh and mh.group(1) not in STOP_IDENTIFIERS:
                introduced.append(mh.group(1))  # `match h : e with` names the equation h
            referenced += _clean_idents(args.split(" with")[0][mh.end() if mh else 0:])
        elif tactic == "calc":
            goal_focus = stmt
            referenced += _clean_idents(stmt[4:])
        else:
            referenced += _clean_idents(args)

        for rm in re.finditer(r"\brename_i\s+([^;<]*)", stmt):  # also after `<;>`
            introduced += [t for t in IDENT_RE.findall(rm.group(1)) if t != "_" and t not in introduced]
        for fm in re.finditer(r"\bfun\s+(.*?)=>", stmt):  # lambda binders: grounded, but not must-mention
            referenced += [b for b in _pattern_binders(fm.group(1)) if b not in introduced]
        introduced = list(dict.fromkeys(introduced))
        referenced = [r for r in dict.fromkeys(referenced) if r not in introduced or tactic == "calc"]
        return ProofStep(
            step_id=step_id, line_no=line_no, tactic=tactic, raw=stmt,
            introduced_symbols=introduced, referenced_symbols=referenced,
            goal_focus=goal_focus, branch_label=branch_label,
            is_terminal=tactic.rstrip("?") in TERMINAL_TACTICS,
        )
