# -*- coding: utf-8 -*-
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL
D = json.load(open('/home/claude/v11/res_post11.json')); P = json.load(open('/home/claude/v10/params10.json')); AN = json.load(open('/home/claude/v11/analisis11.json'))
wb = Workbook(); F = lambda **k: Font(**{**dict(name='Arial', size=10), **k}); H = PatternFill('solid', fgColor='DDE6EE'); AZ = F(color='0000FF'); NB = F(bold=True); NUM = '#,##0;[Red]-#,##0'
def cab(ws, fila, cols):
    for j, c in enumerate(cols, 1):
        x = ws.cell(fila, j, c); x.font = NB; x.fill = H; x.alignment = Alignment(wrap_text=True, vertical='top')
def anchos(ws, w):
    for j, a in enumerate(w, 1): ws.column_dimensions[CL(j)].width = a
REC = D['_frontera']['175']
NOM = dict(P5='Plan base con el menor efectivo externo', P10='Plan base (tope de USD 30.000)', P20='Plan base (tope de USD 40.000)', S30='Plan base (tope de USD 50.000)', S50='Plan base (tope de USD 75.000)', BASE='Plan base sin tope',
           BASEng='Plan base sin comprador de caña curada', BASEag='Plan base sin pozos nuevos ni albarrada (sin café ni cacao)', BASEngag='Plan base sin comprador de caña y sin agua adicional',
           C100='Crecimiento por reinversión con tope de USD 100.000', C125='Crecimiento por reinversión con tope de USD 125.000', C150='Crecimiento por reinversión con tope de USD 150.000', C160='Crecimiento por reinversión con tope de USD 160.000',
           C175='Crecimiento por reinversión con tope de USD 175.000', C200='Crecimiento por reinversión con tope de USD 200.000', C250='Crecimiento por reinversión con tope de USD 250.000', C300='Crecimiento por reinversión con tope de USD 300.000',
           C400='Crecimiento por reinversión con tope de USD 400.000', K200='Optimizador con tope anual de USD 200.000', K300='Optimizador con tope anual de USD 300.000', INF='Plan con granjas y venta directa, sin tope de efectivo',
           EMP90='Máximo empleo con 90 % del valor actual', NG='Granjas y venta directa sin comprador de caña curada', AGX='Granjas y venta directa sin pozos nuevos ni albarrada', TIL0='Granjas y venta directa si los estanques no pierden agua',
           PED='Granjas y venta por pedidos sin local', REF='Mejor plan con precio de referencia de ciudad', CON='Columna conservadora con precio local', OPT='Columna optimizada con precio local')
ORD = ['P5', 'P10', 'P20', 'S30', 'S50', 'BASE', 'BASEng', 'BASEag', 'BASEngag', 'C100', 'C125', 'C150', 'C160', 'C175', 'C200', 'C250', 'C300', 'C400', 'K200', 'K300', 'INF', 'EMP90', 'NG', 'AGX', 'TIL0', 'PED', 'REF', 'CON', 'OPT']
CK = sorted([k for k in D if k[0] == 'C' and k[1:2].isdigit()], key=lambda k: (D[k]['cap'], D[k]['cap_mes']))
for k in CK: NOM[k] = 'Crecimiento por reinversión con tope de USD ' + f"{round(D[k]['cap']):,}".replace(',', '.')
ORD = [k for k in ORD if k in D and not (k[0] == 'C' and k[1:2].isdigit())]; i_ = ORD.index('K200') if 'K200' in ORD else len(ORD); ORD = ORD[:i_] + CK + ORD[i_:]
RIESGO = lambda r: 'Bajo frente a precios de alimentos; depende del comprador de caña' if r['pv'] < 0.05 else 'Alto: con precio de referencia el aporte es negativo'
CERT = lambda k: 'G' if k in ('PED', 'OPT', 'TIL0') else 'E y G'
# ---- Leeme
ws = wb.active; ws.title = 'Leeme'
for i, t in enumerate(['Modelo financiero de la versión 11 · Seminario de Pedro Pablo Gómez · 10/12/2026',
    'Los valores por año y por mes salen del modelo v11 (archivos v11.py, crece11.py y post11.py). Totales, acumulados, coberturas, valor actual, tasa de retorno, anualidades y volúmenes de internalización son fórmulas.',
    'Esta planilla no recalcula el plan productivo: si cambia un parámetro técnico o un precio hay que volver a correr el modelo. El procedimiento está en la hoja Procedimiento.',
    'Celdas en azul: supuestos editables.',
    'El capital de trabajo está dentro de la inversión de cada año y dentro del flujo mensual. La columna «Efectivo externo» es el déficit máximo del flujo mensual acumulado en 180 meses.',
    'Precio al público: relevado local de la Orden. La columna «Con precio de referencia» muestra el mismo plan con el precio de carnicería de ciudad.',
    'Régimen: promedio de 2042 a 2051. Las decisiones de inversión del modelo terminan en 2036.',
    'Clases de certidumbre: A medición directa, B cotización formal, C fuente oficial, D referencia técnica, E precio comercial publicado o relevado, F referencia histórica o indirecta, G hipótesis.'], 1):
    ws.cell(i, 1, t).font = NB if i == 1 else F()
anchos(ws, [170])
# ---- Alternativas
ws = wb.create_sheet('Alternativas'); ws['A1'] = 'Gasto anual del seminario (USD)'; ws['B1'] = 495000; ws['B1'].font = AZ; ws['A1'].font = NB
cols = ['Alternativa', 'Aporte anual en régimen', 'Flujo monetario en régimen', 'Gasto evitado', 'Cobertura total', 'Cobertura en dinero', 'Aporte con todo el trabajo valuado', 'Efectivo externo con capital de trabajo', 'Mes del déficit máximo', 'Meses con caja acumulada negativa',
        'Capital de trabajo incluido', 'Inversión 2027', 'Inversión a diez años', 'Jornales totales', 'Jornales remunerados', 'Empleo remunerado (puestos de 250 jornales)', 'Primer ingreso', 'Maduración', 'Valor actual del aporte al 10 %', 'Tasa de retorno del flujo monetario',
        'Aporte acumulado 2027 a 2036', 'Flujo monetario acumulado 2027 a 2036', 'Con precio de referencia', 'Sólo chacinados a precio de referencia', 'Con precios 10 % más bajos', 'Con precios 20 % más bajos', 'Con caña a USD 3', 'Con maíz en el techo de la banda', 'Con dieta de pollo de mínimo costo', 'Riesgo', 'Certidumbre']
cab(ws, 3, cols); i = 4
for k in ORD:
    r = D[k]; fila = [NOM[k], round(r['aporte']), round(r['caja']), None, None, None, round(r['econ']), round(r['cap_mes']), r['mes_min'], r['meses_exposicion'], round(r['wc_incluido']), round(r['inv1']), round(r['inv10']), round(r['jor']), round(r['jorc']), None,
                              r['primer_ingreso'], r['madura'], round(r['van']), r['tir_caja'], round(r['acum10']), round(r['caja_acum10']), round(r['s_ref']), round(r['s_chac_ref']), round(r['s_m10']), round(r['s_m20']), round(r['s_cana3']), round(r['s_maiz_techo']), round(r['s_dieta']), RIESGO(r), CERT(k)]
    for j, v in enumerate(fila, 1): ws.cell(i, j, v).font = F()
    ws.cell(i, 4, f'=B{i}-C{i}'); ws.cell(i, 5, f'=B{i}/$B$1'); ws.cell(i, 6, f'=C{i}/$B$1'); ws.cell(i, 16, f'=O{i}/250')
    for j in (5, 6, 20): ws.cell(i, j).number_format = '0.0%'
    for j in (2, 3, 4, 7, 8, 11, 12, 13, 14, 15, 19, 21, 22, 23, 24, 25, 26, 27, 28, 29): ws.cell(i, j).number_format = NUM
    ws.cell(i, 16).number_format = '0.0'; i += 1
anchos(ws, [58] + [15]*28 + [58, 10]); ws.freeze_panes = 'B4'
FILA = {k: 4 + n for n, k in enumerate(ORD)}
# ---- Frontera
ws = wb.create_sheet('Frontera'); ws['A1'] = 'Mejor plan encontrado para cada tope de efectivo externo acumulado (capital de trabajo incluido)'; ws['A1'].font = NB
cab(ws, 3, ['Tope de efectivo externo', 'Plan', 'Efectivo externo usado', 'Aporte anual en régimen', 'Cobertura total', 'Flujo monetario', 'Cobertura en dinero', 'Empleo remunerado', 'Maduración', 'Valor actual del aporte', 'Observación'])
fr = D['_frontera']; i = 4
OBS = {0: 'Ni el plan vacío entra: la estructura cuesta USD 396 antes de la primera venta.', 10: 'No se encontró plan con café y cacao. No está demostrado que no exista.', 20: 'El plan base más chico encontrado necesita USD 20.511.',
       75: 'El bloque comercial todavía no entra: mejor el plan base.', 100: 'Primer tope en el que entra el bloque comercial. En 2036 sigue creciendo.', 125: 'En 2036 sigue creciendo.', 160: 'Tope agregado para ubicar el cruce del 60 %.'}
for c in [0, 10, 20, 30, 40, 50, 75, 100, 125, 150, 160, 175, 200, 250, 300, 400]:
    k = fr.get(str(c)); ws.cell(i, 1, c*1000).number_format = NUM
    if k:
        f = FILA[k]; ws.cell(i, 2, NOM[k])
        for j, col in ((3, 'H'), (4, 'B'), (5, 'E'), (6, 'C'), (7, 'F'), (8, 'P'), (9, 'R'), (10, 'S')): ws.cell(i, j, f'=Alternativas!{col}{f}')
        for j in (3, 4, 6, 10): ws.cell(i, j).number_format = NUM
        for j in (5, 7): ws.cell(i, j).number_format = '0.0%'
        ws.cell(i, 8).number_format = '0.0'
    else: ws.cell(i, 2, 'Sin plan encontrado')
    ws.cell(i, 11, OBS.get(c, '')); i += 1
anchos(ws, [18, 58, 16, 16, 12, 16, 12, 12, 12, 16, 80])
# ---- Flujo anual del plan recomendado
r = D[REC]; R = r['R']; ws = wb.create_sheet('Flujo anual')
ws['A1'] = NOM[REC] + ' · flujo anual'; ws['A1'].font = NB
ws['A2'] = 'Gasto anual del seminario'; ws['B2'] = '=Alternativas!B1'; ws['A3'] = 'Tasa de descuento'; ws['B3'] = 0.10; ws['B3'].font = AZ; ws['B3'].number_format = '0%'
ws['A4'] = 'Jornal para valuar el trabajo de la Orden'; ws['B4'] = 25; ws['B4'].font = AZ
filas = [('Ventas', 'ventas'), ('Insumos y costos directos', 'costos'), ('Trabajo contratado', 'mo_contratada'), ('Estructura', 'estructura'), ('Administrador', 'coord'), ('Inversión con capital de trabajo', 'inversion'), ('Reposiciones', 'reposicion'),
         ('Gasto alimentario evitado', 'evitado'), ('Jornales totales', 'jornales'), ('Jornales remunerados', 'jor_contratados')]
ny = len(R['ventas']); cab(ws, 6, ['Concepto'] + [2027 + y for y in range(ny)])
for i, (n, q) in enumerate(filas, 7):
    ws.cell(i, 1, n).font = F()
    for y in range(ny): c = ws.cell(i, 2 + y, R[q][y]); c.font = F(); c.number_format = NUM
ult = CL(1 + ny)
for i, n in enumerate(['Flujo monetario de la explotación', 'Aporte al seminario (flujo más gasto evitado)', 'Aporte con todo el trabajo valuado', 'Flujo monetario acumulado', 'Aporte acumulado', 'Cobertura total del gasto', 'Cobertura en dinero'], 18):
    ws.cell(i, 1, n).font = NB
    for y in range(ny):
        c = CL(2 + y); p = CL(1 + y)
        v = {18: f'={c}7-{c}8-{c}9-{c}10-{c}11-{c}12-{c}13', 19: f'={c}18+{c}14', 20: f'={c}19-({c}15-{c}16)*$B$4', 21: f'={c}18' if y == 0 else f'={p}21+{c}18', 22: f'={c}19' if y == 0 else f'={p}22+{c}19', 23: f'={c}19/$B$2', 24: f'={c}18/$B$2'}[i]
        x = ws.cell(i, 2 + y, v); x.font = F(); x.number_format = '0.0%' if i >= 23 else NUM
ws['A27'] = 'Valor actual del aporte'; ws['B27'] = f'=B19+NPV($B$3,C19:{ult}19)'; ws['A28'] = 'Valor actual del flujo monetario'; ws['B28'] = f'=B18+NPV($B$3,C18:{ult}18)'
ws['A29'] = 'Tasa interna de retorno del flujo monetario'; ws['B29'] = f'=IRR(B18:{ult}18)'; ws['B29'].number_format = '0.0%'
ws['A30'] = 'Déficit máximo acumulado, base anual'; ws['B30'] = f'=-MIN(0,MIN(B21:{ult}21))'; ws['A31'] = 'Aporte medio de 2042 a 2051'; ws['B31'] = f'=AVERAGE(Q19:{ult}19)'
ws['A32'] = 'Cobertura media de 2042 a 2051'; ws['B32'] = '=B31/B2'; ws['B32'].number_format = '0.0%'; ws['A33'] = 'Flujo monetario medio de 2042 a 2051'; ws['B33'] = f'=AVERAGE(Q18:{ult}18)'; ws['A34'] = 'Cobertura en dinero media de 2042 a 2051'; ws['B34'] = '=B33/B2'; ws['B34'].number_format = '0.0%'
for i in (27, 28, 30, 31, 33): ws.cell(i, 2).number_format = NUM
for i in range(27, 35): ws.cell(i, 1).font = NB
anchos(ws, [46] + [11]*ny); ws.freeze_panes = 'B7'
# ---- Flujos comparables
ws = wb.create_sheet('Flujos comparables'); ws['A1'] = 'Flujo monetario y aporte por año de cada alternativa, con sus acumulados'; ws['A1'].font = NB
cab(ws, 3, ['Alternativa', 'Serie'] + [2027 + y for y in range(ny)]); i = 4
for k in ORD:
    x = D[k]['R']
    for n, q in (('Flujo monetario', 'caja_unidad'), ('Aporte', 'aporte')):
        ws.cell(i, 1, NOM[k]); ws.cell(i, 2, n)
        for y in range(ny): ws.cell(i, 3 + y, x[q][y]).number_format = NUM
        ws.cell(i + 1, 1, NOM[k]); ws.cell(i + 1, 2, n + ' acumulado')
        for y in range(ny): ws.cell(i + 1, 3 + y, f'={CL(3+y)}{i}' if y == 0 else f'={CL(2+y)}{i+1}+{CL(3+y)}{i}').number_format = NUM
        i += 2
anchos(ws, [58, 26] + [11]*ny); ws.freeze_panes = 'C4'
# ---- Flujo mensual
ws = wb.create_sheet('Flujo mensual'); ws['A1'] = NOM[REC] + ' · caja mensual de la explotación con capital de trabajo, 180 meses desde enero de 2027'; ws['A1'].font = NB
cab(ws, 3, ['Mes', 'Año', 'Flujo monetario del mes', 'Acumulado']); m = r['mensual']; fin = 3 + len(m)
for i, v in enumerate(m):
    f = 4 + i; ws.cell(f, 1, i + 1); ws.cell(f, 2, 2027 + i // 12); ws.cell(f, 3, v).number_format = NUM
    ws.cell(f, 4, f'=C{f}' if i == 0 else f'=D{f-1}+C{f}').number_format = NUM
ws['F3'] = 'Efectivo externo: déficit máximo acumulado'; ws['G3'] = f'=-MIN(0,MIN(D4:D{fin}))'; ws['G3'].number_format = '#,##0'
ws['F4'] = 'Mes del déficit máximo'; ws['G4'] = f'=MATCH(MIN(D4:D{fin}),D4:D{fin},0)'
ws['F5'] = 'Meses con caja acumulada negativa'; ws['G5'] = f'=COUNTIF(D4:D{fin},"<0")'
ws['F6'] = 'Último mes con caja acumulada negativa'; ws['G6'] = f'=SUMPRODUCT(MAX((D4:D{fin}<0)*A4:A{fin}))'
ws['F8'] = 'Supuestos de calendario: inversiones y capital de trabajo en el primer trimestre de cada año; granos en sus meses de siembra; ventas y demás costos parejos por mes; el primer año arranca en abril.'
anchos(ws, [8, 8, 22, 16, 3, 44, 14])
# ---- Inversiones
ws = wb.create_sheet('Inversiones'); ws['A1'] = NOM[REC] + ' · inversión por línea y por año, con capital de trabajo y sin reposiciones'; ws['A1'].font = NB
cab(ws, 3, ['Línea'] + [2027 + y for y in range(10)] + ['Total']); i = 4
for c, v in r['cat'].items():
    ws.cell(i, 1, c)
    for y in range(10): ws.cell(i, 2 + y, v[y]).number_format = '#,##0'
    ws.cell(i, 12, f'=SUM(B{i}:K{i})').number_format = '#,##0'; i += 1
ws.cell(i, 1, 'Total').font = NB
for j in range(2, 13): ws.cell(i, j, f'=SUM({CL(j)}4:{CL(j)}{i-1})').number_format = '#,##0'
i += 1; ws.cell(i, 1, 'De ese total, capital de trabajo')
for y in range(10): ws.cell(i, 2 + y, r['wc_ruta'][y]).number_format = '#,##0'
ws.cell(i, 12, f'=SUM(B{i}:K{i})').number_format = '#,##0'
i += 2; ws.cell(i, 1, 'Ruta de crecimiento').font = NB; i += 1
RU = dict(PV='Consumidores atendidos (miles)', POC='Lotes de 100 pollos por año', CEC='Lotes de 10 cerdos por año', CHA='Chacinados (toneladas por año)', FLE='Consumidores atendidos con camión propio (miles)', PRE='Cañas curadas (miles por año)', QUE='Queso (lotes de 10.000 litros)', TIL='Estanques (hectáreas)')
for a, n in RU.items():
    if a in r['ruta']:
        ws.cell(i, 1, n)
        for y in range(10): ws.cell(i, 2 + y, r['ruta'][a][y])
        i += 1
i += 1; ws.cell(i, 1, 'Año de cada inversión fija').font = NB; i += 1
FN = dict(BOD='Bodega', EXT='Extracción de miel', VIV='Vivero', RIE='Riego', MOL2='Molino y mezcladora de alimento', FRIO='Camión con frío', SALA='Sala de despiece y chacinados', TOS='Tostadora de maní', LAC='Quesería', PRES='Planta de preservado', SIT='Sitio de granjas: acometidas y cerco',
          CAM='Camino al sitio de granjas', SALm='Faena avícola básica', BEN='Beneficio de café', POZO2='Segundo pozo', POZO3='Tercer pozo', ALB='Albarrada')
for q, v in list(r['plan']['fix'].items()) + list(r['plan']['wat'].items()):
    if v is not None: ws.cell(i, 1, FN.get(q, q)); ws.cell(i, 2, 2027 + v); i += 1
anchos(ws, [58] + [11]*11)
# ---- Módulos
ws = wb.create_sheet('Módulos'); ws['A1'] = 'Bloque de granjas en módulos: inversión de entrada y regla de internalización'; ws['A1'].font = NB
ws['A2'] = 'Tasa de descuento'; ws['B2'] = 0.10; ws['B2'].font = AZ; ws['B2'].number_format = '0%'
cab(ws, 4, ['Componente', 'Inversión en la versión 10', 'Opción de entrada', 'Inversión de entrada', 'Opción propia', 'Inversión propia', 'Vida útil (años)', 'Anualidad de la opción propia', 'Ahorro unitario al internalizar', 'Unidad', 'Volumen anual desde el que conviene', 'Volumen para pagarla en un año', 'Clase', 'Nota'])
MOD = [('Sitio: acometidas y cerco', 26850, 'Núcleo fijo y plataforma por m² de galpón', 8000, 'Igual', 8000, 20, None, None, 'USD 5,1 por m² de galpón', 'G', 'La plataforma se paga a medida que se suman galpones.'),
       ('Camino al sitio (596 m)', 6705, 'Camino', 6705, 'Igual', 6705, 20, None, None, '', 'G', 'No se puede partir.'),
       ('Bodega', 1800, 'Bodega', 1800, 'Igual', 1800, 20, None, None, '', 'G', ''),
       ('Alimento de pollos', 20700, 'Balanceado comprado a USD 0,80 por kg', 0, 'Molino y mezcladora, alimento en harina', 8729, 15, 0.80 - AN['presupuesto']['c_pollo'], 'kg de alimento', 'E y D', 'La elaboración por terceros conviene si cobra menos que el ahorro unitario. Sin cotización.'),
       ('Alimento de cerdos', None, 'Balanceado comprado a USD 0,80 por kg', 0, 'El mismo molino', 8729, 15, 0.80 - AN['presupuesto']['c_cerdo'], 'kg de alimento', 'E y D', ''),
       ('Peletizadora', None, 'Sin peletizar', 0, 'Peletizadora sobre el molino', 20700 - 8729, 15, None, 'mejora de conversión sin demostrar', 'G', 'Entra sólo si una prueba muestra una mejora de conversión que pague la anualidad.'),
       ('Faena de pollos', 23000, 'Faena manual en módulo básico', 6000, 'Igual', 6000, 15, None, 'ave', 'G', 'Faena por terceros sin cotización: conviene el módulo propio si el tercero cobra por ave más que la anualidad dividida por las aves del año.'),
       ('Despiece y chacinados', None, 'Sin chacinados', 0, 'Sala de despiece y chacinados', 23000, 15, 7.09, 'kg de chacinado a precio local', 'G y E', 'Inversión poco reversible: entra cuando el precio del chacinado esté confirmado.'),
       ('Frío y transporte', 28000, 'Flete contratado: USD 4.800 por año cada 1.000 consumidores', 0, 'Camión con frío', 28000, 10, 4800, 'mil consumidores', 'G', 'El costo de operación del camión ya está dentro del costo del punto de venta.'),
       ('Punto de venta', 8000, 'Pedidos con reparto, sin local: USD 2.000 y USD 21.000 por año cada 1.000 consumidores', 2000, 'Local propio: USD 10.000 con existencias y USD 32.400 por año', 10000, 10, None, 'mil consumidores', 'G', 'El costo del canal por pedidos es una hipótesis: es lo primero que mide la prueba piloto.')]
for i, x in enumerate(MOD, 5):
    n, v10_, e, ie, p, ip, vida, ah, un, cl, nota = x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9] if len(x) == 12 else x[9], x[-1]
    cl = x[-2]
    ws.cell(i, 1, n); ws.cell(i, 2, v10_); ws.cell(i, 3, e); c = ws.cell(i, 4, ie); c.font = AZ; ws.cell(i, 5, p); c = ws.cell(i, 6, ip); c.font = AZ; c = ws.cell(i, 7, vida); c.font = AZ
    ws.cell(i, 8, f'=-PMT($B$2,G{i},F{i}-D{i})').number_format = '#,##0'
    if isinstance(ah, (int, float)):
        c = ws.cell(i, 9, round(ah, 3)); c.font = AZ; ws.cell(i, 11, f'=H{i}/I{i}').number_format = '#,##0.0'; ws.cell(i, 12, f'=(F{i}-D{i})/I{i}').number_format = '#,##0.0'
    ws.cell(i, 10, un if isinstance(un, str) else ''); ws.cell(i, 13, cl); ws.cell(i, 14, nota)
    for j in (2, 4, 6): ws.cell(i, j).number_format = '#,##0'
i = 5 + len(MOD); ws.cell(i, 1, 'Entrada mínima con pollos, balanceado comprado y flete').font = NB; ws.cell(i, 4, '=D5+D6+D7+D11').number_format = '#,##0'
ws.cell(i + 1, 1, 'Entrada con molino propio y sala de chacinados').font = NB; ws.cell(i + 1, 4, '=D5+D6+D7+D11+F8+F12').number_format = '#,##0'
ws.cell(i + 2, 1, 'Bloque fijo de la versión 10 (sin puntos de venta)').font = NB; ws.cell(i + 2, 4, '=SUM(B5:B13)').number_format = '#,##0'
anchos(ws, [30, 14, 44, 14, 44, 14, 10, 14, 14, 26, 16, 16, 8, 90])
# ---- Canales
ws = wb.create_sheet('Canales'); ws['A1'] = 'Margen en efectivo por kg, por producto y canal'; ws['A1'].font = NB
ws['A2'] = 'kg vendidos por cada 1.000 consumidores y año'; ws['B2'] = 42000; ws['B2'].font = AZ
cab(ws, 4, ['Canal', 'Inversión cada 1.000 consumidores', 'Costo anual cada 1.000 consumidores', 'Descuento sobre el precio', 'Costo por kg'])
CAN = [('Local propio con flete contratado', 10000, 32400, 0), ('Local propio con camión', 10000, 27600, 0), ('Pedidos con reparto, sin local', 2000, 21000, 0), ('Comercio asociado', 0, 7800, 0.20)]
for i, (n, iv, c, d) in enumerate(CAN, 5):
    ws.cell(i, 1, n); ws.cell(i, 2, iv).font = AZ; ws.cell(i, 3, c).font = AZ; x = ws.cell(i, 4, d); x.font = AZ; x.number_format = '0%'; ws.cell(i, 5, f'=C{i}/$B$2').number_format = '0.00'
cab(ws, 11, ['Producto', 'Costo en efectivo por kg', 'Precio local por kg', 'Precio de referencia por kg'] + [f'{n} · local' for n, *_ in CAN] + [f'{n} · referencia' for n, *_ in CAN])
M = AN['margen']; LBK = 2.2046226
PR = [('Pollo con alimento propio', M['pollo_alimento_propio']['costo'], 1.70*LBK, 1.25*LBK), ('Pollo con balanceado comprado', M['pollo_balanceado_comprado']['costo'], 1.70*LBK, 1.25*LBK), ('Cerdo en canal, ciclo completo', M['cerdo_ciclo_completo']['costo'], 2.25*0.85*LBK, 1.90*0.85*LBK),
      ('Cerdo en canal, lechón comprado', M['cerdo_engorde']['costo'], 2.25*0.85*LBK, 1.90*0.85*LBK), ('Chacinado', 1.2*M['cerdo_ciclo_completo']['costo'] + 0.6, 5.00*LBK, 2.00*LBK)]
for i, (n, c, pl, pr) in enumerate(PR, 12):
    ws.cell(i, 1, n); x = ws.cell(i, 2, round(c, 3)); x.font = AZ; x = ws.cell(i, 3, round(pl, 3)); x.font = AZ; x = ws.cell(i, 4, round(pr, 3)); x.font = AZ
    for j in range(4):
        ws.cell(i, 5 + j, f'=$C{i}*(1-$D${5+j})-$B{i}-$E${5+j}').number_format = '0.00;[Red]-0.00'; ws.cell(i, 9 + j, f'=$D{i}*(1-$D${5+j})-$B{i}-$E${5+j}').number_format = '0.00;[Red]-0.00'
ws['A18'] = 'El precio local es el relevado por la Orden (clase E). El precio de referencia es el de carnicería de ciudad (clase E). Los costos de canal son hipótesis (clase G).'
anchos(ws, [36, 18, 18, 18] + [18]*8)
# ---- Dietas
ws = wb.create_sheet('Dietas'); ws['A1'] = 'Dietas de mínimo costo por categoría (programación lineal sobre maíz, soya, polvillo de arroz, aceite y núcleo)'; ws['A1'].font = NB
cab(ws, 3, ['Categoría', 'Maíz %', 'Torta de soya %', 'Polvillo de arroz %', 'Aceite %', 'Núcleo %', 'Costo USD por kg']); DN = dict(pollo_inicio='Pollo, inicio', pollo_engorde='Pollo, engorde', ponedora='Ponedora', cerdo_crecimiento='Cerdo, crecimiento', cerdo_engorde='Cerdo, engorde', cerda_gestacion='Cerda, gestación', cerda_lactacion='Cerda, lactancia')
for i, (k, n) in enumerate(DN.items(), 4):
    d = AN['dietas'][k]; ws.cell(i, 1, n)
    for j, q in enumerate(('maiz', 'soya', 'polvillo', 'aceite', 'nucleo'), 2): ws.cell(i, j, d['mezcla'][q])
    ws.cell(i, 7, round(d['costo'], 4)).number_format = '0.000'
ws['A13'] = 'Presupuesto de alimento'; ws['A13'].font = NB; cab(ws, 14, ['Etapa', 'kg', 'Fila de dieta', 'Costo USD'])
pr = AN['presupuesto']; EP = [('Pollos, inicio (lote de 100)', pr['pollo_lote']['inicio'], 4), ('Pollos, engorde (lote de 100)', pr['pollo_lote']['engorde'], 5), ('Cerda, gestación por cerdo vendido', pr['cerdo']['gestacion'] + pr['cerdo']['padrillo'], 9), ('Cerda, lactancia por cerdo vendido', pr['cerdo']['lactacion'], 10),
      ('Lechón y crecimiento', pr['cerdo']['lechon'] + pr['cerdo']['crecimiento'], 7), ('Engorde', pr['cerdo']['engorde'], 8)]
for i, (n, kg, f) in enumerate(EP, 15):
    ws.cell(i, 1, n); x = ws.cell(i, 2, round(kg, 1)); x.font = AZ; ws.cell(i, 3, f); ws.cell(i, 4, f'=B{i}*INDEX($G$4:$G$10,C{i}-3)').number_format = '0.00'
ws['A22'] = 'Alimento por lote de 100 pollos (kg)'; ws['B22'] = '=B15+B16'; ws['A23'] = 'Costo de alimento por lote de 100 pollos'; ws['B23'] = '=D15+D16'; ws['A24'] = 'Costo por kg de alimento de pollo'; ws['B24'] = '=B23/B22'
ws['A25'] = 'Alimento por cerdo vendido en ciclo completo, con 3 % de mortalidad (kg)'; ws['B25'] = '=SUM(B17:B20)*1.03'; ws['A26'] = 'Costo de alimento por cerdo vendido'; ws['B26'] = '=SUM(D17:D20)*1.03'; ws['A27'] = 'Costo por kg de alimento de cerdo'; ws['B27'] = '=B26/B25'
for i in (23, 24, 26, 27): ws.cell(i, 2).number_format = '0.000' if i in (24, 27) else '0.00'
ws['A29'] = 'Composición de ingredientes: tablas generales (clase D). Precios de aceite (USD 1,40 por kg) y polvillo (USD 0,25 por kg): hipótesis (clase G). Maíz: banda oficial. Soya y núcleo: base de parámetros.'
anchos(ws, [58, 12, 16, 18, 12, 12, 18])
# ---- Mano de obra
ws = wb.create_sheet('Mano de obra'); ws['A1'] = NOM[REC] + ' · jornales por mes en régimen'; ws['A1'].font = NB
ws['A2'] = 'Jornales por mes que aporta la Orden (6.250 por año, sin comprobar)'; ws['B2'] = round(r['cap_h'], 1); ws['B2'].font = AZ; ws['A3'] = 'Días de trabajo por mes'; ws['B3'] = 26; ws['B3'].font = AZ
MES = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic']; cab(ws, 5, ['Grupo'] + MES + ['Año']); i = 6
for g, v in r['mo_grupo'].items():
    ws.cell(i, 1, g)
    for m_ in range(12): ws.cell(i, 2 + m_, v[m_]).number_format = '#,##0'
    ws.cell(i, 14, f'=SUM(B{i}:M{i})').number_format = '#,##0'; i += 1
f1, f2 = 6, i - 1
for n, fn in (('Total del mes', lambda c: f'=SUM({c}{f1}:{c}{f2})'), ('Personas por día', lambda c: f'={c}{i}/$B$3'), ('Personas por semana (jornales de seis días)', lambda c: f'={c}{i}/$B$3*6'), ('Jornales remunerados', lambda c: f'=MAX(0,{c}{i}-$B$2)'), ('Puestos remunerados del mes', lambda c: f'={c}{i+3}/$B$3')):
    k_ = {'Total del mes': i, 'Personas por día': i + 1, 'Personas por semana (jornales de seis días)': i + 2, 'Jornales remunerados': i + 3, 'Puestos remunerados del mes': i + 4}[n]
    ws.cell(k_, 1, n).font = NB
    for m_ in range(12): ws.cell(k_, 2 + m_, fn(CL(2 + m_))).number_format = '#,##0.0'
ws.cell(i, 14, f'=SUM(B{i}:M{i})').number_format = '#,##0'; ws.cell(i + 3, 14, f'=SUM(B{i+3}:M{i+3})').number_format = '#,##0'
ws.cell(i + 6, 1, 'El reparto por grupo usa el perfil mensual de cada actividad. El modelo suma además jornales de obra en los años de inversión.')
anchos(ws, [46] + [9]*13)
# ---- Agua
ws = wb.create_sheet('Agua'); ws['A1'] = NOM[REC] + ' · agua en mes seco (m³ por mes)'; ws['A1'].font = NB
cab(ws, 3, ['Concepto'] + [2027 + y for y in range(ny)])
ws.cell(4, 1, 'Demanda productiva'); ws.cell(5, 1, 'Disponible para producción'); ws.cell(6, 1, 'Margen')
for y in range(ny):
    ws.cell(4, 2 + y, R['agua_dem'][y]).number_format = '#,##0'; ws.cell(5, 2 + y, R['agua_disp'][y]).number_format = '#,##0'; ws.cell(6, 2 + y, f'={CL(2+y)}5-{CL(2+y)}4').number_format = NUM
ws['A8'] = 'Demanda en régimen por grupo'; ws['A8'].font = NB
for i, (g, v) in enumerate(r['agua_grupo'].items(), 9): ws.cell(i, 1, g); ws.cell(i, 2, v).number_format = '#,##0'
ws['A16'] = 'Estanques: pérdida supuesta por evaporación e infiltración (mm por día)'; ws['B16'] = 5; ws['B16'].font = AZ; ws['A17'] = 'Reposición por hectárea de espejo y por mes (m³)'; ws['B17'] = '=B16*10*30'
ws['A18'] = 'La pérdida de 5 mm por día es una hipótesis (clase G). Se mide con una regla en un estanque de prueba durante cuatro semanas secas.'
anchos(ws, [58] + [10]*ny)
# ---- Regulatoria
ws = wb.create_sheet('Regulatoria'); cab(ws, 1, ['Actividad', 'Trámite', 'Organismo', 'Requisitos publicados', 'Costo publicado', 'Vigencia', 'Plazo', 'Qué falta confirmar', 'Fuente'])
REG = [('Granja porcina', 'Certificado zoosanitario de producción y movilidad', 'Agencia de Regulación y Control Fito y Zoosanitario', 'Solicitud; representante técnico; informe de factibilidad; escritura o pago predial; asesoramiento técnico; inspección con lista de verificación (anexo 3 comercial e industrial, anexo 4 traspatio comercial y productor pequeño)', 'Sin costo', 'Indefinida mientras se mantengan los parámetros sanitarios', '10 días para revisión e inspección, 5 para subsanar, 5 para respuesta', 'Número de animales de cada categoría y porcentaje mínimo de la lista de verificación: están en el texto de la Resolución 0287, que no se pudo abrir', 'gob.ec, trámite ARCFZ-006-01-01'),
       ('Granja avícola', 'Certificado zoosanitario de producción y movilidad', 'Agencia de Regulación y Control Fito y Zoosanitario', 'Solicitud; constancia de asesoramiento de un veterinario autorizado; escritura o contrato de arrendamiento; inspección de aislamiento, bioseguridad e higiene (lista de verificación, anexo 5 de la Resolución 0286)', 'Sin costo', 'No publicada', '3 días laborables en línea', 'Distancias mínimas de aislamiento y cantidad de aves desde la que aplica', 'gob.ec, trámite de granjas avícolas'),
       ('Chacinados, despiece y quesería', 'Permiso de funcionamiento de procesadora de alimentos', 'ARCSA', 'RUC; solicitud en línea; categorización del Ministerio de Producción; responsable técnico', 'Industria 331,20; mediana 220,80; pequeña 165,60; microempresa 0; artesanal 0. Organizaciones de economía popular y solidaria: sin costo', 'Un año calendario', 'En línea', 'Tasas vigentes tras la resolución ARCSA de marzo de 2026; categoría que corresponde a la Orden', 'gob.ec, trámite de procesadoras de alimentos (página actualizada el 24/12/2024)'),
       ('Chacinados y quesos envasados', 'Notificación sanitaria de alimentos procesados', 'ARCSA', 'Por producto', 'USD 104,53 para artesanal y microempresa', 'No leída', 'No leído', 'Si aplica a venta directa sin marca; análisis de laboratorio exigidos', 'gob.ec, notificación sanitaria simplificada'),
       ('Tilapia', 'Autorización para ejercer la actividad acuícola en tierras privadas a escala comercial', 'Subsecretaría de Acuacultura', 'Formulario; pago; tenencia de la tierra; planos; ficha técnica (menos de 25 ha); certificado de intersección; permiso ambiental vigente, con un año de plazo si se pide', 'USD 500', 'Indefinida en tierra propia', 'No publicado', 'Si un estanque de 0,25 ha para venta local entra en «escala comercial»', 'gob.ec, trámite MAG-151-01-06'),
       ('Granjas, estanques y plantas', 'Certificado o registro ambiental', 'Ministerio de Ambiente o gobierno provincial, por el sistema SUIA', 'Registro del proyecto; certificado de intersección; formulario; pago de servicios administrativos', 'No leído', 'No leída', 'En línea', 'Categoría que asigna el catálogo a cada actividad según su tamaño', 'gob.ec, trámites MAE-042 y MAE-043'),
       ('Pozos y albarrada', 'Autorización de uso y aprovechamiento de agua', 'Autoridad del agua', 'No investigado en esta vuelta', 'No leído', '', '', 'Trámite completo', ''),
       ('Faena de cerdos y pollos', 'Faena en centro habilitado y guía de movilización', 'Agencia de Regulación y Control Fito y Zoosanitario', 'El tarifario 2026 no trae la habilitación de faena', 'No publicado en el tarifario', '', '', 'Si la faena avícola propia de pequeña escala se puede habilitar y con qué requisitos', 'Tarifario 2026 de Agrocalidad'),
       ('Locales y obra', 'Uso de suelo, patente y permiso de bomberos', 'Municipio de Jipijapa', 'No investigado', '', '', '', 'Trámite completo', '')]
for i, x in enumerate(REG, 2):
    for j, v in enumerate(x, 1): c = ws.cell(i, j, v); c.alignment = Alignment(wrap_text=True, vertical='top')
anchos(ws, [26, 36, 30, 60, 40, 24, 26, 50, 36])
# ---- Corridas
ws = wb.create_sheet('Corridas'); cab(ws, 1, ['Corrida', 'Argumentos', 'Método', 'Estado', 'Tiempo (s)', 'Mejor valor factible', 'Mejor cota', 'Brecha', 'Nodos', 'Aporte medido', 'Efectivo externo medido', 'Motivo de finalización'])
for i, (k, v) in enumerate(D['_corridas'].items(), 2):
    m_ = v.get('milp') or {}; es = v.get('esq')
    fila = [k, v.get('arg') or '', 'Crecimiento por reinversión sobre ' + es if es else 'Programación entera mixta (HiGHS)', m_.get('estado') if not es else '', v.get('seg'), None if es else m_.get('objetivo'), None if es else m_.get('cota'), None if es else m_.get('brecha'), None if es else m_.get('nodos'), v.get('aporte'), v.get('ext'),
            'Búsqueda golosa: sin cota' if es else (m_.get('mensaje') or '')]
    for j, x in enumerate(fila, 1): ws.cell(i, j, x)
    for j in (6, 7, 10, 11): ws.cell(i, j).number_format = '#,##0'
    ws.cell(i, 8).number_format = '0.0%'
anchos(ws, [12, 30, 44, 8, 10, 16, 16, 10, 10, 14, 16, 70])
# ---- Procedimiento
ws = wb.create_sheet('Procedimiento')
for i, t in enumerate(['Procedimiento para reproducir los resultados', '1. Descomprimir el paquete de código. Requiere Python 3 con numpy, scipy 1.18 y openpyxl.', '2. Corridas del optimizador: python3 v11.py NOMBRE:columna:precio:tope:opciones (columna con, cen u opt; precio ref o loc; opciones base, noguadua, aguaex, pedidos, tilagua0, nopiso).',
    '3. Frontera por reinversión: python3 crece11.py cen loc topes archivo.json esqueletos.', '4. Tablas y balances: python3 analisis11.py y python3 post11.py.', '5. Planilla: python3 excel11.py.',
    'Cada escenario repone sus parámetros al empezar. Las corridas que no lo hacían quedaron guardadas con el sufijo «contaminado» y no se usan.'], 1): ws.cell(i, 1, t).font = NB if i == 1 else F()
anchos(ws, [170])
# ---- Parámetros
ws = wb.create_sheet('Parámetros'); cab(ws, 1, ['Identificador', 'Concepto', 'Unidad', 'Conservador', 'Central', 'Optimizado', 'Clase', 'Fuente', 'Fecha', 'Lugar', 'Nota'])
N11 = [dict(id='bal_pollo', concepto='Balanceado de engorde de pollos y cerdos comprado', unidad='USD por kg', central=0.80, clase='E', fuente='Relevado por la Orden: USD 32 el saco de 40 kg', fecha='12/2026', lugar='Manabí'),
       dict(id='bal_ponedora', concepto='Balanceado de ponedoras comprado', unidad='USD por kg', central=0.75, clase='E', fuente='Relevado por la Orden: USD 30 el saco de 40 kg', fecha='12/2026', lugar='Manabí'),
       dict(id='lechon', concepto='Lechón destetado', unidad='USD', central=57.5, clase='E', fuente='Relevado por la Orden: USD 55 a 60', fecha='12/2026', lugar='Manabí'),
       dict(id='alim_ciclo', concepto='Alimento por cerdo vendido en ciclo completo', unidad='kg', central=300, clase='D', fuente='Presupuesto por etapas de la hoja Dietas', nota='Reemplaza los 310 kg de la versión 10'),
       dict(id='alim_engorde', concepto='Alimento por cerdo de engorde con lechón comprado', unidad='kg', central=255, clase='G', fuente='Se mantiene el valor de la versión 10; el presupuesto por etapas da 235'),
       dict(id='sitio_fijo', concepto='Sitio de granjas: acometidas de agua y luz y cerco mínimo', unidad='USD', central=8000, clase='G', fuente='Reparto del presupuesto de USD 26.850 de la versión 8.1'),
       dict(id='sitio_m2', concepto='Plataforma y cerco por m² de galpón', unidad='USD por m²', central=5.1, clase='G', fuente='Resto del presupuesto del sitio repartido sobre 3.700 m²'),
       dict(id='molino_harina', concepto='Molino de martillos y mezcladora, sin peletizadora', unidad='USD', conservador=12124, central=8729, optimizado=8729, clase='F', fuente='Precio publicado sin verificar, con 15 % de contingencia'),
       dict(id='sala_avicola', concepto='Faena avícola básica con frío chico', unidad='USD', central=6000, clase='G', fuente='Hipótesis'),
       dict(id='flete_extra', concepto='Flete contratado cada 1.000 consumidores', unidad='USD por año', central=4800, clase='G', fuente='Hipótesis'),
       dict(id='til_agua', concepto='Reposición de agua de estanques en mes seco', unidad='m³ por ha y mes', central=1500, clase='G', fuente='5 mm por día de evaporación e infiltración'),
       dict(id='pedidos', concepto='Venta por pedidos sin local: costo anual cada 1.000 consumidores', unidad='USD por año', central=21000, clase='G', fuente='Un repartidor, flete, frío alquilado y administración'),
       dict(id='pv_existencias', concepto='Existencias de un punto de venta', unidad='USD cada 1.000 consumidores', central=2000, clase='G', fuente='Hipótesis'),
       dict(id='f_ciclo', concepto='Parte del costo de un ciclo inmovilizada en promedio', unidad='fracción', central=0.6, clase='G', fuente='Hipótesis'),
       dict(id='ciclos', concepto='Días de ciclo para el capital de trabajo', unidad='días', central='Pollos 45; cerdos 180; engorde 120; ponedoras 30; tilapia 210; preservado 60; queso y chacinados 10; maní 30', clase='G', fuente='Hipótesis'),
       dict(id='coord', concepto='Administrador pago cuando el trabajo supera 1.750 jornales por año', unidad='USD por año', central=23940, clase='E y G', fuente='USD 1.500 por mes relevado más 33 % de cargas; el umbral es una hipótesis heredada')]
for i, x in enumerate(N11 + P['parametros'], 2):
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
json.dump(dict(nuevos=N11, parametros=P['parametros'], heredados=P['heredados']), open('/home/claude/v11/params11.json', 'w'), indent=1, ensure_ascii=False)
wb.save('/home/claude/out/SSEE modelo financiero v11.xlsx'); print('xlsx ok', len(ORD))
