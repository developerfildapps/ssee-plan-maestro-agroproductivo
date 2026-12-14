# Pruebas de regresión del laboratorio sobre errores ya detectados. Cada prueba corre en un proceso propio. Uso: regresion.py [nombre]
import sys, json, copy, subprocess
CASOS = {
 'v30_definitivas_reproducen_tabla': "sys.path.insert(0,'/home/claude/lab/a9'); import lib9 as N; N.instala(); r=[]\nfor f,x,e in (('/home/claude/lab/a8/out/A_e100.json',96997,145159),('/home/claude/lab/a9/out/B30cob.json',180309,109111),('/home/claude/lab/a9/out/Cmax1.json',216601,103346)):\n    s_,p_=N.L.setup(f, N.E9); _p,o=N.L.ev(p_); r.append(o['ext']==x and o['e20']==e and not o['fallas'])\nok=all(r)",
 'v30_corridas_publicadas_iguales_al_laboratorio': "import json; ok=all(json.load(open('/home/claude/v30b/r/%s.json'%n))['lab']['ext']==x for n,x in (('A30',96997),('B30',180309),('C30',216601)))",
 'agua_seca_B_nueva_original': "m,d=medir_lab(cargar('/home/claude/lab/cand/B21wr.json')[1]); ok=any(r.startswith('agua_seca_2027') for r in m['reglas'])",
 'agua_seca_C_ref_original': "m,d=medir_lab(cargar('/home/claude/lab/cand/C7r.json')[1]); ok=any(r.startswith('agua_seca_2029') for r in m['reglas'])",
 'C_ref_reparada_sin_fallas': "m,d=medir_lab(cargar('/home/claude/lab/cand/C7r_v2.json')[1]); ok=not (m['reglas'] or m['neg'] or m['falta_inst'])",
 'propagacion_guadua_2027': "pl=cargar('/home/claude/lab/cand/A23.json')[1]; pl['b']['GUB'][0]=3.6; m,d=medir_lab(pl); ok='propagacion_guadua_2027' in m['reglas']",
 'aprendizaje_pollos_corridos': "pl=cargar('/home/claude/lab/cand/A23.json')[1]; pl['b']['POC']=[0.0]*12+[150.0,656.0]; m,d=medir_lab(pl); ok=any(r.startswith('aprendizaje_POC') for r in m['reglas'])",
 'cerdas_triple_mas_compradas': "import bio19; bio19.ND=14; pl=cargar('/home/claude/lab/cand/A23.json')[1]; pl['b']['CEC']=[0.0]*7+[40.0]+[0.0]*6; ok=bool(bio19.cerdas_ok(pl))",
 'vacas_retencion': "import bio19; bio19.ND=14; pl=cargar('/home/claude/lab/cand/A23.json')[1]; pl['b']['VASr'][1]=0.3; ok=bool(bio19.vacas_ok(pl))",
 'queso_medio_anio_2027': "spec,pl,_=cargar('/home/claude/lab/cand/B22a0_v2.json'); preparar(spec); d=simular(pl, detalle=True); q=[float(x) for x in d['ing']['queso'][:2]]; ok=0 < q[0] < 0.6*q[1]",
 'caja_reproducida_A23': "import subprocess; o=subprocess.run(['python3','/home/claude/lab/a5/caja_ind.py','/home/claude/lab/cand/A23.json','/tmp/ci.json','25'],capture_output=True,text=True).stdout; ok='dif max mensual acumulada 0 ' in o",
 'A23_sin_fallas': "import bio19; bio19.ND=14; pl=cargar('/home/claude/lab/cand/A23.json')[1]; m,d=medir_lab(pl); ok=not (m['reglas'] or m['neg'] or m['falta_inst'] or list(m['tierra']) or bio19.vacas_ok(pl) or bio19.cerdas_ok(pl))",
 'reparacion_parcial_de_balance': "spec,pl,_=cargar('/home/claude/lab/cand/A23.json'); preparar(spec); pl=copy.deepcopy(pl); pl['b']['GUL'][2]=2.4; pl['b']['GUL'][3]=4.5; h=repara_completo(pl); ok=pl['b']['PRE'][6]>0 and sum(pl['b']['PRE'])==12",
 'orden_25_igual_al_original': "spec,pl,_=cargar('/home/claude/lab/a6/A25.json'); preparar(spec); G['cal_real']=True; m0,_d=medir_lab(pl); G['orden_y']=[25]; m1,_d=medir_lab(pl); ok=abs(m0['ext']-m1['ext'])<1 and abs(m0['aporte']-m1['aporte'])<1",
 'orden_7_caja_y_simulador_coinciden': "spec,pl,_=cargar('/home/claude/lab/a6/C25f.json'); preparar(spec); G['orden_y']=[25]; d0=simular(pl, detalle=True); u0=np.array(caja_mensual(pl, meses=300)['unidad']); G['orden_y']=[7]; d1=simular(pl, detalle=True); u1=np.array(caja_mensual(pl, meses=300)['unidad']); dr=float(np.sum(d1['R']['caja_unidad'][:25])-np.sum(d0['R']['caja_unidad'][:25])); du=float(u1.sum()-u0.sum()); ok=abs(dr-du)<1 and dr<-1000",
 'esp_contratado_mueve_jornales': "spec,pl,_=cargar('/home/claude/lab/a6/C25f.json'); preparar(spec); d0=simular(pl, detalle=True); G['esp_contr']=True; d1=simular(pl, detalle=True); ok=d1['R']['jor_contratados'][20] > d0['R']['jor_contratados'][20] + 0.5*d1['R']['jor_esp'][20]",
 'contratacion_con_orden_y': "spec,pl,_=cargar('/home/claude/lab/a7/out/A7x.json'); preparar(spec); G['cal_real']=True; G['orden_y']=[7]; G['hired_max_mes']=300.0; m1,d=medir_lab(pl); G['hired_max_mes']=400.0; m2,d=medir_lab(pl); ok=(not m1['contrat_ok']) and m2['contrat_ok']",
 'lab7_reproduce_finales': "sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L; r=[]\nfor f,x,e in (('A25',94462,144740),('B26',183132,112003)):\n    s_,p_=L.setup('/home/claude/lab/a6/%s.json'%f,{'p_canap':7}); q_,o_=L.ev(p_); r.append(abs(o_['ext']-x)<2 and abs(o_['e20']-e)<2)\nok=all(r)",
 'optimizador_usa_orden_y': "src=open('/home/claude/v6/sistema6.py').read(); ok=\"_oy[min(y, len(_oy) - 1)] * G['jor_anio'] / 12.0\" in src and \"lp.var(f'h_{m}_{y}', 0, G['hired_max_mes'])\" in src",
 'escenarios_sin_arrastre': "sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L; a=[]\nfor e in ({'agua_f':0.8,'orden':[7]},{'agua_f':0.8},{}):\n    s_,p_=L.setup('/home/claude/lab/a6/A25.json',dict(e,p_canap=7)); a.append((round(G['f_seco_pozo2'],4), G.get('orden_y')))\nok=a[0][0]==a[1][0] and a[2][0]>a[0][0] and a[1][1] is None and a[0][1]==[7]",
 'reserva_A25_reproducida': "import sys; sys.path.insert(0,'/home/claude/lab/a6'); import pol; spec,pl,_=cargar('/home/claude/lab/a6/A25.json'); preparar(spec); G['cal_real']=True; m,d=medir_lab(pl); ok=abs(pol.iny_res(pl,d,1,S,G,caja_mensual)-94462)<2",
}
PRE = "import sys, json, copy; sys.path.insert(0,'/home/claude/lab'); sys.path.insert(0,'/home/claude/v19')\nfrom motor import *\nspec0,_p,_r=cargar('/home/claude/lab/cand/A23.json'); preparar(spec0)\n"
sel = sys.argv[1:] or list(CASOS)
res = {}
for k in sel:
    code = PRE + CASOS[k] + "\nprint('RESULTADO', 'PASA' if ok else 'FALLA')"
    p = subprocess.run(['python3', '-c', code], capture_output=True, text=True, timeout=900)
    out = [l for l in p.stdout.splitlines() if l.startswith('RESULTADO')]
    res[k] = out[-1].split()[1] if out else 'ERROR ' + p.stderr.strip().splitlines()[-1][:150] if p.stderr.strip() else 'ERROR'
    print(k, res[k], flush=True)
json.dump(res, open('/home/claude/lab/pruebas/ultimo.json', 'w'), indent=1)
