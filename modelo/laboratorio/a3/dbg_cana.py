import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
exec(open('/home/claude/lab/a3/guadua2.py').read().split('out = {}')[0].replace('def evaluar(pl):', 'def evaluar_old(pl):'))
prep(7, 9000); pl = plan('R', 9000); m, d = medir_lab(pl); R = d['R']
print('PRE b', [round(x,2) for x in pl['b']['PRE']]); print('GUR', [round(x,2) for x in pl['b']['GUR']]); print('GUL', [round(x,2) for x in pl['b']['GUL']])
for k in ('cana_cosecha', 'cana_obra', 'cana_comprada'): print(k, [round(float(x)) for x in R[k][:16]])
print('bal', [round(float(x)) for x in d['prod']['cana'][:16]]); print('canap', [round(float(x)) for x in d['prod']['canap'][:16]] if 'canap' in d['prod'] else None)
