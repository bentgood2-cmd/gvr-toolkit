"""Candidate neighbourhoods for round M1, frozen before any measurement. Writes neighbours_m1.json.

For each bridge (practice and held-out), its single-token forms come from the engine, exactly as testbed's forms() gets
them. Its readout direction is the engine's: the unembedding row times the final RMS-norm gain, unit length. The anchor
is the normalised mean of its forms' directions; the 64 ordinary tokens (type 1, containing a letter or digit) with the
highest cosine to the anchor, other than the forms themselves, are stored in order. run_m1.py takes the first 16 that
survive its answer-exclusion rule. Usage: neighbours_m1.py ENGINE MODEL.gguf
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
    for f in (os.path.join(MT, 'questions.json'), os.path.join(HERE, 'questions_m1.json')):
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
    W = dequantize(out_t.data, out_t.tensor_type).astype(np.float32, copy=False)
    W *= dequantize(ts['output_norm.weight'].data, ts['output_norm.weight'].tensor_type).astype(np.float32)[None, :]
    W /= np.linalg.norm(W, axis=1, keepdims=True) + 1e-30
    f = r.fields
    toks = [bytes(f['tokenizer.ggml.tokens'].parts[i]) for i in f['tokenizer.ggml.tokens'].data]
    types = [int(f['tokenizer.ggml.token_type'].parts[i][0]) for i in f['tokenizer.ggml.token_type'].data]
    dec = byte_decoder()
    text = [bytes(dec.get(ch, 63) for ch in t.decode('utf-8', 'replace')).decode('utf-8', 'replace') for t in toks]
    ok = np.array([ty == 1 and any(ch.isalnum() for ch in tx) for ty, tx in zip(types, text)])
    res = {'model': os.path.basename(model), 'tensor': out_t.name, 'candidates': CANDIDATES, 'words': {}}
    for w in words:
        ids = forms[w]
        if not ids:
            res['words'][w] = {'forms': [], 'neighbours': []}
            continue
        a = W[ids].mean(0); a /= np.linalg.norm(a)
        cos = W @ a
        cos[~ok] = -9; cos[ids] = -9
        top = np.argsort(-cos)[:CANDIDATES]
        res['words'][w] = {'forms': [int(i) for i in ids], 'form_text': [text[i] for i in ids],
                           'neighbours': [[int(i), text[i], round(float(cos[i]), 4)] for i in top]}
        print(f"{w:12} {[text[i] for i in ids]}  ->  {[text[i] for i in top[:8]]}", flush=True)
    json.dump(res, open(os.path.join(HERE, 'neighbours_m1.json'), 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
