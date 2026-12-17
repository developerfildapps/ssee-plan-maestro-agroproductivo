"""Recorre la plataforma compilada en un navegador: todas las rutas, cuatro tamaños de pantalla, las tres estrategias y sus dos variantes.
Controla errores de consola, desbordes horizontales, enlaces internos, descargas, accesibilidad con axe-core y tareas de lectura.
Uso: python3 tests/navegador/recorrer.py [url base] [carpeta de capturas]. Por defecto http://localhost:4173/ y /tmp/capturas.
Las tareas de lectura son pruebas automatizadas de navegación: no reemplazan un estudio con usuarios."""
import asyncio, json, os, sys, urllib.request, urllib.parse
from playwright.async_api import async_playwright
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:4173/'
CAP = sys.argv[2] if len(sys.argv) > 2 else '/tmp/capturas'
os.makedirs(CAP, exist_ok=True)
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AXE = open(os.path.join(RAIZ, 'node_modules', 'axe-core', 'axe.min.js')).read()
D = json.load(open(os.path.join(RAIZ, 'public', 'data', 'proyecto.json')))
AM = json.load(open(os.path.join(RAIZ, 'public', 'data', 'ampliadas.json')))
RUTAS = ['', 'comparador', 'proyecto', 'predio', 'produccion', 'actividad/GUR', 'actividad/POC', 'actividad/CRP', 'actividad/BOV', 'actividad/MNS', 'actividad/CFT', 'actividad/RCO', 'actividad/RMZ', 'guadua', 'estrategias', 'economia', 'riesgos', 'implementacion', 'verificar', 'presentacion']
VISTAS = {'escritorio': (1440, 900), 'notebook': (1280, 760), 'tableta': (820, 1180), 'celular': (390, 844)}
IGNORAR = ('ERR_TUNNEL', 'arcgisonline', 'tile.openstreetmap', 'Failed to load resource')
# tareas: (pregunta, estrategia, pasos de navegación por texto de enlace o botón, texto que debe verse)
TAREAS = [
    ('¿Cuánto capital aporta la Orden con la estrategia B?', 'B', ['Estrategias'], 'USD ' + format(round(D['props']['B']['ind']['ext']), ',').replace(',', '.')),
    ('¿Qué cobertura del gasto logra A hasta 2041?', 'A', ['Economía'], ('%.1f %%' % (100 * D['props']['A']['ind']['cob41'])).replace('.', ',')),
    ('¿Desde qué año transfiere dinero la estrategia A?', 'A', [], '2032'),
    ('¿Cuántos escenarios adversos cumple A con USD 200.000?', 'A', ['Riesgos'], '%d de los 23' % D['escenarios']['resumen']['A200']['cumplen_todos']),
    ('¿Qué hay que validar antes de ampliar la guadua?', 'A', ['Producción', 'Guadua: unidades, rendimiento y crecimiento condicionado'], 'Antes de ampliar la plantación'),
    ('¿El agua es una validación pendiente?', 'A', ['Implementación'], 'El agua no figura entre las validaciones'),
    ('¿Qué rinde el capital adicional de B?', 'B', ['Estrategias'], ('%.1f %%' % (100 * D['comparacion']['BA']['tir_inst'])).replace('.', ',')),
    ('¿Cómo se calcula el VAN económico?', 'A', ['Verificar'], 'jornales de la Orden × USD 20'),
    ('¿Dónde se descarga la planilla?', 'A', ['Verificar'], 'Planilla del plan'),
    ('¿Qué falta ubicar en el predio?', 'A', ['El predio'], 'Reservorios'),
    ('¿Desde qué año transfiere dinero la estrategia C?', 'C', [], '2031'),
    ('¿Qué parte de la carne vacuna de la casa produce C?', 'C', ['Estrategias'], '50,8 %'),
    ('¿Qué superficie tiene el lote anexado?', 'C', ['El predio'], 'Lote anexado de 11 ha'),
    ('¿Cuántas hectáreas más usa la ampliada de A?', 'A', ['Estrategias'], '+5,25 ha'),
    ('¿Cuánto efectivo externo pide la ampliada de B?', 'B', ['Estrategias'], 'USD ' + format(round(AM['props']['B']['ind']['ext']), ',').replace(',', '.')),
    ('¿Qué hay que validar antes de abrir el bloque norte?', 'A', ['Implementación'], 'Estado y límites del bloque norte', 'ampliada'),
    ('¿Con qué precio del maní la ampliada de B queda por debajo de la original?', 'B', ['Riesgos'], 'Maní a USD 0,50 por libra'),
    ('¿Cuántos jornales contratados pide la ampliada de C?', 'C', ['Economía'], 'Jornales contratados por día de trabajo')]
# preguntas de quien llega por primera vez, respondidas desde el Comparador sin tocar los selectores superiores
fmt = lambda v: 'USD ' + format(round(v), ',').replace(',', '.')
EXT = {k: (AM if k.endswith('a') else D)['props'][k[0]]['ind']['ext'] for k in ('A', 'Aa', 'B', 'Ba', 'C', 'Ca')}
TAREAS_CMP = [
    ('¿Cuál de las seis necesita menos efectivo?', ['Comparador'], fmt(min(EXT.values()))),
    ('¿Cuál utiliza más hectáreas?', ['Comparador'], 'Usa más hectáreas'),
    ('¿Cuál genera mayores transferencias al seminario?', ['Comparador'], 'Transfiere más al seminario por año'),
    ('¿Cuál cubre más gastos?', ['Comparador'], 'Cubre más gasto en régimen'),
    ('¿Cuál comienza a transferir antes?', ['Comparador'], 'Empieza a transferir antes'),
    ('¿Qué gano al elegir una ampliada?', ['Comparador'], 'Qué gana y qué arriesga cada ampliada'),
    ('¿Qué riesgos adicionales asumo?', ['Comparador'], 'Validaciones propias'),
    ('¿Qué actividades productivas cambian?', ['Comparador'], 'Qué actividades productivas cambian'),
    ('¿Cómo evoluciona cada configuración en 25 años?', ['Comparador'], 'Cómo evoluciona cada configuración de 2027 a 2051'),
    ('¿En cuántos escenarios adversos cumple cada una?', ['Riesgos'], 'Las configuraciones frente a los mismos 23 escenarios')]

async def main():
    res = dict(rutas={}, axe={}, enlaces=[], descargas=[], tareas=[])
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for vn, (w, hh) in VISTAS.items():
            ctx = await b.new_context(viewport={'width': w, 'height': hh}); pg = await ctx.new_page(); errs = []
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and not any(i in m.text for i in IGNORAR) else None)
            pg.on('pageerror', lambda e: errs.append(str(e)))
            for var in ('', 'ampliada'):
              for p in 'ABC':
                for r in RUTAS:
                    if p != 'A' and r in ('verificar', 'presentacion', 'proyecto'): continue
                    if var and vn in ('notebook', 'tableta') and p != 'A': continue
                    errs.clear(); await pg.goto(f'{BASE}#/{r}?p={p}' + (f'&var={var}' if var else '')); await pg.wait_for_timeout(1200)
                    ancho = await pg.evaluate('document.documentElement.scrollWidth')
                    sel = await pg.evaluate("document.querySelector('#selprop [aria-checked=true]')?.dataset.p")
                    sv = await pg.evaluate("document.querySelector('#selvar [aria-checked=true]')?.dataset.v")
                    h1 = await pg.evaluate("document.querySelectorAll('h1').length")
                    nom = f"{vn}_{p}{'_ampliada' if var else ''}_{r.replace('/', '-') or 'inicio'}"
                    if p == 'A' or r == 'estrategias': await pg.screenshot(path=f'{CAP}/{nom}.png', full_page=vn != 'escritorio')
                    res['rutas'][nom] = dict(errores=list(errs), desborde=ancho > w + 1, estrategia_visible=sel == p and sv == ('a' if var else 'o'), h1=h1)
                    if vn == 'escritorio' and p == 'A':
                        await pg.add_script_tag(content=AXE)
                        ax = await pg.evaluate("axe.run(document, {runOnly: {type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa']}}).then(r => r.violations.map(v => ({id: v.id, impacto: v.impact, nodos: v.nodes.length, ejemplo: v.nodes[0].target.join(' ')})))")
                        res['axe'][(r or 'inicio') + (' ampliada' if var else '')] = ax
                        if r in ('', 'estrategias', 'economia', 'verificar', 'produccion'):
                            hrefs = await pg.evaluate("[...document.querySelectorAll('main a[href^=\"#/\"]')].map(a => a.getAttribute('href'))")
                            res['enlaces'] += [x for x in hrefs if x not in res['enlaces']]
            await ctx.close()
        # enlaces internos: cada uno carga una página con título y sin error
        ctx = await b.new_context(viewport={'width': 1280, 'height': 800}); pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        malos = []
        for x in res['enlaces']:
            errs.clear(); await pg.goto(BASE + x); await pg.wait_for_timeout(500)
            t = await pg.evaluate("document.querySelector('main h1')?.textContent || ''")
            if not t or errs: malos.append(x)
        res['enlaces'] = dict(total=len(res['enlaces']), rotos=malos)
        # descargas
        idx = json.loads(urllib.request.urlopen(BASE + 'descargas/indice.json').read())
        for d in idx:
            u = BASE + 'descargas/' + urllib.parse.quote(d['archivo'])
            try: c = urllib.request.urlopen(urllib.request.Request(u, method='HEAD')).status
            except Exception as e: c = str(e)
            res['descargas'].append((d['archivo'], c))
        # tareas de lectura
        for preg, p, pasos, meta, *var in TAREAS:
            await pg.goto(f'{BASE}#/?p={p}' + (f'&var={var[0]}' if var else '&var=original')); await pg.wait_for_timeout(800); clics = 0
            for t in pasos:
                loc = pg.get_by_role('link', name=t, exact=True)
                if await loc.count() == 0: loc = pg.get_by_role('link', name=t)
                await loc.first.click(); await pg.wait_for_timeout(900); clics += 1
            visto = meta in (await pg.inner_text('main')).replace('\xa0', ' ')
            res['tareas'].append(dict(pregunta=preg, clics=clics, resuelta=visto))
        for preg, pasos, meta in TAREAS_CMP:
            await pg.goto(f'{BASE}#/'); await pg.wait_for_timeout(800); clics = 0
            for t in pasos:
                await pg.locator('nav a', has_text=t).first.click(); await pg.wait_for_timeout(1200); clics += 1
            visto = meta in (await pg.inner_text('main')).replace('\xa0', ' ')
            res['tareas'].append(dict(pregunta=preg, clics=clics, resuelta=visto, selectores_superiores=False))
        await b.close()
    json.dump(res, open(f'{CAP}/resultado.json', 'w'), ensure_ascii=False, indent=1)
    rr = res['rutas']; mal = {k: v for k, v in rr.items() if v['errores'] or v['desborde'] or not v['estrategia_visible'] or v['h1'] != 1}
    ax = {k: v for k, v in res['axe'].items() if v}
    print(f"rutas recorridas {len(rr)}; con problemas {len(mal)}"); [print('  ', k, v) for k, v in mal.items()]
    print(f"axe: páginas con hallazgos {len(ax)}"); [print('  ', k, v) for k, v in ax.items()]
    print(f"enlaces internos {res['enlaces']['total']}; rotos {res['enlaces']['rotos']}")
    print('descargas', [(a, c) for a, c in res['descargas'] if c != 200] or 'todas responden 200')
    print('tareas', sum(t['resuelta'] for t in res['tareas']), 'de', len(res['tareas'])); [print('  NO', t) for t in res['tareas'] if not t['resuelta']]
    return 0 if not mal and not ax and not res['enlaces']['rotos'] and all(t['resuelta'] for t in res['tareas']) else 1
sys.exit(asyncio.run(main()))
