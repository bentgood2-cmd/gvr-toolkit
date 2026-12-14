"""Enumerate real tactic-proof theorems in Lean 4.36.0 core (Init/Std) and build standalone files.

Each candidate becomes: `import <its own module>` + the file's scope skeleton (namespace/section/end/open/
variable/universe/set_option/attribute local/local notation) + the theorem renamed to `lhs_<name>` + closing
`end`s. Docstrings, attributes and modifiers are dropped. Nothing about the proof is changed.
"""
import hashlib, json, os, re, sys
ROOT = os.environ.get("LH_ROOT", "/tmp/lean-4.36.0-linux/src/lean")
DECL = re.compile(r"^(?:@\[[^\]]*\]\s*)?(?:(?:private|protected|noncomputable|nonrec|public|partial|unsafe)\s+)*(theorem|lemma)\s+([^\s(\[{:⦃]+)(.*)$")
FAMILIES = {
    "rewriting": {"rw", "rwa", "simp", "simp_all", "simpa", "dsimp", "simp_arith", "erw", "rewrite", "unfold", "subst", "conv", "show"},
    "decision": {"omega", "decide", "grind", "norm_num", "bv_decide", "native_decide", "linarith", "simp_arith", "ac_rfl", "rfl", "exact_mod_cast", "bv_omega"},
    "structural": {"induction", "cases", "rcases", "obtain", "match", "fun_induction", "split", "by_cases", "rintro", "cases'", "induction'", "next", "case", "|"},
    "goalbuild": {"intro", "intros", "exact", "apply", "refine", "constructor", "calc", "have", "use", "exists", "ext", "funext", "left", "right", "refine'", "specialize", "suffices", "let", "exfalso", "trivial", "assumption", "contradiction", "by_contra", "symm", "congr"},
}
SKEL = re.compile(r"^(namespace\b|section\b|public section\b|noncomputable section\b|@\[expose\] public section\b|end\b|open\b|variable\b|universe\b|set_option\b|attribute \[local|local (notation|infix|infixl|infixr|prefix|postfix)\b|open scoped\b)")

def family(body_lines):
    counts = {}
    for l in body_lines:
        t = l.strip().lstrip("·").strip()
        h = t.split()[0] if t else ""
        h = "|" if h.startswith("|") else h.rstrip(";")
        for fam, s in FAMILIES.items():
            if h in s:
                counts[fam] = counts.get(fam, 0) + 1
                break
        else:
            counts["other"] = counts.get("other", 0) + 1
    return max(counts, key=lambda k: (counts[k], -list(counts).index(k))) if counts else "other"

def length_bucket(n):
    return "1" if n <= 1 else "2-3" if n <= 3 else "4-7" if n <= 7 else "8+"

def module_of(path):
    return os.path.relpath(path, ROOT)[:-5].replace("/", ".")

def candidates():
    for top in os.environ.get("LH_TOPS", "Init,Std").split(","):
        for dp, _, fs in os.walk(os.path.join(ROOT, top)):
            for f in sorted(fs):
                if f.endswith(".lean"):
                    yield from scan(os.path.join(dp, f))

def scan(path):
    lines = open(path, encoding="utf-8").read().split("\n")
    skel, i, in_block = [], 0, 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith("/-"):
            in_block += 1
        if in_block:
            if "-/" in s: in_block = max(0, in_block - 1)
            i += 1; continue
        if line and not line[0].isspace() and SKEL.match(line) and not line.rstrip().endswith(" in"):
            cmd = [line]; j = i + 1
            while j < len(lines) and lines[j].startswith((" ", "\t")) and lines[j].strip():
                cmd.append(lines[j]); j += 1
            skel.append("\n".join(cmd)); i = j; continue
        m = DECL.match(line)
        if m and not (i > 0 and lines[i - 1].rstrip().endswith(" in")):
            # header up to ':= by'
            # header up to the first `:=` at bracket depth 0 (a `:=` inside a binder is an auto-param default)
            hdr, j, depth, found = [line], i, 0, None
            while True:
                for pos, ch in enumerate(lines[j]):
                    if ch in "([{⦃⟨": depth += 1
                    elif ch in ")]}⦄⟩": depth = max(0, depth - 1)
                    elif depth == 0 and lines[j].startswith(":=", pos): found = pos; break
                if found is not None or j + 1 >= len(lines) or not (j == i or lines[j + 1].startswith((" ", "\t"))):
                    break
                j += 1; hdr.append(lines[j])
            last = lines[j]
            if found is not None and re.match(r":=\s*by\b", last[found:]):
                inline = re.split(r":=\s*by\b", last[found:], maxsplit=1)[1]
                body, k = ([inline] if inline.strip() else []), j + 1
                while k < len(lines) and (not lines[k].strip() or lines[k].startswith((" ", "\t"))):
                    if lines[k].strip(): body.append(lines[k])
                    k += 1
                nxt = lines[k].strip() if k < len(lines) else ""
                text = "\n".join(lines[i:k]).rstrip()
                bad = re.search(r"\bsorry\b|termination_by|decreasing_by|\bwhere\b", text) or nxt.startswith(("termination_by", "decreasing_by", "where"))
                if body and not bad:
                    yield {"path": os.path.relpath(path, ROOT), "module": module_of(path), "line": i + 1,
                           "name": m.group(2), "skeleton": list(skel), "decl": text,
                           "n_body": len(body), "length": length_bucket(len(body)), "family": family(body),
                           "source": os.path.relpath(path, ROOT).split("/")[0]}
                i = k; continue
        i += 1

def standalone(c):
    """Build the standalone test file for candidate c (single pass, one scope stack)."""
    out = [f"import {c['module']}", ""]
    stack = []  # (kind, name, kept)
    for cmd in c["skeleton"]:
        first = cmd.split("\n")[0]
        if re.match(r"^(public section|@\[expose\] public section)\b", first):
            stack.append(("sec", None, False)); continue
        if first.startswith("noncomputable section"):
            stack.append(("sec", None, True)); out.append("noncomputable section"); continue
        if first.startswith("namespace"):
            stack.append(("ns", first.split()[1], True)); out.append(cmd); continue
        if first.startswith("section"):
            parts = first.split()
            stack.append(("sec", parts[1] if len(parts) > 1 else None, True)); out.append(cmd); continue
        if first.startswith("end"):
            if stack:
                kind, nm, kept = stack.pop()
                if kept: out.append(cmd)
            continue
        out.append(cmd)
    decl = c["decl"].split("\n")
    m = DECL.match(decl[0])
    parts = m.group(2).split(".")
    base = parts[-1].replace("'", "_p").replace("?", "_q").replace("!", "_b")
    decl[0] = "theorem " + ".".join(parts[:-1] + [f"lhs_{base}"]) + m.group(3)  # keep namespace prefix
    out += [""] + decl + [""]
    for kind, nm, kept in reversed(stack):
        if kept:
            out.append(f"end {nm}" if nm else "end")
    return "\n".join(out) + "\n"

if __name__ == "__main__":
    pop = list(candidates())
    json.dump(pop, open(sys.argv[1], "w"))
    from collections import Counter
    print("population:", len(pop))
    print("by source:", Counter(c["source"] for c in pop))
    print("by length:", Counter(c["length"] for c in pop))
    print("by family:", Counter(c["family"] for c in pop))
    print("files:", len({c["path"] for c in pop}))
