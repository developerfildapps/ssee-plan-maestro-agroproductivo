"""Auditoría de interfaz: recorre cada sección con cada implementación y varios años, y busca errores de consola,
secciones caídas y textos prohibidos (NaN, undefined, códigos internos, rótulos ambiguos). Saca capturas de
escritorio, tableta y teléfono de las secciones principales."""
import asyncio, sys, re, json
from playwright.async_api import async_playwright
BASE = 'http://localhost:8765/ssee-plan-maestro-agroproductivo/index.html'
SECC = ['inicio', 'proposito', 'territorio', 'mapa', 'mapa/comparar', 'agua', 'actividades', 'actividades/POC', 'actividades/CEK', 'sistema', 'huerta', 'avicola', 'infraestructura',
        'destino', 'comercializacion', 'definitivo', 'comparador', 'propuestas', 'inversiones', 'economia', 'transferencias', 'seminario', 'trabajo', 'cronograma', 'ejecucion',
        'riesgos', 'presentacion', 'documentacion', 'suero']
# rutas de publicaciones anteriores: deben abrir la sección vigente equivalente
REDIR = {'historial': 'definitivo', 'refinamiento': 'economia', 'comercial': 'comercializacion'}
ANIO = {'sistema', 'destino', 'huerta', 'actividades', 'actividades/POC', 'actividades/CEK', 'avicola', 'comercializacion', 'trabajo', 'inversiones', 'mapa', 'transferencias', 'agua'}
ANIOS = (2027, 2028, 2036, 2037, 2042, 2051)
PROHIBIDO = [r'\bNaN\b', r'\bundefined\b', r'\bnull\b', r'\bInfinity\b', '—', r'sin escala', r'no disponible', 'Chicharrón', r'\bmanic\b', r'\[object',
             r'(?<![A-Za-zÁÉÍÓÚáéíóúñ])(POC|POB|CEK|CEC|CEE|CEB|VAKr|VASr|VABr|GUL|GUR|GUB|PRE|CHP|CHL|CHC|QUE|MZP|MZB|PD2|SIT2|SALA|LAC|PRES)(?![A-Za-záéíóúñ])',
             r'presupuesto vigente', r'(?<!no se compran )lechones para engorde',
             # retiradas el 11/12/2026: la opción sin tope y las comparaciones con la versión 13
             r'[Ss]in tope', r'[Ss]in límite de efectivo', r'implementación D\b', r'\bD · ', r'[Vv]ersión 13(?![.,]\d)', r'[Vv]ersiones 13', r'\bv13\b(?!\.)', r'(?<![\d.])13\.1(?![.\d])', r'cuatro implementaciones', r'[Cc]uatro maneras',
             # retiradas el 11/12/2026: venta por pedidos individuales, reparto a domicilio y escala en consumidores equivalentes
             r'[Vv]enta por pedidos', r'por pedidos', r'WhatsApp', r'a domicilio', r'[Cc]anastas?\b', r'[Cc]onsumidores equivalentes', r'mil consumidores', r'puntos comunitarios',
             # la plataforma muestra solo el proyecto vigente: sin versiones, laboratorio, corridas ni códigos internos
             r'(?<![A-Za-zñ])[Vv]ersión \d', r'(?<![A-Za-zñ])[Vv]ersión anterior', r'[Ll]aboratorio', r'\b[Cc]orridas?\b', r'[Ii]teraci[oó]n', r'[Oo]ptimizador', r'[Rr]eoptimiz', r'Qué cambió', r'[Aa]ntes de la auditoría',
             r'\b(A30|B30|C30|C29|B29)\b', r'[Ii]mplementaci[oó]n', r'2042 a 2046', r'[Cc]amión propio']
PERMITIDO = ('No hay venta por pedidos a hogares ni reparto a domicilio', 'venta por pedidos individuales que la Orden eliminó', 'Fue diseñada para el menor efectivo con la venta por pedidos', 'Antes todo el pollo por pedidos', 'Antes: toma y armado de pedidos', 'Antes: rutas de reparto', 'Sale el trabajo de armado y reparto de pedidos', 'eliminada por la Orden')
async def main():
    rapido = 'rapido' in sys.argv
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = await b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        pg = await ctx.new_page(); errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        malos = []; n = 0
        for s in SECC:
            for i in ('A', 'B', 'C') if not rapido else ('C',):
                for y in (ANIOS if s in ANIO else (2030,)):
                    errs.clear(); n += 1
                    await pg.goto(f'{BASE}#/{s}?i={i}&y={y}', wait_until='networkidle')
                    await pg.wait_for_timeout(900 if 'mapa' in s else 350)
                    txt = await pg.inner_text('main')
                    e = [x for x in errs if not any(k in x for k in ('tile', 'arcgisonline', 'openstreetmap', 'ERR_', 'Failed to load resource'))]
                    hall = []
                    for pat in PROHIBIDO:
                        for m in re.finditer(pat, txt):
                            # la sección de antecedentes puede nombrar las descartadas; los códigos dentro de la documentación técnica se revisan aparte
                            ctxt = txt[max(0, m.start() - 50):m.end() + 30].replace('\n', ' ')
                            if s == 'documentacion': continue   # la matriz de hallazgos cita los textos corregidos
                            if any(k in txt[max(0, m.start() - 160):m.end() + 160] for k in PERMITIDO): continue   # negación explícita o comparación con el modelo anterior
                            hall.append(ctxt)
                    if 'No se pudo mostrar' in txt or len(txt) < 200 or e or hall:
                        malos.append(dict(s=s, i=i, y=y, err=e[:3], txt=hall[:4], largo=len(txt)))
        for viejo, nuevo in REDIR.items():
            n += 1
            await pg.goto(f'{BASE}#/{nuevo}?i=A', wait_until='networkidle'); await pg.wait_for_timeout(350); h_n = await pg.inner_text('main h1')
            await pg.goto(f'{BASE}#/{viejo}?i=A', wait_until='networkidle'); await pg.wait_for_timeout(350); h_v = await pg.inner_text('main h1')
            menu = await pg.inner_text('nav') if await pg.query_selector('nav') else ''
            if h_v != h_n or re.search(r'[Hh]istorial|[Rr]efinamiento', menu):
                malos.append(dict(s=viejo, i='A', y=None, err=[f'abre «{h_v}» y debería abrir «{h_n}»'], txt=[], largo=0))
        print('cargas', n, 'con problemas', len(malos))
        for m in malos: print(json.dumps(m, ensure_ascii=False)[:600])
        await ctx.close()
        if 'fotos' in sys.argv:
            for ancho, alto, nom in ((1440, 900, 'escritorio'), (820, 1180, 'tableta'), (390, 844, 'telefono')):
                ctx = await b.new_context(viewport={'width': ancho, 'height': alto}, device_scale_factor=1)
                pg = await ctx.new_page()
                for s in SECC:
                    await pg.goto(f'{BASE}#/{s}?i=B&y=2037', wait_until='networkidle'); await pg.wait_for_timeout(1200 if 'mapa' in s else 700)
                    await pg.screenshot(path=f'/home/claude/web/pruebas/aud_{nom}_{s.replace("/", "_")}.png', full_page=nom != 'escritorio')
                await ctx.close()
        await b.close()
asyncio.run(main())
