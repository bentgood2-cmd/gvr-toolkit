"""Candidate neighbourhoods for round MG (method of rounds M1 and M2), computed on the user's machine by run_mg.py all before
any question is put to the model. Writes neighbours_mg.json; its hash goes into every results header.

For each bridge (practice and held-out), its single-token forms come from the engine, exactly as testbed's forms() gets
them. Its readout direction is the engine's: the unembedding row times the final RMS-norm gain, unit length. The anchor
is the normalised mean of its forms' directions; the 64 ordinary tokens (type 1, containing a letter or digit) with the
highest cosine to the anchor, other than the forms themselves, are stored in order. run_mg.py takes the first 16 that
survive its answer-exclusion rule. Same method as ../m1/neighbours_m1.py, computed in blocks of 8,192 tokens so that
the whole output matrix is never in memory (the 8B model's did not fit); on Qwen2.5-3B it reproduces M1's file. Usage: neighbours_mg.py ENGINE MODEL.gguf
"""
import importlib.machinery, importlib.util, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MT = os.path.join(HERE, '..', '..')
l = importlib.machinery.SourceFileLoader('tb', os.path.join(MT, 'testbed'))
tb = importlib.util.module_from_spec(importlib.util.spec_from_loader('tb', l))
l.exec_module(tb)
CANDIDATES = 64


def byte_decoder():
    """Inverse of GPT-2's bytes_to_unicode, which byte-level BPE vocabularies (Qwen2 included) use to spell tokens."""
    bs = list(range(ord('!'), ord('~') + 1)) + list(range(ord('¡'), ord('¬') + 1)) + list(range(ord('®'), ord('ÿ') + 1))
    cs, n = bs[:], 0
    for b in range(256):
        if b not in bs:
            bs.append(b); cs.append(256 + n); n += 1
    return {chr(c): b for b, c in zip(bs, cs)}


def main():
    exe, model = sys.argv[1:3]
    words = []
    for f in (os.path.join(MT, 'questions.json'), os.path.join(HERE, '..', 'm1', 'questions_m1.json')):
        words += [q['bridge'] for q in json.load(open(f)) if q['split'] in ('dev', 'heldout_m1')]
    words = sorted(set(words))
    e = tb.Engine(exe, model, 2)
    forms = dict(zip(words, e.forms(words)))
    e.p.kill()
    import gguf
    from gguf.quants import dequantize
    r = gguf.GGUFReader(model)
    ts = {t.name: t for t in r.tensors}
    out_t = ts.get('output.weight') or ts['token_embd.weight']
    gain = dequantize(ts['output_norm.weight'].data, ts['output_norm.weight'].tensor_type).astype(np.float32).reshape(-1)
    raw = out_t.data                                             # one row per token, still quantized

    def rows(a, b):                                              # unit readout directions of tokens a..b-1
        x = dequantize(raw[a:b], out_t.tensor_type).astype(np.float32, copy=False).reshape(b - a, -1) * gain[None, :]
        return x / (np.linalg.norm(x, axis=1, keepdims=True) + 1e-30)
    f = r.fields
    toks = [bytes(f['tokenizer.ggml.tokens'].parts[i]) for i in f['tokenizer.ggml.tokens'].data]
    has_types = 'tokenizer.ggml.token_type' in f            # optional in GGUF; without it every token counts as ordinary
    types = [int(f['tokenizer.ggml.token_type'].parts[i][0]) for i in f['tokenizer.ggml.token_type'].data] if has_types else [1] * len(toks)
    dec = byte_decoder()
    text = [bytes(dec.get(ch, 63) for ch in t.decode('utf-8', 'replace')).decode('utf-8', 'replace') for t in toks]
    ok = np.array([ty == 1 and any(ch.isalnum() for ch in tx) for ty, tx in zip(types, text)])
    V = raw.shape[0]
    live = [w for w in words if forms[w]]
    anchors = []
    for w in live:
        a = np.mean([rows(i, i + 1)[0] for i in forms[w]], axis=0)
        anchors.append(a / np.linalg.norm(a))
    A = np.stack(anchors)                                        # words x width
    best = [(np.empty(0, np.float32), np.empty(0, np.int64)) for _ in live]
    for a in range(0, V, 8192):                                  # in blocks, so the whole matrix is never in memory
        b = min(V, a + 8192)
        cos = rows(a, b) @ A.T                                   # block x words
        cos[~ok[a:b]] = -9
        for k, w in enumerate(live):
            c = cos[:, k].copy()
            fi = [i - a for i in forms[w] if a <= i < b]
            c[fi] = -9
            vals = np.concatenate([best[k][0], c]); idx = np.concatenate([best[k][1], np.arange(a, b)])
            keep = np.lexsort((idx, -vals))[:CANDIDATES]         # highest cosine first, ties to the lower token id
            best[k] = (vals[keep], idx[keep])
    res = {'model': os.path.basename(model), 'tensor': out_t.name, 'tensor_type': out_t.tensor_type.name, 'token_types_in_file': has_types,
           'candidates': CANDIDATES, 'words': {}}
    for w in words:
        if not forms[w]:
            res['words'][w] = {'forms': [], 'neighbours': []}
            continue
        k = live.index(w); ids = forms[w]
        res['words'][w] = {'forms': [int(i) for i in ids], 'form_text': [text[i] for i in ids],
                           'neighbours': [[int(i), text[i], round(float(v), 4)] for v, i in zip(*best[k])]}
        print(f"{w:12} {[text[i] for i in ids]}  ->  {[text[i] for i in best[k][1][:8]]}", flush=True)
    json.dump(res, open(os.path.join(HERE, 'neighbours_mg.json'), 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
