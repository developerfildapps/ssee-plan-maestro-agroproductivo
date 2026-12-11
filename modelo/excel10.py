# -*- coding: utf-8 -*-
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL
D = json.load(open('/home/claude/v10/res_post10.json')); P = json.load(open('/home/claude/v10/params10.json'))
wb = Workbook(); F = lambda **k: Font(**{**dict(name='Arial', size=10), **k}); H = PatternFill('solid', fgColor='DDE6EE'); AZ = F(color='0000FF'); NB = F(bold=True)
def cab(ws, fila, cols):
    for j, c in enumerate(cols, 1):
        x = ws.cell(fila, j, c); x.font = NB; x.fill = H; x.alignment = Alignment(wrap_text=True, vertical='top')
def anchos(ws, w):
    for j, a in enumerate(w, 1): ws.column_dimensions[CL(j)].width = a
NOM = dict(F25='Plan base sin granjas ni puntos de venta', F100='Plan completo escalonado', F200='Plan completo con arranque en 2027 y tope intermedio', Finf='Plan completo sin tope de capital',
           EMP90='Máximo empleo con 90 % del valor actual', S50='Plan escalonado de menor escala', Rinf='Mejor plan con precio de referencia de ciudad', ENPIE='Cerdo en pie a USD 1,25 con precio de referencia',
           AGUAEX='Sin pozos nuevos ni albarrada', CONinf='Columna conservadora con precio local')
# ---- Leeme
ws = wb.active; ws.title = 'Leeme'
for i, t in enumerate(['Modelo financiero de la versión 10 · Seminario de Pedro Pablo Gómez · 10/12/2026',
    'Los valores por año y por mes salen del optimizador v10 (archivo v10.py). Los totales, acumulados, coberturas, valor actual y tasa de retorno son fórmulas.',
    'Esta planilla no recalcula el plan productivo: si cambia un parámetro técnico o un precio hay que volver a correr el modelo.',
    'Celdas en azul: supuestos editables (gasto anual, tasa de descuento, jornal para la contabilidad económica).',
    'Hojas: Alternativas, Flujo anual (plan escalonado), Flujo mensual (60 meses), Inversiones, Empleo, Parámetros.',
    'Precio al público: relevado local de la Orden. La columna "Con precio de referencia" muestra el mismo plan con el precio de carnicería de ciudad.',
    'Capital de trabajo: estimación de clase G, fuera del flujo mensual.'], 1):
    ws.cell(i, 1, t).font = NB if i == 1 else F()
anchos(ws, [140])
# ---- Alternativas
ws = wb.create_sheet('Alternativas'); ws['A1'] = 'Gasto anual del seminario (USD)'; ws['B1'] = 495000; ws['B1'].font = AZ; ws['A1'].font = NB
cols = ['Alternativa', 'Aporte anual en régimen', 'Flujo en dinero', 'Gasto evitado', 'Cobertura total', 'Cobertura en dinero', 'Aporte con todo el trabajo valuado', 'Déficit máximo de caja mensual', 'Capital de trabajo estimado',
        'Inversión 2027', 'Inversión a diez años', 'Jornales totales', 'Jornales remunerados', 'Puestos remunerados equivalentes', 'Año de maduración', 'Con precio de referencia', 'Con precios 20 % más bajos', 'Con caña a USD 3']
cab(ws, 3, cols); i = 4
for k in ('F25', 'F100', 'S50', 'F200', 'Finf', 'EMP90', 'AGUAEX', 'CONinf', 'Rinf', 'ENPIE'):
    if k not in D: continue
    r = D[k]; fila = [NOM[k], round(r['aporte']), round(r['caja']), None, None, None, round(r['econ']), round(r['cap_mes']), round(r['wc']), round(r['inv1']), round(r['inv10']), round(r['jor']), round(r['jorc']), None, r['madura'], round(r['s_ref']), round(r['s_m20']), round(r['s_cana3'])]
    for j, v in enumerate(fila, 1): ws.cell(i, j, v).font = F()
    ws.cell(i, 4, f'=B{i}-C{i}'); ws.cell(i, 5, f'=B{i}/$B$1'); ws.cell(i, 6, f'=C{i}/$B$1'); ws.cell(i, 14, f'=M{i}/250')
    for j in (5, 6): ws.cell(i, j).number_format = '0.0%'
    for j in (2, 3, 4, 7, 8, 9, 10, 11, 12, 13, 16, 17, 18): ws.cell(i, j).number_format = '#,##0;[Red]-#,##0'
    ws.cell(i, 14).number_format = '0.0'; i += 1
anchos(ws, [52] + [16]*17); ws.freeze_panes = 'B4'
# ---- Flujo anual del plan escalonado
r = D['F100']; R = r['R']; ws = wb.create_sheet('Flujo anual')
ws['A1'] = 'Plan completo escalonado · flujo anual'; ws['A1'].font = NB
ws['A2'] = 'Gasto anual del seminario'; ws['B2'] = '=Alternativas!B1'; ws['A3'] = 'Tasa de descuento'; ws['B3'] = 0.10; ws['B3'].font = AZ; ws['B3'].number_format = '0%'
ws['A4'] = 'Jornal para valuar el trabajo de la Orden'; ws['B4'] = 25; ws['B4'].font = AZ
filas = [('Ventas', 'ventas'), ('Insumos y costos directos', 'costos'), ('Trabajo contratado', 'mo_contratada'), ('Estructura', 'estructura'), ('Administrador', 'coord'), ('Inversión', 'inversion'), ('Reposiciones', 'reposicion'),
         ('Gasto alimentario evitado', 'evitado'), ('Jornales de la Orden', 'jor_hundidos'), ('Jornales remunerados', 'jor_contratados')]
ny = len(R['ventas']); cab(ws, 6, ['Concepto'] + [2027 + y for y in range(ny)])
for i, (n, q) in enumerate(filas, 7):
    ws.cell(i, 1, n).font = F()
    for y in range(ny): c = ws.cell(i, 2 + y, R[q][y]); c.font = F(); c.number_format = '#,##0;[Red]-#,##0'
f0 = 7; rr = dict(ventas=f0, costos=f0+1, mo=f0+2, est=f0+3, adm=f0+4, inv=f0+5, rep=f0+6, evi=f0+7, jo=f0+8, jr=f0+9)
calc = [('Flujo en dinero de la explotación', lambda c: f'={c}{rr["ventas"]}-{c}{rr["costos"]}-{c}{rr["mo"]}-{c}{rr["est"]}-{c}{rr["adm"]}-{c}{rr["inv"]}-{c}{rr["rep"]}'),
        ('Aporte al seminario (flujo más gasto evitado)', lambda c: f'={c}18+{c}{rr["evi"]}'),
        ('Aporte con todo el trabajo valuado', lambda c: f'={c}19-{c}{rr["jo"]}*$B$4'),
        ('Flujo en dinero acumulado', lambda c: f'={c}18' if c == 'B' else f'={CL(ord(c[-1])-65 if len(c)==1 else 0)}21+{c}18'),
        ('Cobertura total del gasto', lambda c: f'={c}19/$B$2'), ('Cobertura en dinero', lambda c: f'={c}18/$B$2')]
for i, (n, fn) in enumerate(calc, 18):
    ws.cell(i, 1, n).font = NB
    for y in range(ny):
        c = CL(2 + y)
        if i == 21: v = f'={c}18' if y == 0 else f'={CL(1 + y)}21+{c}18'
        else: v = fn(c)
        x = ws.cell(i, 2 + y, v); x.font = F(); x.number_format = '0.0%' if i >= 22 else '#,##0;[Red]-#,##0'
ult = CL(1 + ny)
ws['A25'] = 'Valor actual del aporte'; ws['B25'] = f'=B19+NPV($B$3,C19:{ult}19)'; ws['A26'] = 'Valor actual del flujo en dinero'; ws['B26'] = f'=B18+NPV($B$3,C18:{ult}18)'
ws['A27'] = 'Tasa interna de retorno del flujo en dinero'; ws['B27'] = f'=IRR(B18:{ult}18)'; ws['B27'].number_format = '0.0%'
ws['A28'] = 'Déficit máximo acumulado, base anual'; ws['B28'] = f'=-MIN(0,MIN(B21:{ult}21))'; ws['A29'] = 'Aporte medio de 2042 a 2051'; ws['B29'] = f'=AVERAGE(Q19:{ult}19)'
ws['A30'] = 'Cobertura media de 2042 a 2051'; ws['B30'] = '=B29/B2'; ws['B30'].number_format = '0.0%'
for i in (25, 26, 28, 29): ws.cell(i, 2).number_format = '#,##0;[Red]-#,##0'
for i in range(25, 31): ws.cell(i, 1).font = NB
anchos(ws, [46] + [11]*ny); ws.freeze_panes = 'B7'
# ---- Flujo mensual
ws = wb.create_sheet('Flujo mensual'); ws['A1'] = 'Plan completo escalonado · caja mensual de la explotación, 120 meses desde enero de 2027'; ws['A1'].font = NB
cab(ws, 3, ['Mes', 'Año', 'Flujo en dinero del mes', 'Acumulado']); m = r['mensual']
for i, v in enumerate(m):
    f = 4 + i; ws.cell(f, 1, i + 1); ws.cell(f, 2, 2027 + i // 12); ws.cell(f, 3, v).number_format = '#,##0;[Red]-#,##0'
    ws.cell(f, 4, f'=C{f}' if i == 0 else f'=D{f-1}+C{f}').number_format = '#,##0;[Red]-#,##0'
ws['F3'] = 'Déficit máximo acumulado en 120 meses'; ws['G3'] = f'=-MIN(0,MIN(D4:D{3+len(m)}))'; ws['G3'].number_format = '#,##0'
ws['F4'] = 'Mes del déficit máximo'; ws['G4'] = f'=MATCH(MIN(D4:D{3+len(m)}),D4:D{3+len(m)},0)'
ws['F5'] = 'Supuestos de calendario: inversiones en el primer trimestre de cada año; ventas y costos parejos por mes.'
anchos(ws, [8, 8, 22, 16, 3, 44, 14])
# ---- Inversiones
ws = wb.create_sheet('Inversiones'); ws['A1'] = 'Plan completo escalonado · inversión por línea y por año (sin reposiciones)'; ws['A1'].font = NB
cab(ws, 3, ['Línea'] + [2027 + y for y in range(10)] + ['2027', '2028', '2029 a 2031', '2032 a 2036', 'Total']); i = 4
for c, v in r['cat'].items():
    ws.cell(i, 1, c)
    for y in range(10): ws.cell(i, 2 + y, v[y]).number_format = '#,##0'
    ws.cell(i, 12, f'=B{i}'); ws.cell(i, 13, f'=C{i}'); ws.cell(i, 14, f'=SUM(D{i}:F{i})'); ws.cell(i, 15, f'=SUM(G{i}:K{i})'); ws.cell(i, 16, f'=SUM(L{i}:O{i})')
    for j in range(12, 17): ws.cell(i, j).number_format = '#,##0'
    i += 1
ws.cell(i, 1, 'Total').font = NB
for j in range(2, 17): ws.cell(i, j, f'=SUM({CL(j)}4:{CL(j)}{i-1})').number_format = '#,##0'
anchos(ws, [58] + [10]*10 + [12]*5)
# ---- Empleo
ws = wb.create_sheet('Empleo'); cab(ws, 1, ['Alternativa', 'Jornales de la Orden', 'Jornales remunerados', 'Puestos remunerados equivalentes (250 jornales)', 'Puestos permanentes', 'Puestos temporarios', 'Costo anual del trabajo remunerado'])
i = 2
for k in ('F25', 'F100', 'S50', 'F200', 'Finf', 'EMP90'):
    if k not in D: continue
    x = D[k]; ws.cell(i, 1, NOM[k]); ws.cell(i, 2, round(x['jor'] - x['jorc'])); ws.cell(i, 3, round(x['jorc'])); ws.cell(i, 4, f'=C{i}/250'); ws.cell(i, 5, round(x['fte_perm'], 1)); ws.cell(i, 6, f'=D{i}-E{i}'); ws.cell(i, 7, round(x['mo']))
    for j in (4, 6): ws.cell(i, j).number_format = '0.0'
    i += 1
anchos(ws, [52, 16, 16, 22, 16, 16, 20])
# ---- Parámetros
ws = wb.create_sheet('Parámetros'); cab(ws, 1, ['Identificador', 'Concepto', 'Unidad', 'Conservador', 'Central', 'Optimizado', 'Clase', 'Fuente', 'Fecha', 'Lugar', 'Nota'])
for i, x in enumerate(P['parametros'], 2):
    for j, q in enumerate(('id', 'concepto', 'unidad', 'conservador', 'central', 'optimizado', 'clase', 'fuente', 'fecha', 'lugar', 'nota'), 1): ws.cell(i, j, x.get(q)).font = F()
anchos(ws, [20, 52, 16, 12, 12, 12, 7, 70, 12, 20, 50]); ws.freeze_panes = 'A2'
ws2 = wb.create_sheet('Heredados'); cab(ws2, 1, ['Identificador', 'Concepto', 'Valor del escenario central', 'Clase', 'Fuente'])
for i, x in enumerate(P['heredados'], 2):
    ws2.cell(i, 1, x['id']); ws2.cell(i, 2, x['concepto']); ws2.cell(i, 3, json.dumps(x['central'], ensure_ascii=False) if isinstance(x['central'], (list, dict)) else x['central']); ws2.cell(i, 4, x['clase']); ws2.cell(i, 5, x['fuente'])
anchos(ws2, [26, 60, 50, 7, 60])
for w in wb.worksheets:
    for row in w.iter_rows():
        for c in row:
            if c.font is None or c.font.name != 'Arial': c.font = F(bold=c.font.bold if c.font else False, color=c.font.color if c.font else None)
wb.save('/home/claude/out/SSEE modelo financiero v10.xlsx'); print('xlsx ok')
