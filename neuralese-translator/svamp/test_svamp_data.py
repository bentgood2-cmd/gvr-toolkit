import sys; sys.path.insert(0, '/home/claude/codi_real'); sys.path.insert(0, '/home/claude/svamp_round')
import audit as A, svamp_data as SD
df = SD.frame(); assert len(df) == 1000
bad = 0
for i in range(len(df)):
    st = A.parse_program(df.answer[i])
    if not (st and A.program_ok(st, A.gold_of(df, i))): bad += 1
print('programs ok', 1000 - bad, '/ 1000'); assert bad <= 10
print(df.question[0]); print(df.answer[0])
assert SD.steps_of('( ( 8.0 - 5.0 ) * 4.0 )') == ['<<8-5=3>>', '<<3*4=12>>']
print('ALL PASS')
