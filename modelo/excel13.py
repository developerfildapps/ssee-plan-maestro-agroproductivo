# -*- coding: utf-8 -*-
import json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL
import contenido13 as C
D = json.load(open('/home/claude/v13/datos13.json')); R = D['R']; RES = D['res']; FM = D['fmt']; REC = D['rec']
wb = Workbook(); F = lambda **k: Font(**{**dict(name='Arial', size=10), **k}); H = PatternFill('solid', fgColor='DDE6EE'); AZ = F(color='0000FF'); NB = F(bold=True); NUM = '#,##0;[Red]-#,##0'
def cab(ws, fila, cols):
    for j, c in enumerate(cols, 1):
        x = ws.cell(fila, j, c); x.font = NB; x.fill = H; x.alignment = Alignment(wrap_text=True, vertical='top')
def anchos(ws, w):
    for j, a in enumerate(w, 1): ws.column_dimensions[CL(j)].width = a
def filas(ws, f0, datos, fmt=None, wrap=False):
    for i, fila in enumerate(datos, f0):
        for j, v in enumerate(fila, 1):
            c = ws.cell(i, j, v)
            if fmt and j in fmt: c.number_format = fmt[j]
            elif isinstance(v, (int, float)) and not isinstance(v, bool): c.number_format = NUM if abs(v) >= 100 else '0.00'
            if wrap: c.alignment = Alignment(wrap_text=True, vertical='top')
    return f0 + len(datos)
tx = lambda s: s.format(**FM) if isinstance(s, str) else s
NOM = dict(A='Proyecto maestro sin tope de efectivo', B_250='Implementación recomendada (tope de USD 250.000)', B_200='Implementación con tope de USD 200.000', B_150='Implementación con tope de USD 150.000', B_100='Implementación de mínimo efectivo (tope de USD 100.000)',
           B_75='Implementación con tope de USD 75.000', B_own_150='Con construcción propia de galpones, tope de USD 150.000', B_own_100='Con construcción propia de galpones, tope de USD 100.000', A_van='Sin tope, escala de máximo valor actual', A_reg='Sin tope, escala de máximo régimen',
           A_sincek='Sin granja porcina comercial', A_m765='Mercado de 7.650 consumidores', A_m50='Mercado de 5.000 consumidores', A_til025='Tilapia en 0,25 ha', A_t10='Con una plataforma más de galpones (1.000 m² de techo)', A_t25='Con 2.500 m² más de techo',
           C_precio='Precios de carnes, queso y tilapia 15 % más bajos', C_p95='Precios 5 % más bajos', C_p90='Precios 10 % más bajos', C_costo='Costos de granja y maíz 10 % más altos', C_dem='Compra por consumidor 25 % menor sin ajustar la producción', C_agua='Pozos y albarrada al 60 % e infiltración de 4 mm por día',
           C_cana='Sin comprador de caña curada', C_ref='Precios de referencia de ciudad', C_con='Columna técnica conservadora', C_pago='Todo el trabajo pagado', C_canal2='Canal por pedidos al doble', C_fijo='Todos los factores de estrés juntos',
           C_reopt='Proyecto reoptimizado con todos los factores juntos', S_precio='Reoptimizado con precios 15 % más bajos', S_precio90='Reoptimizado con precios 10 % más bajos', S_dem='Reoptimizado con compra 25 % menor', S_costo='Reoptimizado con costos 10 % más altos',
           S_ref='Reoptimizado con precios de referencia', S_con='Reoptimizado con la columna conservadora', H_v11_INF='Plan sin tope de la versión 11', H_v11_C175='Plan de USD 175.000 de la versión 11', H_v12_P_inf='Pedidos con producción propia de la versión 12',
           H_v12_L_inf='Local propio de la versión 12', H_v12_X_inf='Pedidos con producto comprado de la versión 12, sin la compra', H_v12_GX75='Plan de referencia de la versión 12, sin la compra', H_v12_B10='Plan base de la versión 12', A_m15='Mercado de 12.500 con una plataforma más', A_sincek2='Sin granja porcina comercial (repetición)')
ws = wb.active; ws.title = 'Leeme'
for i, t in enumerate(['Modelo financiero de la versión 13 · Seminario de Pedro Pablo Gómez · 11/12/2026',
    'Proyecto recomendado: explotación propia con la implementación de la clave ' + REC + '. Los valores salen del modelo v13 (v13.py, corre13.py, analisis13.py, datos13.py). Cada corrida se ejecutó en un proceso propio.',
    'Todo lo que se vende, se consume o se procesa sale de la producción de la finca. La compra de producto terminado no existe en el modelo. Se compran insumos: maíz, soya, núcleo, pollitos, alevines, reproductores.',
    'Totales, acumulados, coberturas, valor actual, tasa de retorno y efectivo externo de las hojas de flujo son fórmulas. Celdas en azul: supuestos editables. Esta planilla no recalcula el plan productivo.',
    'Aporte: flujo monetario más comida propia que el seminario deja de comprar. El ahorro alimentario no es efectivo. Régimen: promedio de 2042 a 2051. Efectivo externo: déficit máximo de la caja mensual acumulada en 240 meses.',
    'Condiciones del resultado: precio local relevado por la Orden, mercado regional de hasta 12.500 consumidores equivalentes con curva de crecimiento, granja porcina comercial aprobada por Agrocalidad desde 2029, infiltración del bajo de hasta 2,5 mm por día.',
    'Clases de certidumbre: A medición directa, B cotización formal, C fuente oficial, D referencia técnica, E precio publicado o relevado, F referencia histórica o indirecta, G hipótesis.'], 1): ws.cell(i, 1, t).font = NB if i == 1 else F()
anchos(ws, [200])
# ---------------- Proyecto
ws = wb.create_sheet('Proyecto'); ws['A1'] = 'Gasto anual del seminario (USD)'; ws['B1'] = 495000; ws['B1'].font = AZ
cols = ['Plan', 'Facturación anual', 'Flujo monetario anual', 'Ahorro alimentario', 'Aporte total', 'Cobertura monetaria', 'Cobertura total', 'Efectivo externo', 'Mes de máxima necesidad', 'Inversión a diez años', 'Primer flujo anual positivo', 'Primer excedente transferible',
        'Año del 60 %', 'Maduración', 'Valor actual del aporte al 10 %', 'Tasa interna de retorno', 'Aporte acumulado 5 años', 'Puestos remunerados', 'Jornales totales', 'Aporte con todo el trabajo valuado', 'Consumidores equivalentes', 'Pollos por año', 'Cerdos por año', 'Brecha del optimizador', 'Clave']
cab(ws, 3, cols); i = 4
ORD = [REC, 'A', 'B_100', 'B_150', 'B_200', 'B_250', 'B_75', 'B_own_150', 'B_own_100', 'A_van', 'A_reg', 'A_sincek', 'A_m765', 'A_m50', 'A_til025', 'A_t10', 'A_m15'] + sorted(n for n in RES if n[:2] in ('C_', 'S_')) + sorted(n for n in RES if n[:2] == 'H_')
seen = set(); FILA = {}
for n in ORD:
    if n not in RES or n in seen: continue
    seen.add(n); r = RES[n]
    fila = [NOM.get(n, n), round(r['ventas']), round(r['caja']), round(r['evitado']), None, None, None, round(r['ext']), r['mes_ext'], round(r['inv10']), r['primer_flujo'], r['transferible'], r['anio60'], r['madura'], round(r['van']), r['tir'], round(r['ac5']), round(r['emp'], 1), round(r['jor']),
            round(r['econ']), round(r['cons']*1000), round(r['pollos']), round(r['cerdos']), r['brecha'], n]
    for j, v in enumerate(fila, 1): ws.cell(i, j, v).font = F()
    ws.cell(i, 5, f'=C{i}+D{i}'); ws.cell(i, 6, f'=C{i}/$B$1'); ws.cell(i, 7, f'=E{i}/$B$1')
    for j in (6, 7, 16, 24): ws.cell(i, j).number_format = '0.0%'
    for j in (2, 3, 4, 5, 8, 10, 15, 17, 19, 20, 21, 22, 23): ws.cell(i, j).number_format = NUM
    FILA[n] = i; i += 1
anchos(ws, [62] + [14]*23 + [14]); ws.freeze_panes = 'B4'
ws.cell(i+1, 1, 'Los planes cuya clave empieza con C valúan el proyecto maestro sin tope con un cambio y sin ajustar el plan. Los que empiezan con S reoptimizan. Los que empiezan con H valúan planes de versiones anteriores con la base de la versión 13.')
# ---------------- Actividades
ws = wb.create_sheet('Actividades'); ws['A1'] = 'Ficha de cada actividad en régimen, implementación recomendada. Jornal para valuar el trabajo:'; ws['A1'].font = NB; ws['M1'] = 25; ws['M1'].font = AZ
cols = ['Actividad', 'Escala', 'Unidad', 'Superficie (ha)', 'Ubicación', 'Producción anual', 'Maíz que usa (kg; negativo: produce)', 'Facturación', 'Ahorro alimentario', 'Costos en dinero', 'Ganancia monetaria', 'Jornales', 'Ganancia con el trabajo valuado', 'Inversión', 'De ella, capital de trabajo', 'Agua (m³ por mes seco)', 'Inicio', 'Plena producción']
cab(ws, 3, cols); i = 4
for f in R['fichas']:
    pr = '; '.join(f"{v:,.0f} {R['prod'][p]['u'] if p in R['prod'] else p} de {R['prod'][p]['n'] if p in R['prod'] else p}".replace(',', '.') for p, v in f['productos'].items() if v > 0)
    fila = [f['n'], round(f['escala'], 2), f['u'], round(f['superficie'], 2), f['ubicacion'], pr, round(f['maiz_kg']), round(f['facturacion']), round(f['ahorro']), round(f['costo']), None, round(f['jornales']), None, round(f['inversion']), round(f['capital_trabajo']), round(f['agua_mes_seco']), f['inicio'], f['pleno']]
    for j, v in enumerate(fila, 1): ws.cell(i, j, v)
    ws.cell(i, 11, f'=H{i}-J{i}'); ws.cell(i, 13, f'=K{i}+I{i}-L{i}*$M$1')
    for j in (7, 8, 9, 10, 11, 12, 13, 14, 15, 16): ws.cell(i, j).number_format = NUM
    i += 1
ws.cell(i, 1, 'Total').font = NB
for j in (4, 8, 9, 10, 11, 12, 13, 14, 15, 16): ws.cell(i, j, f'=SUM({CL(j)}4:{CL(j)}{i-1})').number_format = NUM if j != 4 else '0.00'
ws.cell(i+2, 1, 'La facturación de la carne, la leche y la caña que pasan a proceso figura en la planta que vende el producto final. Los canales de venta figuran con su costo y sin facturación propia. Faltan en los costos la estructura y la administración, que están en la hoja Flujo anual.')
ws.cell(i+3, 1, 'Energía: el bloque de granjas, frío y proceso consume unos 1.755 kWh por mes con 19 kW simultáneos (hoja Energía del modelo v12, potencias de catálogo).')
anchos(ws, [46, 9, 20, 10, 52, 60, 14, 13, 12, 13, 13, 10, 14, 12, 12, 12, 8, 10]); ws.freeze_panes = 'B4'
# ---------------- Productos
ws = wb.create_sheet('Productos'); cab(ws, 1, ['Producto', 'Unidad', 'Producción propia', 'Pasa a proceso propio', 'Autoconsumo', 'Venta directa', 'Venta mayorista', 'Sin destino', 'Precio directo', 'Precio mayorista', 'Valor del autoconsumo', 'Facturación', 'Ahorro alimentario', 'Control: producción menos destinos'])
i = 2
for p, q in R['prod'].items():
    fila = [q['n'], q['u'], round(q['producido']), round(q['proceso']), round(q['auto']), round(q['venta1']), round(q['venta2']), round(q['sin_destino']), round(q['precio1'], 3), round(q['precio2'], 3), round(q['precio_auto'], 3)]
    for j, v in enumerate(fila, 1): ws.cell(i, j, v)
    ws.cell(i, 12, f'=F{i}*I{i}+G{i}*J{i}').number_format = NUM; ws.cell(i, 13, f'=E{i}*K{i}').number_format = NUM; ws.cell(i, 14, f'=C{i}-D{i}-E{i}-F{i}-G{i}-H{i}').number_format = NUM
    for j in (3, 4, 5, 6, 7, 8): ws.cell(i, j).number_format = NUM
    i += 1
ws.cell(i, 1, 'Total').font = NB; ws.cell(i, 12, f'=SUM(L2:L{i-1})').number_format = NUM; ws.cell(i, 13, f'=SUM(M2:M{i-1})').number_format = NUM
ws.cell(i+2, 1, 'El control de la última columna da cero o positivo: ningún producto se vende, se consume ni se procesa por encima de lo producido en la finca. Precios por kg salvo huevo (cubeta), queso y maní (libra), cacao (quintal) y caña (unidad).')
anchos(ws, [38, 9] + [13]*12)
# ---------------- Flujo anual
an = R['anual']; ny = len(an['ventas'])
ws = wb.create_sheet('Flujo anual'); ws['A1'] = NOM.get(REC, REC) + ' · flujo anual'; ws['A1'].font = NB
ws['A2'] = 'Gasto anual del seminario'; ws['B2'] = '=Proyecto!B1'; ws['A3'] = 'Tasa de descuento'; ws['B3'] = 0.10; ws['B3'].font = AZ; ws['B3'].number_format = '0%'; ws['A4'] = 'Jornal para valuar el trabajo de la Orden'; ws['B4'] = 25; ws['B4'].font = AZ
cab(ws, 6, ['Concepto'] + [2027 + y for y in range(ny)])
for i, (n, q) in enumerate([('Facturación', 'ventas'), ('Insumos y costos directos', 'costos'), ('Trabajo contratado', 'mo_contratada'), ('Estructura', 'estructura'), ('Administración remunerada', 'coord'), ('Inversión con capital de trabajo', 'inversion'), ('Reposiciones', 'reposicion'),
                            ('Ahorro alimentario (no es efectivo)', 'evitado'), ('Jornales totales', 'jornales'), ('Jornales remunerados', 'jor_contratados')], 7):
    ws.cell(i, 1, n)
    for y in range(ny): ws.cell(i, 2 + y, an[q][y]).number_format = NUM
ult = CL(1 + ny)
for i, n in enumerate(['Efectivo generado por la operación', 'Reinvertido en ampliar la explotación', 'Reservado para reposiciones', 'Flujo monetario de la explotación', 'Flujo monetario acumulado', 'Aporte externo del año', 'Transferible al seminario sin volver a endeudarse',
                       'Aporte al seminario (flujo más ahorro alimentario)', 'Aporte con todo el trabajo valuado', 'Cobertura monetaria', 'Cobertura total', 'Puestos remunerados'], 18):
    ws.cell(i, 1, n).font = NB
    for y in range(ny):
        c = CL(2 + y); p = CL(1 + y)
        v = {18: f'={c}7-{c}8-{c}9-{c}10-{c}11', 19: f'=MIN({c}12,MAX({c}18,0))', 20: f'={c}13', 21: f'={c}18-{c}12-{c}13', 22: f'={c}21' if y == 0 else f'={p}22+{c}21', 23: f'=MAX(0,-{c}21)', 24: f'=MAX(0,MIN({c}21,{c}22))',
             25: f'={c}21+{c}14', 26: f'={c}25-({c}15-{c}16)*$B$4', 27: f'={c}21/$B$2', 28: f'={c}25/$B$2', 29: f'={c}16/250'}[i]
        ws.cell(i, 2 + y, v).number_format = '0.0%' if i in (27, 28) else ('0.0' if i == 29 else NUM)
for i, (n, fm, nf) in enumerate([('Valor actual del aporte', f'=B25+NPV($B$3,C25:{ult}25)', NUM), ('Valor actual del flujo monetario', f'=B21+NPV($B$3,C21:{ult}21)', NUM), ('Tasa interna de retorno del flujo monetario', f'=IRR(B21:{ult}21)', '0.0%'),
                                 ('Déficit máximo acumulado, base anual', f'=-MIN(0,MIN(B22:{ult}22))', NUM), ('Aportes externos brutos', f'=SUM(B23:{ult}23)', NUM), ('Año de recuperación (primer acumulado positivo)', f'=2026+MATCH(TRUE,INDEX(B22:{ult}22>0,0),0)', '0'),
                                 ('Aporte medio de 2042 a 2046', f'=AVERAGE(Q25:{ult}25)', NUM), ('Flujo monetario medio de 2042 a 2046', f'=AVERAGE(Q21:{ult}21)', NUM), ('Transferible acumulado de 2027 a 2031', '=SUM(B24:F24)', NUM), ('Transferible acumulado de 2027 a 2036', '=SUM(B24:K24)', NUM),
                                 ('Aporte acumulado de 2027 a 2031', '=SUM(B25:F25)', NUM)], 32):
    ws.cell(i, 1, n).font = NB; ws.cell(i, 2, fm).number_format = nf
anchos(ws, [56] + [11]*ny); ws.freeze_panes = 'B7'
# ---------------- Flujo mensual
ws = wb.create_sheet('Flujo mensual'); ws['A1'] = NOM.get(REC, REC) + ' · caja mensual con capital de trabajo, 240 meses desde enero de 2027'; ws['A1'].font = NB
ws['F3'] = 'Tasa anual de financiación (hipótesis)'; ws['G3'] = 0.12; ws['G3'].font = AZ; ws['G3'].number_format = '0%'; ws['F4'] = 'Efectivo mínimo de seguridad (hipótesis)'; ws['G4'] = 10000; ws['G4'].font = AZ
cab(ws, 3, ['Mes', 'Año', 'Flujo monetario del mes', 'Acumulado']); m = R['mensual']; fin = 3 + len(m)
for i, v in enumerate(m):
    f = 4 + i; ws.cell(f, 1, i + 1); ws.cell(f, 2, 2027 + i // 12); ws.cell(f, 3, v).number_format = NUM; ws.cell(f, 4, f'=C{f}' if i == 0 else f'=D{f-1}+C{f}').number_format = NUM
for i, (n, fm) in enumerate([('Efectivo externo: déficit máximo acumulado', f'=-MIN(0,MIN(D4:D{fin}))'), ('Mes de máxima necesidad', f'=MATCH(MIN(D4:D{fin}),D4:D{fin},0)'), ('Meses con caja acumulada negativa', f'=COUNTIF(D4:D{fin},"<0")'),
                             ('Último mes con caja acumulada negativa', f'=SUMPRODUCT(MAX((D4:D{fin}<0)*A4:A{fin}))'), ('Aportes externos brutos hasta el mes de máxima necesidad', f'=-SUMPRODUCT((A4:A{fin}<=G7)*(C4:C{fin}<0)*C4:C{fin})'),
                             ('Costo de financiación del saldo negativo en todo el período', f'=-SUMPRODUCT((D4:D{fin}<0)*D4:D{fin})*G3/12'), ('Efectivo externo con el mínimo de seguridad', '=G6+G4')], 6):
    ws.cell(i, 6, n); ws.cell(i, 7, fm).number_format = '#,##0'
ws['F14'] = 'Calendario: inversiones y capital de trabajo en el primer trimestre de cada año; granos en sus meses; ventas y demás costos parejos por mes; 2027 arranca en abril.'
anchos(ws, [8, 8, 22, 16, 3, 60, 14])
# ---------------- Inversiones y ruta
ws = wb.create_sheet('Inversiones'); ws['A1'] = NOM.get(REC, REC) + ' · inversión por rubro y por año, con capital de trabajo y sin reposiciones'; ws['A1'].font = NB
cab(ws, 3, ['Rubro'] + [2027 + y for y in range(14)] + ['Total']); i = 4
for k, v in R['inv'].items():
    ws.cell(i, 1, v['n'])
    for y in range(14): ws.cell(i, 2 + y, v['v'][y]).number_format = '#,##0'
    ws.cell(i, 16, f'=SUM(B{i}:O{i})').number_format = '#,##0'; i += 1
ws.cell(i, 1, 'Total').font = NB
for j in range(2, 17): ws.cell(i, j, f'=SUM({CL(j)}4:{CL(j)}{i-1})').number_format = '#,##0'
ws.cell(i+1, 1, 'Acumulado')
for j in range(2, 16): ws.cell(i+1, j, f'={CL(j)}{i}' if j == 2 else f'={CL(j-1)}{i+1}+{CL(j)}{i}').number_format = '#,##0'
ws.cell(i+3, 1, 'Montos del relevado de la Orden y supuestos del modelo sin cotización formal. Segundo sitio, reservorios, cosecha de techos y obra adicional de estanques: hipótesis a cotizar.')
anchos(ws, [70] + [10]*15)
ws = wb.create_sheet('Ruta'); ws['A1'] = 'Niveles de cada actividad al cierre de cada año'; ws['A1'].font = NB; cab(ws, 3, ['Actividad', 'Unidad'] + [2027 + y for y in range(14)]); i = 4
nf = {f['a']: (f['n'], f['u']) for f in R['fichas']}
for a, v in R['Ly'].items():
    if a in nf: ws.cell(i, 1, nf[a][0]); ws.cell(i, 2, nf[a][1]); [ws.cell(i, 3 + y, round(v[y], 2)) for y in range(14)]; i += 1
i += 1; ws.cell(i, 1, 'Año de cada inversión fija y de agua').font = NB; i += 1
for k, y in list(R['fix'].items()) + list(R['wat'].items()):
    if y: ws.cell(i, 1, (R['nombres_fix'].get(k) or R['nombres_wat'].get(k) or k)); ws.cell(i, 3, y); i += 1
anchos(ws, [60, 22] + [9]*14)
# ---------------- tablas de texto
for nombre, cols, datos, w in (('Matriz de actividades', C.MATRIZ_COLS, C.MATRIZ, [24, 26, 28, 28, 28, 34, 40, 26, 40]), ('Restricciones', C.RESTR_COLS, C.RESTR, [34, 40, 60, 30, 34, 20]), ('Ejecución', C.EJEC_COLS, C.EJEC, [22, 50, 50, 40, 50, 16]),
                               ('Validaciones', C.VALID_COLS, C.VALID, [28, 60, 30, 26, 22, 40]), ('Mercado', C.MERCADO_COLS, C.MERCADO, [36, 18, 14, 40, 26, 50])):
    ws = wb.create_sheet(nombre); cab(ws, 1, cols); n = filas(ws, 2, [[tx(c) for c in fila] for fila in datos], wrap=True); anchos(ws, w)
    if nombre == 'Validaciones':
        ws.cell(n+1, 1, 'Protocolos de campo').font = NB; filas(ws, n+2, C.PROTOCOLOS, wrap=True)
    if nombre == 'Mercado':
        ws.cell(n+1, 1, 'Demanda por producto en régimen').font = NB; cab(ws, n+2, ['Producto', 'Compra por consumidor y año', 'Unidad', 'Consumidores que cubre la venta', 'Venta directa', 'Estado'])
        cons = R['L'].get('PD', 0) + R['L'].get('PD2', 0) + R['L'].get('PV', 0); QQ = dict(pollo=30.0, cerdo=9.6, chp=0.7, chl=0.9, chc=0.4, queso=12.0, tilapia=3.0, huevo=7.0, mani=2.0, miel=0.05)
        filas(ws, n+3, [[R['prod'][p]['n'], q, R['prod'][p]['u'], f'=E{n+3+k}/B{n+3+k}', round(R['prod'][p]['venta1']), 'Hipótesis de consumo; pollo: 30 kg por persona (Conave)' if p == 'pollo' else 'Hipótesis'] for k, (p, q) in enumerate((p, q) for p, q in QQ.items() if p in R['prod'])], {4: '#,##0', 5: '#,##0'})
# ---------------- Versiones
ws = wb.create_sheet('Versiones'); ws['A1'] = 'Comparación homogénea: planes de versiones anteriores valuados con la base de la versión 13'; ws['A1'].font = NB
cab(ws, 3, ['Plan', 'Aporte informado en su versión', 'Aporte con la base v13', 'Cobertura', 'Efectivo externo', 'Pasa la prueba de producción propia', 'Qué explica la diferencia']); g = lambda n, k: RES[n][k] if n in RES else None
VE = [('Plan sin tope de la versión 11', 343079, 'H_v11_INF', 'Dietas factibles, chacinados a USD 3,30 en lugar de 5,00 y administración proporcional'), ('Plan de USD 175.000 de la versión 11', 332216, 'H_v11_C175', 'Las mismas correcciones'),
      ('Pedidos con producción propia de la versión 12', 276773, 'H_v12_P_inf', 'Chacinados por producto y tope de mercado'), ('Local propio de la versión 12', 219030, 'H_v12_L_inf', 'Costo del local'),
      ('Pedidos con producto comprado de la versión 12', 325444, 'H_v12_X_inf', 'Sin la compra de pollo y cerdo a terceros'), ('Plan de referencia de la versión 12', 302518, 'H_v12_GX75', 'Sin la compra queda el plan base'),
      ('Plan base de la versión 12', 107165, 'H_v12_B10', 'Sin cambio'), ('Proyecto maestro de la versión 13, sin tope', None, 'A', 'Escala recuperada y restricciones resueltas'), ('Implementación recomendada de la versión 13', None, REC, 'La misma escala con menos efectivo externo')]
i = 4
for n, inf, k, ex in VE:
    if k in RES: filas(ws, i, [[n, inf, round(g(k, 'aporte')), g(k, 'aporte')/495000.0, round(g(k, 'ext')), 'Sí' if g(k, 'propia') else 'No', ex]], {4: '0.0%'}); i += 1
i += 1; ws.cell(i, 1, 'Puente entre versiones (aporte anual en régimen, planes reoptimizados)').font = NB; i += 1; cab(ws, i, ['Paso', 'Aporte', 'Diferencia', 'Causa']); i += 1
PU = [('Versión 11, plan sin tope', 343079, 'Punto de partida'), ('Con las correcciones técnicas y las condiciones comerciales de la versión 11', 337333, 'Corrección técnica necesaria'), ('Versión 12, local propio con chacinados a 3,30, mercado de 5.000 y tope porcino', 219030, 'Precio de chacinados, mercado, escala animal y su interacción'),
      ('Versión 12, pedidos con producción propia', 276773, 'Cambio de canal'), ('Versión 12, con compra y reventa', 325444, 'Negocio de reventa, ahora eliminado'), ('Versión 13 con mercado de 5.000, 2 ha de tilapia, chacinados por producto y errores de arranque corregidos', g('A_m50', 'aporte'), 'Deficiencias del optimizador, superficie de tilapia y precios'),
      ('Versión 13 con mercado de 7.650', g('A_m765', 'aporte'), 'Mercado'), ('Versión 13, proyecto maestro (mercado regional y granja porcina comercial)', g('A', 'aporte'), 'Mercado y escala animal'), ('Versión 13, implementación recomendada', g(REC, 'aporte'), 'Restricción financiera elegida'),
      ('Versión 13 con una plataforma más de galpones', g('A_t10', 'aporte'), 'Superficie de granjas pendiente de ubicar')]
for k, (n, v, c) in enumerate(PU):
    if v is None: continue
    ws.cell(i, 1, n); ws.cell(i, 2, round(v)).number_format = NUM; ws.cell(i, 4, c)
    if k: ws.cell(i, 3, f'=B{i}-B{i-1}').number_format = NUM
    i += 1
ws.cell(i+1, 1, 'Dentro de la caída de la versión 11 a la 12 en local propio (118.303), las corridas separadas dan: precio de chacinados 38.437, tope porcino 39.641, mercado 2.123 y 38.102 de efecto conjunto.')
anchos(ws, [84, 18, 16, 12, 16, 16, 70])
# ---------------- Estrés
ws = wb.create_sheet('Estrés'); ws['A1'] = 'Escenario de estrés del proyecto maestro'; ws['A1'].font = NB; cab(ws, 3, ['Caso', 'Aporte anual', 'Cobertura', 'Flujo monetario', 'Efectivo externo', 'Diferencia con el proyecto maestro', 'Lectura']); i = 4; base = FILA.get('A')
LE = dict(C_precio='Plan fijo', C_p95='Plan fijo', C_p90='Plan fijo', C_costo='Plan fijo', C_dem='Plan fijo: el producto sin vender se pierde', C_agua='El balance hídrico deja de cerrar: ver hoja Agua', C_cana='Plan fijo', C_ref='Plan fijo', C_con='Plan fijo', C_pago='Contabilidad económica',
          C_canal2='Plan fijo', C_fijo='Plan fijo', C_reopt='Lo que convendría construir si todo esto se supiera de antemano', S_precio='Plan rediseñado', S_precio90='Plan rediseñado', S_dem='Plan rediseñado', S_costo='Plan rediseñado', S_ref='Plan rediseñado', S_con='Plan rediseñado')
for n in ['A', 'C_p95', 'C_p90', 'C_precio', 'S_precio90', 'S_precio', 'C_costo', 'S_costo', 'C_dem', 'S_dem', 'C_canal2', 'C_cana', 'C_agua', 'C_pago', 'C_ref', 'S_ref', 'C_con', 'S_con', 'C_fijo', 'C_reopt', 'A_sincek', 'A_m765', 'A_m50']:
    if n in RES:
        r = RES[n]; filas(ws, i, [[NOM.get(n, n), round(r['aporte']), r['aporte']/495000.0, round(r['caja']), round(r['ext']), None, LE.get(n, 'Plan rediseñado' if n != 'A' else '')]], {3: '0.0%'})
        if n != 'A': ws.cell(i, 6, f'=B{i}-$B$4').number_format = NUM
        if n == 'C_agua': ws.cell(i, 8, 'Faltante de agua (m³ por año)'); ws.cell(i, 9, r['agua_falta'])
        i += 1
i += 1; ws.cell(i, 1, 'Mecanismos de protección').font = NB
for k, t in enumerate(['Los galpones se construyen por bloques de 200 a 600 m². Cada bloque se decide con las ventas del anterior: el capital expuesto en cada paso es el del bloque.',
    'Los lotes de pollos se programan contra los pedidos de las seis semanas siguientes. El 85 % del costo del pollo es alimento y pollito, que no se compra si el lote no entra.',
    'El precio mínimo del pollo que sostiene el 60 % y el que anula el aporte están en la hoja Proyecto. Por debajo del primero se frena la ampliación; por debajo del segundo se achican los lotes.',
    'Caña curada, tilapia, queso, miel y cacao no dependen del precio del pollo. Con las carnes en precios de referencia, el plan rediseñado conserva esas líneas.',
    'La granja porcina comercial y el segundo nivel de destinos entran sólo con su condición cumplida.', 'Reserva de efectivo de seis semanas de alimento antes de transferir excedentes.'], 1): ws.cell(i + k, 1, t)
anchos(ws, [70, 14, 10, 14, 14, 16, 60, 26, 12])
# ---------------- Agua
ws = wb.create_sheet('Agua'); ws['A1'] = 'Balance hídrico mensual con almacenamiento, año de régimen (m³). El modelo exige que cierre.'; ws['A1'].font = NB; MES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']; ag = R['agua']
cab(ws, 3, ['Concepto'] + MES + ['Año']); i = 4; AN = {f['a']: f['n'] for f in R['fichas']}
for a, v in ag['por_actividad'].items():
    if sum(v) > 0: filas(ws, i, [[AN.get(a, a)] + v]); i += 1
filas(ws, i, [['Comunidad de 100 personas'] + [ag['comunidad']]*12]); i += 1; f1_, f2_ = 4, i - 1
ws.cell(i, 1, 'Demanda total').font = NB; ws.cell(i+1, 1, 'Oferta de pozos, albarrada y techos').font = NB; ws.cell(i+2, 1, 'Saldo del mes').font = NB; ws.cell(i+3, 1, 'Agua guardada al cierre del mes'); ws.cell(i+4, 1, 'Faltante')
for m_ in range(12):
    c = CL(2 + m_); ws.cell(i, 2 + m_, f'=SUM({c}{f1_}:{c}{f2_})').number_format = NUM; ws.cell(i+1, 2 + m_, ag['oferta'][m_]).number_format = NUM; ws.cell(i+2, 2 + m_, f'={c}{i+1}-{c}{i}').number_format = NUM; ws.cell(i+3, 2 + m_, ag['nivel'][m_]).number_format = NUM; ws.cell(i+4, 2 + m_, ag['falta'][m_]).number_format = NUM
for k in list(range(4, i + 3)) + [i + 4]: ws.cell(k, 14, f'=SUM(B{k}:M{k})').number_format = NUM
i += 6; ws.cell(i, 1, f"Capacidad de almacenamiento del plan: {ag['capacidad']:,} m³. El agua guardada descuenta la evaporación del reservorio.".replace(',', '.')); i += 2
ws.cell(i, 1, 'Estanques de tilapia: nivel al cierre de cada mes (m), con 1,8 m de hondo, lluvia, escorrentía de 6,3 ha medidas, evaporación e infiltración de 2 mm por día').font = NB; i += 1; filas(ws, i, [['Nivel'] + ag['estanque_nivel']], {j: '0.00' for j in range(2, 14)}); i += 2
ws.cell(i, 1, 'Nivel mínimo de los estanques sin reposición, según infiltración (filas, mm por día) y coeficiente de escorrentía (columnas)').font = NB; i += 1; cab(ws, i, ['Infiltración', '0,15', '0,25', '0,35', 'Reposición de seca para mantener 1,0 m (m³ por mes, 2 ha)'])
filas(ws, i+1, [[1, 1.14, 1.20, 1.23, 0], [2, 0.64, 0.98, 1.04, 100], [3, -0.29, 0.54, 0.83, 800], [4, -1.24, -0.38, 0.44, 1700], [5, -2.18, -1.32, -0.47, 2700]]); i += 7
for k, t in enumerate(['Lluvia sobre 2 ha de espejo: 24.840 m³ por año. Evaporación: 25.420 m³. Escorrentía de la cuenca medida con coeficiente 0,25: 19.560 m³. Infiltración a 2 mm por día: 14.600 m³.',
    'Control dimensional: 5 mm por día sobre 2 ha son 100 m³ por día. Con 2 mm de infiltración el estanque baja 0,8 m en la seca sin bombear. Con más de 3 mm hay que impermeabilizar: arcilla compactada, unos USD 22.000, o geomembrana, unos USD 99.000 a USD 4,5 por m² (hipótesis).',
    'Reposición no es recambio: los estanques trabajan con agua verde y recambio mínimo; el agua que sale se usa para regar. Volumen almacenado: 36.000 m³.',
    'Lluvia media mensual de Jipijapa (clase F), evapotranspiración (G), infiltración (G hasta la prueba), caudal de pozos (G hasta la prueba de bombeo), cuenca de 6,3 ha medida sobre el relieve de 1 m del bloque norte (A).'], 0): ws.cell(i + k, 1, t)
anchos(ws, [64] + [9]*13)
# ---------------- Dietas, corridas, pruebas, parámetros, fuentes
ws = wb.create_sheet('Dietas'); ws['A1'] = 'Dietas de tilapia y de lechería con el mismo método de mínimo costo y requerimientos obligatorios. Las de pollos y cerdos siguen como en la versión 12.'; ws['A1'].font = NB
cab(ws, 3, ['Etapa', 'Maíz %', 'Torta de soya %', 'Polvillo %', 'Aceite %', 'Núcleo %', 'Carbonato %', 'Proteína lograda %', 'USD por kg'])
DN = dict(tilapia_inicio='Tilapia inicio (32 % de proteína)', tilapia_engorde='Tilapia engorde (28 %)', vaca_concentrado='Concentrado de vaca en ordeño (16 %)', ternero_iniciador='Iniciador de terneros (18 %)')
filas(ws, 4, [[DN.get(k, k)] + [round(v['mezcla'].get(q, 0), 1) for q in ('maiz', 'soya', 'polvillo', 'aceite', 'nucleo', 'carbonato')] + [round(v['pb'], 1), round(v['costo'], 3)] for k, v in R['dietas'].items() if 'costo' in v], {9: '0.000'})
for k, t in enumerate(['Sistema elegido para tilapia: balanceado extruido comprado durante los dos primeros ciclos. La mezcla propia cuesta USD 0,60 a 0,66 por kg en ingredientes, pero sale en harina o pélet que se hunde; se prueba con comederos antes de reemplazar el comprado.',
    'Sistema elegido para lechería: pasto de corte y silvopastura, reserva de forraje de julio a noviembre y concentrado propio de USD 0,46 por kg en el ordeño. Terneros con iniciador propio.', 'Ingredientes: maíz al centro de la banda oficial (C); soya, núcleo, polvillo y carbonato como hipótesis (G).'], 9): ws.cell(k, 1, t)
anchos(ws, [44] + [12]*8)
ws = wb.create_sheet('Corridas'); cab(ws, 1, ['Clave', 'Plan', 'Tipo', 'Objetivo', 'Tope pedido', 'Efectivo externo medido', 'Aporte', 'Mejor valor del optimizador', 'Mejor cota', 'Brecha', 'Nodos', 'Tiempo (s)', 'Estado del solucionador', 'Pruebas'])
for i, (n, r) in enumerate(sorted(RES.items()), 2):
    sp = r['spec']; tipo = 'Valuación de un plan dado' if sp.get('plan') else 'Optimización entera mixta (HiGHS)'
    filas(ws, i, [[n, NOM.get(n, n), tipo, sp.get('obj', 'van') if not sp.get('plan') else '', sp.get('K'), round(r['ext']), round(r['aporte']), r['objetivo'], r['cota'], r['brecha'], r['nodos'], r['seg'], r['mensaje'] or '', '; '.join(r['pruebas'][:2]) or 'Sin observaciones']], {10: '0.00%'})
k = len(RES) + 3
for n in D['sinplan']: ws.cell(k, 1, n); ws.cell(k, 13, 'Sin solución factible en el tiempo dado: no demuestra que no exista'); k += 1
ws.cell(k+1, 1, 'Las brechas indican la distancia entre el mejor plan hallado y la cota del solucionador en el problema lineal entero. El plan se redondea y se mide después mes a mes; el máximo absoluto no está demostrado.')
anchos(ws, [14, 60, 30, 10, 12, 14, 12, 16, 14, 9, 8, 9, 40, 50]); ws.freeze_panes = 'A2'
ws = wb.create_sheet('Pruebas'); ws['A1'] = 'Salida de tests13.py'; ws['A1'].font = NB
try:
    for i, l in enumerate(open('/home/claude/v13/tests13.log').read().splitlines(), 3): ws.cell(i, 1, l[:400])
except Exception: ws['A3'] = 'Sin registro'
anchos(ws, [200])
ws = wb.create_sheet('Parámetros'); ws['A1'] = 'Parámetros nuevos o cambiados en la versión 13. Los 930 heredados están en params12.csv, dentro del archivo de código.'; ws['A1'].font = NB; cab(ws, 3, ['Parámetro', 'Valor', 'Unidad', 'Clase', 'Fuente o criterio'])
PA = [('Mercado total de diseño', 12500, 'consumidores equivalentes', 'G', '8,6 % de los 145.626 habitantes de Jipijapa, Paján y Puerto López (censo de 2022)'), ('Nivel A', 7650, 'consumidores', 'G', 'Referencia de la versión 11; 6,4 % de Jipijapa y Paján'), ('Nivel B', 4850, 'consumidores', 'G', 'Canal 30 % más caro'),
      ('Curva del nivel A', '1.500; 3.500; 5.500; 7.650', 'por año desde 2027', 'G', 'Hipótesis de crecimiento comercial'), ('Curva del nivel B', '0; 0; 1.500; 3.000; 4.850', 'por año desde 2027', 'G', 'Empieza con el nivel A cubierto'),
      ('Chorizo artesanal', 5.00, 'USD por libra', 'E', 'Relevado de la Orden'), ('Longaniza', 2.50, 'USD por libra', 'E', 'Mercado Central de Portoviejo, octubre de 2026'), ('Chorizo tipo cuencano', 2.25, 'USD por libra', 'E', 'Comercios de Guayaquil, 2,00 a 2,50'),
      ('Compra de chacinados por consumidor', '0,7; 0,9; 0,4', 'kg por año', 'G', 'Artesanal, longaniza y cuencano'), ('Maní en cáscara', 3086, 'libras por ha', 'D', '1.400 kg por ha'), ('Rinde de maní procesado', 0.65, 'fracción', 'D', ''),
      ('Tilapia', 2.0, 'ha de espejo', 'Diseño', 'Escala original de la versión 7'), ('Reposición de estanques', 250, 'm³ por ha y mes seco', 'G', 'Con infiltración de 2 mm por día'), ('Obra adicional de estanques', 6000, 'USD por ha', 'G', 'Profundidad de 1,8 m, toma y vertedero'),
      ('Cuenca del bajo', 6.3, 'ha', 'A', 'Relieve de 1 m del bloque norte'), ('Coeficiente de escorrentía', 0.25, '', 'G', 'Rango 0,15 a 0,35'), ('Reservorio', 6000, 'm³ por módulo', 'G', 'USD 20.000; 4.300 m³ útiles'), ('Cosecha de techos', 2000, 'm³', 'G', 'USD 13.400 con cisterna'),
      ('Segundo sitio de granjas', 30000, 'USD', 'G', 'Plataforma, camino, agua, cerco y energía; 1.600 m² de techo'), ('Granja porcina comercial desde', 2029, 'año', 'Condición', 'Evaluación de barreras de Agrocalidad'), ('Tope junto a los pollos', '10 madres y 110 cerdos', '', 'C', 'Resolución 0287, traspatio comercial'),
      ('Escala mínima porcina', 100, 'cerdos por año', 'G', 'Antes 300'), ('Huerta, gallinas y colmenas mínimas', '0,23 ha; 100 aves; 50 colmenas', '', 'Decisión', 'Alimentos propios aprobados'), ('Café y cacao', '1 ha desde 2028; 1,75 ha desde 2031', '', 'Decisión', 'Escalas aprobadas'),
      ('Galpón con construcción propia', 45, 'USD por m²', 'G', 'Variante; el relevado es USD 70')]
filas(ws, 4, PA); anchos(ws, [44, 28, 26, 10, 80])
ws = wb.create_sheet('Fuentes'); cab(ws, 1, ['Tema', 'Fuente', 'Dato usado', 'Clase'])
filas(ws, 2, [('Población', 'Censo de 2022 por citypopulation.de y Wikipedia', 'Jipijapa 78.117; Paján 41.879 (ciudad 7.686); Puerto López 25.630 (ciudad 12.598)', 'C'), ('Granjas porcinas', 'Resolución 0287 de Agrocalidad, 13/11/2024', 'Categorías y distancia de 3 km con excepción por barreras', 'C'),
              ('Granjas porcinas, norma anterior', 'Texto unificado de legislación secundaria del MAG, libro II (FAOLEX ecu165574)', '3 km a centro poblado y 5 km a otra granja porcina; 20 m entre galpones', 'C'), ('Granjas avícolas', 'Texto unificado del MAG, libro II (FAOLEX ecu165553) y reglamento de 1995 (ecu5500)', '4 km entre granjas de engorde; 20 m entre galpones', 'C'),
              ('Registro de granjas', 'Portal gob.ec, trámites de Agrocalidad', 'Certificados sin costo con asesor veterinario autorizado', 'C'), ('Albarradas con geomembrana', 'Términos de referencia de Ayuda en Acción, Santa Elena, julio de 2026', 'Reservorio de 650 m³ con geomembrana como obra tipo', 'F'),
              ('Geomembrana', 'SINAPI Brasil, mayo de 2026', 'PEAD de 0,8 mm a R$ 21,42 por m²; se usa USD 4,5 instalado como hipótesis', 'F'), ('Precios, clima, nutrición y trámites', 'Fuentes de la versión 12', 'Sin cambio', ''), ('Decisiones', 'Mensaje de la Orden del 11/12/2026, versión 13', 'Producción propia, escala, mercado y cierre', 'Decisión')])
anchos(ws, [30, 70, 80, 10])
for w in wb.worksheets:
    for row in w.iter_rows():
        for c in row:
            if c.font is None or c.font.name != 'Arial': c.font = F(bold=c.font.bold if c.font else False, color=c.font.color if c.font else None)
os.makedirs('/home/claude/out', exist_ok=True); wb.save('/home/claude/out/SSEE modelo financiero v13.xlsx'); print('xlsx ok', len(wb.worksheets), 'hojas')
