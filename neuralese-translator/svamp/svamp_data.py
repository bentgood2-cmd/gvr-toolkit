"""SVAMP as a GSM8k-format DataFrame for the frozen audit code: question = Body + ' ' + Question; answer = the reference
Equation written as post-order steps '<<a op b=v>>' plus '#### Answer'. Index 0-699 = train.json, 700-999 = test.json."""
import ast, json, pandas as pd

HERE = '/home/claude/svamp_round'
OPS = {ast.Add: '+', ast.Sub: '-', ast.Mult: '*', ast.Div: '/'}


def fmt(x):
    return f'{x:g}' if abs(x - round(x)) > 1e-9 else str(int(round(x)))


def steps_of(eq):
    out = []
    def walk(n):
        if isinstance(n, ast.Constant): return float(n.value)
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            a, b = walk(n.left), walk(n.right); o = OPS[type(n.op)]
            v = a + b if o == '+' else a - b if o == '-' else a * b if o == '*' else a / b
            out.append(f'<<{fmt(a)}{o}{fmt(b)}={fmt(v)}>>'); return v
        raise ValueError(eq)
    walk(ast.parse(eq, mode='eval').body)
    return out


def frame():
    recs = json.load(open(f'{HERE}/svamp_train.json')) + json.load(open(f'{HERE}/svamp_test.json'))
    q, a, ids = [], [], []
    for r in recs:
        body = r['Body'].strip(); body = body if body.endswith('.') else body + '.'
        q.append(body + ' ' + r['Question'].strip())
        a.append(' '.join(steps_of(r['Equation'])) + '\n#### ' + fmt(float(r['Answer']))); ids.append(r['ID'])
    return pd.DataFrame(dict(question=q, answer=a, svamp_id=ids))
