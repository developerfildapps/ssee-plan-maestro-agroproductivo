# Calendario por bloque y caja por año. Uso: etapas.py plan 'E'
import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
f = sys.argv[1]; e = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
spec, pl = L.setup(f, dict(e, p_canap=7)); p, o, d, T, inj = L.ev(pl, full=True); R = d['R']; b = p['b']
GR = dict(queseria=('QUE',), lecheria=('VAS','VAK','VASr','VAKr','VAB'), tilapia=('TIL',), gua_ribera=('GUR',), gua_bajo=('GUB',), gua_ladera=('GUL',), planta=('PRE',),
          pollos=('POC','POB'), cerdos=('CEC','CEK'), chacinados=('CHP','CHL','CHC','CHA'), mani=('MNI','MAN'), cafe=('CAF',), cacao=('CAC',), frutales=('FRU',), platano=('PLA',),
          huerta=('HUE',), miel=('MIE',), maiz=('MZP','MZB','MZL'), arroz=('ARR',), legumbres=('LEG',), gallinas_casa=('GAP',))
cal = {}
for g, acts in GR.items():
    v = [sum(b[a][y] for a in acts if a in b) for y in range(len(b['GUR']))]
    yrs = [(2027 + y, round(x, 2)) for y, x in enumerate(v) if x > 1e-9]
    if yrs: cal[g] = yrs[:5]
obras = {k: 2027 + v for k, v in p['fix'].items() if v is not None}; agua = {k: 2027 + v for k, v in p['wat'].items() if v is not None}
print('CAL', json.dumps(cal)); print('OBRAS', json.dumps(obras)); print('AGUA', json.dumps(agua), 'LOCALES', {k: 2027 + v for k, v in p['com']['locales'].items()})
un = np.array(caja_mensual(p, meses=300)['unidad']); ese = np.array([(R['costos'][y] + R['mo_contratada'][y] + R['estructura'][y] + R['coord'][y] + R['com_personal'][y]) / 12.0 for y in range(25)])
acu = 0.0
for y in range(10):
    acu += inj[y]
    print(2027 + y, 'inv', round(float(R['inversion'][y] + R['com_inv'][y])), 'aporte_ext', round(float(inj[y])), 'acum', round(acu), 'caja_unidad', round(float(R['caja_unidad'][y])), 'reserva', round(float(ese[y])), 'transf', round(float(T[y])))
