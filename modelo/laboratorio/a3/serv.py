import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
import v8, v11
spec, pl, r = cargar('/home/claude/lab/cand/C7r.json'); preparar(spec)
P11 = v11.P11
print('P11', {k: P11[k] for k in P11 if any(s in k for s in ('bal', 'lechon', 'alim', 'molino', 'sala', 'pollito'))})
print('P_SOYA', v8.P_SOYA, 'P_NUC', v8.P_NUC, 'p_maiz_c', G['p_maiz_c'], 'p_maiz_v', G['p_maiz_v'])
for a in ('POC', 'POB', 'CEC', 'CEK', 'CEB', 'GAP', 'GAC', 'GAB', 'MZP', 'VAS', 'VAKr', 'QUE', 'CHP'):
    if a in A: print(a, 'UB', UB.get(a), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in A[a].items() if k in ('n', 'u', 'cost', 'inv', 'jor', 'maiz', 'out', 'land', 'agua', 'ramp', 'vida', 'mes')})
print('G0', {a: S.G0.get(a) for a in ('POC','CEC','CEK','VAS','VAKr','QUE','CHP','GUB','TIL','MZP')})
print('MINS', {a: S.MINS.get(a) for a in ('POC','CEC','CEK','QUE','CHP','TIL','POB')})
print('jornal', G['jornal'], 'tasa', G.get('tasa'), 'imprev', G.get('imprev'))
