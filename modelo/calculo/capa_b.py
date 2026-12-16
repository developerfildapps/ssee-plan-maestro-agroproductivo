import os
import sys, json, numpy as np
import capa_a
from capa_a import *
LAND.update(BJD=5.9, REC=8.9, RIP=5.0, BO2=0.0)
base = dict(mes=uni(), mult=(1, 1, 1), fert=0, N=0)

def gua(n, cl, m=1.0):
    return dict(base, n=n, u='ha', land=(cl, 1), inv=600, invj=30, vida=99, repo=0, cost=100, jor=40, agua=0, maiz=0, out=dict(cana=1200 * m), ramp=[0, 0, 0, 0, 0.5, 1], mult=(1, 0.85, 1))
A['GUR'] = gua('Guadua en riberas y fondos de valle', 'RIP')
A['GUL'] = gua('Guadua en laderas fuertes', 'REC', 0.7)
A['GUB'] = gua('Guadua en el bajo', 'BJD')
A['GUF'] = gua('Guadua en el bosque de pendiente media', 'BO2', 0.8)
A['PRE'] = dict(base, n='Preservado y secado de caña', u='1.000 cañas por año', land=(None, 0), inv=200, invj=2, vida=10, repo=0.5, cost=600, jor=10, agua=2, maiz=0, out=dict(cana=-1000, canap=1000), ramp=[1])
A['TIL'] = dict(base, n='Tilapia en estanques del bajo', u='ha de espejo', land=('BJD', 1.15), inv=15000, invj=40, vida=15, repo=0.3, cost=8960, jor=120, agua=0, maiz=0, out=dict(tilapia=6000), ramp=[0.7, 1])
NEW7 = ['GUR', 'GUL', 'GUB', 'GUF', 'PRE', 'TIL']
for a in NEW7:
    S.AK.append(a)
    FAM[a] = a
    S.FAMK.append(a)
G0.update(GUR=5, GUL=5, GUB=3, GUF=6, PRE=10, TIL=0.5)
UB.update(GUR=5, GUL=8.9, GUB=5.9, GUF=17.9, PRE=60, TIL=2)
S.PASO6.update(GUR=0.1, GUL=0.1, GUB=0.1, GUF=0.1, PRE=1, TIL=0.25)
PROD['ganado'] = dict(n='Terneros y vacas de descarte', u='USD', dem=0, pa=0, s1=(0, 0), s2=1.0)
PROD['cana'] = dict(n='Caña guadua rolliza', u='caña', dem=0, pa=0, s1=(0, 0), s2=1.5)
PROD['canap'] = dict(n='Caña guadua preservada', u='caña', dem=0, pa=0, s1=(0, 0), s2=4.0)
PROD['tilapia'] = dict(n='Tilapia', u='kg', dem=3.0, pa=3.3, s1=(0, 3.3), s2=2.4, q=3000.0)
for p in ('ganado', 'cana', 'canap', 'tilapia'):
    S.PK.append(p)
FIX['PRES'] = dict(n='Planta de preservado y secado de caña', c=15000, req=['PRE'], vida=15)
for k in ('PRES',):
    S.FK.append(k)
DIR = [p for p in PK if PROD[p].get('q')]
P0 = {p: PROD[p]['s1'] for p in DIR}
J0 = {a: (A[a]['jor'], A[a]['inv']) for a in ('CEC', 'POC', 'GAC')}
TEC = dict(CEC=(8, 1200), POC=(1.5, 225), GAC=(5, 3000))

def escenario(nombre, bosque):
    fp = 1.1 if nombre == 'favorable' else 1.0
    for p in DIR:
        PROD[p]['s1'] = (P0[p][0], P0[p][1] * fp)
    for a in J0:
        A[a]['jor'], A[a]['inv'] = J0[a] if nombre == 'prudente' else TEC[a]
    LAND['BO2'] = 17.9 if bosque else 0.0

def pmx7(f_dir=1.0, f_maiz=1.0):
    pm = {p: np.full(NY, f_dir if PROD[p].get('q') else 1.0) for p in PK}
    pm['maiz'] = np.full(NY, f_maiz)
    return pm
capa_a.pmx = pmx7
if __name__ == '__main__':
    try:
        out = json.load(open('res_v7.json'))
    except Exception:
        out = {}
    for arg in sys.argv[1:]:
        esc, bos = arg.split('_')
        escenario(esc, bos == 'bosque')
        try:
            pl = redondear(optimizar(modelo(5000000.0, pv=40, tlim=150)))
            o = informe(pl)
            out[arg] = o
            k = o['K']
            print(arg, 'reg', round(o['regimen']), 'cob', round(o['cob'] * 100, 1), 'VAN', round(k['van_aporte']), 'inv10', round(k['inv_10a']), 'pico', round(k['max_capital']), 'a60', o['anio60'], 'PV', o['pv'], 'jor', round(o['jor_reg']), 'jorc', round(o['jorc_reg']), 'ventas', round(o['ventas_reg']), 'maiz_t', round(o['maizc_reg'] / 1000), flush=True)
            print('   L2036', {a: o['L'][a][9] for a in AK if o['L'][a][9] > 0}, flush=True)
            print('   aporte', [round(x / 1000) for x in o['R']['aporte'][:16]], 'fix', pl['fix'], 'wat', pl['wat'], flush=True)
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print(arg, 'ERROR', repr(ex), flush=True)
        json.dump(out, open('res_v7.json', 'w'), indent=1)
