"""GSM-Plus 'distraction insertion' items (qintongli/GSM-Plus, test split; CC BY-SA 4.0) as a GSM8k-format DataFrame for the frozen
audit code: question = the perturbed question, answer = its solution (GSM8k <<a op b=v>> steps, '#### answer'). Index = position among
the 1,319 distraction-insertion items in file order; gsm8k_index = the GSM8k test index of its seed question."""
import json, pandas as pd

HERE = '/home/claude/a20'


def frame():
    rows = [json.loads(l) for l in open(f'{HERE}/data/test-00000-of-00001.jsonl')]
    d = [r for r in rows if r['perturbation_type'] == 'distraction insertion']
    g = pd.read_parquet('/home/claude/codi_real/gsm8k_test.parquet')
    idx = {q.strip(): i for i, q in enumerate(g.question)}
    return pd.DataFrame(dict(question=[r['question'].strip() for r in d], answer=[r['solution'] for r in d],
                             gsm8k_index=[idx.get(r['seed_question'].strip(), -1) for r in d]))
