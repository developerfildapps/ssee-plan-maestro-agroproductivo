# -*- coding: utf-8 -*-
"""Análisis fuera del optimizador (v12): chacinados por producto, canales y rutas, prueba piloto, balances mensuales de agua, forraje, energía
y existencias, servicios contratados, 500 ha. Cada número lleva su clase en la base de parámetros."""
import sys, json, numpy as np
sys.argv = ['x']
import v12
from v12 import *
escenario12('cen', 'loc', 'pedidos'); pm = G['p_maiz_c']; LBK = v9.LBK; out = {}; jr = G['jornal']
c_cerdo = (A['CEC']['cost'] + A['CEC']['maiz']*pm)/735.0; c_cerdo_comp = A['CEX']['cost']/735.0; c_pollo = (A['POC']['cost'] + A['POC']['maiz']*pm)/171.0; c_pollo_comp = A['POX']['cost']/171.0
out['costos'] = dict(cerdo_propio=c_cerdo, cerdo_comprado=c_cerdo_comp, pollo_propio=c_pollo, pollo_comprado=c_pollo_comp, pollo_alimento=(A['POC']['cost']-100*0.825-20+A['POC']['maiz']*pm)/434.0)
# ---------------- chacinados por producto. Formulación y rendimiento: referencias técnicas generales (D). Precios: relevados (E). Insumos menores: hipótesis (G)
# nombre: (carne magra, grasa/recorte, otros kg por kg de masa, rendimiento, jornales por 100 kg, insumos USD/kg (tripa, especias, envase, energía), vida útil días a 4 °C, precios USD/lb (bajo, alto), fuente del precio, permiso)
CHA = {
 'Longaniza manaba': (0.75, 0.20, 0.05, 0.95, 2.5, 0.45, 5, (2.50, 3.14), 'Portoviejo 2,50; Guayaquil 3,00 a 3,14', 'Artesanal'),
 'Chorizo fresco tipo cuencano': (0.65, 0.30, 0.05, 0.96, 2.5, 0.45, 5, (2.00, 2.50), 'Guayaquil 2,00 a 2,50', 'Artesanal'),
 'Chorizo artesanal parrillero': (0.75, 0.20, 0.05, 0.95, 3.0, 0.60, 7, (4.45, 5.00), 'Guayaquil 4,45 a 4,77; relevado de la Orden 5,00', 'Artesanal'),
 'Hamburguesa de cerdo': (0.70, 0.20, 0.10, 0.98, 2.0, 0.35, 3, (None, None), 'Sin precio relevado', 'Artesanal'),
 'Salchicha cocida': (0.50, 0.25, 0.25, 1.05, 4.0, 0.70, 15, (None, None), 'Sin precio relevado', 'Requiere cocción, embutidora y control de temperatura'),
 'Embutido curado': (0.70, 0.30, 0.00, 0.62, 5.0, 0.80, 60, (None, None), 'Sin precio relevado', 'Requiere cámara de curado; fuera de la escala artesanal inicial'),
 'Chorizo de pollo': (0.80, 0.15, 0.05, 0.96, 2.5, 0.45, 4, (None, None), 'Sin precio relevado', 'Artesanal')}
tab = {}
for n, (mag, gra, otr, rend, jor100, ins, vida, (pb, pa), fte, perm) in CHA.items():
    carne = (mag + gra)/rend                                   # kg de canal por kg de producto; el recorte graso sale de la misma canal
    base = c_pollo if 'pollo' in n else c_cerdo
    costo = carne*base + ins; costo_c = carne*(c_pollo_comp if 'pollo' in n else c_cerdo_comp) + ins
    tab[n] = dict(carne=carne, rend=rend, jor=jor100/100.0, insumos=ins, vida=vida, costo=costo, costo_comprado=costo_c, costo_con_jornal=costo + jor100/100.0*jr, precio_bajo=pb, precio_alto=pa,
                  margen_bajo=None if pb is None else pb*LBK - costo, margen_alto=None if pa is None else pa*LBK - costo, empate_lb=(costo + jor100/100.0*jr)/LBK, fuente=fte, permiso=perm,
                  wc_kg=costo*min(vida, 7)/7.0*0.5)
    print(n.ljust(30), 'canal %.2f kg/kg costo %.2f (comprado %.2f) con jornal %.2f USD/kg | empate %.2f USD/lb | margen %s a %s USD/kg' % (carne, costo, costo_c, costo + jor100/100*jr, (costo + jor100/100*jr)/LBK, None if pb is None else round(pb*LBK-costo, 2), None if pa is None else round(pa*LBK-costo, 2)))
out['chacinados'] = tab
# sala propia frente a elaboración contratada: la sala cuesta 23.000 (15 años, 10 %): anualidad
anu = lambda c, n, i=0.10: c*i/(1-(1+i)**-n)
out['sala'] = dict(anualidad=anu(23000, 15), kg_para=dict((f'{m:.2f}', anu(23000, 15)/m) for m in (0.5, 1.0, 2.0, 3.0)))
print('sala: anualidad %.0f; conviene frente a un maquilador que cobre 0,50/1/2/3 USD por kg desde' % anu(23000, 15), [round(anu(23000, 15)/m) for m in (0.5, 1, 2, 3)], 'kg por año')
# ---------------- canales: costo por 1.000 consumidores, por modalidad y volumen
can = {}
for n in (0.1, 0.25, 0.5, 1, 2, 5):
    can[str(n)] = {m: dict(usd=ped_costo(n, m)['usd']/n, jor=ped_costo(n, m)['jor']/n, total=ped_costo(n, m)['total_pago']/n, por_kg=ped_costo(n, m)['total_pago']/n/42000.0, por_pedido=ped_costo(n, m)['total_pago']/(ped_costo(n, m)['pedidos']*52)) for m in ('puntos', 'domicilio', 'retiro')}
out['canales'] = can; print('canal por pedidos, USD por 1.000 consumidores:', {k: {m: round(v[m]['total']) for m in v} for k, v in can.items()})
# rutas: distancia en línea recta desde el seminario por factor de sinuosidad 1,4 (G). Coordenadas de cabeceras (C)
import math
def km(lat1, lon1, lat2, lon2):
    R = 6371.0; p1, p2 = math.radians(lat1), math.radians(lat2); dl = math.radians(lon2-lon1); a = math.sin((p2-p1)/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*R*math.asin(math.sqrt(a))
SEM = (-1.6537, -80.5472)
DEST = dict(Pedro_Pablo_Gomez=(-1.6290, -80.5600, 4067), Jipijapa=(-1.3486, -80.5789, 44870), Pajan=(-1.5540, -80.4300, 12000), Puerto_Lopez=(-1.5667, -80.8167, 11600), Guayaquil=(-2.1900, -79.8900, 2700000))
p = P12['ped']; rut = {}
for d, (la, lo, pob) in DEST.items():
    recta = km(SEM[0], SEM[1], la, lo); via = recta*1.4; viaje = 2*via + 10; horas = viaje/35.0 + 6*0.5
    costo = viaje*p['usd_km'] + p['hielo_ruta'] + max(1.0, horas/8.0)*jr
    rut[d] = dict(recta=recta, via=via, km_viaje=viaje, horas=horas, costo_viaje=costo, por_pedido=costo/240.0, por_kg=costo/(240*3.23), poblacion=pob)
    print(d.ljust(18), 'recta %.0f km, por camino %.0f km, viaje %.0f km, %.1f h, USD %.0f por viaje, %.2f por pedido, %.3f por kg' % (recta, via, viaje, horas, costo, costo/240, costo/(240*3.23)))
out['rutas'] = rut
# ---------------- prueba piloto corregida
con = 100; sem = 12; pollo_kg = con*30.0/52*sem; cerdo_kg = con*9.6/52*sem; chac_kg = con*2.0/52*sem; canal_cerdo = cerdo_kg + chac_kg*1.2
lotes = int(np.ceil(pollo_kg/0.80/171.0*0 + pollo_kg/171.0)); cerdos = int(np.ceil(canal_cerdo/73.5))
compra_pollo = pollo_kg*c_pollo_comp; compra_cerdo = cerdos*(216*1.00 + 8) ; proc = chac_kg*0.45
reparto = sem*(80*p['usd_km'] + p['hielo_ruta']); bolsas = con/4*sem*p['bolsa']; equipo = 600.0
v_loc = pollo_kg*1.70*LBK + cerdo_kg*2.25*0.85*LBK + chac_kg*P12['chac_mezcla']*LBK; v_ref = pollo_kg*1.25*LBK + cerdo_kg*1.90*0.85*LBK + chac_kg*2.0*LBK
bruto_com = compra_pollo + compra_cerdo + proc + reparto + bolsas + equipo; jor_com = sem*(con/4*(2+4)/60/8 + 1 + 1)
lote_c = 100*0.825 + 434*P11['bal_pollo'] + 20; prod_lotes = 3; bruto_prod = prod_lotes*lote_c + 500; v_prod_ref = prod_lotes*171*1.25*LBK
out['piloto'] = dict(consumidores=con, semanas=sem, pollo_kg=pollo_kg, cerdo_kg=cerdo_kg, chac_kg=chac_kg, lotes_para_cubrir=lotes, cerdos=cerdos, bruto_comercial=bruto_com, ventas_local=v_loc, ventas_ref=v_ref,
                     neto_local=v_loc-bruto_com, neto_ref=v_ref-bruto_com, jornales_comercial=jor_com, lotes_productiva=prod_lotes, bruto_productiva=bruto_prod, ventas_productiva_ref=v_prod_ref, neto_productiva_ref=v_prod_ref-bruto_prod)
print('piloto: pollo %.0f kg (%d lotes de 171 kg), cerdo %.0f kg + chacinado %.0f kg -> %.0f kg de canal = %d cerdos' % (pollo_kg, lotes, cerdo_kg, chac_kg, canal_cerdo, cerdos))
print('  comercial con producto comprado: bruto %.0f, ventas a precio local %.0f (neto %.0f), a referencia %.0f (neto %.0f), jornales %.0f' % (bruto_com, v_loc, v_loc-bruto_com, v_ref, v_ref-bruto_com, jor_com))
print('  productiva: %d lotes con balanceado comprado, bruto %.0f, ventas a referencia %.0f, neto %.0f' % (prod_lotes, bruto_prod, v_prod_ref, v_prod_ref-bruto_prod))
# ---------------- balance hídrico mensual. Lluvia media mensual de Jipijapa (F); evaporación de tanque por Hargreaves simplificado con 23 a 25 °C (G)
LLU = [183, 259, 304, 191, 121, 33, 12, 10, 12, 22, 16, 79]; ET0 = [112, 104, 118, 111, 105, 93, 96, 102, 105, 108, 105, 112]
out['clima'] = dict(lluvia=LLU, et0=ET0)
def agua(L, wat, pers=100):
    dem = dict(riego=[0]*12, estanques=[0]*12, animales=[0]*12, proceso=[0]*12, comunidad=[0]*12); ofe = [0]*12
    for m in range(12):
        seco = max(0.0, ET0[m]*0.9 - LLU[m]*0.75)              # déficit de riego en mm
        dem['riego'][m] = seco*10*(L.get('CAC', 0)*1.0 + 0.2)   # el plan riega el cacao y la huerta; café, plátano y frutales van en secano
        dem['estanques'][m] = L.get('TIL', 0)*10*max(0.0, (ET0[m]*1.1 + 60.0) - LLU[m])          # evaporación de lámina libre más 2 mm por día de infiltración (G)
        dem['animales'][m] = (L.get('POC', 0)*100/6.0*0.25 + L.get('CEC', 0)*10/2.0*12 + L.get('LEC', 0)*5 + sum(L.get(a, 0) for a in VACAS)*10*60)*30/1000.0
        dem['proceso'][m] = (L.get('POC', 0)*100*8 + L.get('CHA', 0)*1000*5 + L.get('QUE', 0)*10000*3)/12/1000.0
        dem['comunidad'][m] = pers*G['agua_pp']*30
        f = 1.0 if LLU[m] > 60 else 0.8
        ofe[m] = G['pozo_m3h']*G['pozo_horas']*30*(1.0 if LLU[m] > 60 else G['f_seco_pozo']) + sum(WAT[k]['m3mes']*(f if k != 'ALB' else (1.0 if LLU[m] > 60 else G['f_seco_alb'])) for k in WAT if wat.get(k) is not None)
    tot = [sum(dem[k][m] for k in dem) for m in range(12)]
    return dict(dem=dem, total=tot, oferta=ofe, saldo=[ofe[m]-tot[m] for m in range(12)])
out['agua_fun'] = 'ver analisis12.agua'
# ---------------- balance forrajero mensual. Pasto saboya o brachiaria en secano de la Costa: 12 a 18 t MS/ha·año (D), repartidas según lluvia con rezago de un mes (G)
ms_anual = dict(bajo=10.0, medio=14.0, alto=18.0); pes = np.array([LLU[(m-1) % 12]*0.5 + LLU[m]*0.5 for m in range(12)]); pes = pes/pes.sum()
forr = {}
for k, v in ms_anual.items():
    of = v*1000*pes*0.6                                        # 60 % de aprovechamiento en pastoreo
    dm = 450*0.03*30*1.0                                       # vaca de 450 kg come 3 % de su peso: 405 kg MS por mes
    forr[k] = dict(oferta_ha=[round(float(x)) for x in of], demanda_vaca=dm, carga=[round(float(x/dm), 2) for x in of], carga_segura=float(sorted(of/dm)[2]))
out['forraje'] = forr; print('forraje: vacas por ha por mes', {k: v['carga'] for k, v in forr.items()})
# ---------------- balance energético. Potencias de catálogo típicas (D/G); tarifa: costo medio nacional 2026 de 12,83 centavos por kWh (C), rango 10 a 30
EQ = dict(molino_martillos=(7.5, 1.0), mezcladora=(2.2, 0.5), camara_frio=(2.0, 12.0), congeladores=(0.6, 12.0), bomba_pozo=(1.5, 8.0), embutidora_picadora=(2.2, 1.0), iluminacion_galpones=(1.0, 6.0), aireador_estanque=(0.75, 8.0), escaldadora_peladora=(1.5, 1.0))
out['energia'] = {k: dict(kw=v[0], horas_dia=v[1], kwh_mes=v[0]*v[1]*26) for k, v in EQ.items()}
out['energia_total'] = dict(kwh_mes=sum(v[0]*v[1]*26 for v in EQ.values()), simultanea_kw=sum(v[0] for v in EQ.values()), usd_mes={t: sum(v[0]*v[1]*26 for v in EQ.values())*t for t in (0.10, 0.1283, 0.30)})
print('energía: %.0f kWh por mes, %.1f kW simultáneos, USD por mes' % (out['energia_total']['kwh_mes'], out['energia_total']['simultanea_kw']), {k: round(v) for k, v in out['energia_total']['usd_mes'].items()})
# ---------------- servicios contratados: precio máximo que conviene pagar
anual = dict(molino=anu(P11['molino_harina'], 15), faena_avicola=anu(P11['sala_avicola'], 15), sala=anu(23000, 15), camion=anu(28000, 10), preservado=anu(FIX['PRES']['c'], 15))
out['servicios'] = dict(anualidades=anual, balanceado_maquila_max=P11['bal_pollo'] - out['costos']['pollo_alimento'], faena_ave_max={n: anual['faena_avicola']/n for n in (2000, 5000, 20000, 50000)}, preservado_cana_max=anual['preservado']/12000.0)
print('servicios:', {k: round(v) for k, v in anual.items()}, 'maquila de balanceado hasta %.3f USD/kg' % out['servicios']['balanceado_maquila_max'])
# ---------------- 500 ha: maíz
mz = A['MZP']; rinde = dict(bajo=4.1, medio=4.75, alto=5.4)
out['maiz500'] = {k: dict(costo_t=(mz['cost'] + mz['jor']*jr)/r, costo_t_caja=mz['cost']/r, jornales_ha=mz['jor'], ha_100t=100/r) for k, r in rinde.items()}
out['maiz_precios'] = dict(banda_centro=18.53/0.045359, banda_piso=17.45/0.045359, productor_serie=dict(sep24=16.69, oct24=16.47, nov24=13.37, abr25=14.47, may25=13.10, jul25=14.92, ago25=15.76, oct25=13.12, nov25=11.91, dic25=12.75))
print('maíz propio USD/t', {k: (round(v['costo_t']), round(v['costo_t_caja'])) for k, v in out['maiz500'].items()}, 'banda centro %.0f, productor dic-25 %.0f USD/t' % (18.53/0.045359, 12.75/0.045359))
json.dump(out, open('/home/claude/v12/analisis12.json', 'w'), indent=1, default=float)
