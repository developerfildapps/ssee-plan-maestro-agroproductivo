# -*- coding: utf-8 -*-
import json, shutil
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL
SRC = '/home/claude/out/SSEE modelo financiero v13.xlsx'; DST = '/home/claude/out/SSEE modelo financiero v13_1 avicola.xlsx'
J = json.load(open('/home/claude/v13/avicola13.json')); P = J['pres']; C = J['conj']; T = J['terr']; B = J['base']
R = {k: json.load(open('/home/claude/v13/ra/G_%s.json' % k)) for k in ('A', 'B_100', 'B_150', 'B_250')}
O = {k: json.load(open('/home/claude/v13/r/%s.json' % k)) for k in ('A', 'B_100', 'B_150', 'B_250')}
NOM = dict(B_100='Tope de USD 100.000', B_150='Tope de USD 150.000', B_250='Tope de USD 250.000 (recomendada)', A='Sin tope')
wb = load_workbook(SRC)
F = Font(name='Arial', size=10); FB = Font(name='Arial', size=10, bold=True); FT = Font(name='Arial', size=13, bold=True); FI = Font(name='Arial', size=10, color='0000FF'); FN = Font(name='Arial', size=9, italic=True, color='555555')
HD = PatternFill('solid', fgColor='E7E5E4'); OK = PatternFill('solid', fgColor='C2410C'); OK2 = PatternFill('solid', fgColor='FDBA74')
def hoja(nombre, titulo, nota=None, anchos=()):
    ws = wb.create_sheet(nombre); ws['A1'] = titulo; ws['A1'].font = FT
    if nota: ws['A2'] = nota; ws['A2'].font = FN
    for i, w in enumerate(anchos): ws.column_dimensions[CL(i+1)].width = w
    return ws
def fila(ws, r, vals, bold=False, fill=None, fmt=None, inp=()):
    for i, v in enumerate(vals):
        c = ws.cell(r, i+1, v); c.font = FB if bold else (FI if i in inp else F)
        if fill: c.fill = fill
        if fmt and isinstance(v, (int, float)) or (fmt and isinstance(v, str) and v.startswith('=')): c.number_format = fmt
        c.alignment = Alignment(wrap_text=True, vertical='top')
    return r+1
# ---- 1 resumen
ws = hoja('Avícola resumen', 'Unidad avícola: diseño vigente y diseño optimizado', 'Versión 13.1 del 11/12/2026. Las demás actividades de la versión 13 no cambian. Azul: dato de entrada.', (46, 22, 22, 18))
r = fila(ws, 4, ['Concepto', 'Versión 13 vigente', 'Optimizado', 'Diferencia'], True, HD)
rec = J['conf']['medio'][1]; m2l = J['mod']['m2_lote']; lot = B['lotes']
inv_o = lot*246.6538; inv_n = lot*(m2l*(P['obra_m2']+P['equipo_m2']+5.1)+36.4538)
for a, x, y, f in (('Superficie de galpones, m2', 3631, 3240, '#,##0'), ('Aves simultáneas, promedio', 20890, rec['aves_sim_media'], '#,##0'), ('Aves simultáneas, máximo', None, rec['aves_sim_max'], '#,##0'),
                   ('Pollitos ingresados por año', B['pollitos'], B['pollitos'], '#,##0'), ('Pollos faenados por año', B['faenados'], B['faenados'], '#,##0'), ('Carne por año, kg', B['kg_canal'], B['kg_canal'], '#,##0'),
                   ('Inversión en galpones, equipo, plataforma y capital de trabajo, USD', inv_o, inv_n, '#,##0'), ('Acondicionamiento del sitio, USD', 8000, 12000, '#,##0'), ('Bodega y silos, USD', 1800, 6200, '#,##0'),
                   ('Jornales de obra de la Orden', lot*3, lot*m2l*P['jor_m2'], '#,##0'), ('Capital de trabajo, USD', lot*36.4538, lot*36.4538, '#,##0'), ('Alimento, t por año', C['alimento']['t_anio'], C['alimento']['t_anio'], '#,##0'),
                   ('Agua, m3 por año', lot*0.1*12, C['agua']['total'], '#,##0'), ('Energía, kWh por año', None, C['energia']['total'], '#,##0'), ('Mano de obra permanente, jornales por año', lot*3, lot*3, '#,##0'),
                   ('Faena, aves por día (máximo)', None, C['faena']['aves_dia_max'], '#,##0'), ('Faena, días por año', None, C['faena']['dias_anio'], '#,##0'),
                   ('Reposición anual de instalaciones, USD', (inv_o-lot*36.4538)*0.05, (inv_n-lot*36.4538)*0.05, '#,##0')):
    ws.cell(r, 1, a).font = F
    for j, v in ((2, x), (3, y)):
        c = ws.cell(r, j, v if v is not None else 'sin dimensionar'); c.font = FI if v is not None else F; c.number_format = f
    if x is not None: c = ws.cell(r, 4, f'=C{r}-B{r}'); c.font = F; c.number_format = '#,##0;-#,##0;-'
    r += 1
r += 1; ws.cell(r, 1, 'Las cuatro implementaciones, con el mismo plan y las mismas fechas').font = FB; r += 1
h = ['Implementación', 'Aporte v13', 'Aporte optimizado', 'Diferencia', 'Cobertura optimizada', 'Caja v13', 'Caja optimizada', 'Efectivo externo v13', 'Efectivo externo optimizado', 'Diferencia', 'VAN v13', 'VAN optimizado', 'TIR v13', 'TIR optimizada', 'Año del 60 % v13', 'Año del 60 % optimizado', 'Inversión a 10 años v13', 'Inversión a 10 años optimizada']
for i in range(5, len(h)+1): ws.column_dimensions[CL(i)].width = 17
r = fila(ws, r, h, True, HD)
for k in ('B_100', 'B_150', 'B_250', 'A'):
    o, n = O[k], R[k]
    vals = [NOM[k], o['aporte'], n['aporte'], f'=C{r}-B{r}', f'=C{r}/495000', o['caja'], n['caja'], o['ext'], n['ext'], f'=I{r}-H{r}', o['van'], n['van'], o['tir'], n['tir'], o['anio60'], n['anio60'], o['inv10'], n['inv10']]
    for i, v in enumerate(vals):
        c = ws.cell(r, i+1, v); c.font = F if (isinstance(v, str)) else FI
        c.number_format = '0.0%' if i in (4, 12, 13) else ('0' if i in (14, 15) else '#,##0;-#,##0;-')
    r += 1
ws.cell(r+1, 1, 'Fuente: corridas G_A, G_B_100, G_B_150 y G_B_250 de fijo_avi.py sobre los planes de la versión 13. En la de USD 100.000 se adelanta el segundo reservorio a 2028 para cerrar el agua. Gasto de referencia: USD 495.000 por año.').font = FN
# ---- 2 densidad y configuraciones
ws = hoja('Avícola densidad', 'Clima, densidad por mes y configuraciones', 'Clima: ERA5 2021-2025 (Open-Meteo), celda a 604 m, corregido 1,3 °C por altura. Densidad: bandas del manual Ross 2025 para galpones abiertos de clima cálido (20 a 25 kg/m2; 16 a 18 en las épocas más calurosas). Regla de asignación: supuesto a validar.', (30, 14, 16, 14, 12, 16, 18, 14, 14, 16, 16, 14, 16))
r = fila(ws, 4, ['Mes', 'Máxima media °C', 'Máxima p90 °C', 'Mínima media °C', 'Humedad %', 'Densidad kg/m2', 'Densidad año cálido kg/m2', 'Días'], True, HD)
MES = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']; DI = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]; r0 = r
for c in J['clima']: r = fila(ws, r, [MES[c['mes']-1], c['tmax'], c['tmax_p90'], c['tmin'], c['hr'], c['d_medio'], c['d_calido'], DI[c['mes']-1]], inp=(1, 2, 3, 4, 5, 6))
ws.cell(r, 1, 'Densidad media ponderada').font = FB
for col in ('F', 'G'): c = ws[f'{col}{r}']; c.value = f'=SUMPRODUCT({col}{r0}:{col}{r-1},$H${r0}:$H${r-1})/SUM($H${r0}:$H${r-1})'; c.font = FB; c.number_format = '0.00'
rd = r; r += 2
for a, v in (('Pollos faenados por año', B['faenados']), ('Peso vivo a faena, kg', B['vivo']), ('Días de ciclo (42 + 3 + 15)', 60)):
    ws.cell(r, 1, a).font = F; c = ws.cell(r, 2, v); c.font = FI; c.number_format = '#,##0.00' if v < 10 else '#,##0'; r += 1
ws.cell(r, 1, 'Superficie necesaria con lotes ajustados por mes, m2').font = FB; c = ws.cell(r, 2, f'=B{r-3}*B{r-2}/(F{rd}*365/B{r-1})'); c.font = FB; c.number_format = '#,##0'; r += 1
ws.cell(r, 1, 'Superficie necesaria en año cálido, m2').font = FB; c = ws.cell(r, 2, f'=B{r-4}*B{r-3}/(G{rd}*365/B{r-2})'); c.font = FB; c.number_format = '#,##0'; r += 1
ws.cell(r, 1, 'Margen de 3.240 m2 en clima medio').font = FB; c = ws.cell(r, 2, f'=3240/B{r-2}-1'); c.font = FB; c.number_format = '0.0%'; r += 2
h = ['Configuración', 'Edificios', 'm2', 'Ciclo días', 'Lotes por año', 'Aves simultáneas máx.', 'Días de faena', 'Aves por día máx.', 'Carne semanal mín. kg', 'Carne semanal máx. kg', 'Semanas sin faena', 'Existencia para venta pareja kg', 'Capacidad en año cálido']
r = fila(ws, r, h, True, HD)
for a, b in zip(J['conf']['medio'], J['conf']['calido']):
    r = fila(ws, r, [a['nombre'], a['galpones'], a['m2'], a['ciclo'], a['lotes'], a['aves_sim_max'], a['dias_faena'], a['aves_dia_max'], a['kg_sem_min'], a['kg_sem_max'], a['sem_sin_faena'], a['stock_venta_pareja_kg'], 1/b['uso']], fmt='#,##0')
    ws.cell(r-1, 13).number_format = '0%'
ws.cell(r+1, 1, 'Simulación diaria de avicola13.py para 172.473 pollos faenados. Elegida: tres galpones de 12 × 90 en nueve secciones.').font = FN
# ---- 3 presupuesto
ws = hoja('Avícola presupuesto', 'Presupuesto de un galpón de 12 × 90 m (1.080 m2)', 'Azul: cantidad o precio de entrada. Solo el cemento tiene precio publicado (USD 8,95 el saco, OneEstimate, agosto de 2026); el resto son supuestos a cotizar en Jipijapa.', (58, 12, 12, 14, 14, 10))
r = fila(ws, 4, ['Rubro de obra', 'Cantidad', 'Unidad', 'Precio unitario USD', 'Total USD', 'Clase'], True, HD); r0 = r
for m in P['materiales']:
    fila(ws, r, [m['rubro'], m['cant'], m['u'], m['pu'], f'=B{r}*D{r}', m['clase']], inp=(1, 3)); ws.cell(r, 5).number_format = '#,##0'; ws.cell(r, 4).number_format = '#,##0.00'; r += 1
ws.cell(r, 1, 'Imprevistos').font = F; c = ws.cell(r, 2, P['imprevistos']); c.font = FI; c.number_format = '0%'; ri = r; c = ws.cell(r, 5, f'=SUM(E{r0}:E{r-1})*B{r}'); c.number_format = '#,##0'; c.font = F; r += 1
ws.cell(r, 1, 'Obra en efectivo').font = FB; c = ws.cell(r, 5, f'=SUM(E{r0}:E{r-1})'); c.number_format = '#,##0'; c.font = FB; ro = r; r += 2
r = fila(ws, r, ['Equipo', 'Cantidad', 'Unidad', 'Precio unitario USD', 'Total USD', 'Clase'], True, HD); r0 = r
for m in P['equipo']:
    fila(ws, r, [m['rubro'], m['cant'], m['u'], m['pu'], f'=B{r}*D{r}', m['clase']], inp=(1, 3)); ws.cell(r, 5).number_format = '#,##0'; ws.cell(r, 4).number_format = '#,##0.00'; r += 1
ws.cell(r, 1, 'Equipo con imprevistos').font = FB; c = ws.cell(r, 5, f'=SUM(E{r0}:E{r-1})*(1+B{ri})'); c.number_format = '#,##0'; c.font = FB; re_ = r; r += 2
r = fila(ws, r, ['Tarea de la Orden', 'Jornales'], True, HD); r0 = r
for j in P['jornales']: fila(ws, r, [j['tarea'], j['jor']], inp=(1,)); r += 1
ws.cell(r, 1, 'Jornales con 10 % de dirección de obra').font = FB; c = ws.cell(r, 2, f'=SUM(B{r0}:B{r-1})*1.1'); c.number_format = '#,##0'; c.font = FB; rj = r; r += 2
ws.cell(r, 1, 'Superficie del galpón, m2').font = F; c = ws.cell(r, 2, 1080); c.font = FI; rm = r; r += 1
ws.cell(r, 1, 'Valor del jornal, USD').font = F; c = ws.cell(r, 2, 25); c.font = FI; rv = r; r += 1
for a, f_ in (('Obra en efectivo por m2', f'=E{ro}/B{rm}'), ('Equipo en efectivo por m2', f'=E{re_}/B{rm}'), ('Obra y equipo en efectivo por m2', f'=(E{ro}+E{re_})/B{rm}'), ('Jornales por m2', f'=B{rj}/B{rm}'),
              ('Obra sola con la mano de obra valuada, por m2', f'=(E{ro}+B{rj}*B{rv})/B{rm}'), ('Obra y equipo con la mano de obra valuada, por m2', f'=(E{ro}+E{re_}+B{rj}*B{rv})/B{rm}'), ('Referencia a verificar, por m2', 45)):
    ws.cell(r, 1, a).font = FB; c = ws.cell(r, 2, f_); c.font = FB if isinstance(f_, str) else FI; c.number_format = '#,##0.00'; r += 1
r += 1; ws.cell(r, 1, f'Caña guadua por galpón: {P["canas"]} cañas de 6 m ({", ".join(k.replace("_", " ")+" "+str(v) for k, v in P["canas_det"].items())}). Plataforma aparte: USD 5,10 por m2, como en la versión 13.').font = FN
# ---- 4 servicios
ws = hoja('Avícola servicios', 'Alimento, agua, energía, faena, frío y distribución', 'Dimensionado para 181.550 pollitos por año en nueve secciones. Supuestos: 2,2 L de agua por kg de alimento, 12 L por ave faenada, 6 L por m2 de lavado, USD 0,10 por kWh.', (40, 16, 60))
r = fila(ws, 4, ['Concepto', 'Valor', 'Nota'], True, HD)
al, ag, en, fa, fr = C['alimento'], C['agua'], C['energia'], C['faena'], C['frio']
for a, v, nt in (('Alimento, t por año', al['t_anio'], '434 kg por 100 pollitos ingresados'), ('Alimento, t por semana', al['t_semana'], ''), ('Maíz, t por año', al['maiz_t'], 'insumo comprado'), ('Horas de planta por semana', al['horas_molino_semana'], 'a 1,5 t por hora'),
                 ('Reserva en bodega, t', al['bodega_t'], 'dos semanas; bodega de 80 m2 y dos silos de 10 t'), ('Agua de bebida, m3 por año', ag['bebida'], ''), ('Agua de faena, m3 por año', ag['faena'], 'no estaba en el coeficiente de la versión 13'),
                 ('Agua de lavado, m3 por año', ag['lavado'], ''), ('Agua de personal y pediluvios, m3 por año', ag['personal_pediluvios'], ''), ('Agua total, m3 por año', ag['total'], ''), ('Agua, m3 por día promedio', C['agua_m3_dia'], ''),
                 ('Agua, m3 en el día pico', C['agua_dia_pico'], 'día de faena con todas las secciones ocupadas'), ('Agua por lote y mes en el modelo, m3', C['agua_lote_mes'], 'antes 0,10'), ('Techo de captación de lluvia, m2', C['techo_captacion_m2'], 'tres galpones con aleros'),
                 ('Energía: frío, kWh', en['frio'], ''), ('Energía: ventiladores, kWh', en['ventiladores'], 'tres por sección, 10 horas, últimas tres semanas'), ('Energía: planta de alimento, kWh', en['molino'], '12 kWh por t'), ('Energía: faena, kWh', en['faena'], ''),
                 ('Energía: bombeo, kWh', en['bombeo'], '60 m de altura'), ('Energía: luces, kWh', en['luces'], ''), ('Energía total, kWh por año', en['total'], ''), ('Potencia simultánea, kW', C['kw_pico'], 'estimación'),
                 ('Faena: aves por día, promedio', fa['aves_dia_media'], ''), ('Faena: aves por día, máximo', fa['aves_dia_max'], ''), ('Faena: días por año', fa['dias_anio'], ''), ('Faena: aves por hora', fa['aves_hora'], 'jornada de 5 horas'),
                 ('Faena: puestos en día de faena', fa['puestos'], '85 aves por persona'), ('Faena: efluente, m3 por día', fa['agua_dia_m3'], fa['efluente']), ('Subproductos, t por año', fa['subproductos_t'], 'vísceras, plumas y sangre a compost'),
                 ('Frío: enfriado, kg por día de faena', fr['enfriado_kg_dia'], ''), ('Frío: cámara de fresco, kg', fr['camara_fresco_kg'], 'dos días de faena'), ('Frío: congelado, kg', fr['congelado_kg'], 'una semana de producción'), ('Frío: volumen útil, m3', fr['camara_m3'], '300 kg por m3'),
                 ('Distribución: kg por semana', C['distribucion']['kg_semana'], ''), ('Distribución: viajes por semana', C['distribucion']['viajes_semana'], '1.500 kg por viaje'), ('Consumidores equivalentes', C['distribucion']['consumidores'], '30 kg por persona y año'),
                 ('Cama, m3 por año', C['cama']['m3_anio'], '8 cm por ciclo'), ('Gallinaza, t por año', C['cama']['gallinaza_t'], '')):
    r = fila(ws, r, [a, v, nt], fmt='#,##0.0', inp=(1,))
# ---- 5 sitio y normativa
ws = hoja('Avícola sitio', 'Encaje en el sitio sur-sudeste y distancias', 'Relieve del bloque sur: grilla de 5 m estimada por lectura de colores de FinnApp. Anteproyecto; el replanteo necesita nivel y GPS. Coordenadas UTM 17S.', (46, 14, 16, 14, 16, 16, 16))
r = fila(ws, 4, ['Disposición', 'Giro del eje °', 'Plataforma hasta 25 %, peor galpón', 'Corte m3'], True, HD)
for nm, k in (('Tres galpones de 90 m, 20 m de separación', '3x90'), ('Galpones de 72, 99 y 99 m, 20 m de separación', '72_99_99'), ('Tres galpones de 90 m, 24 m de separación', '3x90_sep24')):
    r = fila(ws, r, [nm, T[k]['az'], T[k]['f25_min'], T[k]['corte_m3']]); ws.cell(r-1, 3).number_format = '0.0%'
r = fila(ws, r, ['Tres galpones de 90 m, eje este-oeste', 90, T['3x90']['este_oeste']['f25_min'], T['3x90']['este_oeste']['corte_m3']]); ws.cell(r-1, 3).number_format = '0.0%'; r += 1
r = fila(ws, r, ['Galpón', 'Centro E', 'Centro N', 'Largo m', 'Cota de plataforma', 'Hasta 25 %', 'Hasta 20 %'], True, HD)
for i, g in enumerate(T['3x90']['galpones']): r = fila(ws, r, [f'Galpón {i+1}', g['cx'], g['cy'], g['L'], g['cota'], g['f25'], g['f20']], fmt='#,##0.0'); ws.cell(r-1, 6).number_format = '0%'; ws.cell(r-1, 7).number_format = '0%'
r += 1; r = fila(ws, r, ['Prolongación de 12 × 30 m', 'Entra', 'Motivo'], True, HD)
for a in T['ampliaciones']: r = fila(ws, r, [f'Galpón {a["galpon"]}, extremo {a["lado"]}', 'sí' if a['cabe'] else 'no', a['motivo']])
r += 1; r = fila(ws, r, ['Distancia desde el centro de los galpones', 'Metros'], True, HD)
for a, v in (('Seminario', T['distancias']['seminario']), ('Lepanto', T['distancias']['lepanto']), ('Estanques del bajo', T['distancias']['estanques'])): r = fila(ws, r, [a, v])
r += 1; r = fila(ws, r, ['Exigencia de Agrocalidad', 'Norma', 'Situación del proyecto'], True, HD); ws.column_dimensions['C'].width = 60
for a, b, c in (('3 km a centros poblados', '0286, 13.1.1', 'Lepanto a 723 m. Sin excepción escrita. Consulta'), ('3 km a otros predios avícolas, mismo o distinto propietario', '0286, 13.1.2', 'gallinero de 300 ponedoras del seminario. Consulta'),
                ('3 km a faenamiento, derivados y granjas porcinas; exentos los del mismo propietario', '0286, 13.1.3', 'granja porcina y sala de derivados propias: exentas a confirmar. Faena propia: consulta'),
                ('3 km a humedales y lagunas con aves silvestres', '0286, 13.1.4', 'estanques de tilapia a 793 m. Consulta'), ('20 m entre galpones', '0286, 13.2.3 j', 'cumple'), ('Doble del ancho para galpones nuevos en granja registrada', '0286, 14.3 d', '24 m: entra con 6,5 % de una plataforma sobre pendiente mayor'),
                ('Vacío sanitario óptimo de 14 a 30 días', '0286, formulario de inspección', '15 días'), ('3 km de granjas porcinas a avícolas, poblados, alimento y faena; exención de ciclo completo y avícolas del mismo propietario', '0287, 6.1.1 a 6.1.3', 'granja porcina comercial propia: exenta a confirmar')):
    r = fila(ws, r, [a, b, c])
# ---- 6 inversión por año
ws = hoja('Inversión v13.1', 'Inversión por año de la implementación recomendada', 'Mismo plan de la versión 13 (tope de USD 250.000) con la unidad avícola optimizada. USD.', (12, 18, 18, 16, 18, 18))
r = fila(ws, 4, ['Año', 'Inversión v13', 'Inversión optimizada', 'Diferencia', 'Aporte v13', 'Aporte optimizado'], True, HD); r0 = r
for i in range(14):
    fila(ws, r, [2027+i, O['B_250']['R']['inversion'][i], R['B_250']['R']['inversion'][i], f'=C{r}-B{r}', O['B_250']['R']['aporte'][i], R['B_250']['R']['aporte'][i]], fmt='#,##0;-#,##0;-', inp=(1, 2, 4, 5)); ws.cell(r, 1).number_format = '0'; r += 1
ws.cell(r, 1, 'Total').font = FB
for col in 'BCDEF': c = ws[f'{col}{r}']; c.value = f'=SUM({col}{r0}:{col}{r-1})'; c.font = FB; c.number_format = '#,##0;-#,##0;-'
# ---- 7 Gantt
ws = hoja('Gantt avícola', 'Cronograma de obra de la unidad avícola', 'Los años de cada sección salen de la escala de pollos del plan recomendado. Los meses de 2027 son una secuencia propuesta, condicionada a la respuesta de Agrocalidad.', (58,))
per = ['ene 27', 'feb 27', 'mar 27', 'abr 27', 'may 27', 'jun 27', 'jul 27', 'ago 27', 'sep 27', 'oct 27', 'nov 27', 'dic 27', '2028', '2029', '2030', '2031', '2032', '2033', '2034', '2035']
r = fila(ws, 4, ['Tarea'] + per + ['Jornales de la Orden', 'Efectivo USD'], True, HD)
for i in range(len(per)+2): ws.column_dimensions[CL(i+2)].width = 8 if i < len(per) else 16
G_ = P['jornales_total']/3.0; E_ = (P['obra']+P['equipo_total'])/3.0
GT = [('Consulta formal a Agrocalidad y respuesta', [0, 1], 0, 0, OK), ('Levantamiento con nivel y GPS, registradores de temperatura, inventario del guadual', [0, 1], 12, 150, OK2),
      ('Camino al sitio y terraza del galpón 1', [2, 3], 0, 6705+5.1*1080, OK2), ('Acometidas de agua y luz, cerco y filtro sanitario', [3, 4], 40, 12000, OK2), ('Corte y preservado de caña (170 por sección)', [2, 3, 4], 14, 150, OK2),
      ('Sección 1 del galpón 1', [5, 6, 7], G_, E_, OK), ('Bodega, silos y planta de alimento', [6, 7], 40, 6200+8729, OK2), ('Faena básica con frío chico', [7], 30, 6000, OK2), ('Primer lote (10.000 pollitos en 2027)', [8, 9, 10, 11], 0, 0, OK),
      ('Sección 2 (33.500 pollitos)', [12], G_, E_, OK), ('Sección 3: galpón 1 completo (54.300 pollitos)', [13], G_, E_, OK), ('Terraza del galpón 2 y secciones 4 y 5 (89.400 pollitos)', [14], 2*G_, 2*E_+5.1*1080, OK),
      ('Secciones 6 y 7 con caña propia y terraza del galpón 3 (121.300 pollitos)', [15], 2*G_, 2*E_+5.1*1080, OK), ('Secciones 8 y 9 (163.600 pollitos)', [17], 2*G_, 2*E_, OK), ('Escala completa (181.550 pollitos)', [19], 0, 0, OK),
      ('Décima sección, solo si las mediciones de temperatura la piden', [16, 17, 18], G_, E_, OK2)]
r0 = r
for t, cols, j, e, fl in GT:
    ws.cell(r, 1, t).font = F
    for c_ in cols: ws.cell(r, c_+2).fill = fl
    c = ws.cell(r, len(per)+2, round(j)); c.font = FI; c.number_format = '#,##0;-#,##0;-'; c = ws.cell(r, len(per)+3, round(e)); c.font = FI; c.number_format = '#,##0;-#,##0;-'; r += 1
ws.cell(r, 1, 'Total sin la décima sección').font = FB
for k in (len(per)+2, len(per)+3): c = ws.cell(r, k, f'=SUM({CL(k)}{r0}:{CL(k)}{r-2})'); c.font = FB; c.number_format = '#,##0'
ws.cell(r+2, 1, 'Color oscuro: hito o sección de galpón. Color claro: obra auxiliar o tarea previa. Camino, sitio, bodega, planta y faena ya figuran en la planilla de inversiones de la versión 13 con otros montos donde se indica.').font = FN
# nota en la hoja de versiones si existe
if 'Versiones' in wb.sheetnames:
    v = wb['Versiones']; rr = v.max_row + 2; v.cell(rr, 1, '13.1').font = FB; v.cell(rr, 2, 'Unidad avícola optimizada: tres galpones de 12 × 90 m en nueve secciones, caña propia, agua con faena. El resto de la versión 13 no cambia. Ver las hojas que empiezan con Avícola, Inversión v13.1 y Gantt avícola.').font = F
wb.save(DST); print('ok', len(wb.sheetnames))
