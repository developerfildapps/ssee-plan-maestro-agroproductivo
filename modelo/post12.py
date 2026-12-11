# -*- coding: utf-8 -*-
"""Posproceso v12: fronteras por familia, por objetivo y por tope; sensibilidades con precios independientes; balances del plan de referencia."""
import sys, os, json, glob, copy
import numpy as np
REF = sys.argv[1] if len(sys.argv) > 1 else None
sys.argv = ['x']
import v12, analisis12 as AN
from v12 import *
D = '/home/claude/v12/r/'; RR = {}
for f in glob.glob(D + '*.json'):
    r = json.load(open(f))
    if not r.get('noviable'): RR[r['nombre']] = r
def fam(n, r):
    sp = r['spec']; fl = set(sp.get('flags', [])); e = sp.get('esc', {})
    if set(e) - {'compra'} or sp.get('tec', 'cen') != 'cen' or sp.get('precio', 'loc') != 'loc' or (fl - {'base'}): return None      # variantes: fuera de las fronteras centrales
    if 'base' in fl: return 'B'
    if sp.get('canal') == 'mixto': return None
    if sp.get('canal') == 'pedidos': return 'X' if e.get('compra') else 'P'
    return 'L'
FAM = {}
for n, r in RR.items():
    f = fam(n, r)
    if f and not r['pruebas']: FAM.setdefault(f, []).append(n)
for f in ('P', 'X', 'L'): FAM[f] = FAM.get(f, []) + FAM.get('B', [])       # un plan base es factible en cualquier familia
CAPS = [0, 5, 10, 15, 20, 25, 30, 40, 50, 60, 75, 90, 100, 125, 150, 160, 175, 200, 250, 300, 400, None]
OBJ = dict(aporte=lambda r: r['aporte'], caja=lambda r: r['caja'], van=lambda r: r['van'], ac5=lambda r: r['ac5'], empleo=lambda r: r['emp'] if r['aporte'] > 0 else -1, anio60=lambda r: -(r['anio60'] or 9999))
front = {}
for f, ns in FAM.items():
    front[f] = {}
    for o, fn in OBJ.items():
        front[f][o] = {}
        for c in CAPS:
            ok = [(fn(RR[n]), n) for n in ns if c is None or RR[n]['ext'] <= c*1000.0 + 1]
            front[f][o]['inf' if c is None else str(c)] = max(ok)[1] if ok else None
for f in ('B', 'P', 'X', 'L'):
    print('==== familia', f, len(FAM.get(f, [])), 'planes')
    for c in CAPS:
        k = 'inf' if c is None else str(c); a = front[f]['aporte'][k]; v = front[f]['van'][k]; q = front[f]['ac5'][k]
        if a: print(k.rjust(4), 'aporte', a.ljust(22), round(RR[a]['aporte']), f"{RR[a]['aporte']/4950:.1f}%", 'ext', round(RR[a]['ext']), '| van', v.ljust(22), round(RR[v]['van']), round(RR[v]['aporte']), '| ac5', q.ljust(22), round(RR[q]['ac5']), round(RR[q]['aporte']))
        else: print(k.rjust(4), 'sin plan')
print('==== variantes')
for n in sorted(RR):
    r = RR[n]
    if fam(n, r) is None and not n.startswith('G'): print(n.ljust(18), 'aporte', round(r['aporte']), f"{r['aporte']/4950:.1f}%", 'caja', round(r['caja']), 'econ', round(r['econ']), 'ext', round(r['ext']), 'emp', round(r['emp'], 1), 'ac5', round(r['ac5']), 'van', round(r['van']), 'a60', r['anio60'], 'brecha', None if not r.get('milp') or r['milp'].get('brecha') is None else round(r['milp']['brecha']*100, 1), r['pruebas'][:1],
                                                         {a: round(v, 1) for a, v in r['L'].items() if a in ('PV', 'PD', 'POC', 'POX', 'CEC', 'CEX', 'CHA', 'LEC', 'TIL', 'PRE', 'QUE')})
json.dump(dict(front=front, fam=FAM), open('/home/claude/v12/front12.json', 'w'), indent=1)
if REF:
    sel = REF.split(','); out = {}
    for n in sel:
        r = RR[n]; sp = r['spec']; pl = r['plan']
        def esc(**kw):
            e = dict(sp.get('esc', {})); e.update(kw); escenario12(sp.get('tec', 'cen'), sp.get('precio', 'loc'), sp.get('canal', 'local'), **e)
        def ap(**kw):
            esc(**kw); return float(np.mean(simular(pl, detalle=True)['R']['aporte'][15:25]))
        s = dict(base=ap(), pollo_140=ap(pollo=1.40), pollo_ref=ap(pollo=1.25), cerdo_ref=ap(cerdo=1.90), chac_500=ap(chac=5.0), chac_250=ap(chac=2.5), chac_200=ap(chac=2.0), todo_ref=ap(pollo=1.25, cerdo=1.90, chac=2.0),
                 canal_x2=ap(ped_f=2.0), canal_x3=ap(ped_f=3.0), adm_x2=ap(adm=2.0), mortalidad=ap(mortalidad=0.95), pollo_mayor_130=ap(pollo_mayor=1.30) if sp.get('esc', {}).get('compra') else None)
        P12['pollo_mayor'] = 1.15
        esc(); G['p_maiz_c'] = 19.61/v10.QQ100; s['maiz_techo'] = float(np.mean(simular(pl, detalle=True)['R']['aporte'][15:25]))
        esc(); G['jornal'] = 30.0; s['jornal_30'] = float(np.mean(simular(pl, detalle=True)['R']['aporte'][15:25]))
        esc(); s['todo_pago'] = float(np.mean(simular(pl, detalle=True, sunk_frac=0.0)['R']['aporte'][15:25])); s['precios_m10'] = float(np.mean(simular(pl, detalle=True, pm=pmx(0.9))['R']['aporte'][15:25]))
        esc(); d = simular(pl, detalle=True); Rr = d['R']; L = d['L']; y = 16
        GR = {'Granjas': ['POC', 'POB', 'CEC', 'CEE', 'CEB', 'GAC', 'GAB', 'LEC'], 'Canales, compra y agroindustria': ['PV', 'PD', 'CHA', 'MAN', 'FLE', 'QUE', 'PRE', 'POX', 'CEX'], 'Lechería': VACAS, 'Bambú': GUA, 'Tilapia': ['TIL']}
        GR['Cultivos, café, cacao y colmenas'] = [a for a in AK if not any(a in v for v in GR.values())]
        mo = {g: [round(float(sum(L[a][y]*A[a]['jor']*A[a]['mes'][m] for a in acts if a in L)), 1) for m in range(12)] for g, acts in GR.items()}
        adm = G['adm_fijo'] + G['adm_frac']*float(Rr['jornales'][y]); mo['Administración'] = [round(adm/12.0, 1)]*12
        inv = {}
        for g, acts in GR.items():
            v = np.zeros(ND)
            for a in acts: v += np.array(pl['b'].get(a, [0]*ND)) * A[a]['inv']
            inv[g] = [round(float(x)) for x in v]
        fx = np.zeros(ND)
        for q in FK:
            if pl['fix'].get(q) is not None: fx[pl['fix'][q]] += FIX[q]['c']
        for q in WK:
            if pl['wat'].get(q) is not None: fx[pl['wat'][q]] += WAT[q]['c']
        inv['Instalaciones fijas, pozos y pruebas piloto'] = [round(float(x)) for x in fx]
        wc = [round(float(sum(pl['b'].get(a, [0]*ND)[yy]*w for a, w in v11.WCU.items() if a in pl['b']))) for yy in range(ND)]
        ag = AN.agua({a: float(L[a][y]) for a in L}, pl['wat'])
        ing = {p: [round(float(np.mean(d['v1'][p][15:25]))*PROD[p]['s1'][1]), round(float(np.mean(d['v2'][p][15:25]))*(PROD[p]['s2'] or 0)), round(float(np.mean(d['auto'][p][15:25]))*PROD[p]['pa'])] for p in PK}
        ing = {p: v for p, v in ing.items() if sum(v) > 300}
        ruta = {a: [round(float(x), 2) for x in L[a][:ND]] for a in ('PD', 'PV', 'POC', 'POX', 'CEC', 'CEX', 'CHA', 'LEC', 'QUE', 'PRE', 'TIL', 'FLE') if a in L and L[a][ND-1] > 0}
        # existencias mensuales en régimen (kg o cabezas)
        ex = dict(pollos_vivos=float(L.get('POC', np.zeros(25))[y]*100*45/365.0), cerdos_vivos=float(L.get('CEC', np.zeros(25))[y]*10*180/365.0 + L.get('LEC', np.zeros(25))[y]*10*60/365.0),
                  alimento_kg=float((L.get('POC', np.zeros(25))[y]*434 + L.get('CEC', np.zeros(25))[y]*10*300)/12.0), maiz_kg=float(Rr['maiz_comp'][y]/12.0) if 'maiz_comp' in Rr else None,
                  pollo_mes_kg=float(d['prod']['pollo'][y]/12.0), cerdo_mes_kg=float((d['v1']['cerdo'][y] + d['v2']['cerdo'][y] + d['auto']['cerdo'][y])/12.0), chac_mes_kg=float(d['prod']['chac'][y]/12.0), terminado_kg=float((d['prod']['pollo'][y] + d['prod']['chac'][y])/52.0*0.5))
        out[n] = dict(sens=s, mo=mo, jm=[round(float(x), 1) for x in d['jm'][y]], cap_h=float(cap_hundido()), inv=inv, wc=wc, agua=ag, ing=ing, ruta=ruta, existencias=ex,
                      R={q: [round(float(x)) for x in Rr[q]] for q in ('ventas', 'costos', 'mo_contratada', 'estructura', 'coord', 'inversion', 'reposicion', 'evitado', 'caja_unidad', 'aporte', 'economico', 'jornales', 'jor_contratados', 'agua_dem', 'agua_disp')})
        print('REF', n, {k: (None if v is None else round(v)) for k, v in s.items()})
    json.dump(out, open('/home/claude/v12/ref12.json', 'w'), indent=1, default=float)
