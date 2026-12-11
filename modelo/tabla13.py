import json, glob, sys
pat = sys.argv[1] if len(sys.argv) > 1 else '*'
for f in sorted(glob.glob('/home/claude/v13/r/%s.json' % pat)):
    r = json.load(open(f))
    if r.get('noviable'): print(r['nombre'], 'SIN PLAN', str(r.get('error'))[:80]); continue
    L = r['L']; mi = r.get('milp') or {}
    print(f"{r['nombre']:12s} ap {r['aporte']/1000:6.1f} ({r['aporte']/4950:5.1f}%) cj {r['caja']/1000:6.1f} ({r['caja']/4950:5.1f}%) ext {r['ext']/1000:6.1f} m{r['mes_ext']:<3d} emp {r['emp']:5.1f} jor {r['jor']:6.0f} vtas {r['ventas']/1000:6.0f} ac5 {r['ac5']/1000:6.0f} van {r['van']/1000:5.0f} tir {'' if not r.get('tir') else round(r['tir']*100)} a60 {r['anio60']} a100 {r['anio100']} mad {r['madura']} br {'' if mi.get('brecha') is None else round(mi['brecha']*100,1)} agua {r['agua13']['faltante_anual']} | cons {L.get('PD',0)+L.get('PD2',0)+L.get('PV',0):.2f} POC {L.get('POC',0)+L.get('POB',0):.0f} cer {L.get('CEC',0)+L.get('CEK',0)+L.get('CEE',0)+L.get('CEB',0):.0f} TIL {L.get('TIL',0):.2f} vac {10*(L.get('VAK',0)+L.get('VAS',0)+L.get('VAB',0)):.0f} QUE {L.get('QUE',0):.1f} cha {L.get('CHP',0):.1f}/{L.get('CHL',0):.1f}/{L.get('CHC',0):.1f} MAN {L.get('MAN',0):.1f} GA {L.get('GAC',0)+L.get('GAB',0)+L.get('GAP',0):.0f} PRE {L.get('PRE',0):.0f} CAC {L.get('CAC',0):.2f} | {r['pruebas'][:1]}")
