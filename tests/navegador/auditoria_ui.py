"""Auditoría de interfaz: recorre cada sección con cada implementación y varios años, y busca errores de consola,
secciones caídas y textos prohibidos (NaN, undefined, códigos internos, rótulos ambiguos). Saca capturas de
escritorio, tableta y teléfono de las secciones principales."""
import asyncio, sys, re, json
from playwright.async_api import async_playwright
BASE = 'http://localhost:8765/ssee-plan-maestro-agroproductivo/index.html'
SECC = ['inicio', 'proposito', 'definitivo', 'propuestas', 'transferencias', 'historial', 'refinamiento', 'comparador', 'territorio', 'mapa', 'mapa/comparar', 'sistema', 'destino', 'huerta', 'suero', 'actividades', 'actividades/POC', 'actividades/CEK', 'avicola', 'infraestructura', 'agua',
        'comercializacion', 'trabajo', 'seminario', 'economia', 'inversiones', 'cronograma', 'riesgos', 'ejecucion', 'presentacion', 'documentacion']
ANIO = {'sistema', 'destino', 'huerta', 'suero', 'actividades', 'actividades/POC', 'actividades/CEK', 'avicola', 'comercializacion', 'trabajo', 'inversiones', 'mapa'}
PROHIBIDO = [r'\bNaN\b', r'\bundefined\b', r'\bnull\b', r'\bInfinity\b', '—', r'sin escala', r'no disponible', 'Chicharrón', r'\bmanic\b', r'\[object',
             r'(?<![A-Za-zÁÉÍÓÚáéíóúñ])(POC|POB|CEK|CEC|CEE|CEB|VAKr|VASr|VABr|GUL|GUR|GUB|PRE|CHP|CHL|CHC|QUE|MZP|MZB|PD2|SIT2|SALA|LAC|PRES)(?![A-Za-záéíóúñ])',
             r'presupuesto vigente', r'(?<!no se compran )lechones para engorde',
             # retiradas el 11/12/2026: la opción sin tope y las comparaciones con la versión 13
             r'[Ss]in tope', r'[Ss]in límite de efectivo', r'implementación D\b', r'\bD · ', r'[Vv]ersión 13(?![.,]\d)', r'[Vv]ersiones 13', r'\bv13\b(?!\.)', r'(?<![\d.])13\.1(?![.\d])', r'cuatro implementaciones', r'[Cc]uatro maneras',
             # retiradas el 11/12/2026: venta por pedidos individuales, reparto a domicilio y escala en consumidores equivalentes
             r'[Vv]enta por pedidos', r'por pedidos', r'WhatsApp', r'a domicilio', r'[Cc]anastas?\b', r'[Cc]onsumidores equivalentes', r'mil consumidores', r'puntos comunitarios']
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
                for y in ((2027, 2031, 2046) if s in ANIO else (2030,)):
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
        print('cargas', n, 'con problemas', len(malos))
        for m in malos: print(json.dumps(m, ensure_ascii=False)[:600])
        await ctx.close()
        if 'fotos' in sys.argv:
            for ancho, alto, nom in ((1440, 900, 'escritorio'), (820, 1180, 'tableta'), (390, 844, 'telefono')):
                ctx = await b.new_context(viewport={'width': ancho, 'height': alto}, device_scale_factor=1)
                pg = await ctx.new_page()
                for s in ('inicio', 'comparador', 'inversiones', 'sistema', 'actividades', 'cronograma', 'trabajo', 'ejecucion', 'huerta', 'suero'):
                    await pg.goto(f'{BASE}#/{s}?i=C&y=2031', wait_until='networkidle'); await pg.wait_for_timeout(900)
                    await pg.screenshot(path=f'/home/claude/web/pruebas/aud_{nom}_{s}.png', full_page=False)
                await ctx.close()
        await b.close()
asyncio.run(main())
