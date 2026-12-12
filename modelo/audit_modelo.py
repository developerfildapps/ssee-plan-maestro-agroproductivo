"""Controles independientes del modelo sobre los planes de las tres implementaciones."""
import sys, json; sys.argv=['x']; sys.path.insert(0,'/home/claude/v6')
import numpy as np
import v13; from v13 import *
J0=json.load(open('/home/claude/v13/avicola13.json')); J=J0['mod']; KC=3*J0['pres']['canas']/J['ub_poc']
RUNS=dict(A=('conv_B_100','conv'),B=('guad_B_own_150','guad'),C=('conv_B_250','conv'))   # D retirada por la Orden el 11/12/2026
for i,(run,av) in RUNS.items():
    escenario13(avi=dict(J, canas_lote=KC) if av=='guad' else dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
    r=json.load(open(f'/home/claude/v132/r/{run}.json')); pl=r['plan']
    d=simular(pl, detalle=True); R=d['R']; L=d['L']; prod=d['prod']
    print('=====', i, run, 'propia', r.get('propia'), 'pruebas', r.get('pruebas'))
    neg={p:[(2027+y, round(prod[p][y],1)) for y in range(20) if prod[p][y] < -0.5] for p in prod}
    print(' productos con producción neta negativa:', {p:v[:4] for p,v in neg.items() if v})
    # ventas superiores a producción
    for p in prod:
        for y in range(20):
            tot=d['auto'][p][y]+d['v1'][p][y]+d['v2'][p][y]+d['desp'][p][y]+d['mer'][p][y]+d['uso'][p][y]   # merma y uso interno son destinos
            if abs(tot-max(prod[p][y],0))>1 and prod[p][y]>0: print('  balance', p, 2027+y, round(tot), round(prod[p][y]))
    # producción en el primer año de actividades con rezago biológico
    for a in ('CEC','CEK','CEE','VAK','VAS','VAB','VAKr','VASr','TIL','CHP','CHL','CHC','QUE','GAP','POC'):
        b=np.array(list(pl['b'].get(a,[0]*ND))+[0]*(NY-ND)); 
        if b.sum()<=0: continue
        y0=int(np.argmax(b>0)); print(f'  {a} primer año {2027+y0} b={b[y0]:.1f} rampa={A[a]["ramp"][:3]} producción año 1={sum(v*b[y0]*A[a]["ramp"][0] for v in A[a]["out"].values() if v>0):.0f}')
    # tierra
    tl={}
    for a in L:
        if a in A and A[a]['land'][0]:
            cl=A[a]['land'][0]; tl.setdefault(cl,np.zeros(NY)); tl[cl]+=L[a]*A[a]['land'][1]
    exc={cl:(round(float(v.max()),3), LAND.get(cl)) for cl,v in tl.items() if LAND.get(cl) is not None and v.max()>LAND[cl]+1e-6}
    print(' tierra excedida:', exc)
    print(' agua faltante:', r['agua13'].get('faltante_anual') if isinstance(r.get('agua13'),dict) else None, ' jornales 2046:', round(R['jornales'][19]), 'contratados', round(R['jor_contratados'][19]), 'hundidos', round(R['jor_hundidos'][19]))
    # cerdo para chacinados en 2027
    print(' cerdo 2027: prod neta', round(prod['cerdo'][0]), ' chacinados 2027 kg:', round(prod['chp'][0]+prod['chl'][0]+prod['chc'][0]))
