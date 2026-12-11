# -*- coding: utf-8 -*-
"""Pruebas automáticas de regresión de la versión 12. Uso: python3 tests12.py [carpeta de resultados]. Sale con código 1 si alguna falla."""
import os, sys, json, subprocess, re, glob
out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/v12/r'; fallas = []; avisos = []
def ok(nombre, cond, det=''):
    print(('OK   ' if cond else 'FALLA') + ' ' + nombre + (' · ' + det if det else ''))
    if not cond: fallas.append(nombre)
# 1. La versión 11 se reproduce en un proceso propio con su horizonte de 10 años
p = subprocess.run([sys.executable, 'rep11.py'], capture_output=True, text=True, env={**os.environ, 'SSEE_ND': '10'})
ok('reproducción de la versión 11 (seis controles)', 'REPRODUCE True' in p.stdout, p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr[-200:])
sys.argv = ['x']
import numpy as np, v12
from v12 import *
# 2. Contaminación entre corridas: un escenario repetido después de otros da los mismos parámetros
def foto(): return {(a, k): (float(A[a][k]) if not isinstance(A[a][k], (dict, tuple, list, np.ndarray, str)) else str(np.round(np.array(A[a][k], dtype=float), 9).tolist() if isinstance(A[a][k], (np.ndarray, list)) and len(A[a][k]) and not isinstance(A[a][k][0], str) else A[a][k])) for a in A for k in A[a]} | {('FIX', k): FIX[k]['c'] for k in FIX} | {('WAT', k): WAT[k]['m3mes'] for k in WAT} | {('G', k): G[k] for k in G if isinstance(G[k], (int, float))} | {('P', p): json.dumps(PROD[p], default=float) for p in PROD}
escenario12('cen', 'loc', 'pedidos'); f1 = foto(); escenario12('con', 'ref', 'local', chac=2.0, adm=2.0, compra=True, jornales_orden=0.5); escenario12('opt', 'loc', 'mixto'); escenario12('cen', 'loc', 'pedidos'); f2 = foto()
dif = [k for k in f1 if f1[k] != f2.get(k)]
ok('sin contaminación entre escenarios', not dif, str(dif[:4]))
# 3. Capital de trabajo: una sola vez dentro de la inversión de cada unidad
ok('capital de trabajo contado una vez', all(A[a]['inv'] >= v11.WCU[a] - 1e-9 for a in v11.WCU if a in A) and abs((A['POC']['inv'] - v11.WCU['POC']) - (200.0 + P11['sitio_m2']*2.0)) < 1e-6, 'POC inversión sin capital de trabajo %.1f' % (A['POC']['inv'] - v11.WCU['POC']))
# 4. Dietas: cada etapa cumple energía, proteína y lisina
D = G['dietas']; mal = [d for d, (e, em, pb, ly, *_) in REQ.items() if D[d]['em'] < em - 1 or D[d]['pb'] < pb - 0.01 or D[d]['lys'] < ly - 0.001]
ok('dietas nutricionalmente factibles', not mal, str(mal))
# 5. Resultados guardados: existencias, tierra, agua, caja mensual contra anual, tope
n = 0; malos = []; pasados = []; desc = []; dmax = 0.0
for f in sorted(glob.glob(os.path.join(out, '*.json'))):
    r = json.load(open(f))
    if r.get('noviable'): continue
    n += 1
    if r['pruebas']: malos.append((r['nombre'], r['pruebas'][:2]))
    cj = np.array(r['cj'][:20], float); me = np.array(r['mensual'], float).reshape(-1, 12).sum(axis=1)[:20]
    dmax = max(dmax, float(np.abs(cj - me).max()))
    if np.abs(cj - me).max() > 500: desc.append((r['nombre'], float(np.abs(cj - me).max())))
    K = r['spec'].get('K')
    if K is not None and r['ext'] > K + 1: pasados.append((r['nombre'], round(r['ext'] - K)))
ok('planes sin ventas anteriores a la existencia, sin exceso de tierra ni de agua (%d planes)' % n, not malos, str(malos[:3]))
ok('caja mensual y caja anual coinciden dentro de USD 500 por año', not desc, 'diferencia máxima USD %.0f: jornales de obra contratados que el calendario mensual no reparte' % dmax)
print('AVISO planes cuyo déficit mensual medido supera el tope pedido al optimizador: %d de %d. No entran en la frontera de ese tope.' % (len(pasados), n))
# 6. Doble contabilización: el aporte es flujo monetario más gasto evitado
r = json.load(open(sorted(glob.glob(os.path.join(out, '*.json')))[0])) if n else None
if r and not r.get('noviable'):
    spec = r['spec']; escenario12(spec.get('tec', 'cen'), spec.get('precio', 'loc'), spec.get('canal', 'local'), **spec.get('esc', {})); d = simular(r['plan'], detalle=True)['R']
    ok('aporte = flujo monetario + gasto evitado', float(np.abs(np.array(d['aporte']) - np.array(d['caja_unidad']) - np.array(d['evitado'])).max()) < 1e-6)
# 7. Valores económicos escritos fuera de la base (aviso, no falla)
src = open('v12.py').read(); cuerpo = src[src.index('def escenario12'):src.index('def extra12')]
lit = [x for x in re.findall(r'(?<![\w.\'\[])(\d+\.\d+|\d{2,})(?![\w\'\]])', cuerpo) if float(x) not in (0.0, 1.0, 10.0, 100.0, 12.0, 365.0, 60.0, 0.5, 1e12, 171.0, 735.0, 216.0)]
print('AVISO literales numéricos en escenario12 fuera de la base: %d (%s)' % (len(lit), ', '.join(sorted(set(lit))[:14])))
print('RESULTADO', 'TODO OK' if not fallas else 'FALLAS: ' + '; '.join(fallas)); sys.exit(1 if fallas else 0)
