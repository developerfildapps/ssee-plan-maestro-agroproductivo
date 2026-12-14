# -*- coding: utf-8 -*-
"""Bloque comercial de la plataforma (corrección estructural del 11/12/2026).
Lee las exportaciones de las tres implementaciones, las corridas de estrategias y sensibilidad, y los datos previos al cambio.
Versión 30 (14/12/2026): lee las tres propuestas definitivas desde /home/claude/v30b con el escenario del laboratorio (estado30). Versión 19: lee las tres propuestas desde la base vigente (SSEE_BASE, /home/claude/v19b). Versión 18: las leía de /home/claude/v18b
y compara cada una con la implementación recomendada de la versión comercial del 11/12/2026.
Escribe <base>/web/comercial_datos.json."""
import sys, os, json, glob, copy
import numpy as np
sys.path.insert(0, '/home/claude/v6'); sys.argv = ['x']
import v13
from v13 import *
import comercial17 as C

V132 = '/home/claude/v132/'; V18B = os.environ.get('SSEE_BASE', '/home/claude/v30b/')
CFG = json.load(open(V18B + 'config.json')); REC = CFG['rec']
IMPL = CFG['impl']; AVIK = CFG['avi']
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5), guad_eq30=dict(J, equipo_m2=30.0, canas_lote=KC))
sys.path.insert(0, '/home/claude/v30'); import estado30; estado30.prepara(V18B + 'r/%s.json' % IMPL['A'])   # versión 30: escenario del laboratorio
M = S6.COM17['M']; PC = S6.COM17['pc']; P = C.P
W = {i: json.load(open(V18B + 'web/%s.json' % r)) for i, r in IMPL.items()}
RUNS = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(V18B + 'r/*.json')}
OLD = json.load(open('/home/claude/dest/bak/proyecto_antes_reopt.json'))      # plataforma publicada antes de la reoptimización (versión comercial)
OLDC = {f['n']: f['despues'] for f in OLD['comercial']['impl']['C']['antes']}   # indicadores de la implementación recomendada de la versión comercial
REG = list(range(15, 25))                                   # régimen 2042-2051 (horizonte de 25 años)
NOMP = {p: PROD[p].get('n', p) for p in PROD}
UNI = dict(kg='kg', cubeta='cubeta de 30', lb='libra', qq='quintal', caña='caña', cabeza='cabeza', USD='USD de animal en pie', L='litro')
r2 = lambda x: round(float(x), 2)
r0 = lambda x: round(float(x))
mer = lambda p, c: P['merma'][c] * (1.0 if p in C.PERECIBLE else 0.25)
kgu = lambda p: C.KG.get(p, 1.0)
punto_ppg = next(f for f in json.load(open('/home/claude/web/ssee/public/data/geo/puntos.geojson'))['features'] if f['properties'].get('nombre', '').startswith('Casa parroquial'))
FINCA = [-1.6551, -80.5476]                                 # centro del predio en la capa pública de uso del suelo

def prom(lst): return float(np.mean(lst)) if len(lst) else 0.0

# ------------------------------------------------------------------ costos comerciales por canal (régimen)
def asignacion(i):
    """Asigna los costos comerciales del régimen a canales y localidades. Devuelve tasas por canal y costo logístico por kg por localidad."""
    A_ = W[i]['comercial']['anios']; out = dict(canal={c: dict(ing=0.0, costo=0.0, kg=0.0) for c in C.CANALES}, loc={}, total=dict(ing=0.0, costo=0.0))
    tripul = C.costo_anual(P['sal']['chofer']) + C.costo_anual(P['sal']['ayudante'])
    for y in REG:
        a = A_[y]; xs = a['x']
        kg_loc = {}; ing_c = {c: 0.0 for c in C.CANALES}; ing_cl = {}
        for k, (q, v, prc) in xs.items():
            p, c, l = k.split('|')
            ing_c[c] += v; ing_cl[(c, l)] = ing_cl.get((c, l), 0.0) + v
            if c != 'ORI':
                kg_loc[l] = kg_loc.get(l, 0.0) + q * kgu(p) / (1 - mer(p, c))
                out['canal'][c]['kg'] += q * kgu(p) / len(REG)
            out['canal'][c]['ing'] += v / len(REG)
        kgt = sum(kg_loc.values()) or 1.0
        # logística: variable por localidad (km de sus viajes) y fija de la flota repartida por kg
        fija = a['costos']['seguro_camion'] + a['camiones'] * (tripul + P['camion'] / P['camion_vida'])
        for l, (tr, ft) in a['viajes'].items():
            var = tr * 52 * 2 * C.LX[l]['km'] * P['usd_km'] + ft * 52 * 2 * C.LX[l]['km'] * P['flete_km']
            e = out['loc'].setdefault(l, dict(kg=0.0, log=0.0, viajes_propios=0.0, viajes_flete=0.0, km=0.0))
            e['kg'] += kg_loc.get(l, 0.0) / len(REG); e['log'] += (var + fija * kg_loc.get(l, 0.0) / kgt) / len(REG)
            e['viajes_propios'] += tr / len(REG); e['viajes_flete'] += ft / len(REG); e['km'] += (tr + ft) * 52 * 2 * C.LX[l]['km'] / len(REG)
        # ventas: responsable, administrativos y teléfono sobre todo lo que no es retiro en finca; vendedores sobre comercios e instituciones
        cp = a['costo_personal']
        b2b = ing_c['MIN'] + ing_c['INS']; noori = sum(v for c, v in ing_c.items() if c != 'ORI') or 1.0
        for c in C.CANALES:
            if c == 'ORI': continue
            co = (cp.get('responsable', 0) + cp.get('administrativos', 0) + a['costos']['telefono_oficina']) * ing_c[c] / noori
            if c in ('MIN', 'INS') and b2b > 0: co += cp.get('vendedores', 0) * ing_c[c] / b2b
            if c == 'LOC': co += a['costos']['locales'] + cp.get('encargados', 0) + cp.get('vendedores_local', 0) + len(a['locales']) * P['local_inv'] / P['local_vida'] + a['costos']['tarjeta']
            if c in ('MIN', 'INS', 'MAY'): co += ing_c[c] * P['incobrable'][c]
            out['canal'][c]['costo'] += co / len(REG)
    for c, e in out['canal'].items(): e['tasa'] = e['costo'] / e['ing'] if e['ing'] > 0 else None
    for l, e in out['loc'].items(): e['por_kg'] = e['log'] / e['kg'] if e['kg'] > 0 else None
    kg_all = sum(e['kg'] for e in out['loc'].values()); out['log_kg'] = sum(e['log'] for e in out['loc'].values()) / kg_all if kg_all else 0.0
    return out

ASG = {i: asignacion(i) for i in IMPL}

# ------------------------------------------------------------------ matriz de precios
ORDEN = ['pollo', 'cerdo', 'huevo', 'queso', 'tilapia', 'chp', 'chl', 'chc', 'miel', 'cafe', 'mani', 'legum', 'plat', 'tomate', 'pimiento', 'cebolla', 'pepino', 'zapallo', 'camote',
         'berenjena', 'acelga', 'lechuga', 'cilantro', 'aromaticas', 'naranja', 'mandarina', 'limon', 'aguacate', 'guanabana', 'papaya', 'maracuya', 'canap', 'cana', 'cacao', 'ganado', 'lechon', 'manic']
def costo_unit(i, p, c, prc):
    """Costo comercial por unidad vendida en el canal: personal, local, incobrables, merma valorizada, crédito y logística."""
    if c == 'ORI': return 0.0
    t = ASG[i]['canal'][c]['tasa'] or 0.0
    m = mer(p, c)
    return prc * (t + m / (1 - m) + P['dias'][c] / 365.0 * C.TASA) + ASG[i]['log_kg'] * kgu(p) / (1 - m)

matriz = []
for p in ORDEN:
    if p not in M: continue
    pz = M[p]['precios']; fila = dict(p=p, n=NOMP.get(p, p), u=UNI.get(PROD[p].get('u'), PROD[p].get('u')), fuente=M[p]['fuente'], cert=M[p]['cert'], precios={}, costo={}, margen={})
    for c in C.CANALES:
        if c not in pz: continue
        fila['precios'][c] = dict(pueblo=r2(pz[c]['pueblo']), ciudad=r2(pz[c]['ciudad']))
        cu = costo_unit(REC, p, c, pz[c]['pueblo']); fila['costo'][c] = r2(cu); fila['margen'][c] = r2(pz[c]['pueblo'] - cu)
    matriz.append(fila)

# ------------------------------------------------------------------ localidades
def estab_tiendas(l): return round(C.LX[l]['area'] / 113.0)
PRINC = ['pollo', 'cerdo', 'huevo', 'queso']
locs = []
for L in C.LOCS:
    l = L['id']; mk = {}
    for p in PRINC:
        T = L['area'] * PC.get(p, 0.0); prc = M[p]['precios']['LOC'][L['clase']]
        mk[p] = dict(u=r0(T), usd=r0(T * prc), cap={c: r0(C.capacidad(p, c, l, PC, 99)) for c in ('MIN', 'INS', 'LOC', 'MAY') if c in M[p]['precios']})
    lat, lon = (L['lat'], L['lon']) if L['lat'] is not None else (punto_ppg['geometry']['coordinates'][1], punto_ppg['geometry']['coordinates'][0])
    e = dict(id=l, n=L['n'], pob=L['pob'], area=L['area'], km=L['km'], clase=L['clase'], lat=lat, lon=lon, s_out=L['s_out'], a=L['a'], renta_m2=L['renta_m2'], nota=L['nota'],
             tiendas_est=estab_tiendas(l), mercado=mk, impl={})
    for i in IMPL:
        A_ = W[i]['comercial']['anios']; ap = W[i]['comercial']['apertura']
        can = {c: prom([sum(v for k, (q, v, pr) in A_[y]['x'].items() if k.split('|')[1] == c and k.split('|')[2] == l) for y in REG]) for c in C.CANALES}
        cli = {c: prom([A_[y]['clientes'].get(f'{c}|{l}', 0.0) for y in REG]) for c in ('MIN', 'INS', 'MAY')}
        pri = {}
        for y in range(25):
            for k in A_[y]['x']:
                p_, c_, l_ = k.split('|')
                if l_ == l and c_ not in pri: pri[c_] = 2027 + y
        tot = sum(can.values())
        if l in ap: razon = f"Local propio desde {ap[l]}: el margen del local sobre el precio al comercio paga su alquiler, su personal y su equipamiento"
        elif tot > 1 and can['MAY'] >= 0.8 * tot: razon = 'Solo mayoristas: la distancia y el precio no justifican visitar comercios ni abrir un local'
        elif tot > 1: razon = 'Comercios e instituciones sin local propio: el volumen de la localidad no cubre el costo fijo de un local'
        else: razon = 'No se atiende: la producción se coloca antes en localidades más cercanas o con mejor precio neto'
        e['impl'][i] = dict(canales={c: r0(v) for c, v in can.items() if v > 1}, clientes={c: round(v, 1) for c, v in cli.items() if v > 0.05}, total=r0(tot),
                            local=ap.get(l), primer=pri, razon=razon)
    locs.append(e)

# ------------------------------------------------------------------ por implementación: serie anual, red, logística, personal, capital de trabajo
def serie(i):
    A_ = W[i]['comercial']['anios']; out = []
    for y, a in enumerate(A_):
        kg = sum(q * kgu(k.split('|')[0]) for k, (q, v, pr) in a['x'].items() if k.split('|')[1] != 'ORI')
        ing = sum(a['canal'].values())
        cobrado = ing - (a['cxc'] - (A_[y-1]['cxc'] if y > 0 else 0.0))
        out.append(dict(anio=2027+y, canal={c: r0(v) for c, v in a['canal'].items()}, loc={k: r0(v) for k, v in a['loc'].items()}, ventas=r0(ing), cobrado=r0(cobrado),
                        cxc=r0(a['cxc']), stock=r0(a['stock']), ctc=r0(a['ctc']), locales=a['locales'], camiones=a['camiones'], personal=a['personal'], fte=a['fte'],
                        costo_personal=r0(sum(a['costo_personal'].values())), costos={k: r0(v) for k, v in a['costos'].items()}, costo_total=r0(a['costo_total']),
                        inversion=r0(sum(a['inversion'].values())), reposicion=r0(sum(a['reposicion'].values())), km=r0(a['km_propio'] + a['km_flete']), kg=r0(kg),
                        clientes=r0(sum(a['clientes'].values())), sin_vender={p: r0(v) for p, v in a['sin_vender'].items()}))
    return out

def red(i):
    A_ = W[i]['comercial']['anios']; filas = {}
    for y in REG:
        a = A_[y]
        for k, (q, v, pr) in a['x'].items():
            p, c, l = k.split('|')
            if c == 'ORI': continue
            e = filas.setdefault((c, l), dict(ing=0.0, kg=0.0, prod={}))
            e['ing'] += v / len(REG); e['kg'] += q * kgu(p) / len(REG); e['prod'][p] = e['prod'].get(p, 0.0) + v / len(REG)
        for kk, n in a['clientes'].items():
            c, l = kk.split('|'); filas.setdefault((c, l), dict(ing=0.0, kg=0.0, prod={}))['cli'] = filas[(c, l)].get('cli', 0.0) + n / len(REG)
    tot = sum(e['ing'] for e in filas.values()) or 1.0
    out = []
    for (c, l), e in sorted(filas.items(), key=lambda kv: -kv[1]['ing']):
        cli = e.get('cli', 1.0 if c == 'LOC' else 0.0)
        t = ASG[i]['canal'][c]['tasa'] or 0.0; logk = ASG[i]['loc'].get(l, {}).get('por_kg') or 0.0
        costo = e['ing'] * t + e['kg'] * logk
        top = sorted(e['prod'].items(), key=lambda kv: -kv[1])[:3]
        out.append(dict(canal=c, loc=l, ing=r0(e['ing']), kg=r0(e['kg']), clientes=round(cli, 1), por_cliente_sem=r0(e['ing'] / 52 / cli) if cli > 0 else None,
                        kg_cliente_sem=r0(e['kg'] / 52 / cli) if cli > 0 else None, frecuencia=(P['frec'] if c in ('MIN', 'INS', 'LOC') else 1.0), plazo=P['dias'][c],
                        incobrable=P['incobrable'][c], costo=r0(costo), margen=r0(e['ing'] - costo), log_kg=r2(logk), part=round(e['ing'] / tot, 4),
                        horas_sem=round((P['frec'] * P['stop_h'] * cli) if c in ('MIN', 'INS') else (P['stop_h'] * cli if c == 'MAY' else P['frec'] * P['stop_h']), 1),
                        productos=[[NOMP.get(p, p), r0(v)] for p, v in top]))
    return out

def logistica(i):
    a = ASG[i]; A_ = W[i]['comercial']['anios']
    cam = prom([A_[y]['camiones'] for y in REG]); km = prom([A_[y]['km_propio'] for y in REG]); kmf = prom([A_[y]['km_flete'] for y in REG])
    tripul = C.costo_anual(P['sal']['chofer']) + C.costo_anual(P['sal']['ayudante'])
    fijo = cam * (tripul + P['seguro'] * P['camion'] + P['camion'] / P['camion_vida'])
    var = km * P['usd_km'] + kmf * P['flete_km']
    viajes = sum(e['viajes_propios'] + e['viajes_flete'] for e in a['loc'].values()) * 52
    kg = sum(e['kg'] for e in a['loc'].values())
    cli = prom([sum(v for kk, v in A_[y]['clientes'].items()) for y in REG]) + prom([len(A_[y]['locales']) for y in REG])
    # alternativa: todo con flete contratado (sin camión ni tripulación propios) y equilibrio del camión propio
    flete_todo = (km + kmf) * P['flete_km']
    km_eq = (tripul + P['seguro'] * P['camion'] + P['camion'] / P['camion_vida']) / (P['flete_km'] - P['usd_km'])
    por_loc = [dict(loc=l, n=C.LX[l]['n'], km_camino=C.LX[l]['km'], viajes_sem=round(e['viajes_propios'] + e['viajes_flete'], 2), viajes_flete_sem=round(e['viajes_flete'], 2),
                    kg=r0(e['kg']), costo=r0(e['log']), por_kg=r2(e['por_kg']) if e['por_kg'] else None) for l, e in sorted(a['loc'].items(), key=lambda kv: C.LX[kv[0]]['km'])]
    por_canal = {c: dict(kg=r0(e['kg']), costo_log=r0(e['kg'] * a['log_kg'])) for c, e in a['canal'].items() if c != 'ORI' and e['kg'] > 0}
    return dict(camiones=round(cam, 2), km=r0(km), km_flete=r0(kmf), fijo=r0(fijo), variable=r0(var), total=r0(fijo + var), viajes=r0(viajes), kg=r0(kg),
                por_km=r2((fijo + var) / (km + kmf)) if km + kmf else None, por_viaje=r2((fijo + var) / viajes) if viajes else None, por_kg=r2((fijo + var) / kg) if kg else None,
                por_cliente=r0((fijo + var) / cli) if cli else None, flete_todo=r0(flete_todo), km_equilibrio=r0(km_eq), por_loc=por_loc, por_canal=por_canal,
                cap_kg=P['cap_kg'], usd_km=P['usd_km'], flete_km=P['flete_km'], camion=P['camion'], vida=P['camion_vida'], tripulacion=r0(tripul))

def personal(i):
    A_ = W[i]['comercial']['anios']; S = P['sal']
    roles = [('responsable', 'Responsable comercial', S['responsable']), ('vendedores', 'Vendedores a comercios e instituciones', S['vendedor']), ('administrativos', 'Facturación y cobranza', S['administrativo']),
             ('choferes', 'Choferes', S['chofer']), ('ayudantes', 'Ayudantes de carga y descarga', S['ayudante']), ('encargados', 'Encargados de local', S['encargado']), ('vendedores_local', 'Vendedores de local', S['vend_local'])]
    return dict(roles=[dict(k=k, n=n, sueldo=s, costo_anual=r0(C.costo_anual(s)), serie=[A_[y]['personal'].get(k, 0) for y in range(25)]) for k, n, s in roles],
                fte=[A_[y]['fte'] for y in range(25)])

# ------------------------------------------------------------------ evaluación de locales por localidad (implementación C)
def eval_locales(i='C'):
    A_ = W[i]['comercial']['anios']; ap = W[i]['comercial']['apertura']; out = []
    # margen adicional del local frente a vender lo mismo a comercios, con la mezcla de régimen
    mix = {}
    for y in REG:
        for k, (q, v, pr) in A_[y]['x'].items():
            p, c, l = k.split('|')
            if c == 'LOC': mix[p] = mix.get(p, 0.0) + q / len(REG)
    if not mix: mix = dict(pollo=1.0)
    for L in C.LOCS:
        l = L['id']
        if L['a'].get('LOC', 0) <= 0: continue
        clase = L['clase']; v_loc = 0.0; v_min = 0.0
        for p, q in mix.items():
            pz = M[p]['precios']; pl_ = pz['LOC'][clase]; pm_ = pz.get('MIN', pz.get('MAY', pz['LOC']))[clase]
            v_loc += q * pl_ * (1 - mer(p, 'LOC') - P['tarjeta']['LOC']); v_min += q * pm_ * (1 - mer(p, 'MIN') - P['incobrable']['MIN'] - P['dias']['MIN'] / 365 * C.TASA)
        tasa_inc = (v_loc - v_min) / v_loc if v_loc else 0.0
        renta = L['renta_m2'] * P['local_m2'] * 12
        personal_min = C.costo_anual(P['sal']['encargado']) + C.costo_anual(P['sal']['vend_local'])
        fijo = renta + P['local_serv'] + P['local_perm'] + personal_min + P['local_inv'] / P['local_vida']
        # capacidad: mercado del local con los productos de la mezcla, tope físico del local
        capm = sum(C.capacidad(p, 'LOC', l, PC, 99) * M[p]['precios']['LOC'][clase] for p in M if 'LOC' in M[p]['precios'])
        cap = min(P['local_max'], capm)
        equil = fijo / tasa_inc if tasa_inc > 0 else None
        ventas_reg = prom([sum(v for k, (q, v, pr) in A_[y]['x'].items() if k.split('|')[1] == 'LOC' and k.split('|')[2] == l) for y in REG])
        vend = prom([1 for y in REG]) if ventas_reg <= 0 else max(1, int(np.ceil(ventas_reg / P['local_vend_usd'])))
        margen_op = ventas_reg * tasa_inc - (renta + P['local_serv'] + P['local_perm'] + C.costo_anual(P['sal']['encargado']) + vend * C.costo_anual(P['sal']['vend_local']))
        stock = ventas_reg * P['stock_loc'] / 365 * P['costo_stock']
        caja = P['local_inv'] + stock + (renta + P['local_serv']) / 12 * 3 + personal_min / 12
        out.append(dict(loc=l, n=L['n'], renta=r0(renta), adecuacion=P['local_inv'], equipos=[[n, v, f] for n, v, f in C.LOCAL_INV], servicios=r0(P['local_serv']), permisos=r0(P['local_perm']),
                        personal_min=r0(personal_min), fijo=r0(fijo), tasa=round(tasa_inc, 4), capacidad=r0(cap), mercado=r0(capm), equilibrio=r0(equil) if equil else None,
                        ventas=r0(ventas_reg), margen=r0(margen_op), recupero=(round(P['local_inv'] / margen_op, 1) if margen_op > 0 and ventas_reg > 0 else None),
                        empleo=(1 + vend) if ventas_reg > 0 else 2, caja=r0(caja), stock=r0(stock), apertura=ap.get(l),
                        decision=('Abre en %d' % ap[l]) if l in ap else ('No abre: el equilibrio supera la capacidad del mercado' if (equil is None or equil > cap)
                                  else ('No abre: la producción ya se coloca con mejor margen en localidades más cercanas' if not any(x['id'] == l and x['impl'][i]['total'] > 1 for x in locs)
                                        else 'No abre: vender a comercios de la localidad deja más'))))
    return out

# ------------------------------------------------------------------ estrategias y sensibilidad (producción de C fija)
def resumen_run(n):
    r = RUNS.get(n)
    if not r: return None
    return dict(aporte=r0(r['aporte']), caja=r0(r['caja']), van=r0(r['van']), ext=r0(r['ext']), a60=r['anio60'], a100=r.get('anio100'), ventas=r0(r['ventas']), emp=round(r['emp'], 1), inv10=r0(r['inv10']))

def sin_vender_run(n, esc):
    """Volumen sin comprador en el régimen para una corrida de estrategia (se vuelve a simular el plan con el mismo escenario)."""
    estado30.prepara(V18B + 'r/%s.json' % n)            # versión 30: el escenario de la corrida, con sus canales
    pl = RUNS[n]['plan']; d = S6.simular(pl, detalle=True)
    out = {}
    for y in range(15, 25):
        for p, v in d['com'][y]['sin_vender'].items():
            if v > 0.5: out[p] = out.get(p, 0.0) + v / 5
    val = sum(v * (M[p]['precios'].get('MAY') or M[p]['precios'].get('MIN') or M[p]['precios'].get('LOC') or M[p]['precios'].get('ORI'))['pueblo'] for p, v in out.items() if p in M)
    loc = sorted(d['com_estado'].abiertos.items(), key=lambda kv: kv[1])
    return dict(sin_vender={p: r0(v) for p, v in out.items()}, sin_vender_usd=r0(val), locales=[[l, 2027 + y] for l, y in loc])

estado30.prepara(V18B + 'r/%s.json' % IMPL[REC])
EST = [(f'E_{REC}_may', 'Solo mayoristas y distribuidores', dict(canales=['MAY'])), (f'E_{REC}_min', 'Solo comercio minorista independiente', dict(canales=['MIN'])),
       (f'E_{REC}_ins', 'Solo institucional y gastronómico', dict(canales=['INS'])), (f'E_{REC}_loc', 'Solo locales propios', dict(canales=['LOC'])),
       (f'E_{REC}_min_ins', 'Comercios e instituciones', dict(canales=['MIN', 'INS'])), (f'E_{REC}_sinloc', 'Comercios, instituciones y mayoristas, sin locales', dict(canales=['MIN', 'INS', 'MAY'])),
       (f'E_{REC}_sinmay', 'Comercios, instituciones y locales, sin mayoristas', dict(canales=['MIN', 'INS', 'LOC'])),
       (IMPL[REC], 'Estrategia integrada: la mezcla de canales de la propuesta', {})]
estrategias = []
for n, t, esc in EST:
    e = resumen_run(n)
    if e is None: continue
    e.update(id=n, n=t, canales=esc.get('canales', ['MAY', 'MIN', 'INS', 'LOC']) + ['ORI']); e.update(sin_vender_run(n, esc)); estrategias.append(e)
LOCV = [(f'L_{REC}_0', 'Ningún local', {}), (IMPL[REC], 'Red de la propuesta: Jipijapa desde 2037', {}),
        (f'L_{REC}_jip_paj', 'Jipijapa y Paján desde 2037', {}), (f'L_{REC}_jip_paj_ppg', 'Jipijapa, Paján y Pedro Pablo Gómez desde 2037', {}),
        (f'L_{REC}_cuatro', 'Cuatro locales desde 2037: Jipijapa, Paján, Pedro Pablo Gómez y Puerto López', {})]
locales_comp = []
for n, t, esc in LOCV:
    e = resumen_run(n)
    if e is None: continue
    e.update(id=n, n=t); e.update(sin_vender_run(n, esc)); locales_comp.append(e)
SENS = [(IMPL[REC], 'Hipótesis central', {}), (f'S_part50_{REC}', 'Participación alcanzable a la mitad', dict(f_part=0.5)), (f'S_part150_{REC}', 'Participación alcanzable 50 % más alta', dict(f_part=1.5)),
        (f'S_dem75_{REC}', 'Consumo por persona 25 % más bajo', dict(f_dem=0.75)), (f'S_dem75sm_{REC}', 'Consumo 25 % más bajo y sin mayoristas', dict(f_dem=0.75, mayorista=False)),
        (f'S_ref_{REC}', 'Precios de ciudad en todas las localidades', {}), (f'S_p85_{REC}', 'Precios de carnes, huevo y tilapia 15 % más bajos', dict(f_precio=0.85)), (f'S_p105_{REC}', 'Esos precios 5 % más altos', dict(f_precio=1.05))]
sens = []
for n, t, esc in SENS:
    e = resumen_run(n)
    if e is None: continue
    e.update(id=n, n=t); sens.append(e)
sys.path.insert(0, '/home/claude/v30'); import estado30; estado30.prepara(V18B + 'r/%s.json' % IMPL['A'])   # versión 30: escenario del laboratorio

# ------------------------------------------------------------------ antes y después
def costo_pedidos_viejo(i):
    """Costo anual del canal por pedidos del modelo anterior en el régimen: insumos con imprevistos y trabajo valorado al jornal."""
    w = W0[i]; U = w['unidades']; Ly = w['Ly']; G0 = w['G']; tot = 0.0; jor = 0.0; inv = 0.0; ct = 0.0; logi = 0.0
    import v12
    for a in ('PD', 'PD2', 'PV'):
        if a not in Ly: continue
        lv = prom([Ly[a][min(y, len(Ly[a]) - 1)] for y in REG])
        tot += lv * U[a]['cost'] * (1 + G0['imprev']); jor += lv * U[a]['jor']
        inv += lv * U[a]['inv']; ct += lv * U[a]['wcu']
        if a in ('PD', 'PD2'):
            pc_ = v12.ped_costo(lv); logi += pc_['rutas'] * 52 * (v12.P12['ped']['km_ruta'] * v12.P12['ped']['usd_km'] + v12.P12['ped']['hielo_ruta']) * (1.3 if a == 'PD2' else 1.0) + pc_['rutas'] * 52 * G0['jornal']
    return dict(costo=tot + jor * G0['jornal'], jornales=jor, inv=inv, ct=ct, log=logi)

def inv_com_vieja(i):
    w = W0[i]; tot = 0.0
    for e in w['partidas']:
        if e['k'] in ('PD', 'PD2', 'PV', 'FRIO', 'FLE'): tot += sum(e['v'][:10])
    return tot

def precio_pollo(w, nuevo):
    if nuevo:
        q = sum(prom([v[0] for k, v in [(k, v) for k, v in w['comercial']['anios'][y]['x'].items()] if k.startswith('pollo|')]) for y in [0]) if False else None
        qs = []; vs = []
        for y in REG:
            for k, (q, v, pr) in w['comercial']['anios'][y]['x'].items():
                if k.startswith('pollo|'): qs.append(q); vs.append(v)
        return sum(vs) / sum(qs) if qs else None
    fl = w['flujos']['pollo']; q1 = prom([fl['v1'][y] for y in REG]); q2 = prom([fl['v2'][y] for y in REG])
    pr = w['precios']['pollo']; return (q1 * pr['s1'] + q2 * (pr['s2'] or 0.0)) / (q1 + q2) if q1 + q2 else None

def realizacion(w, nuevo):
    """Ventas sobre el valor de lo vendido a precio al público del pueblo (cuánto del precio de góndola llega a la Orden)."""
    num = 0.0; den = 0.0
    if nuevo:
        for y in REG:
            for k, (q, v, pr) in w['comercial']['anios'][y]['x'].items():
                p, c, l = k.split('|')
                if 'LOC' in M[p]['precios']: num += v / len(REG); den += q * M[p]['precios']['LOC']['pueblo'] / len(REG)
    else:
        for p, fl in w['flujos'].items():
            if p in M and 'LOC' in M[p]['precios']:
                pr = w['precios'][p]; q1 = prom([fl['v1'][y] for y in REG]); q2 = prom([fl['v2'][y] for y in REG])
                num += q1 * (pr['s1'] or 0) + q2 * (pr['s2'] or 0); den += (q1 + q2) * M[p]['precios']['LOC']['pueblo']
    return num / den if den else None

antes = {}
for i, run in IMPL.items():
    rn = RUNS[run]; wn = W[i]; sn = serie(i)
    cnuevo = prom([sn[y]['costo_total'] for y in REG]); logn = ASG[i]['log_kg'] * sum(e['kg'] for e in ASG[i]['loc'].values())
    invn = sum(sn[y]['inversion'] + sn[y]['reposicion'] for y in range(10))
    ctn = max(s['cxc'] + s['stock'] for s in sn)
    p1 = precio_pollo(wn, True); z1 = realizacion(wn, True)
    filas = [
        ('Facturación anual de régimen', rn['ventas'], 'usd', 'La escala de cada actividad se eligió por su margen neto de costos comerciales y no por volumen'),
        ('Precio neto promedio del pollo (USD por kg)', p1, 'usd2', 'Mezcla de canales del pollo: más venta en locales propios, comercios e instituciones y menos a mayoristas'),
        ('Parte del precio al público que recibe la Orden', z1, 'pct', 'Mayor peso de los canales que pagan más por kg'),
        ('Costos comerciales anuales', cnuevo, 'usd', 'Personal comercial, flete, locales, incobrables y merma dimensionados por el volumen que se vende'),
        ('Logística anual', logn, 'usd', 'Flete contratado con frecuencia fija solo en las localidades que se atienden'),
        ('Inversión comercial de los primeros 10 años', invn, 'usd', 'Locales y notificaciones sanitarias en el año en que la venta los paga'),
        ('Capital de trabajo comercial (máximo)', ctn, 'usd', 'Crédito a comercios, instituciones y mayoristas y stock de locales sobre un volumen menor'),
        ('Empleo total (puestos equivalentes)', rn['emp'], 'n1', 'Menos escala avícola y comercial en el régimen'),
        ('Ganancia monetaria anual de la unidad', rn['caja'], 'usd', 'Ventas menos costos, mano de obra, estructura, inversión y reposición'),
        ('Aporte anual al seminario', rn['aporte'], 'usd', 'La ganancia monetaria más el ahorro alimentario'),
        ('Efectivo externo máximo', rn['ext'], 'usd', 'Inversión escalonada y caja mensual limitada por el tope de la propuesta'),
        ('VAN del aporte a 10 %', rn['van'], 'usd', 'Flujo anual positivo desde los primeros años'),
        ('Año en que el aporte cubre el 60 % del gasto', rn['anio60'], 'anio', 'Primer año en que el aporte llega a 225.720 por año'),
        ('Año en que el aporte cubre el 100 % del gasto', rn.get('anio100'), 'anio', 'Primer año en que el aporte llega al gasto del año'),
    ]
    antes[i] = []
    for n, b, t, c in filas:
        a = OLDC.get(n)
        fa = (lambda x: None if x is None else (round(float(x), 4) if t in ('pct', 'usd2', 'n1') else (x if t == 'anio' else r0(x))))
        antes[i].append(dict(n=n, antes=fa(a), despues=fa(b), dif=(None if (a is None or b is None or t == 'anio') else (round(float(b) - float(a), 4) if t in ('pct', 'usd2', 'n1') else r0(float(b) - float(a)))), tipo=t, causa=c))

def control_cap(i):
    A_ = W[i]['comercial']['anios']; acc = {}
    for y in REG:
        for k, (q, v, pr) in A_[y]['x'].items():
            p, c, l = k.split('|')
            if c == 'ORI': continue
            acc[(p, c, l)] = acc.get((p, c, l), 0.0) + q / len(REG)
    return [[p, c, l, round(q, 2), round(C.capacidad(p, c, l, PC, 99), 2)] for (p, c, l), q in sorted(acc.items())]

# ------------------------------------------------------------------ calendario comercial de productos
VIDA = [('Pollo faenado refrigerado', '5 a 7 días', '2 por semana', '2 días en cámara de la finca y 4 en el local', 'Pareja todo el año; la faena sigue los lotes cada 6,7 días'),
        ('Cerdo en canal y cortes', '5 a 7 días refrigerado', '2 por semana', '2 días', 'Más demanda en diciembre'),
        ('Chacinados', '15 a 20 días refrigerados', '1 o 2 por semana', '1 semana', 'Pareja'),
        ('Queso fresco', '7 a 10 días refrigerado', '2 por semana', '3 días', 'Más leche en la época de lluvias'),
        ('Tilapia fresca', '3 días en hielo; meses congelada', 'Por cosecha', 'Congelado en la cámara de la finca', 'Dos o tres cosechas por año'),
        ('Huevos', '3 a 4 semanas', '1 o 2 por semana', '1 semana', 'Pareja'),
        ('Hortalizas y frutas', '3 a 15 días según especie', '2 por semana', '2 días', 'Según el calendario de cosecha de cada especie'),
        ('Miel, café y maní', 'Meses', 'Quincenal', '1 mes', 'Cosecha de miel en el segundo semestre; café de julio a septiembre'),
        ('Caña guadua', 'No perece', 'Retiro del comprador', 'Patio de la finca', 'Corte en verano')]

# ------------------------------------------------------------------ hoja de ruta (implementación C)
def hoja_ruta(i='C'):
    sn = serie(i); ap = W[i]['comercial']['apertura']; out = []
    pri = {}
    for y, a in enumerate(W[i]['comercial']['anios']):
        for k in a['x']:
            p, c, l = k.split('|')
            if c != 'ORI': pri.setdefault((c, l), 2027 + y)
    for (c, l), y0 in sorted(pri.items(), key=lambda kv: (kv[1], C.LX[kv[0][1]]['km'])):
        out.append(dict(anio=y0, canal=c, loc=l, tipo='primera venta'))
    for l, y0 in sorted(ap.items(), key=lambda kv: kv[1]): out.append(dict(anio=y0, canal='LOC', loc=l, tipo='apertura de local'))
    return sorted(out, key=lambda e: (e['anio'], e['tipo'] != 'primera venta'))

datos = dict(
    canales=[dict(id=c, n=C.NOMBRE_CANAL[c], dias=P['dias'][c], incobrable=P['incobrable'][c], merma=P['merma'][c]) for c in C.CANALES],
    localidades=locs, matriz=matriz, fuentes=[[{'Camión liviano': 'Camión liviano, para comparar con el flete'}.get(x[0], x[0]), *x[1:]] for x in C.FUENTES], hipotesis=[[{'Furgón isotérmico con equipo de frío': 'Vehículo propio de comparación: furgón isotérmico', 'Costo por km del camión propio': 'Costo por km de un vehículo propio, para comparar con el flete'}.get(x[0], x[0]), *x[1:]] for x in C.HIPOTESIS],
    param=dict(cli_vend=P['cli_vend'], cli_adm=P['cli_adm'], frec=P['frec'], cap_kg=P['cap_kg'], usd_km=P['usd_km'], flete_km=P['flete_km'], camion=P['camion'], camion_vida=P['camion_vida'],
               local_m2=P['local_m2'], local_inv=P['local_inv'], local_max=P['local_max'], local_vend_usd=P['local_vend_usd'], s_trad=C.S_TRAD, tasa=C.TASA, ticket=P['ticket'], rampa=P['rampa'],
               dias=P['dias'], incobrable=P['incobrable'], merma=P['merma'], sal=P['sal'], local_desde=2027 + P['local_desde']),
    finca=FINCA, vida=[list(x) for x in VIDA],
    impl={i: dict(serie=serie(i), red=red(i), control_cap=control_cap(i), logistica=logistica(i), personal=personal(i), apertura=W[i]['comercial']['apertura'], camiones_compra=W[i]['comercial']['camiones_compra'],
                  canal_reg={c: dict(ing=r0(e['ing']), costo=r0(e['costo']), kg=r0(e['kg'])) for c, e in ASG[i]['canal'].items()}, antes=antes[i]) for i in IMPL},
    estrategias=estrategias, locales_comp=locales_comp, locales_eval=eval_locales(REC), sensibilidad=sens, hoja_ruta=hoja_ruta(REC))
json.dump(datos, open(V18B + 'web/comercial_datos.json', 'w'), ensure_ascii=False, default=float)
print('comercial_datos', len(locs), 'localidades', len(matriz), 'productos', len(estrategias), 'estrategias', len(locales_comp), 'comparaciones de locales', len(sens), 'sensibilidades')
for i in IMPL: print(i, [(f['n'][:30], f['antes'], f['despues']) for f in antes[i][:4]])
