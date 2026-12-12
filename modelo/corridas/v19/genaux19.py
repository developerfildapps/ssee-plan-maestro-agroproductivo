# -*- coding: utf-8 -*-
"""Genera la lista de corridas auxiliares de la versión 19 (copia de genaux.py de la versión 18, sin la variante guad_: la arma variantes19.py) (estrés, estrategias comerciales, locales, método constructivo, causal).
Uso: python3 genaux.py <dir de corridas principales> <id recomendado> > lista_aux.jsonl"""
import sys, json
DIR, REC = sys.argv[1], sys.argv[2]
RUN = dict(A='A200', B='B300', C='C400')
P = {i: f'{DIR}/{r}.json' for i, r in RUN.items()}
L = []
def s(n, plan, **kw): d = dict(nombre=n, plan=plan); d.update(kw); L.append(d)
for i in RUN:
    for n, f in (('p85', 0.85), ('p90', 0.90), ('p95', 0.95), ('p105', 1.05)): s(f'S_{n}_{i}', P[i], esc=dict(f_precio=f))
    s(f'S_costo110_{i}', P[i], esc=dict(f_costo=1.1))
    s(f'S_sincana_{i}', P[i], esc=dict(cana=False))
    s(f'S_pago_{i}', P[i], esc=dict(jornales_orden=0.0))
    s(f'S_dem75_{i}', P[i], esc=dict(f_dem=0.75))
    s(f'S_dem75sm_{i}', P[i], esc=dict(f_dem=0.75, mayorista=False))
    s(f'S_agua60_{i}', P[i], esc=dict(f_agua=0.6, til_agua=1300.0), cerrar_agua=True)
    s(f'S_ref_{i}', P[i], precio='ref')
    s(f'S_part50_{i}', P[i], esc=dict(f_part=0.5))
    s(f'S_part150_{i}', P[i], esc=dict(f_part=1.5))
# estrategias comerciales y locales con la producción de la propuesta recomendada
p = P[REC]
s(f'E_{REC}_may', p, esc=dict(canales=['MAY']), locales={})
s(f'E_{REC}_min', p, esc=dict(canales=['MIN']), locales={})
s(f'E_{REC}_ins', p, esc=dict(canales=['INS']), locales={})
s(f'E_{REC}_loc', p, esc=dict(canales=['LOC']))
s(f'E_{REC}_min_ins', p, esc=dict(canales=['MIN', 'INS']), locales={})
s(f'E_{REC}_sinloc', p, esc=dict(canales=['MIN', 'INS', 'MAY']), locales={})
s(f'E_{REC}_sinmay', p, esc=dict(canales=['MIN', 'INS', 'LOC']))
s(f'L_{REC}_0', p, locales={})
s(f'L_{REC}_jip', p, locales=dict(JIP=1))
s(f'L_{REC}_jip_paj', p, locales=dict(JIP=1, PAJ=3))
s(f'L_{REC}_jip_paj_ppg', p, locales=dict(JIP=1, PAJ=3, PPG=5))
s(f'L_{REC}_cuatro', p, locales=dict(JIP=1, PAJ=3, PPG=5, PLO=7), srv_fijo=dict(PPG=0, JIP=0, PAJ=0, PLO=0))
s(f'T_{REC}_camion27', p, camiones=[0])
s(f'T_{REC}_camion32', p, camiones=[5])
# análisis causal: cada grupo de decisiones de A y de B puesto en el plan de C
GR = dict(pollos=dict(b=['POC', 'POB']), cerdos=dict(b=['CEC', 'CEK', 'CEE', 'CEB', 'LEC'], fix=['SIT2']), chacinados=dict(b=['CHP', 'CHL', 'CHC'], fix=['SALA']),
          lecheria=dict(b=['VAB', 'VAK', 'VAS', 'VABr', 'VAKr', 'VASr', 'QUE'], fix=['LAC']), guadua=dict(b=['GUR', 'GUL', 'GUB', 'PRE'], fix=['PRES']),
          tilapia=dict(b=['TIL']), agua=dict(wat=['POZO2', 'POZO3', 'ALB', 'RES1', 'RES2', 'TEC']),
          cultivos=dict(b=['MZP', 'MZL', 'MZB', 'ARR', 'PLA', 'LEG', 'HUE', 'FRU', 'CAF', 'CAC', 'MIE', 'MNI', 'MAN', 'GAP'], fix=['BEN', 'EXT', 'VIV', 'RIE', 'TOS']),
          ventas=dict(com=True))
YG = dict(pollos_y_ventas=dict(b=['POC', 'POB'], com=True), cerdos_y_chacinados=dict(b=['CEC', 'CEK', 'CEE', 'CEB', 'LEC', 'CHP', 'CHL', 'CHC'], fix=['SIT2', 'SALA']),
          lecheria=GR['lecheria'], guadua=GR['guadua'], tilapia=GR['tilapia'], agua=GR['agua'], cultivos=GR['cultivos'])
for par, de in (('CA', 'A'), ('CB', 'B')):
    for g, v in GR.items(): s(f'X_{par}_{g}', P['C'], swap={g: dict(v, de=P[de])})
    s(f'X_{par}_todos', P['C'], swap={g: dict(v, de=P[de]) for g, v in GR.items()})
    for g, v in YG.items(): s(f'Y_{par}_{g}', P['C'], swap={g: dict(v, de=P[de])})
# escala de la versión comercial con la red comercial de la propuesta recomendada: muestra por qué no conviene volver a la escala anterior
OLDP = '/home/claude/v132/r/conv_B_250.json'
for g in ('pollos', 'cerdos', 'chacinados', 'lecheria', 'guadua', 'tilapia'):
    s(f'X_VC_{g}', P[REC], swap={g: dict(GR[g], de=OLDP)})
s('X_VC_produccion', P[REC], swap={g: dict(GR[g], de=OLDP) for g in ('pollos', 'cerdos', 'chacinados', 'lecheria', 'guadua', 'tilapia', 'agua', 'cultivos')})
for d in L: print(json.dumps(d))
