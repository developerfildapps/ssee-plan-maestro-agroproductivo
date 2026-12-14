# Sensibilidad biológica de la guadúa sobre un plan fijo. Uso: guad.py plan.json 'json_escenario' [salida.jsonl]
# escenario: ramp (curva por edad, edad 0 = año de plantación), fy (factor de rendimiento), cap (ha acumuladas máximas por año, lista desde 2027; None = sin tope),
#            p_canap, st (estrés del motor), tag
import sys, json, copy, os; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src = os.path.abspath(sys.argv[1]); E = json.loads(sys.argv[2]); out = sys.argv[3] if len(sys.argv) > 3 else '/home/claude/lab/a6/guad.jsonl'
spec, pl, r = cargar(src); spec = dict(spec)
if E.get('p_canap') is not None: spec['p_canap'] = E['p_canap']
spec.update(E.get('spec', {})); preparar(spec, E.get('st'))
if E.get('cal_real'): G['cal_real'] = True
GU = [a for a in ('GUB', 'GUR', 'GUL', 'GUF') if a in A]
if E.get('ramp'):
    for a in GU: A[a]['ramp'] = list(E['ramp'])
if E.get('fy'):
    for a in GU: A[a]['out']['cana'] = A[a]['out']['cana'] * E['fy']
pl = copy.deepcopy(pl); nd = len(pl['b']['GUR']); gua = [a for a in ('GUB', 'GUR', 'GUL') if a in pl['b']]
cam = []
if E.get('nobuyer'):   # sin comprador de caña: sólo la ribera para la obra propia, sin plantas ni planta de preservado
    for a in ('GUL', 'GUB', 'GUF', 'PRE'):
        if a in pl['b']: pl['b'][a] = [0.0] * len(pl['b'][a])
    pl['fix']['PRES'] = None
if E.get('sin_planta'):   # plantaciones hechas y sin comprador: no se construye la planta ni se vende caña
    if 'PRE' in pl['b']: pl['b']['PRE'] = [0.0] * len(pl['b']['PRE'])
    pl['fix']['PRES'] = None
if E.get('orden'): G['orden_y'] = list(E['orden'])
if E.get('agua_f'):    # oferta de pozos, reservorios y albarrada menor en año seco
    G['f_seco_pozo'] *= E['agua_f']; G['f_seco_pozo2'] *= E['agua_f']; G['f_seco_alb'] *= E['agua_f']
if E.get('fy') and 'PRE' in pl['b']:   # la planta se dimensiona a la caña que el rendimiento permite
    import math
    ps = S.PASO6.get('PRE', 1e-3) or 1e-3
    acu = np.cumsum(pl['b']['PRE']); acf = [math.floor(c * E['fy'] / ps + 1e-9) * ps for c in acu]   # iteración 25: se ajusta la capacidad acumulada, no cada ampliación
    pl['b']['PRE'] = [acf[0]] + [acf[i] - acf[i - 1] for i in range(1, len(acf))]
if E.get('cap'):
    cap = list(E['cap']) + [None] * nd
    for y in range(nd - 1):
        if cap[y] is None: continue
        tot = sum(sum(pl['b'][a][:y + 1]) for a in gua)
        if tot > cap[y] + 1e-6:
            ex = tot - cap[y]
            for a in gua[::-1]:
                q = min(ex, pl['b'][a][y])
                if q > 0: pl['b'][a][y] -= q; pl['b'][a][y + 1] += q; ex -= q
                if ex <= 1e-9: break
            cam.append('prop_%d' % (2027 + y))
import regla
_rp = regla.repara_propagacion
if E.get('cap'): regla.repara_propagacion = lambda p: []      # la regla del escenario reemplaza a la del modelo
h = repara_completo(pl, max_it=int(E.get('it', 12))); m, d = medir_lab(pl); bio19.ND = nd
if E.get('margen_agua'):   # margen hídrico exigido en el mes seco del año seco
    h += repara_agua_seca(pl, np.array(d['R']['agua_dem'][:25]) * E['margen_agua']); m, d = medir_lab(pl)
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
if E.get('res'):
    sys.path.insert(0, '/home/claude/lab/a6'); import pol
    m['ext'] = pol.iny_res(pl, d, E['res'], S, G, caja_mensual)
R = d['R']
o = dict(plan=src.split('/')[-1], tag=E.get('tag'), p=spec.get('p_canap'), ext=round(m['ext']), e20=round(m['e20']), e25=round(m.get('e25', 0)), vancj=round(m['van_cj']), aporte=round(m['aporte']),
         cob=round(m['cob'], 4), sost=m['sost60'], cana=[round(x) for x in R['cana_cosecha'][:14]], fallas=fa, rep=(cam + h)[:8])
print(json.dumps(o)); open(out, 'a').write(json.dumps(o) + '\n')
if os.environ.get('GUARDA'):
    json.dump(dict(spec=spec, plan=pl), open(os.environ['GUARDA'], 'w'))
