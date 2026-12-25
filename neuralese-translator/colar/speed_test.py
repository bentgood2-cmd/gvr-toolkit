import sys, time, torch
sys.path.insert(0, '/home/claude/colar'); import colar_runner as CR, audit as A
torch.set_num_threads(2); df, _ = A.load_data()
for speed, dt in ((2, torch.bfloat16), (5, torch.float32)):
    R = CR.ColarRunner(speed=speed, dtype=dt); c = 0; n = 0; t0 = time.time()
    for i in range(6):
        R.n_lat = None; pkv, h0 = R.prefix(df.question[i]); y, f, _ = R.tail(pkv, h0); c += A.close(y, A.gold_of(df, i)); n += len(f)
    print(speed, dt, 'acc', c, '/6', 'mean n', n / 6, 'sec/problem', round((time.time() - t0) / 6, 2), flush=True)
    del R
