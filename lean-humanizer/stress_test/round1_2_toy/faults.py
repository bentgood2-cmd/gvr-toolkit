"""Deterministic synthetic fault operators over an honest output (list of segment dicts)."""
import copy
import json

FORWARD = {"T03": ("S1", "ih"), "T12": ("S1", "h3")}


def apply(op, tid, H):
    """Return ('segments', list) | ('content', str) | ('envelope', dict) | None if not applicable."""
    h = copy.deepcopy(H)
    if op == "S1":
        return None if len(h) < 2 else ("segments", h[:-1])
    if op == "S2":
        if len(h) < 2:
            return None
        h[0], h[1] = h[1], h[0]
        return ("segments", h)
    if op == "S3":
        return ("segments", [h[0], copy.deepcopy(h[0])] + h[1:])
    if op == "S4":
        return ("segments", h + [{"step_id": "S99", "tactic": "exact", "prose": "Finally conclude the theorem.", "cited_symbols": []}])
    if op == "S5":
        h[0]["tactic"] = "rw" if h[0]["tactic"] != "rw" else "simp"
        return ("segments", h)
    if op == "S6":
        h[0]["cited_symbols"].append("phantom_lemma_42")
        return ("segments", h)
    if op == "S7":
        if tid not in FORWARD:
            return None
        sid, sym = FORWARD[tid]
        next(s for s in h if s["step_id"] == sid)["cited_symbols"].append(sym)
        return ("segments", h)
    if op == "S8":
        h[0]["prose"] += " Obviously, this is immediate."
        return ("segments", h)
    if op == "S9":
        h[0]["prose"] = "Done."
        return ("segments", h)
    if op == "S10":
        return ("content", json.dumps({"segments": h})[:-7])  # truncated JSON
    if op == "S11":
        del h[0]["cited_symbols"]
        return ("segments", h)
    if op == "S12":
        return ("envelope", {"model": "qwen2.5-coder:7b", "response": json.dumps({"segments": h}), "done": True})
    raise ValueError(op)


def patch(H, patch_map):
    h = copy.deepcopy(H)
    for s in h:
        if s["step_id"] in patch_map:
            s["prose"], s["cited_symbols"] = patch_map[s["step_id"]][0], list(patch_map[s["step_id"]][1])
    return h
