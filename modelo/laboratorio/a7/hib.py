# Construye el híbrido C25 + (cerdos, tilapia, guadúa de C27) y lo guarda como semilla.
import sys, json; sys.path.insert(0,'/home/claude/lab/a7')
sys.argv = ['x', '/home/claude/lab/archivo/C_C25.json', '/home/claude/lab/a6/C27.json', '/dev/null']
src = open('/home/claude/lab/a7/shapley.py').read().split('V = {}')[0]; exec(src)
p = hibrido(('cerdos', 'tilapia', 'guadua')); _, o = L.ev(p)
spec, _ = L.setup('/home/claude/lab/archivo/C_C25.json', {'p_canap': 7})
L.guarda('/home/claude/lab/a7/out/C28h.json', spec, p, o); print(json.dumps(o))
print({a: [round(x, 2) for x in p['b'][a][:12]] for a in ('CEC','CEK','CHP','POC','QUE','TIL','VAS','VAK','VASr','VAKr','GUR','GUB','GUL','PRE')})
print(p['fix'], p['wat'], p['com']['locales'])
