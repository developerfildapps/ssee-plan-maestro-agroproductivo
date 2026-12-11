# -*- coding: utf-8 -*-
"""Base única de parámetros de la versión 10: los 26 de la v9 reclasificados de A a G, los nuevos de la v10 y la exportación completa
de los parámetros heredados del modelo (actividades, productos, inversiones fijas, agua, generales)."""
import json, numpy as np, v10
from v10 import *
MAPA = dict(OFICIAL='C', TECNICA='D', PUBLICADO='E', HISTORICO='F', RELEVADO='E', PRESUP='G', HIPOTESIS='G', DEFINICION='A')
hoy = '2026-12-10'
reg = []
for x in params9.P:
    reg.append(dict(id='v9.'+x['clave'], concepto=x['concepto'], unidad=x['unidad'], conservador=x['con'], central=x['cen'], optimizado=x['opt'], clase=MAPA.get(x['clase'].split()[0], 'G'),
                    fuente=x['fuente'], fecha=x['fecha'], lugar=x['lugar'], canal='', aplicabilidad='Ver nota', nota=x['nota'], actualizado=hoy, depende='v9.escenario9'))
N = [
 ('v10.maiz_compra', 'Maíz amarillo duro comprado', 'USD/quintal de 100 lb', 19.61, 18.53, 17.45, 'C', 'MAG, franja de precios de la campaña 2026, 27/03/2026; grano limpio y seco en bodega del vendedor', '2026-03-27', 'Ecuador', 'Productor a industria', 'Precio oficial de sustentación; no es precio observado ni incluye flete', 'El relevado local de la Orden da USD 12 a 16; se muestra aparte'),
 ('v10.maiz_local', 'Maíz amarillo duro, relevado local', 'USD/quintal', 16, 16, 12, 'E', 'Planilla OSE Precios de la Orden', '2026-12-10', 'Pedro Pablo Gómez', 'Local', 'Precio de la zona; sin volumen ni época confirmados', 'Solo como sensibilidad'),
 ('v10.leche_costa', 'Leche por vaca en ordeño, Costa', 'L/día', 4.2, 4.2, 4.2, 'C', 'INEC, ESPAC 2025, presentación de resultados, página 42', '2026-05', 'Costa de Ecuador', '', 'Promedio regional; el establecimiento no tiene medición', 'ESPAC 2024 daba 4,5'),
 ('v10.pollo_lote', 'Carne por lote de 100 pollitos ingresados', 'kg', 171, 171, 171, 'D', '100 × (1 − 5 %) × 1,8 kg', hoy, 'Proyecto', '', 'Aritmética sobre parámetros D', 'La v9 usaba 103 pollitos y 176 kg'),
 ('v10.pollo_alimento', 'Factor de alimento del lote de 100 pollitos frente al lote anterior', 'fracción', 0.96, 0.96, 0.96, 'G', 'Supuesto de la auditoría', hoy, 'Proyecto', '', 'A validar con registro de consumo', ''),
 ('v10.cerdo_alimento', 'Alimento por cerdo vendido en ciclo completo, incluye reproductoras', 'kg', 310, 310, 310, 'G', 'Supuesto de la auditoría; la v9 usaba 281 kg', hoy, 'Proyecto', '', 'A reemplazar por una referencia técnica o registro propio', ''),
 ('v10.ciclos', 'Ciclo de efectivo por actividad: pollos 45, cerdos 180, tilapia 210, caña curada 60, existencias de maíz 30, cobro al por mayor 30', 'días', None, None, None, 'G', 'Supuesto de la auditoría', hoy, 'Proyecto', '', 'Para el capital de trabajo', ''),
 ('v10.tope_caja', 'Factor entre el déficit anual y el mensual de caja', 'fracción', 0.85, 0.85, 0.85, 'G', 'Calibrado con la caja mensual del plan v9', hoy, 'Proyecto', '', '', ''),
]
for t in N: reg.append(dict(id=t[0], concepto=t[1], unidad=t[2], conservador=t[3], central=t[4], optimizado=t[5], clase=t[6], fuente=t[7], fecha=t[8], lugar=t[9], canal=t[10], aplicabilidad=t[11], nota=t[12], actualizado=hoy, depende='v10.escenario10'))
escenario10('cen', 'loc')
def lim(v):
    if isinstance(v, np.ndarray): return [round(float(z), 4) for z in v]
    if isinstance(v, (tuple, list)): return [lim(z) for z in v]
    if isinstance(v, dict): return {k: lim(z) for k, z in v.items()}
    if isinstance(v, (np.floating, float)): return round(float(v), 6)
    return v
her = []
for a in AK:
    for k, v in A[a].items():
        if k in ('n', 'u'): continue
        her.append(dict(id=f'act.{a}.{k}', concepto=f"{A[a]['n']}: {k}", unidad=A[a].get('u', ''), central=lim(v), clase='G', fuente='Modelo heredado (versiones 5 a 9); valor del escenario central con precio local', actualizado=hoy))
for p in PK:
    for k, v in PROD[p].items(): her.append(dict(id=f'prod.{p}.{k}', concepto=f'Producto {p}: {k}', central=lim(v), clase='G', fuente='Modelo heredado', actualizado=hoy))
for q, d in FIX.items(): her.append(dict(id=f'fix.{q}', concepto=d['n'], unidad='USD', central=lim(d['c']), clase='G', fuente='Modelo heredado', actualizado=hoy))
for q, d in WAT.items(): her.append(dict(id=f'agua.{q}', concepto=d['n'], unidad='USD y m3/mes', central=[d['c'], d['m3mes']], clase='G', fuente='Modelo heredado; caudal sin prueba de bombeo', actualizado=hoy))
for k, v in G.items(): her.append(dict(id=f'gen.{k}', concepto=f'General: {k}', central=lim(v), clase='G', fuente='Modelo heredado', actualizado=hoy))
for k, v in (LAND.items() if isinstance(LAND, dict) else []): her.append(dict(id=f'tierra.{k}', concepto=f'Superficie disponible de la clase {k}', unidad='ha', central=lim(v), clase='A' if k not in ('GRJ', 'BO2') else 'D', fuente='Levantamiento de 1 m, FinnApp y zonificación v5', actualizado=hoy))
json.dump(dict(parametros=reg, precios=params9.PRECIOS, heredados=her), open('/home/claude/v10/params10.json', 'w'), indent=1, ensure_ascii=False, default=str)
print(len(reg), 'parámetros clasificados;', len(her), 'heredados exportados')
