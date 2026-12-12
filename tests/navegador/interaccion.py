import asyncio, re
from playwright.async_api import async_playwright
BASE = 'http://localhost:8765/ssee-plan-maestro-agroproductivo/index.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await (await b.new_context(viewport={'width': 1440, 'height': 900})).new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        ok = True
        def chk(c, t):
            nonlocal ok; print('OK  ' if c else 'FALLA', t); ok = ok and c
        for sec in ['inicio', 'comparador', 'seminario', 'economia', 'inversiones', 'avicola', 'agua', 'trabajo', 'cronograma', 'mapa', 'actividades', 'riesgos', 'ejecucion', 'sistema', 'comercializacion', 'infraestructura']:
            await pg.goto(f'{BASE}#/{sec}?i=C&y=2030', wait_until='networkidle'); await pg.wait_for_timeout(600)
            t0 = await pg.inner_text('main')
            await pg.click('#sel-impl button[data-i="A"]'); await pg.wait_for_timeout(900)
            t1 = await pg.inner_text('main'); on = await pg.get_attribute('#sel-impl button[data-i="A"]', 'aria-checked')
            chk(on == 'true' and 'i=A' in pg.url, f'{sec}: el selector pasa a A ({pg.url.split("?")[1][:12]})')
            if sec in ('avicola', 'riesgos', 'infraestructura'):
                await pg.click('#sel-impl button[data-i="B"]'); await pg.wait_for_timeout(900); t1 = await pg.inner_text('main')
                chk(t0 != t1 or sec in ('riesgos', 'infraestructura'), f'{sec}: el contenido cambia de C a B (riesgos e infraestructura muestran las cuatro a la vez)')
            else:
                chk(t0 != t1 or sec in ('mapa', 'actividades', 'sistema'), f'{sec}: el contenido cambia con la implementación')
            await pg.select_option('#sel-anio', '2035'); await pg.wait_for_timeout(700)
            chk('y=2035' in pg.url and (await pg.input_value('#sel-anio')) == '2035', f'{sec}: el año pasa a 2035')
        # inicio muestra la facturación de A
        await pg.goto(f'{BASE}#/inicio?i=C&y=2030', wait_until='networkidle'); await pg.wait_for_timeout(500)
        await pg.click('#sel-impl button[data-i="D"]'); await pg.wait_for_timeout(700)
        # el valor esperado sale del archivo de datos publicado, no de una cifra escrita en la prueba
        import json as _j; import pathlib as _p; _D = _j.load(open(_p.Path(__file__).resolve().parents[2] / 'public' / 'data' / 'proyecto.json'))
        esperado = f"{round(_D['impl']['D']['resumen']['ventas']):,}".replace(',', '.')
        k = await pg.inner_text('.kpi-v >> nth=0'); chk(esperado in k, f'inicio con D muestra la facturación de D: {k} (datos: USD {esperado})')
        # evolución del seminario: el selector de año cambia el gasto y la cobertura
        _G = _D['demografia']['central']['anual']['gasto']; _cob = _D['impl']['C']['cobertura_anual']['economica']
        for _y in (2027, 2034):
            await pg.goto(f'{BASE}#/seminario?i=C&y={_y}', wait_until='networkidle'); await pg.wait_for_timeout(700)
            kv = await pg.locator('.kpi').all_inner_texts()
            gtxt = 'USD ' + f"{round(_G[_y - 2027]):,}".replace(',', '.'); ctxt = f"{_cob[_y - 2027] * 100:.1f}".replace('.', ',') + ' %'
            chk(any(gtxt in x and f'Gasto institucional de {_y}' in x for x in kv) and any(ctxt in x for x in kv), f'seminario {_y}: gasto {gtxt} y cobertura {ctxt} de los datos')
        # presentación con teclado
        await pg.goto(f'{BASE}#/presentacion?i=C&y=2030', wait_until='networkidle'); await pg.wait_for_timeout(600)
        a = await pg.inner_text('main'); await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(500); bb = await pg.inner_text('main')
        chk(a != bb, 'presentación: la flecha derecha cambia de diapositiva')
        # ejecución: progreso local
        await pg.goto(f'{BASE}#/ejecucion?i=C&y=2030', wait_until='networkidle'); await pg.wait_for_timeout(600)
        cb = pg.locator('main input[type=checkbox]').first
        if await cb.count():
            await cb.check(); await pg.reload(wait_until='networkidle'); await pg.wait_for_timeout(600)
            chk(await pg.locator('main input[type=checkbox]').first.is_checked(), 'ejecución: el avance marcado queda guardado en el navegador')
        chk(not errs, f'sin errores de página {errs[:3]}')
        await b.close(); print('RESULTADO', 'OK' if ok else 'FALLA')
asyncio.run(main())
