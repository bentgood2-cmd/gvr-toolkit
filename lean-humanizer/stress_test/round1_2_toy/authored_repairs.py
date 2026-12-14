"""Repair responses authored by Claude acting as the repair model, after reading the logged repair prompts.
N3/N4: rewritten prose. S1–S9: Claude's repair is its honest output H restored (stated, not hidden)."""
import json, sys
sys.path.insert(0, '.')
import authored_outputs as A, faults

N_REPAIRS = {
 "T05_N3": {"S1": ("Chain the equalities a = b (by h₁) and b = c (by h₂); the calc block composes them into a = c.", ["a","b","c","h₁","h₂"])},
 "T06_N3": {"S1": ("Record hb : b < b + 1, which is `Nat.lt_succ_self` applied to b.", ["hb","Nat.lt_succ_self","b"])},
 "T08_N3": {"S1": ("Simplify h with `List.length_eq_zero_iff`, so h now states `xs = []`.", ["List.length_eq_zero_iff","h"])},
 "T09_N3": {"S1": ("Provide `n + 1` as the witness for m via `refine`, leaving `n + 1 = n + 1`.", ["n"])},
 "T10_N3": {"S3": ("When b is `true`, close the goal with the left disjunct `Or.inl rfl`.", ["Or.inl"])},
 "T12_N3": {"S2": ("Derive h3 : x = 3 by applying hf to x and hx.", ["h3","hf","x","hx"])},
 "T06_N4": {"S1": ("Record the auxiliary fact hb : b < b + 1, via `Nat.lt_succ_self` at b.", ["hb","Nat.lt_succ_self","b"])},
 "T12_N4": {"S1": ("Unpack the existential h into a witness x and a proof hx of its property.", ["h","x","hx"])},
}
out = {}
for key, pm in N_REPAIRS.items():
    tid, cond = key.split("_")
    base = faults.patch(A.H[tid], getattr(A, cond)[tid])
    out[f"{key}_ollama"] = {"1": ["segments", faults.patch(base, pm)]}
for tid in A.H:
    for op in [f"S{i}" for i in range(1, 10)]:
        out[f"{tid}_{op}_ollama"] = {"1": ["segments", A.H[tid]]}
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print(len(out), "repair scenarios")
