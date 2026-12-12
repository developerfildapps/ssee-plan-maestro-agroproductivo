import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await (await b.new_context(viewport={'width': 390, 'height': 800})).new_page()
        for s in ['inicio', 'comparador', 'avicola', 'cronograma', 'mapa', 'economia']:
            await pg.goto(f'http://localhost:8765/ssee-plan-maestro-agroproductivo/index.html#/{s}?i=C&y=2030', wait_until='networkidle'); await pg.wait_for_timeout(800)
            r = await pg.evaluate("""() => { const W = document.documentElement.clientWidth; const out = []; document.querySelectorAll('main *, header *').forEach(e => { const r = e.getBoundingClientRect(); if (r.right > W + 2 && !e.closest('.tabla-wrap') && !e.closest('.gantt')) out.push((e.className||e.tagName)+':'+Math.round(r.right)); }); return [document.documentElement.scrollWidth, out.slice(0, 8)]; }""")
            print(s, r)
        await b.close()
asyncio.run(main())
