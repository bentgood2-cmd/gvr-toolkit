"""Ground-truth distractor numbers for GSM-Plus distraction insertion: numeric occurrences of the perturbed question whose value does
not occur among the seed question's numbers (scoring only; reads the dataset's seed question)."""
import json, sys
sys.path.insert(0, '/home/claude/codi_real')
import audit as A, audit9 as G

HERE = '/home/claude/a20'
_rows = [json.loads(l) for l in open(f'{HERE}/data/test-00000-of-00001.jsonl')]
_SEED = [r['seed_question'] for r in _rows if r['perturbation_type'] == 'distraction insertion']


def inserted_values(i, q):
    seed = [v for _, v in G.qnumbers(_SEED[i])]
    return [v for _, v in G.qnumbers(q) if not any(A.close(v, s) for s in seed)]
