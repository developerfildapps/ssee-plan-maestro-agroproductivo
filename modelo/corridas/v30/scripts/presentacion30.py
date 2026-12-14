import json
D = json.load(open('/home/claude/ssee-plan-maestro-agroproductivo/public/data/proyecto.json'))
F = D['definitivo']; P = F['props']; IM = ['A', 'B', 'C']; M = {i: P[i]['m'] for i in IM}
def miles(v, d=0):
    s = f'{abs(v):,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.'); return ('−' if round(v, d) < 0 else '') + s
def usd(v): return ('−' if round(v) < 0 else '') + 'USD ' + miles(abs(round(v)))
def pct(v): return miles(100 * v, 1) + ' %'
S = {}
def tab(cab, filas, hlcol=None):
    h = '<table>\n<tr>' + ''.join(f'<th{" class=\"n\"" if k else ""}>{c}</th>' for k, c in enumerate(cab)) + '</tr>\n'
    for f in filas: h += '<tr>' + ''.join(f'<td{" class=\"n\"" if k else ""}>{c}</td>' for k, c in enumerate(f)) + '</tr>\n'
    return h + '</table>'
NOM = {i: f'{i} · {P[i]["nombre"]}' for i in IM}
S['cover'] = f'''<section id="cover" class="dark" data-transition="fade">
<p class="eyebrow">Orden de San Elías · Seminario de Pedro Pablo Gómez</p>
<h1>Plan maestro agroproductivo</h1>
<p class="lead">Proyecto definitivo, versión 30: tres propuestas para presupuestos de USD 100.000, USD 200.000 y USD 300.000, con siete trabajadores de la Orden y transformación contratada.</p>
<p class="small source" style="color:#BFD0BC">Pedro Pablo Gómez, Jipijapa, Manabí · 14 de diciembre de 2026 · developerfildapps.github.io/ssee-plan-maestro-agroproductivo</p>
<aside>Todo lo que se vende sale de la finca. Las cifras vienen del modelo de la versión 30, publicado con la plataforma web, la planilla en Excel, el documento y el código. Las láminas de la primera versión quedan al final como anexo.</aside>
</section>'''
S['resumen'] = f'''<section id="resumen" class="foot" data-transition="fade">
<p class="eyebrow">Tres propuestas definitivas</p>
<h2>Lo que logra cada presupuesto</h2>
{tab(['Indicador', 'A · A30', 'B · B30 cobertura', 'C · cobertura máxima'], [
    ['Presupuesto máximo', *[usd(P[i]['presupuesto']) for i in IM]], ['Efectivo externo', *[usd(M[i]['ext']) for i in IM]], ['VAN económico', *[usd(M[i]['e20']) for i in IM]],
    ['Transferencia anual', *[usd(M[i]['treg']) for i in IM]], ['Autoconsumo anual', *[usd(M[i]['evit']) for i in IM]], ['Cobertura institucional', *[pct(M[i]['cobT']) for i in IM]], ['Empleo remunerado (puestos)', *[miles(M[i]['emp'], 1) for i in IM]]])}
<p class="source">Régimen de 2042 a 2051. VAN a 10 % en 25 años con el trabajo de la Orden valuado a USD 20 por jornal. Efectivo externo con un mes de reserva.</p>
<aside>La cobertura institucional suma la transferencia al seminario y la comida propia que la casa deja de comprar. El gasto de régimen es de USD 376.200.</aside>
</section>'''
S['comparacion'] = f'''<section id="comparacion" class="foot" data-transition="fade">
<p class="eyebrow">Lo que muestra la comparación</p>
<h2>Rentabilidad frente a cobertura y empleo</h2>
<div class="stats">
<div class="stat anim d1"><p class="big">{usd(M['A']['e20'])}</p><p class="small">VAN económico de A, el mayor de las tres. B: {usd(M['B']['e20'])}. C: {usd(M['C']['e20'])}.</p></div>
<div class="stat anim d2"><p class="big">{pct(M['C']['cobT'])}</p><p class="small">Cobertura de C, la mayor medida. B: {pct(M['B']['cobT'])}. A: {pct(M['A']['cobT'])}.</p></div>
<div class="stat anim d3"><p class="big">{miles(M['C']['emp'], 1)}</p><p class="small">Puestos remunerados de C. B: {miles(M['B']['emp'], 1)}. A: {miles(M['A']['emp'], 1)}.</p></div>
<div class="stat anim d4"><p class="big">{usd(M['C']['falta60'])}</p><p class="small">Lo que le falta a C por año para el 60 % del gasto. Ninguna llega.</p></div>
</div>
<p class="source">B y C ofrecen más cobertura y empleo a cambio de menor eficiencia económica.</p>
<aside>{F['comparacion']['hechos'][2]}</aside>
</section>'''
S['capital'] = f'''<section id="capital" class="foot" data-transition="fade">
<p class="eyebrow">Capital</p>
<h2>Cuándo se necesita el dinero</h2>
{tab(['Momento', 'A', 'B', 'C'], [['Aporte comprometido en 2027', *[usd(M[i]['inj2027']) for i in IM]], ['Aporte acumulado hasta 2031', *[usd(M[i]['inj2031']) for i in IM]], ['Efectivo externo total', *[usd(M[i]['ext']) for i in IM]],
    ['Último año con aporte', *[str(M[i]['inj_ultimo']) for i in IM]], ['Presupuesto sin comprometer', *[usd(M[i]['holgura']) for i in IM]], ['Reserva de régimen, con fondos propios', *[usd(M[i]['reserva_reg']) for i in IM]]])}
<p class="source">La Orden aporta solo el déficit de la caja mensual y un mes de egresos como reserva. Ninguna propuesta pasa su presupuesto en el caso central.</p>
<aside>El presupuesto sin comprometer no se aporta por defecto. Es margen para contingencias.</aside>
</section>'''
S['transferencias'] = f'''<section id="transferencias" class="sand foot" data-transition="fade">
<p class="eyebrow">Transferencias al seminario</p>
<h2>Cuándo empieza a recibir el seminario</h2>
{tab(['Hito', 'A', 'B', 'C'], [['Primera transferencia', *[str(M[i]['prim']) for i in IM]], ['Transferencias todos los años desde', *[str(M[i]['prims']) for i in IM]], ['Maduración: 90 % del régimen', *[str(M[i]['madur']) for i in IM]],
    ['Transferencia anual en régimen', *[usd(M[i]['treg']) for i in IM]], ['Falta para el 60 % del gasto', *[usd(M[i]['falta60']) for i in IM]]])}
<p class="source">Cada diciembre se transfiere lo que excede la reserva, el fondo de reposición y los déficits que todavía vengan.</p>
<aside>Las carnes empiezan en 2037 en las tres propuestas. Antes, la caja viene de la caña preservada, la tilapia y los cultivos.</aside>
</section>'''
X = F['diferencias']; dif = {a['a']: a for a in X['actividades']}
cel = lambda a, i: (f"{miles(dif[a][i]['final'], 2 if dif[a][i]['final'] < 50 else 0)} desde {dif[a][i]['inicio']}" if dif.get(a) and dif[a][i] else 'no')
S['diferencias'] = f'''<section id="diferencias" class="foot" data-transition="fade">
<p class="eyebrow">Diferencias físicas</p>
<h2>Qué cambia entre las tres</h2>
{tab(['Actividad', 'A', 'B', 'C'], [['Pollos (lotes de 100 por año)', *[cel('POC', i) for i in IM]], ['Cerdas madres (unidades de 10)', *[cel('CEC', i) for i in IM]], ['Frutales (ha)', *[cel('FRU', i) for i in IM]],
    ['Cacao con riego (ha)', *[cel('CAC', i) for i in IM]], ['Maní de invierno (ha)', *[cel('MNI', i) for i in IM]], ['Locales propios', *[', '.join(f"{X['locales_n'].get(l, l)} {y}" for l, y in X['locales'][i].items()) for i in IM]]])}
<p class="source">Iguales en las tres: guadua, preservado de caña, tilapia, café, miel y gallinas. Ninguna tiene lechería ni quesería.</p>
<aside>{F['comparacion']['hechos'][-1]}</aside>
</section>'''
R = F['robustez']['filas']; es = [('p5', 'Caña a USD 5'), ('y80', '20 % menos de caña'), ('p95', 'Precios −5 %'), ('c110', 'Costos +10 %'), ('w32', 'Jornal contratado de USD 32'), ('nobuyer', 'Sin comprador de caña')]
S['riesgo'] = f'''<section id="riesgo" class="foot" data-transition="fade">
<p class="eyebrow">Escenarios adversos</p>
<h2>VAN económico con el plan fijo</h2>
{tab(['Escenario', 'A', 'B', 'C'], [[n, *[usd(R[i][k]['e20']) for i in IM]] for k, n in es])}
<p class="source">A resiste {F['robustez']['resumen']['A']['simples']} de 11 escenarios simples dentro de USD 100.000 y {F['robustez']['resumen']['A']['simples_200']} con USD 200.000 autorizados. B resiste {F['robustez']['resumen']['B']['simples']} y C {F['robustez']['resumen']['C']['simples']} dentro de su presupuesto.</p>
<aside>Sin comprador de caña ninguna propuesta es rentable y todas pasan su presupuesto. La plataforma tiene los 27 escenarios.</aside>
</section>'''
J = F['jornal']
S['empleo'] = f'''<section id="empleo" class="foot" data-transition="fade">
<p class="eyebrow">Trabajo</p>
<h2>Empleo y costo laboral</h2>
{tab(['Indicador', 'A', 'B', 'C'], [['Puestos remunerados en régimen', *[miles(M[i]['emp'], 1) for i in IM]], ['Personas permanentes contratadas', *[miles(M[i]['perm_reg'], 1) for i in IM]], ['Pico de jornales contratados por mes', *[miles(M[i]['hpico']) for i in IM]],
    ['VAN económico con jornal de USD 27', *[usd(J[i]['w27']) for i in IM]], ['VAN económico con jornal de USD 32', *[usd(J[i]['w32']) for i in IM]]])}
<p class="source">Siete trabajadores de la Orden a tiempo completo. El jornal de USD 20 no incluye cargas de ley; con contratación formal cuesta entre USD 27 y 33.</p>
<aside>B y C pasan los 400 jornales contratados por mes. La disponibilidad de personal en la zona es una validación previa.</aside>
</section>'''
ALT = {a['id']: a for a in F['alternativas']}
card = lambda a: f'''<div class="card"><h3>{a['n']}</h3><p>Efectivo {usd(a['ext'])} · VAN {usd(a['e20'])} · cobertura {pct(a['cobT'])}</p><p>{a['pros'][0]}</p><p>{a['contras'][0]}</p></div>'''
S['alternativas'] = f'''<section id="alternativas" class="sand" data-transition="fade">
<p class="eyebrow">Fuera de la selección</p>
<h2>Alternativas medidas</h2>
<div class="cols3">
{card(ALT['A30_respaldo'])}
{card(ALT['C29tem'])}
{card(ALT['C29cob'])}
</div>
<aside>Se documentan para que la Orden conozca qué gana y qué resigna con cada una. No cambian las propuestas seleccionadas.</aside>
</section>'''
S['condiciones'] = '''<section id="condiciones" class="foot" data-transition="fade">
<p class="eyebrow">Decisiones condicionadas</p>
<h2>Cada inversión espera su condición</h2>
<ul>
<li>Expansión de la guadua: carta de intención de un comprador antes de enero de 2028.</li>
<li>Planta de preservado: contrato escrito de volumen, precio y calidad.</li>
<li>Galpón de guadua: cálculo estructural, cotización y prueba de preservado; si falta, sección convencional solo con caja.</li>
<li>Pozos y riego: prueba de bombeo en la seca. Tilapia: prueba de infiltración del bajo.</li>
<li>Carnes en 2037: Agrocalidad, precios relevados y personal especializado disponible.</li>
<li>Ningún aporte lleva el acumulado por encima del presupuesto: la ampliación se posterga.</li>
</ul>
<p class="source">La tabla completa de cada propuesta, con qué se hace si la condición no se cumple, está en la plataforma y en el documento.</p>
<aside>Las decisiones se toman con lo invertido como costo hundido. El respaldo de capital se usa solo si seguir tiene más VAN económico que adaptar.</aside>
</section>'''
S['etapas'] = '''<section id="etapas" data-transition="fade">
<p class="eyebrow">Etapas</p>
<h2>Cómo crece la explotación</h2>
<div class="tl">
<div class="step now anim d1"><h3>2027</h3><p>Cultivos, café, miel, huevos, bodega, molino, riego y vivero. Pruebas, trámites y carta de intención.</p></div>
<div class="step anim d2"><h3>2028 a 2031</h3><p>Guadua, cacao y frutales. Pozos, reservorios y cosecha de lluvia.</p></div>
<div class="step anim d3"><h3>2032 a 2036</h3><p>Planta de preservado y tilapia. Primeras transferencias en A.</p></div>
<div class="step anim d4"><h3>2037 a 2041</h3><p>Pollos, cerdos y chacinados, sitio de granjas y red comercial.</p></div>
<div class="step anim d5"><h3>2042 en adelante</h3><p>Régimen con la escala alcanzada y reposiciones.</p></div>
</div>
<aside>El calendario es el mismo en las tres hasta 2036, salvo frutales, cacao y obras de agua. B y C amplían las carnes desde 2037.</aside>
</section>'''
S['limites'] = f'''<section id="limites" class="dark" data-transition="fade">
<p class="eyebrow">Limitaciones y oportunidades</p>
<h2>Lo que todavía no se puede garantizar</h2>
<ul>
<li>La viabilidad depende de vender la caña. El comprador de hasta 17.000 cañas es potencial.</li>
<li>Ninguna propuesta llega al 60 %. Con unas 8 ha más de ladera apta y agua de seca se llegaría a {pct(F['diag60'][-1]['cobT'])} con {usd(F['diag60'][-1]['ext'])}.</li>
<li>Con precios 5 % más altos B y C pasan el 60 %. No se incorpora: los precios son los relevados.</li>
<li>Conversión, mortalidad y rendimientos se miden en los primeros lotes antes de ampliar.</li>
</ul>
<aside>Las oportunidades no se suman a las proyecciones ni se optimizaron.</aside>
</section>'''
S['decisiones'] = f'''<section id="decisiones" class="dark" data-transition="fade">
<p class="eyebrow">Para decidir</p>
<h2>Lo que la Orden tiene que resolver</h2>
<ol>
<li>Elegir la propuesta: A con hasta USD 100.000, B con hasta USD 200.000 o C con hasta USD 300.000.</li>
<li>Decidir si la contratación será formal.</li>
<li>Gestionar la carta de intención del comprador de caña antes de enero de 2028.</li>
<li>Firmar la consulta preliminar a Agrocalidad y el trámite de agua.</li>
<li>Designar encargado de granja, responsable comercial y quien lleva los trámites.</li>
<li>Informar la composición del gasto de USD 450 por residente.</li>
</ol>
<p class="small" style="margin-top:auto;color:#BFD0BC">Revisión de la Orden en enero de 2028, antes de plantar la guadua y de construir los pozos.</p>
<aside>Las tres propuestas comparten el arranque de 2027. La elección pesa desde 2029.</aside>
</section>'''
S['anexo'] = '''<section id="anexo" class="dark" data-transition="fade">
<p class="eyebrow">Anexo</p>
<h2>Láminas de la primera versión</h2>
<p class="lead">Quedan como referencia histórica del terreno y del diseño inicial. Sus cifras no corresponden a la versión 30.</p>
<aside>Las cuatro láminas que siguen son de la versión del 7 de diciembre de 2026.</aside>
</section>'''
for k, v in S.items(): open(f'/home/claude/deck30/project/slides/{k}.html', 'w').write(v + '\n')
order = ['cover', 'resumen', 'comparacion', 'capital', 'transferencias', 'diferencias', 'riesgo', 'empleo', 'alternativas', 'condiciones', 'etapas', 'limites', 'decisiones', 'anexo', 'terreno', 'agua', 'unidades', 'circulo']
idx = json.load(open('/home/claude/deck30/project/deck.json'))
idx['order'] = order
idx['sections'] = {'s1': {'description': 'Las tres propuestas definitivas', 'start': 'cover'}, 's2': {'description': 'Capital, transferencias, diferencias, riesgo y empleo', 'start': 'capital'},
                   's3': {'description': 'Alternativas, condiciones, etapas y decisiones', 'start': 'alternativas'}, 's4': {'description': 'Anexo histórico de la primera versión', 'start': 'anexo'}}
idx['cover'] = 'cover'
json.dump(idx, open('/home/claude/deck30/project/deck.json', 'w'), ensure_ascii=False)
open('/home/claude/deck30/todo.txt', 'w').write('\n'.join(S.keys()))
