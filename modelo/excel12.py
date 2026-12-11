# -*- coding: utf-8 -*-
import json, glob, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL
from nombres12 import nombre, riesgo, f0
D = '/home/claude/v12/'; RR = {}
for f in glob.glob(D + 'r/*.json'):
    r = json.load(open(f)); RR[r['nombre']] = r
FR = json.load(open(D + 'front12.json')); RF = json.load(open(D + 'ref12.json')); AN = json.load(open(D + 'analisis12.json')); PB = json.load(open(D + 'params12.json'))
REC = 'GX_75_X_45_B_20'
wb = Workbook(); F = lambda **k: Font(**{**dict(name='Arial', size=10), **k}); H = PatternFill('solid', fgColor='DDE6EE'); AZ = F(color='0000FF'); NB = F(bold=True); NUM = '#,##0;[Red]-#,##0'
def cab(ws, fila, cols):
    for j, c in enumerate(cols, 1):
        x = ws.cell(fila, j, c); x.font = NB; x.fill = H; x.alignment = Alignment(wrap_text=True, vertical='top')
def anchos(ws, w):
    for j, a in enumerate(w, 1): ws.column_dimensions[CL(j)].width = a
def filas(ws, f0_, datos, fmt=None):
    for i, fila in enumerate(datos, f0_):
        for j, v in enumerate(fila, 1):
            c = ws.cell(i, j, v)
            if fmt and j in fmt: c.number_format = fmt[j]
            elif isinstance(v, (int, float)) and not isinstance(v, bool): c.number_format = NUM if abs(v) >= 100 else '0.00'
    return f0_ + len(datos)
def tope(r): return 'Sin tope' if r['spec'].get('K') is None else f0(r['spec']['K'])
ws = wb.active; ws.title = 'Leeme'
for i, t in enumerate(['Modelo financiero de la versión 12 · Seminario de Pedro Pablo Gómez · 11/12/2026',
    'Los valores por año y por mes salen del modelo v12 (v12.py, corre12.py, crece12.py, post12.py, analisis12.py, base12.py). Cada corrida se ejecutó en un proceso propio.',
    'Totales, acumulados, coberturas, valor actual, tasa de retorno, costo de financiación, costos de canal, márgenes de chacinados y dimensionamiento del piloto son fórmulas. Celdas en azul: supuestos editables.',
    'Esta planilla no recalcula el plan productivo. Para eso: python3 corre12.py lista.jsonl carpeta; python3 post12.py; python3 excel12.py.',
    'Escenario central: precio local relevado por la Orden para pollo y cerdo, chacinados a USD 3,30 la libra (mezcla de longaniza y chorizo artesanal), mercado de 5.000 consumidores equivalentes, columna técnica central,',
    'granja porcina dentro de la categoría de traspatio comercial de la Resolución 0287, dietas que cumplen los requerimientos, administración proporcional a los jornales y 2027 como año de pruebas sin bloque comercial.',
    'Aporte: flujo monetario más alimento propio que el seminario deja de comprar. El ahorro alimentario no es efectivo. Régimen: promedio de 2042 a 2051. Decisiones de inversión hasta 2040.',
    'Efectivo externo: déficit máximo de la caja mensual acumulada en 240 meses, con capital de trabajo.',
    'Clases de certidumbre: A medición directa, B cotización formal, C fuente oficial, D referencia técnica, E precio comercial publicado o relevado, F referencia histórica o indirecta, G hipótesis.',
    'Plan de referencia de las hojas de flujo: ' + nombre(RR[REC]) + ', tope de USD 75.000.'], 1): ws.cell(i, 1, t).font = NB if i == 1 else F()
anchos(ws, [190])
# ---------------- Alternativas
ws = wb.create_sheet('Alternativas'); ws['A1'] = 'Gasto anual del seminario (USD)'; ws['B1'] = 495000; ws['B1'].font = AZ
cols = ['Alternativa', 'Tope pedido', 'Flujo monetario anual', 'Ahorro alimentario', 'Aporte total', 'Cobertura total', 'Cobertura en dinero', 'Efectivo externo', 'Aportes externos brutos hasta el mes de máxima necesidad', 'Mes de máxima necesidad', 'Meses con caja acumulada negativa',
        'Empleo remunerado (puestos)', 'Jornales totales', 'Primer flujo anual positivo', 'Primer excedente transferible', 'Año en que pasa el 60 %', 'Maduración', 'Aporte acumulado 3 años', 'Aporte acumulado 5 años', 'Aporte acumulado 10 años', 'Valor actual del aporte al 10 %',
        'Aporte con todo el trabajo valuado', 'Método', 'Brecha del optimizador', 'Riesgo', 'Clave']
cab(ws, 3, cols)
SEL = ['B_5', 'B_10', 'B_20', 'B_inf', 'B_ng', 'B_ag', 'B_ngag', 'B_mo50'] + sorted({v for o in ('aporte', 'van', 'ac5') for v in FR['front']['X'][o].values() if v} | {v for o in ('aporte', 'van', 'ac5') for v in FR['front']['P'][o].values() if v} | {v for v in FR['front']['L']['aporte'].values() if v}, key=lambda n: RR[n]['ext'])
SEL += [n for n in ('X_emp90', 'P_emp90', 'X_emp75', 'P_emp75', 'M_inf', 'MX_inf', 'X_m25', 'X_m765', 'X_m150', 'P_m25', 'P_m765', 'P_m150', 'X_ch50', 'X_ch25', 'X_ch20', 'P_ch50', 'P_ch20', 'X_pollo140', 'X_polloref', 'P_polloref', 'X_ref', 'P_ref', 'L_ref', 'X_con', 'P_con', 'L_con', 'X_opt', 'P_opt',
                           'X_mo50', 'P_mo50', 'X_ng', 'P_ng', 'P_ag', 'X_adm2', 'P_adm2', 'X_f20', 'P_f20', 'X_f30', 'X_pm130', 'P_mort', 'P_sinpiloto', 'P_cerdocom', 'L_cerdocom', 'L_ch50_m765_cc', 'P_ch50_m150_cc', 'X_m765_40', 'X_m25_40') if n in RR and not RR[n].get('noviable')]
seen = set(); SEL = [n for n in SEL if n in RR and not (n in seen or seen.add(n))]
i = 4; FILA = {}
for n in SEL:
    r = RR[n]; g = (r.get('milp') or {}).get('brecha')
    fila = [nombre(r), tope(r), round(r['caja']), round(r['evitado']), None, None, None, round(r['ext']), round(r['bruto']), r['mes_ext'], r['meses_neg'], round(r['emp'], 1), round(r['jor']), r['primer_flujo'], r['primer_transferible'], r['anio60'], r['madura'], round(r['ac3']), round(r['ac5']), round(r['ac10']),
            round(r['van']), round(r['econ']), 'Reinversión medida mes a mes' if r['spec'].get('metodo') else 'Optimizador entero mixto', g, riesgo(r), n]
    for j, v in enumerate(fila, 1): ws.cell(i, j, v).font = F()
    ws.cell(i, 5, f'=C{i}+D{i}'); ws.cell(i, 6, f'=E{i}/$B$1'); ws.cell(i, 7, f'=C{i}/$B$1')
    for j in (6, 7, 24): ws.cell(i, j).number_format = '0.0%'
    for j in (3, 4, 5, 8, 9, 13, 18, 19, 20, 21, 22): ws.cell(i, j).number_format = NUM
    FILA[n] = i; i += 1
anchos(ws, [70, 12] + [14]*20 + [30, 10, 70, 22]); ws.freeze_panes = 'B4'
# ---------------- Fronteras
ws = wb.create_sheet('Fronteras'); ws['A1'] = 'Mejor plan medido para cada tope de efectivo externo, por familia y por objetivo. Cada frontera usa un solo objetivo; un plan factible con un tope sigue siéndolo con un tope mayor.'; ws['A1'].font = NB
FN = dict(B='Plan base', P='Pedidos con producción propia', X='Pedidos con producto comprado y propio', L='Local propio con producción propia'); ON = dict(aporte='Máximo aporte anual', caja='Máximo flujo monetario', van='Máximo valor actual', ac5='Máximo aporte acumulado a cinco años', empleo='Máximo empleo remunerado', anio60='Menor tiempo hasta el 60 %')
cab(ws, 3, ['Familia', 'Objetivo', 'Tope', 'Efectivo usado', 'Aporte anual', 'Cobertura', 'Flujo monetario', 'Valor actual', 'Aporte acumulado 5 años', 'Empleo', 'Año del 60 %', 'Beneficio por cada USD 1.000 adicionales de tope', 'Clave']); i = 4
for f in ('B', 'P', 'X', 'L'):
    for o in ('aporte', 'caja', 'van', 'ac5', 'empleo', 'anio60'):
        ant = None
        for c in ['0', '5', '10', '15', '20', '25', '30', '40', '50', '60', '75', '90', '100', '125', '150', '160', '175', '200', '250', '300', '400', 'inf']:
            n = FR['front'][f][o].get(c); ws.cell(i, 1, FN[f]); ws.cell(i, 2, ON[o]); ws.cell(i, 3, 'Sin tope' if c == 'inf' else int(c)*1000)
            if n:
                r = RR[n]
                for j, v in enumerate([round(r['ext']), round(r['aporte']), r['aporte']/495000.0, round(r['caja']), round(r['van']), round(r['ac5']), round(r['emp'], 1), r['anio60']], 4): ws.cell(i, j, v)
                met = dict(aporte=5, caja=7, van=8, ac5=9, empleo=10).get(o)
                if ant and met and c != 'inf': ws.cell(i, 12, f'=({CL(met)}{i}-{CL(met)}{ant})/((C{i}-C{ant})/1000)').number_format = '#,##0.0'
                ws.cell(i, 13, n); ws.cell(i, 6).number_format = '0.0%'
                for j in (3, 4, 5, 7, 8, 9): ws.cell(i, j).number_format = NUM
                if c != 'inf': ant = i
            else: ws.cell(i, 4, 'Sin plan encontrado')
            i += 1
anchos(ws, [40, 36, 12, 14, 14, 10, 14, 14, 16, 9, 10, 18, 24]); ws.freeze_panes = 'A4'; ws.auto_filter.ref = f'A3:M{i-1}'
# ---------------- Flujo anual y mensual del plan de referencia
r = RR[REC]; X = RF[REC]; R = X['R']; ny = len(R['ventas'])
ws = wb.create_sheet('Flujo anual'); ws['A1'] = nombre(r) + ' · tope de USD 75.000 · flujo anual'; ws['A1'].font = NB
ws['A2'] = 'Gasto anual del seminario'; ws['B2'] = '=Alternativas!B1'; ws['A3'] = 'Tasa de descuento'; ws['B3'] = 0.10; ws['B3'].font = AZ; ws['B3'].number_format = '0%'; ws['A4'] = 'Jornal para valuar el trabajo de la Orden'; ws['B4'] = 25; ws['B4'].font = AZ
cab(ws, 6, ['Concepto'] + [2027 + y for y in range(ny)])
for i, (n, q) in enumerate([('Ventas', 'ventas'), ('Insumos, compras y costos directos', 'costos'), ('Trabajo contratado', 'mo_contratada'), ('Estructura', 'estructura'), ('Administración remunerada', 'coord'), ('Inversión con capital de trabajo', 'inversion'), ('Reposiciones', 'reposicion'),
                            ('Ahorro alimentario (no es efectivo)', 'evitado'), ('Jornales totales', 'jornales'), ('Jornales remunerados', 'jor_contratados')], 7):
    ws.cell(i, 1, n)
    for y in range(ny): ws.cell(i, 2 + y, R[q][y]).number_format = NUM
ult = CL(1 + ny)
for i, n in enumerate(['Flujo monetario de la explotación', 'Aporte al seminario (flujo más ahorro alimentario)', 'Aporte con todo el trabajo valuado', 'Flujo monetario acumulado', 'Excedente transferible al seminario sin volver a endeudarse', 'Aporte acumulado', 'Cobertura total del gasto', 'Cobertura en dinero'], 18):
    ws.cell(i, 1, n).font = NB
    for y in range(ny):
        c = CL(2 + y); p = CL(1 + y)
        v = {18: f'={c}7-{c}8-{c}9-{c}10-{c}11-{c}12-{c}13', 19: f'={c}18+{c}14', 20: f'={c}19-({c}15-{c}16)*$B$4', 21: f'={c}18' if y == 0 else f'={p}21+{c}18', 22: f'=MAX(0,MIN({c}18,{c}21))', 23: f'={c}19' if y == 0 else f'={p}23+{c}19', 24: f'={c}19/$B$2', 25: f'={c}18/$B$2'}[i]
        x = ws.cell(i, 2 + y, v); x.number_format = '0.0%' if i >= 24 else NUM
for i, (n, fm, nf) in enumerate([('Valor actual del aporte', f'=B19+NPV($B$3,C19:{ult}19)', NUM), ('Valor actual del flujo monetario', f'=B18+NPV($B$3,C18:{ult}18)', NUM), ('Tasa interna de retorno del flujo monetario', f'=IRR(B18:{ult}18)', '0.0%'), ('Déficit máximo acumulado, base anual', f'=-MIN(0,MIN(B21:{ult}21))', NUM),
                                 ('Aporte medio de 2042 a 2051', f'=AVERAGE(Q19:{ult}19)', NUM), ('Cobertura media de 2042 a 2051', '=B32/B2', '0.0%'), ('Flujo monetario medio de 2042 a 2051', f'=AVERAGE(Q18:{ult}18)', NUM), ('Aporte acumulado de 2027 a 2031', '=SUM(B19:F19)', NUM), ('Aporte acumulado de 2027 a 2036', '=SUM(B19:K19)', NUM),
                                 ('Excedente transferible acumulado de 2027 a 2036', '=SUM(B22:K22)', NUM)], 28):
    ws.cell(i, 1, n).font = NB; ws.cell(i, 2, fm).number_format = nf
anchos(ws, [56] + [11]*ny); ws.freeze_panes = 'B7'
ws = wb.create_sheet('Flujo mensual'); ws['A1'] = nombre(r) + ' · caja mensual de la explotación con capital de trabajo, 240 meses desde enero de 2027'; ws['A1'].font = NB
ws['F3'] = 'Tasa anual de financiación (hipótesis)'; ws['G3'] = 0.12; ws['G3'].font = AZ; ws['G3'].number_format = '0%'; ws['F4'] = 'Efectivo mínimo de seguridad (hipótesis)'; ws['G4'] = 5000; ws['G4'].font = AZ
cab(ws, 3, ['Mes', 'Año', 'Flujo monetario del mes', 'Acumulado']); m = r['mensual']; fin = 3 + len(m)
for i, v in enumerate(m):
    f = 4 + i; ws.cell(f, 1, i + 1); ws.cell(f, 2, 2027 + i // 12); ws.cell(f, 3, v).number_format = NUM; ws.cell(f, 4, f'=C{f}' if i == 0 else f'=D{f-1}+C{f}').number_format = NUM
for i, (n, fm) in enumerate([('Efectivo externo: déficit máximo acumulado', f'=-MIN(0,MIN(D4:D{fin}))'), ('Mes de máxima necesidad', f'=MATCH(MIN(D4:D{fin}),D4:D{fin},0)'), ('Meses con caja acumulada negativa', f'=COUNTIF(D4:D{fin},"<0")'),
                             ('Último mes con caja acumulada negativa', f'=SUMPRODUCT(MAX((D4:D{fin}<0)*A4:A{fin}))'), ('Aportes externos brutos hasta el mes de máxima necesidad', f'=-SUMPRODUCT((A4:A{fin}<=G7)*(C4:C{fin}<0)*C4:C{fin})'),
                             ('Costo de financiación del saldo negativo en todo el período', f'=-SUMPRODUCT((D4:D{fin}<0)*D4:D{fin})*G3/12'), ('Efectivo externo con el mínimo de seguridad', '=G6+G4')], 6):
    ws.cell(i, 6, n); ws.cell(i, 7, fm).number_format = '#,##0'
ws['F14'] = 'Calendario: inversiones y capital de trabajo en el primer trimestre de cada año; granos en sus meses de siembra; ventas y demás costos parejos por mes; 2027 arranca en abril.'
anchos(ws, [8, 8, 22, 16, 3, 60, 14])
# ---------------- Inversiones y ruta
ws = wb.create_sheet('Inversiones'); ws['A1'] = nombre(r) + ' · inversión por línea y por año, con capital de trabajo y sin reposiciones'; ws['A1'].font = NB
cab(ws, 3, ['Línea'] + [2027 + y for y in range(len(X['wc']))] + ['Total']); i = 4; nd = len(X['wc'])
for c, v in X['inv'].items():
    ws.cell(i, 1, c)
    for y in range(nd): ws.cell(i, 2 + y, v[y]).number_format = '#,##0'
    ws.cell(i, 2 + nd, f'=SUM(B{i}:{CL(1+nd)}{i})').number_format = '#,##0'; i += 1
ws.cell(i, 1, 'Total').font = NB
for j in range(2, 3 + nd): ws.cell(i, j, f'=SUM({CL(j)}4:{CL(j)}{i-1})').number_format = '#,##0'
i += 1; ws.cell(i, 1, 'De ese total, capital de trabajo')
for y in range(nd): ws.cell(i, 2 + y, X['wc'][y]).number_format = '#,##0'
i += 2; ws.cell(i, 1, 'Ruta de crecimiento (niveles al cierre de cada año)').font = NB; i += 1
RU = dict(PD='Consumidores atendidos por pedidos (miles)', PV='Consumidores atendidos en local (miles)', POX='Pollo comprado (lotes de 171 kg por año)', POC='Pollos propios (lotes de 100 por año)', CEX='Cerdos comprados (decenas por año)', CEC='Cerdos propios (decenas por año)', CHA='Chacinados (t por año)',
          LEC='Lechones para la venta (decenas por año)', QUE='Queso (lotes de 10.000 litros)', PRE='Cañas curadas (miles por año)', TIL='Estanques (ha)')
for a, n in RU.items():
    if a in X['ruta']:
        ws.cell(i, 1, n)
        for y in range(nd): ws.cell(i, 2 + y, X['ruta'][a][y])
        i += 1
i += 1; ws.cell(i, 1, 'Año de cada inversión fija').font = NB; i += 1
for q, v in list(r['fix'].items()) + list(r['wat'].items()):
    if v is not None: ws.cell(i, 1, q); ws.cell(i, 2, v); i += 1
anchos(ws, [56] + [10]*(nd+1))
# ---------------- Sensibilidad con precios independientes
ws = wb.create_sheet('Sensibilidad'); ws['A1'] = 'Aporte anual en régimen del mismo plan con un cambio por vez (el plan no se reoptimiza)'; ws['A1'].font = NB
SN = dict(base='Base', pollo_140='Pollo a USD 1,40 la libra (mercados de Guayaquil)', pollo_ref='Pollo a USD 1,25 (referencia de ciudad)', cerdo_ref='Cerdo a USD 1,90', chac_500='Chacinados a USD 5,00 (relevado de la Orden)', chac_250='Chacinados a USD 2,50 (longaniza en Portoviejo)', chac_200='Chacinados a USD 2,00',
          todo_ref='Pollo, cerdo y chacinados a referencia', canal_x2='Canal por pedidos al doble', canal_x3='Canal por pedidos al triple', adm_x2='Administración al doble', mortalidad='5 % menos de pollo por lote', pollo_mayor_130='Pollo mayorista a USD 1,30', maiz_techo='Maíz en el techo de la banda', jornal_30='Jornal a USD 30',
          precios_m10='Todos los precios 10 % más bajos', todo_pago='Todo el trabajo pagado')
ks = [k for k in RF if k in RR]; cab(ws, 3, ['Cambio'] + [nombre(RR[k]) + ' · tope ' + tope(RR[k]) for k in ks])
for i, (q, n) in enumerate(SN.items(), 4):
    ws.cell(i, 1, n)
    for j, k in enumerate(ks, 2):
        v = RF[k]['sens'].get(q)
        if v is not None: ws.cell(i, j, round(v)).number_format = NUM
anchos(ws, [56] + [26]*len(ks)); ws.row_dimensions[3].height = 60
# ---------------- Canales
ws = wb.create_sheet('Canales'); ws['A1'] = 'Venta por pedidos: costo anual por cada 1.000 consumidores equivalentes'; ws['A1'].font = NB; p = AN['canales']
par = [('Personas por hogar', 4, 'F'), ('kg por consumidor y año', 42, 'G'), ('Minutos para tomar un pedido', 2, 'G'), ('Minutos para armar un pedido', 4, 'G'), ('Pedidos por punto comunitario', 40, 'G'), ('Puntos por recorrido', 6, 'G'), ('Entregas a domicilio por recorrido', 25, 'G'), ('km por recorrido', 80, 'G'),
       ('USD por km (combustible a USD 3,08 el galón, mantenimiento y desgaste)', 0.241, 'C y G'), ('Hielo por recorrido', 5, 'G'), ('Bolsa y etiqueta por pedido', 0.10, 'G'), ('Merma, devoluciones e incobrables sobre ventas', 0.03, 'G'), ('Ventas por cada 1.000 consumidores', 180300, 'G'),
       ('Jornales de captación por año', 52, 'G'), ('Jornales de facturación y cobranza por año', 26, 'G'), ('Comunicaciones por año', 300, 'G'), ('Jornal', 25, 'E'), ('Consumidores (miles)', 1, '')]
cab(ws, 3, ['Parámetro', 'Valor', 'Clase'])
for i, (n, v, c) in enumerate(par, 4): ws.cell(i, 1, n); x = ws.cell(i, 2, v); x.font = AZ; ws.cell(i, 3, c)
b = 4 + len(par) + 1; cab(ws, b, ['Concepto', 'Puntos comunitarios', 'Domicilio', 'Retiro en origen'])
fr = [('Pedidos por semana', '=B21*1000/B4', '=B21*1000/B4', '=B21*1000/B4'), ('Recorridos por semana', f'=ROUNDUP(B{b+1}/(B8*B9),0)', f'=ROUNDUP(C{b+1}/B10,0)', '=0'),
      ('Jornales de toma y armado', f'=B{b+1}*(B6+B7)/60/8*52', f'=C{b+1}*(B6+B7)/60/8*52', f'=D{b+1}*(B6+B7)/60/8*52'), ('Jornales de reparto', f'=B{b+2}*52', f'=C{b+2}*52', '=0'), ('Jornales de captación, facturación y cobranza', '=(B17+B18)*MAX(B21,0.25)', '=(B17+B18)*MAX(B21,0.25)', '=(B17+B18)*MAX(B21,0.25)'),
      ('Jornales totales', f'=SUM(B{b+3}:B{b+5})', f'=SUM(C{b+3}:C{b+5})', f'=SUM(D{b+3}:D{b+5})'), ('Recorridos: km, desgaste y hielo', f'=B{b+2}*52*(B11*B12+B13)', f'=C{b+2}*52*(B11*B12+B13)', '=0'), ('Bolsas y etiquetas', f'=B{b+1}*52*B14', f'=C{b+1}*52*B14', f'=D{b+1}*52*B14'),
      ('Merma, devoluciones e incobrables', '=B15*B16*B21', '=B15*B16*B21', '=B15*B16*B21'), ('Comunicaciones', '=B19', '=B19', '=B19'), ('Gasto en dinero', f'=SUM(B{b+7}:B{b+10})', f'=SUM(C{b+7}:C{b+10})', f'=SUM(D{b+7}:D{b+10})'),
      ('Costo total con todos los jornales pagos', f'=B{b+11}+B{b+6}*B20', f'=C{b+11}+C{b+6}*B20', f'=D{b+11}+D{b+6}*B20'), ('Costo por cada 1.000 consumidores', f'=B{b+12}/B21', f'=C{b+12}/B21', f'=D{b+12}/B21'), ('Costo por kg', f'=B{b+13}/(B5*1000)', f'=C{b+13}/(B5*1000)', f'=D{b+13}/(B5*1000)'),
      ('Costo por pedido', f'=B{b+12}/(B{b+1}*52)', f'=C{b+12}/(C{b+1}*52)', f'=D{b+12}/(D{b+1}*52)'), ('Puestos de trabajo', f'=B{b+6}/250', f'=C{b+6}/250', f'=D{b+6}/250')]
for i, fila in enumerate(fr, b + 1):
    for j, v in enumerate(fila, 1): ws.cell(i, j, v).number_format = '#,##0.00'
i = b + len(fr) + 3; ws.cell(i, 1, 'Rutas desde el seminario (distancia en línea recta por 1,4; clase G)').font = NB; cab(ws, i + 1, ['Destino', 'Población de referencia', 'km en línea recta', 'km por camino', 'km por viaje', 'Horas por viaje', 'USD por viaje', 'USD por pedido', 'USD por kg'])
filas(ws, i + 2, [[k.replace('_', ' '), v['poblacion'], round(v['recta'], 1), round(v['via'], 1), round(v['km_viaje']), round(v['horas'], 1), round(v['costo_viaje'], 1), round(v['por_pedido'], 2), round(v['por_kg'], 3)] for k, v in AN['rutas'].items()], {2: '#,##0', 9: '0.000'})
i += 9; ws.cell(i, 1, 'Costo máximo del canal por pedidos por cada 1.000 consumidores (interpolado entre corridas reoptimizadas, mercado de 5.000)').font = NB
c1 = RR['X_inf']['aporte']; c2 = RR['X_f20']['aporte']; base_c = 18147.0
for k, (n, obj) in enumerate([('Para 60 % con producto comprado y propio', 297000), ('Para 75 %', 371250), ('Para 90 %', 445500), ('Para 100 %', 495000)], 1):
    fct = 1 + (c1 - obj)/(c1 - c2); ws.cell(i + k, 1, n); ws.cell(i + k, 2, round(base_c*fct) if fct > 0 else 'No se alcanza ni con canal sin costo').number_format = '#,##0'
anchos(ws, [70, 20, 14, 16, 12, 14, 12, 12, 12])
# ---------------- Chacinados
ws = wb.create_sheet('Chacinados'); ws['A1'] = 'Chacinados por producto. Formulación y rendimiento: referencias técnicas generales (clase D). Insumos menores: hipótesis (G). Precios: relevados (E).'; ws['A1'].font = NB
ws['A2'] = 'Costo del cerdo propio en canal (USD por kg)'; ws['B2'] = round(AN['costos']['cerdo_propio'], 3); ws['B2'].font = AZ; ws['A3'] = 'Costo del cerdo comprado y faenado (USD por kg)'; ws['B3'] = round(AN['costos']['cerdo_comprado'], 3); ws['B3'].font = AZ
ws['D2'] = 'Costo del pollo propio (USD por kg)'; ws['E2'] = round(AN['costos']['pollo_propio'], 3); ws['E2'].font = AZ; ws['D3'] = 'Jornal'; ws['E3'] = 25; ws['E3'].font = AZ
cab(ws, 5, ['Producto', 'kg de canal por kg de producto', 'Insumos USD por kg (tripa, especias, envase, energía)', 'Jornales por kg', 'Vida útil a 4 °C (días)', 'Precio bajo USD por libra', 'Precio alto USD por libra', 'Fuente del precio', 'Costo en dinero por kg', 'Costo con jornal por kg',
            'Precio de empate USD por libra', 'Margen por kg a precio bajo', 'Margen por kg a precio alto', 'Costo con cerdo comprado', 'Capital de trabajo por kg', 'Requisito'])
for i, (n, v) in enumerate(AN['chacinados'].items(), 6):
    base = '$E$2' if 'pollo' in n else '$B$2'
    for j, x in enumerate([n, round(v['carne'], 3), v['insumos'], v['jor'], v['vida'], v['precio_bajo'], v['precio_alto'], v['fuente']], 1):
        c = ws.cell(i, j, x)
        if j in (2, 3, 4, 6, 7): c.font = AZ
    ws.cell(i, 9, f'=B{i}*{base}+C{i}'); ws.cell(i, 10, f'=I{i}+D{i}*$E$3'); ws.cell(i, 11, f'=J{i}/2.2046'); ws.cell(i, 12, f'=IF(F{i}="","",F{i}*2.2046-I{i})'); ws.cell(i, 13, f'=IF(G{i}="","",G{i}*2.2046-I{i})'); ws.cell(i, 14, f'=B{i}*$B$3+C{i}'); ws.cell(i, 15, f'=I{i}*MIN(E{i},7)/7*0.5'); ws.cell(i, 16, v['permiso'])
    for j in range(9, 16): ws.cell(i, j).number_format = '0.00'
i += 2; ws.cell(i, 1, 'Sala propia: inversión'); ws.cell(i, 2, 23000).font = AZ; ws.cell(i + 1, 1, 'Anualidad a 15 años y 10 %'); ws.cell(i + 1, 2, f'=-PMT(0.1,15,B{i})').number_format = '#,##0'
ws.cell(i + 2, 1, 'Precio del elaborador contratado (USD por kg)'); ws.cell(i + 2, 2, 1.0).font = AZ; ws.cell(i + 3, 1, 'kg por año desde los que conviene la sala propia'); ws.cell(i + 3, 2, f'=B{i+1}/B{i+2}').number_format = '#,##0'
anchos(ws, [32, 14, 18, 10, 10, 10, 10, 44, 12, 12, 12, 12, 12, 12, 12, 50]); ws.row_dimensions[5].height = 62
# ---------------- Dietas
ws = wb.create_sheet('Dietas'); ws['A1'] = 'Dietas de mínimo costo con requerimientos obligatorios (energía, proteína, lisina digestible, calcio, fibra y topes de inclusión)'; ws['A1'].font = NB
import subprocess
dj = json.loads(subprocess.run([sys.executable, '-c', "import sys,json;sys.argv=['x'];import v12;from v12 import *;escenario12('cen','loc','pedidos');print(json.dumps(dict(d=G['dietas'],req={k:list(v) for k,v in REQ.items()},pres={k:(v if not isinstance(v,dict) else v) for k,v in PRES.items()},pm=G['p_maiz_c'],soya=v82.P_SOYA,nuc=v82.P_NUC,ac=P12['aceite'],pol=P12['polvillo']),default=float))"], capture_output=True, text=True, cwd='/home/claude/v6').stdout.strip().splitlines()[-1])
cab(ws, 3, ['Etapa', 'EM pedida kcal/kg', 'Proteína pedida %', 'Lisina digestible pedida %', 'Calcio pedido %', 'Maíz %', 'Torta de soya %', 'Polvillo de arroz %', 'Aceite %', 'Núcleo %', 'Carbonato %', 'EM lograda', 'Proteína lograda', 'Lisina lograda', 'USD por kg'])
filas(ws, 4, [[k.replace('_', ' '), dj['req'][k][1], dj['req'][k][2], dj['req'][k][3], dj['req'][k][4]] + [v['mezcla'][q] for q in ('maiz', 'soya', 'polvillo', 'aceite', 'nucleo', 'carbonato')] + [round(v['em']), round(v['pb'], 1), round(v['lys'], 2), round(v['costo'], 3)] for k, v in dj['d'].items()], {15: '0.000', 2: '#,##0', 12: '#,##0'})
i = 14; ws.cell(i, 1, 'Precios de ingredientes (USD por kg)').font = NB
filas(ws, i + 1, [['Maíz, centro de la banda oficial (C)', round(dj['pm'], 4)], ['Torta de soya (G)', dj['soya']], ['Núcleo (G)', dj['nuc']], ['Aceite de palma: conservador, central, optimizado (G; crudo a USD 1,02 en enero de 2026)', str(dj['ac'])], ['Polvillo de arroz: conservador, central, optimizado (G)', str(dj['pol'])]], {2: '0.000'})
ws.cell(i + 7, 1, 'Presupuesto de alimento por etapa (kg): ' + json.dumps(dj['pres'], ensure_ascii=False, default=float)[:900])
ws.cell(i + 8, 1, 'El núcleo entra al 5 % en aves y al 4 % en cerdos como macropremezcla con minerales, vitaminas y aminoácidos. La dosis real depende de la ficha del producto que se compre; hay que pedirla al proveedor. Lechones: preiniciador comprado. Tilapia y vacas: balanceado comercial.')
anchos(ws, [60] + [12]*14)
# ---------------- Balances
ws = wb.create_sheet('Agua mensual'); ws['A1'] = nombre(r) + ' · balance hídrico mensual en régimen (m³)'; ws['A1'].font = NB; MES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']
cab(ws, 3, ['Concepto'] + MES + ['Año']); ag = X['agua']; cl = AN['clima']
dat = [['Lluvia media en Jipijapa (mm; clase F)'] + cl['lluvia'], ['Evapotranspiración de referencia (mm; clase G)'] + cl['et0']] + [[dict(riego='Riego de cacao y huerta', estanques='Reposición de estanques (evaporación más 2 mm por día de infiltración)', animales='Bebida de animales', proceso='Faena, proceso y limpieza', comunidad='Comunidad de 100 personas')[k]] + [round(x) for x in v] for k, v in ag['dem'].items()]
i = filas(ws, 4, dat); ws.cell(i, 1, 'Demanda total').font = NB; ws.cell(i + 1, 1, 'Oferta de pozos y albarrada').font = NB; ws.cell(i + 2, 1, 'Saldo').font = NB
for m_ in range(12):
    c = CL(2 + m_); ws.cell(i, 2 + m_, f'=SUM({c}6:{c}{i-1})').number_format = NUM; ws.cell(i + 1, 2 + m_, round(ag['oferta'][m_])).number_format = NUM; ws.cell(i + 2, 2 + m_, f'={c}{i+1}-{c}{i}').number_format = NUM
for k in range(4, i + 3): ws.cell(k, 14, f'=SUM(B{k}:M{k})').number_format = NUM
ws.cell(i + 4, 1, 'La oferta de los pozos nuevos es una hipótesis hasta la prueba de bombeo. La pérdida de los estanques no está medida. El riego usa 90 % de la evapotranspiración menos 75 % de la lluvia; café, plátano y frutales van en secano.')
anchos(ws, [64] + [9]*13)
ws = wb.create_sheet('Forraje'); ws['A1'] = 'Balance forrajero mensual por hectárea de pasto en secano (kg de materia seca aprovechable y vacas de 450 kg que sostiene)'; ws['A1'].font = NB; cab(ws, 3, ['Escenario'] + MES + ['Carga segura sin reservas'])
i = 4
for k, v in AN['forraje'].items():
    ws.cell(i, 1, f'Oferta, producción {k} (10, 14 o 18 t de materia seca por ha y año; clase D)'); [setattr(ws.cell(i, 2 + m_, v['oferta_ha'][m_]), 'number_format', NUM) for m_ in range(12)]; i += 1
    ws.cell(i, 1, 'Vacas por hectárea'); [ws.cell(i, 2 + m_, v['carga'][m_]) for m_ in range(12)]; ws.cell(i, 14, round(v['carga_segura'], 2)); i += 1
ws.cell(i + 1, 1, 'De julio a noviembre el pasto de secano sostiene menos de 0,5 vacas por hectárea. La lechería necesita riego, pasto del bajo, heno o ensilaje y balanceado en esos meses. El modelo usa un balance anual por tipo de vaca; este cuadro fija la reserva a prever.')
anchos(ws, [70] + [9]*12 + [16])
ws = wb.create_sheet('Energía'); ws['A1'] = 'Balance energético con el bloque comercial en régimen. Potencias típicas de catálogo (clase D y G); faltan las fichas de los equipos que se coticen.'; ws['A1'].font = NB
ws['A2'] = 'Tarifa (USD por kWh): costo medio nacional 2026 de 0,1283 (clase C); rango de 0,10 a 0,30'; ws['B2'] = 0.1283; ws['B2'].font = AZ; ws['A3'] = 'Días de uso por mes'; ws['B3'] = 26; ws['B3'].font = AZ
cab(ws, 5, ['Equipo', 'kW', 'Horas por día', 'kWh por mes', 'USD por mes']); i = 6
for k, v in AN['energia'].items():
    ws.cell(i, 1, k.replace('_', ' ')); ws.cell(i, 2, v['kw']).font = AZ; ws.cell(i, 3, v['horas_dia']).font = AZ; ws.cell(i, 4, f'=B{i}*C{i}*$B$3').number_format = '#,##0'; ws.cell(i, 5, f'=D{i}*$B$2').number_format = '#,##0.00'; i += 1
ws.cell(i, 1, 'Total').font = NB; ws.cell(i, 2, f'=SUM(B6:B{i-1})'); ws.cell(i, 4, f'=SUM(D6:D{i-1})').number_format = '#,##0'; ws.cell(i, 5, f'=SUM(E6:E{i-1})').number_format = '#,##0.00'
ws.cell(i + 1, 1, 'Demanda simultánea máxima (kW): suma de potencias. El generador de 8.000 W no cubre el molino y el frío a la vez.'); anchos(ws, [70, 10, 14, 14, 14])
ws = wb.create_sheet('Existencias'); ws['A1'] = nombre(r) + ' · existencias medias en régimen'; ws['A1'].font = NB; ex = X['existencias']
filas(ws, 3, [['Pollos vivos en galpón (cabezas)', round(ex['pollos_vivos'])], ['Cerdos vivos (cabezas)', round(ex['cerdos_vivos'])], ['Alimento consumido por mes (kg)', round(ex['alimento_kg'])], ['Pollo propio y comprado que pasa por mes (kg)', round(ex['pollo_mes_kg'])], ['Cerdo en canal vendido o consumido por mes (kg)', round(ex['cerdo_mes_kg'])],
              ['Chacinados elaborados por mes (kg)', round(ex['chac_mes_kg'])], ['Producto terminado en frío, media semana de venta (kg)', round(ex['terminado_kg'])]], {2: '#,##0'})
ws['A12'] = 'El modelo impide por año procesar o vender más de lo producido o comprado. La carne fresca rota en menos de una semana, por lo que el control mensual coincide con el anual salvo en caña, queso y granos. Un registro mes a mes por transacciones queda para la planilla operativa del piloto.'
anchos(ws, [70, 14])
ws = wb.create_sheet('Mano de obra'); ws['A1'] = nombre(r) + ' · jornales por mes en régimen'; ws['A1'].font = NB
ws['A2'] = 'Jornales por mes que aporta la Orden (6.250 por año; disponibilidad sin comprobar)'; ws['B2'] = round(X['cap_h'], 1); ws['B2'].font = AZ; ws['A3'] = 'Días de trabajo por mes'; ws['B3'] = 26; ws['B3'].font = AZ
cab(ws, 5, ['Grupo'] + MES + ['Año']); i = 6
for g, v in X['mo'].items():
    ws.cell(i, 1, g); [setattr(ws.cell(i, 2 + m_, v[m_]), 'number_format', '#,##0') for m_ in range(12)]; ws.cell(i, 14, f'=SUM(B{i}:M{i})').number_format = '#,##0'; i += 1
f1, f2 = 6, i - 1
for k_, (n, fn) in enumerate([('Total del mes', lambda c: f'=SUM({c}{f1}:{c}{f2})'), ('Personas por día', lambda c: f'={c}{i}/$B$3'), ('Jornales por semana', lambda c: f'={c}{i}/$B$3*6'), ('Jornales remunerados', lambda c: f'=MAX(0,{c}{i}-$B$2)'), ('Puestos remunerados del mes', lambda c: f'={c}{i+3}/$B$3')]):
    ws.cell(i + k_, 1, n).font = NB
    for m_ in range(12): ws.cell(i + k_, 2 + m_, fn(CL(2 + m_))).number_format = '#,##0.0'
ws.cell(i, 14, f'=SUM(B{i}:M{i})').number_format = '#,##0'; ws.cell(i + 3, 14, f'=SUM(B{i+3}:M{i+3})').number_format = '#,##0'
ws.cell(i + 6, 1, 'Turnos: faena y armado de pedidos dos días por semana; reparto uno o dos días; granjas todos los días con descanso rotativo de un día por persona. La administración figura aparte y la Orden cubre los primeros 100 jornales.')
anchos(ws, [56] + [9]*13)
# ---------------- Piloto
ws = wb.create_sheet('Piloto'); ws['A1'] = 'Pruebas piloto corregidas'; ws['A1'].font = NB; pl = AN['piloto']
par = [('Consumidores inscriptos', 100), ('Semanas', 12), ('Pollo por consumidor y año (kg)', 30), ('Cerdo fresco por consumidor y año (kg)', 9.6), ('Chacinado por consumidor y año (kg)', 2), ('kg de canal de cerdo por kg de chacinado', 1.2), ('kg de pollo por lote de 100', 171), ('kg de canal por cerdo', 73.5),
       ('Precio de compra del pollo faenado (USD por kg, con flete)', round(AN['costos']['pollo_comprado'], 3)), ('Costo de un cerdo comprado y faenado (USD)', 224), ('Insumos de chacinado (USD por kg)', 0.45), ('Costo por recorrido (USD)', 24.3), ('Bolsa por pedido (USD)', 0.10), ('Equipo: balanza, hieleras y congelador (USD)', 600),
       ('Precio local del pollo (USD por libra)', 1.70), ('Precio local del cerdo (USD por libra)', 2.25), ('Precio de chacinados (USD por libra)', 3.30), ('Precio de referencia del pollo', 1.25), ('Precio de referencia del cerdo', 1.90), ('Precio de referencia de chacinados', 2.00)]
cab(ws, 3, ['Parámetro de la prueba comercial', 'Valor'])
for i, (n, v) in enumerate(par, 4): ws.cell(i, 1, n); ws.cell(i, 2, v).font = AZ
b = 26; cab(ws, b, ['Resultado', 'Valor'])
fr = [('Pollo a vender (kg)', '=B4*B6/52*B5'), ('Lotes de 100 pollos equivalentes', '=B27/B10'), ('Cerdo fresco a vender (kg)', '=B4*B7/52*B5'), ('Chacinado a vender (kg)', '=B4*B8/52*B5'), ('Canal de cerdo necesaria (kg)', '=B29+B30*B9'), ('Cerdos a comprar', '=ROUNDUP(B31/B11,0)'),
      ('Desembolso bruto', '=B27*B12+B32*B13+B30*B14+B5*B15+B4/4*B5*B16+B17'), ('Ventas a precio local', '=(B27*B18+B29*B19*0.85+B30*B20)*2.2046'), ('Resultado a precio local', '=B34-B33'), ('Ventas a precio de referencia', '=(B27*B21+B29*B22*0.85+B30*B23)*2.2046'), ('Resultado a precio de referencia', '=B36-B33')]
for i, (n, fm) in enumerate(fr, b + 1): ws.cell(i, 1, n); ws.cell(i, 2, fm).number_format = '#,##0.0'
ws['A39'] = 'La prueba comercial vende producto comprado a terceros habilitados: mide demanda, precio, recompra y costo de reparto sin depender de la producción propia. Tres lotes propios daban 513 kg frente a 692 kg de demanda.'
ws['A40'] = f"Prueba productiva aparte: {pl['lotes_productiva']} lotes de 100 pollos con balanceado comprado. Desembolso bruto de USD {f0(pl['bruto_productiva'])}; a precio de referencia recupera USD {f0(pl['ventas_productiva_ref'])}."
cab(ws, 42, ['Condición de aprobación', 'Unidad que habilita', 'Umbral', 'Cómo se mide'])
COND = [('Margen de contribución por consumidor y año después del canal', 'Venta por pedidos con producto comprado', 'USD 25 o más', 'Ventas menos compras, reparto, bolsas y merma, sobre consumidores activos'), ('Clientes que repiten compra en la semana 8', 'Venta por pedidos', '70 % o más', 'Planilla de pedidos'),
        ('Volumen vendido sobre el esperado, con abastecimiento completo', 'Venta por pedidos', '80 % o más', 'kg entregados sobre kg esperados'), ('Costo del canal por kg', 'Venta por pedidos', 'USD 0,60 o menos', 'Costo de recorridos, armado y cobranza sobre kg'), ('Cobranza', 'Venta por pedidos', '95 % o más', 'Cobros sobre ventas'),
        ('Costo propio del pollo en canal frente al precio de compra', 'Galpones de pollos y molino', 'Costo propio al menos USD 0,25 por kg menor', 'Prueba productiva: conversión, mortalidad, rendimiento de faena'), ('Conversión sobre peso vivo y mortalidad', 'Galpones de pollos', '1,9 o menos y 5 % o menos', 'Pesadas y registro de alimento'),
        ('Margen por kg de chacinado con su precio real', 'Sala de chacinados', 'USD 2,00 por kg o más con 3.000 kg por año', 'Ventas de longaniza y chorizo en la prueba'), ('Consulta escrita a Agrocalidad sobre categoría y distancias', 'Granja porcina y galpones', 'Respuesta favorable', 'Oficio a la dirección distrital'),
        ('Prueba de bombeo', 'Cacao con riego, pozos y estanques', 'Caudal de año seco confirmado', 'Bombeo de 8 horas en septiembre u octubre'), ('Carta de compra de caña curada', 'Planta de preservado', '7.000 cañas por año a USD 5', 'Cotizaciones escritas'), ('Jornales efectivos de la Orden', 'Toda ampliación', '480 por mes', 'Planilla de ocho semanas')]
filas(ws, 43, COND); anchos(ws, [70, 40, 34, 70])
# ---------------- Cronograma adaptativo
ws = wb.create_sheet('Cronograma'); cab(ws, 1, ['Momento', 'Qué se hace', 'Desembolso', 'Depende de', 'Si el resultado es desfavorable'])
CRO = [('Antes de las pruebas (primer trimestre de 2027)', 'Plan base: cultivos, café y cacao aprobados, miel, vivero de guadua con chusquines propios, lechería inicial', 'Hasta USD 15.600 de efectivo externo (plan base de USD 107.000 por año)', 'Nada: no depende del precio de la carne', 'Sigue igual'),
       ('Durante las pruebas (2027)', 'Prueba comercial de 12 semanas con producto comprado y prueba productiva de tres lotes; consultas a Agrocalidad, ARCSA y autoridad del agua; prueba de bombeo; cotizaciones de caña', 'USD 3.700 brutos la comercial y USD 1.850 la productiva; pérdida máxima estimada USD 1.200', 'Nada', 'Se repite con otra localidad o se cierra el bloque comercial'),
       ('Después de aprobar la prueba comercial (2028)', 'Venta por pedidos con producto comprado: congeladores, hieleras, existencias', 'USD 4.000 por cada 1.000 consumidores', 'Margen, recompra, volumen y costo del canal', 'No se compra nada: el capital expuesto son las existencias'),
       ('Después de aprobar la prueba productiva y la consulta sanitaria', 'Camino, sitio, galpones de pollos, molino y faena avícola básica', 'USD 22.500 de entrada más galpones', 'Costo propio menor que la compra; categoría y distancias aceptadas', 'Se sigue comprando el pollo a terceros'),
       ('Con precio de chacinados confirmado', 'Sala de despiece y chacinados o elaboración contratada', 'USD 23.000 la sala propia', 'Margen por kg y volumen', 'Se vende cerdo fresco o se contrata la elaboración'),
       ('Con carta de compra de caña', 'Planta de preservado', 'Según el modelo, 2032 a 2034', 'Comprador', 'Se vende caña sin curar o no se cosecha: el plan base baja a USD 84.300'),
       ('Con prueba de bombeo favorable', 'Segundo y tercer pozo, albarrada, riego de cacao', 'USD 10.000 por pozo', 'Caudal de año seco', 'Cacao en la superficie que el agua sostenga; la escala aprobada se revisa con la Orden')]
filas(ws, 2, CRO)
for row in ws.iter_rows(min_row=2):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
anchos(ws, [38, 70, 44, 44, 50])
# ---------------- Regulatoria, series, servicios
ws = wb.create_sheet('Regulatoria'); cab(ws, 1, ['Actividad', 'Trámite', 'Organismo', 'Lo que dice la fuente', 'Costo publicado', 'Costos de adecuación no incluidos en la tasa', 'Efecto en el plan', 'Falta confirmar', 'Fuente'])
REG = [('Granja porcina', 'Certificado zoosanitario de producción y movilidad (Resolución 0287 del 13/11/2024)', 'Agrocalidad', 'Categorías: traspatio comercial de 2 a 10 madres y 11 a 110 cerdos; comercial pequeño de 11 a 15 madres; comercial de 16 a 300. Las granjas nuevas desde comercial pequeño deben estar a 3 km en línea recta de otras granjas porcinas o avícolas, centros poblados urbanos, plantas de alimentos y de faena, salvo barreras naturales o físicas. Aprobación con 80 % de la lista de verificación.', 'Sin costo', 'Cerco perimetral, desinfección de vehículos, manejo de desechos, fosa o compost de mortalidad, representante técnico', 'El modelo limita la granja porcina a traspatio comercial (hasta 200 cerdos por año) porque comparte sitio con los pollos. La variante con excepción por barreras suma USD 37.400 por año.', 'Si la loma entre el sitio y el seminario vale como barrera; categoría que asigna la inspección', 'Texto de la Resolución 0287, agrocalidad.gob.ec'),
       ('Granja avícola', 'Certificado zoosanitario de producción y movilidad', 'Agrocalidad', 'Reglamentos anteriores fijan 3 km a centros poblados y 4 km entre granjas de engorde (1995) o 1 km a centros poblados y entre granjas (otra resolución). Los corrales caseros, 100 m.', 'Sin costo', 'Asesoramiento de veterinario autorizado, cerco, bioseguridad', 'Riesgo de ubicación sin resolver para galpones comerciales', 'Norma vigente de distancias y categoría de un galpón de menos de 20.000 aves por año', 'FAOLEX, reglamentos avícolas de Ecuador'),
       ('Faena de aves', 'Habilitación de matadero artesanal de aves', 'Agrocalidad y MAG', 'Existe la categoría artesanal con lista de verificación propia; en 2018 había 451 mataderos artesanales de aves catastrados. La planta debe estar en zona rural.', 'No leído', 'Planos, agua potable, manejo de efluentes, veterinario autorizado para inspección', 'La faena avícola propia es habilitable; mientras tanto se compra pollo faenado a terceros habilitados', 'Requisitos y costo de la habilitación artesanal vigente', 'FAOLEX y avinews'),
       ('Faena de cerdos', 'Faena en centro habilitado', 'Agrocalidad', 'Los cerdos se faenan en camal habilitado', 'USD 8 por cerdo en el modelo (hipótesis)', 'Transporte de animales con guía', 'Sin cambio', 'Camal más cercano y tarifa real', ''),
       ('Chacinados, despiece y quesería', 'Permiso de funcionamiento y notificación sanitaria', 'ARCSA', 'Permiso anual; categoría artesanal y microempresa sin tasa; notificación sanitaria por producto', '0 a USD 331,20 el permiso; USD 104,53 por notificación', 'Responsable técnico, adecuación de la sala, análisis de laboratorio', 'Sala propia sólo con precio confirmado; antes, elaboración contratada', 'Tasas 2026 y si la venta directa sin marca exige notificación', 'gob.ec'),
       ('Tilapia', 'Autorización de actividad acuícola en tierras privadas', 'Subsecretaría de Acuacultura', 'Exige permiso ambiental', 'USD 500', 'Ficha técnica y planos', 'Sin cambio', 'Si 0,25 ha es escala comercial', 'gob.ec MAG-151-01-06'),
       ('Pozos', 'Licencia de exploración de aguas subterráneas y autorización de uso o aprovechamiento', 'Ministerio de Ambiente y Energía, con certificado de disponibilidad de la Agencia de Regulación y Control del Agua', 'La perforación necesita licencia previa; el riego para soberanía alimentaria, abrevadero y acuicultura va por autorización de uso; la producción para la venta, por aprovechamiento productivo', 'El trámite no tiene costo', 'Estudio y prueba de bombeo; tarifa anual por volumen no leída', 'Los pozos nuevos no se pueden perforar sin licencia: condición previa del cacao con riego', 'Tarifa por volumen y plazos', 'gob.ec MAE-033-01-01 a 05 y ARCA-001'),
       ('Albarrada', 'Autorización de uso de agua superficial', 'Ministerio de Ambiente y Energía', 'Mismo trámite que el uso de agua', 'Sin costo', 'Diseño de la obra', 'Sin cambio', 'Si la albarrada chica necesita permiso de obra', 'gob.ec'),
       ('Granjas, estanques y plantas', 'Certificado o registro ambiental', 'Ministerio de Ambiente y Energía por el sistema SUIA', 'Categoría según el catálogo de actividades', 'No leído', 'Plan de manejo ambiental si es registro', 'Sin cambio', 'Categoría de cada actividad', 'gob.ec MAE-042 y 043'),
       ('Venta directa y reparto', 'RUC o RIMPE, facturación, permiso de transporte de alimentos', 'SRI, ARCSA y municipio', 'No investigado en fuentes primarias', '', '', 'Costo administrativo incluido como jornales de facturación', 'Régimen tributario de la Orden y exigencias para vehículo de reparto de carne', ''),
       ('Obligaciones laborales', 'Contrato, afiliación al IESS, décimos y vacaciones', 'Ministerio del Trabajo e IESS', 'Salario básico 2026 de USD 482; costo de unos USD 656 por mes', '', '', 'El jornal de USD 25 cubre el costo formal de un trabajador a tiempo completo', 'Modalidad para trabajo por jornal o temporal', 'El Universo'),
       ('Locales y obra', 'Uso de suelo, patente y bomberos', 'Municipio de Jipijapa', 'No investigado', '', '', '', 'Trámite entero', '')]
filas(ws, 2, REG)
for row in ws.iter_rows(min_row=2):
    for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
anchos(ws, [22, 34, 26, 70, 22, 40, 50, 40, 30])
ws = wb.create_sheet('Series oficiales'); ws['A1'] = 'Precios al productor, promedio nacional (SIPA, boletines mensuales). Unidades: maíz y cacao por quintal; cerdo y pollo en pie por libra; huevo por cubeta de 30; leche por litro.'; ws['A1'].font = NB
cab(ws, 3, ['Mes', 'Maíz duro seco', 'Cacao CCN51', 'Café robusta cereza', 'Cerdo en pie', 'Pollo en pie', 'Huevo mediano', 'Leche cruda'])
SER = [('2024-08', 17.18, 314.64, 25.53, None, None, None, None), ('2024-09', 16.69, 325.43, 27.87, 1.00, 0.74, 3.02, 0.45), ('2024-10', 16.47, 292.85, 26.00, 0.94, 0.78, 3.14, 0.45), ('2024-11', 13.37, 282.99, 32.38, None, None, None, None), ('2025-04', 14.47, 334.54, 36.00, 0.90, 0.66, 3.01, 0.46), ('2025-05', 13.10, 346.98, 36.00, 0.93, 0.71, 2.95, 0.47),
       ('2025-07', 14.92, 263.16, 23.67, None, None, None, None), ('2025-08', 15.76, 251.14, 28.16, None, None, None, None), ('2025-10', 13.12, 238.99, 33.47, None, None, None, None), ('2025-11', 11.91, 175.27, 34.97, None, None, None, None), ('2025-12', 12.75, 217.80, 33.47, None, None, None, None)]
i = filas(ws, 4, SER, {j: '0.00' for j in range(2, 9)})
for j in range(2, 9):
    c = CL(j); ws.cell(i + 1, j, f'=AVERAGE({c}4:{c}{i-1})').number_format = '0.00'; ws.cell(i + 2, j, f'=MIN({c}4:{c}{i-1})').number_format = '0.00'; ws.cell(i + 3, j, f'=MAX({c}4:{c}{i-1})').number_format = '0.00'
ws.cell(i + 1, 1, 'Promedio'); ws.cell(i + 2, 1, 'Mínimo'); ws.cell(i + 3, 1, 'Máximo')
for k, t in enumerate(['Otros datos: banda oficial de maíz 2026 de USD 17,45 a 19,61 el quintal (precio de sustentación, distinto del precio observado al productor). Pollo faenado al por mayor en Guayaquil a USD 1,08 la libra y USD 1,40 en mercados (Expreso, agosto de 2026).',
    'Cerdo: USD 0,99 la libra en centros de faenamiento y USD 1,90 en mercados (Extra, octubre de 2026). Portoviejo: cerdo de primera USD 3,00, regular 2,75 y longaniza 2,50 la libra (El Diario, octubre de 2026).',
    'Procedimiento para completar la serie: los boletines están en sipa.agricultura.gob.ec/boletines/nacionales/productor/AAAA/boletin_precios_productor_MES_AAAA.pdf y en /boletines/nacionales/mayoristas/AAAA/precios_mayoristas_MES_AAAA.pdf. Faltan 2022, 2023 y los meses no listados.',
    'Ninguno de estos precios es el costo entregado en Pedro Pablo Gómez. Sin serie: soya, polvillo, aceite, balanceados, pollitos, lechones, queso, miel, tilapia y guadua.'], i + 5): ws.cell(k, 1, t)
anchos(ws, [14] + [14]*7)
ws = wb.create_sheet('Servicios'); ws['A1'] = 'Servicios contratados: precio máximo que conviene pagar antes de invertir'; ws['A1'].font = NB; sv = AN['servicios']
cab(ws, 3, ['Servicio', 'Inversión propia que evita', 'Vida útil', 'Anualidad al 10 %', 'Volumen anual', 'Precio máximo por unidad', 'Unidad', 'Referencia encontrada', 'Pedido de cotización'])
SV = [('Molienda y mezcla de balanceado', 8729, 15, 60000, 'kg de alimento', 'Ahorro adicional frente al balanceado comprado: USD %.3f por kg' % sv['balanceado_maquila_max'], '60 t por año de alimento de pollo en harina, fórmula propia, entregado en Pedro Pablo Gómez cada 15 días'),
      ('Faena avícola', 6000, 15, 10000, 'aves', 'Sin precio publicado', '200 aves por semana, faena, pelado, eviscerado y enfriado, con retiro en finca'), ('Elaboración de chacinados', 23000, 15, 5000, 'kg', 'Sin precio publicado', '100 kg por semana de longaniza y chorizo con carne provista, en planta con permiso de ARCSA'),
      ('Transporte refrigerado', 28000, 10, 5, 'miles de consumidores', 'Flete supuesto de USD 4.800 por año cada 1.000 consumidores', 'Dos recorridos semanales de 80 a 110 km con 800 kg en frío'), ('Preservado de caña', 15000, 15, 12000, 'cañas', 'Sin precio publicado', '1.000 cañas por mes de 6 m, inmersión en bórax, secado y entrega')]
for i, (n, inv, vida, vol, un, ref, ped) in enumerate(SV, 4):
    ws.cell(i, 1, n); ws.cell(i, 2, inv).font = AZ; ws.cell(i, 3, vida).font = AZ; ws.cell(i, 4, f'=-PMT(0.1,C{i},B{i})').number_format = '#,##0'; ws.cell(i, 5, vol).font = AZ; ws.cell(i, 6, f'=D{i}/E{i}').number_format = '#,##0.000'; ws.cell(i, 7, un); ws.cell(i, 8, ref); ws.cell(i, 9, ped)
ws['A10'] = 'Balanceado terminado: USD 32 el saco de 40 kg de engorde y USD 30 el de ponedoras (relevado por la Orden). No se simularon respuestas de proveedores.'; anchos(ws, [32, 16, 10, 14, 14, 16, 20, 60, 80])
# ---------------- Parámetros, corridas, pruebas, fuentes, cambios
ws = wb.create_sheet('Parámetros'); cols = ['id', 'grupo', 'concepto', 'unidad', 'valor', 'clase', 'fuente', 'fecha', 'tipo', 'aplicabilidad', 'dependencias', 'estado', 'influencia_usd', 'material']
cab(ws, 1, ['Identificador', 'Grupo', 'Concepto', 'Unidad', 'Valor', 'Clase', 'Fuente', 'Fecha', 'Tipo', 'Aplicabilidad', 'Dependencias', 'Estado de revisión', 'Cambio del aporte anual con +10 % (USD)', 'Material'])
for i, x in enumerate(sorted(PB['registros'], key=lambda x: -abs(x['influencia_usd'] or 0)), 2):
    for j, q in enumerate(cols, 1):
        v = x.get(q); ws.cell(i, j, ('Sí' if v else 'No') if isinstance(v, bool) else (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v))
anchos(ws, [28, 14, 60, 14, 22, 7, 50, 12, 24, 18, 30, 22, 16, 9]); ws.freeze_panes = 'A2'; ws.auto_filter.ref = f'A1:N{len(PB["registros"])+1}'
ws = wb.create_sheet('Corridas'); cab(ws, 1, ['Clave', 'Alternativa', 'Método', 'Objetivo', 'Tope pedido', 'Efectivo externo medido', 'Aporte', 'Mejor valor factible del optimizador', 'Mejor cota', 'Brecha', 'Nodos', 'Tiempo (s)', 'Motivo de finalización', 'Entra en la frontera de su tope'])
for i, (n, r_) in enumerate(sorted(RR.items()), 2):
    m_ = r_.get('milp') or {}
    if r_.get('noviable'): fila = [n, '', 'Optimizador entero mixto', r_['spec'].get('obj', 'van'), r_['spec'].get('K'), None, None, None, None, None, None, r_.get('seg'), 'Sin solución factible dentro del tiempo: no demuestra que no exista', 'No']
    else: fila = [n, nombre(r_), 'Reinversión medida mes a mes' if r_['spec'].get('metodo') else 'Optimizador entero mixto (HiGHS)', r_['spec'].get('obj', 'van'), r_['spec'].get('K'), round(r_['ext']), round(r_['aporte']), m_.get('objetivo'), m_.get('cota'), m_.get('brecha'), m_.get('nodos'), r_.get('seg'),
                  'Búsqueda golosa sin cota' if r_['spec'].get('metodo') else m_.get('mensaje'), 'Sí' if (r_['spec'].get('K') is None or r_['ext'] <= r_['spec']['K'] + 1) else 'No: supera el tope en la medición mensual']
    for j, v in enumerate(fila, 1): ws.cell(i, j, v)
    for j in (5, 6, 7, 8, 9): ws.cell(i, j).number_format = '#,##0'
    ws.cell(i, 10).number_format = '0.0%'
anchos(ws, [22, 60, 30, 10, 12, 14, 12, 16, 14, 9, 8, 9, 50, 30]); ws.freeze_panes = 'A2'
ws = wb.create_sheet('Pruebas'); ws['A1'] = 'Salida de tests12.py'; ws['A1'].font = NB
try:
    for i, l in enumerate(open(D + 'tests12.log').read().splitlines(), 3): ws.cell(i, 1, l)
except Exception: ws['A3'] = 'Sin registro'
anchos(ws, [200])
ws = wb.create_sheet('Fuentes'); cab(ws, 1, ['Tema', 'Fuente', 'Dato usado', 'Clase'])
FU = [('Regulación porcina', 'Resolución 0287 de Agrocalidad, 13/11/2024 (agrocalidad.gob.ec)', 'Categorías por madres y distancia de 3 km', 'C'), ('Regulación avícola', 'Reglamentos y resoluciones en FAOLEX (ecu5500, ecu165553, ecu34701)', 'Distancias de 1 a 4 km', 'C, vigencia sin confirmar'),
      ('Agua', 'gob.ec, trámites MAE-033-01-01 a 05 y ARCA-001', 'Licencia de exploración y autorización de uso, sin costo', 'C'), ('Faena avícola', 'FAOLEX ecu165530 y avinews', 'Categoría artesanal de mataderos de aves', 'C y F'), ('ARCSA y acuicultura', 'gob.ec', 'Tasas y requisitos', 'C'),
      ('Precios al productor', 'SIPA, boletines de 2024 y 2025', 'Maíz, cacao, café, cerdo y pollo en pie, huevo, leche', 'C'), ('Pollo', 'Expreso, agosto de 2026', 'USD 1,08 al por mayor y USD 1,40 en mercados de Guayaquil; costo de producción USD 0,65 la libra en pie', 'E'),
      ('Cerdo y longaniza', 'El Diario de Portoviejo, octubre de 2026; Extra, octubre de 2026', 'Cerdo de primera USD 3,00; longaniza USD 2,50; USD 0,99 en centro de faenamiento', 'E'), ('Chacinados', 'Embutidos El Dorado, Pamplona\'s Market y Fernández por Rappi, Guayaquil', 'Longaniza USD 3,00 a 3,15; chorizo cuencano USD 2,00 a 2,50; chorizo artesanal USD 4,45 a 4,77 la libra', 'E'),
      ('Combustible', 'El Comercio y Lexis, noviembre de 2026', 'Extra y Ecopaís USD 3,08 y diésel USD 3,02 el galón desde el 12/12/2026', 'C'), ('Electricidad', 'ARCONEL por El Comercio y El Diario, diciembre de 2025', 'Costo medio nacional de 12,83 centavos por kWh', 'C'),
      ('Aceite de palma', 'Primicias, enero de 2026', 'Aceite crudo a USD 1.010 a 1.030 la tonelada', 'E'), ('Clima', 'nomadseason.com y climate-data.org, Jipijapa', 'Lluvia mensual media: 1.241 a 1.486 mm por año', 'F'), ('Nutrición de pollos', 'Especificaciones Ross y Arbor Acres 2022 y suplemento Cobb 500', 'Energía de 2.975 a 3.100 kcal y lisina digestible de 1,32 a 1,02 %', 'D'),
      ('Consumo de pollo', 'Conave por Expreso', '30 kg por persona y año', 'C'), ('Población', 'INEC por citypopulation y fuentes cantonales', 'Parroquia Pedro Pablo Gómez 4.067; ciudad de Jipijapa 44.870; cantón 78.117', 'C'), ('Precios y definiciones de la Orden', 'Planilla OSE Precios y mensajes del 8 al 11 de diciembre de 2026', 'Precios locales, jornales, decisiones', 'E y decisiones')]
filas(ws, 2, FU); anchos(ws, [24, 70, 80, 24])
ws = wb.create_sheet('Cambios'); cab(ws, 1, ['Cambio de la versión 12', 'Efecto'])
CA = [('Dietas factibles obligatorias', 'Alimento de pollo de USD 0,601 a 0,651 por kg; cerdo de 0,588 a 0,541 por kg'), ('Administración proporcional a los jornales en lugar del umbral de 1.750', 'El plan base sube de USD 93.000 a 114.000 por año'), ('Chacinados a USD 3,30 la libra en lugar de 5,00', 'Con precios relevados de longaniza y chorizo'),
      ('Mercado de 5.000 consumidores equivalentes en lugar de 7.650 a 15.000', 'Hipótesis explícita; el resultado se muestra para 2.500, 5.000, 7.650 y 15.000'), ('Granja porcina en traspatio comercial', 'Hasta 200 cerdos por año salvo excepción por barreras'), ('Venta por pedidos como canal propio del modelo', 'Costo armado desde tareas, recorridos y mermas'),
      ('Producto comprado a terceros para vender y procesar', 'Permite empezar a vender sin granjas'), ('2027 como año de pruebas sin bloque comercial', 'Ninguna inversión comercial antes del resultado'), ('Horizonte de decisiones hasta 2040', 'Los planes de poco capital terminan de crecer dentro del modelo'),
      ('Caja de cierre de trimestre dentro del optimizador y verificación mes a mes', 'Las fronteras sólo usan planes cuyo déficit mensual medido respeta el tope'), ('Cada corrida en un proceso propio y pruebas de regresión', 'Sin contaminación entre corridas'), ('Base de 930 parámetros con clase, tipo, estado e influencia', 'Reemplaza la lista de 709 heredados')]
filas(ws, 2, CA); anchos(ws, [80, 90])
for w in wb.worksheets:
    for row in w.iter_rows():
        for c in row:
            if c.font is None or c.font.name != 'Arial': c.font = F(bold=c.font.bold if c.font else False, color=c.font.color if c.font else None)
os.makedirs('/home/claude/out', exist_ok=True); wb.save('/home/claude/out/SSEE modelo financiero v12.xlsx'); print('xlsx ok', len(SEL), 'alternativas', len(wb.worksheets), 'hojas')
