"""All GSM-Plus test items (qintongli/GSM-Plus; CC BY-SA 4.0) as a GSM8k-format DataFrame. Index = line number in the test file.
answer = the item's solution ('#### x'); critical-thinking items have no answer, so their answer is '#### nan': no model answer
equals NaN (audit.close is False for non-finite values), so every answer to an unanswerable item is scored wrong.
gsm8k_index = GSM8k test index of the seed question; type = perturbation type."""
import json, pandas as pd
SRC = '/home/claude/a20/data/test-00000-of-00001.jsonl'


def frame():
    rows = [json.loads(l) for l in open(SRC)]
    g = pd.read_parquet('/home/claude/codi_real/gsm8k_test.parquet')
    idx = {q.strip(): i for i, q in enumerate(g.question)}
    ans = [('We do not know.\n#### nan' if r['perturbation_type'] == 'critical thinking' else r['solution']) for r in rows]
    return pd.DataFrame(dict(question=[r['question'].strip() for r in rows], answer=ans, type=[r['perturbation_type'] for r in rows],
                             gsm8k_index=[idx.get(r['seed_question'].strip(), -1) for r in rows]))
