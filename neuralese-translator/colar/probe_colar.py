"""Development: accuracy, thought counts, time and lens readability of CoLaR on GSM8k dev problems (first N of 0-299)."""
import sys, time, json, torch
sys.path.insert(0, '/home/claude/colar'); import colar_runner as CR, audit as A
torch.set_num_threads(2)
N, speed = int(sys.argv[1]), int(sys.argv[2])
df, _ = A.load_data(); R = CR.ColarRunner(speed=speed); out = []
for i in range(N):
    t0 = time.time(); R.n_lat = None
    pkv, h0 = R.prefix(df.question[i]); y, feds, lin = R.tail(pkv, h0)
    steps = A.parse_program(df.answer[i]); inter = [s[-1] for s in steps] if steps else []
    lat_read = [R.lens_num(v) for v in feds]; hid = None
    o = dict(i=i, correct=A.close(y, A.gold_of(df, i)), answer=y, n=len(feds), sec=round(time.time() - t0, 1), lens_latent=lat_read,
             top_latent=[R.lens_top(v, 1)[0] for v in feds[:8]], ref=inter)
    out.append(o); print(json.dumps(o), flush=True)
print('acc', sum(o['correct'] for o in out), '/', N, 'mean n', sum(o['n'] for o in out) / N, 'mean s', sum(o['sec'] for o in out) / N)
