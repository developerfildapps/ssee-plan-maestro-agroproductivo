import sys, json, copy; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
f = sys.argv[1]; spec, pl0 = L.setup(f, {'p_canap': 7}); _, o0 = L.ev(pl0)
K = ('ext','e20','vancj','aporte','vaT','emp_com','cobT')
print('LOCS', [(l['id'], l.get('n', l.get('nombre', ''))[:20]) for l in C17.LOCS], pl0['com']['locales'], pl0['com'].get('srv_fijo'), flush=True)
print('base', {k: o0[k] for k in K}, flush=True)
loc = pl0['com']['locales']; yj = loc.get('JIP'); yp = loc.get('PAJ')
var = [('camion_JIP', dict(camiones=[yj])), ('camion_JIP+2', dict(camiones=[yj + 2])), ('camion_JIP+5', dict(camiones=[yj + 5]))]
if yp is not None: var += [('camion_PAJ', dict(camiones=[yp])), ('dos_camiones', dict(camiones=[yj, yp])), ('sin_PAJ', dict(locales={k: v for k, v in loc.items() if k != 'PAJ'}))]
for nl in [l['id'] for l in C17.LOCS if l['a']['LOC'] > 0 and l['id'] not in loc]:
    for yy in ((yp or yj) + 2, (yp or yj) + 5):
        var.append(('local_%s_%d' % (nl, 2027 + yy), dict(locales=dict(loc, **{nl: yy}))))
for nom, ch in var:
    pl = copy.deepcopy(pl0); pl['com'].update(ch)
    try: _, o = L.ev(pl); print(nom, {k: o[k] for k in K}, o['fallas'][:2], flush=True)
    except Exception as ex: print(nom, 'ERR', str(ex)[:100], flush=True)
