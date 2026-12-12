import asyncio, sys, json
from playwright.async_api import async_playwright
BASE = 'http://localhost:8765/ssee-plan-maestro-agroproductivo/index.html'
SECC = ['inicio', 'proposito', 'comparador', 'territorio', 'mapa', 'mapa/comparar', 'mapa/3d', 'sistema', 'destino', 'huerta', 'suero', 'actividades', 'actividades/POC', 'avicola', 'infraestructura', 'agua', 'comercializacion', 'trabajo', 'seminario', 'economia', 'inversiones', 'cronograma', 'riesgos', 'ejecucion', 'presentacion', 'documentacion']
FOTOS = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else {'inicio', 'comparador', 'avicola', 'mapa', 'cronograma'}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        res = {}
        for ancho, nom in ((1440, 'pc'), (390, 'movil')):
            ctx = await b.new_context(viewport={'width': ancho, 'height': 900}, device_scale_factor=1)
            pg = await ctx.new_page(); errs = []
            pg.on('console', lambda m: errs.append(('console', m.text)) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append(('page', str(e))))
            for s in (SECC if nom == 'pc' else ['inicio', 'comparador', 'mapa', 'avicola', 'cronograma', 'presentacion', 'huerta', 'suero']):
                errs.clear()
                await pg.goto(f'{BASE}#/{s}?i=C&y=2030', wait_until='networkidle')
                await pg.wait_for_timeout(1500 if '3d' in s or 'mapa' in s else 700)
                txt = await pg.inner_text('main')
                e = [x for x in errs if 'tile' not in x[1] and 'arcgisonline' not in x[1] and 'openstreetmap' not in x[1] and 'ERR_' not in x[1] and 'Failed to load resource' not in x[1]]
                res[f'{nom}:{s}'] = dict(ok='No se pudo mostrar' not in txt and len(txt) > 200, largo=len(txt), errores=e[:4])
                if s.replace('/', '_') in FOTOS or s in FOTOS:
                    await pg.screenshot(path=f'/home/claude/web/pruebas/{nom}_{s.replace("/", "_")}.png', full_page=(nom == 'movil'))
            await ctx.close()
        await b.close()
        for k, v in res.items(): print('OK ' if v['ok'] and not v['errores'] else 'MAL', k, v['largo'], v['errores'])
asyncio.run(main())
