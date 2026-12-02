# Pruebas de extremo a extremo en navegador (computador 1440px y celular 390px):
# inicio de sesión, exploración de la oferta y chatbot NexIA.
# Requisitos: pip install playwright && python -m playwright install chromium
# Uso (con el sistema corriendo):  BASE_URL=http://localhost:8080 python pruebas/e2e_navegador.py
import asyncio, json, re
from playwright.async_api import async_playwright
import os
BASE = os.environ.get('BASE_URL', 'http://localhost:8080')
PASS = 'Afronexia2026*'
R = []
def ok(nombre, cond, detalle=''):
    R.append((nombre, bool(cond), detalle)); print(('OK  ' if cond else 'FAIL'), nombre, detalle)

async def abrir_menu(pg, movil):
    if movil: await pg.click('.nav-menu-toggle')

async def flujo(b, tam, w, h):
    movil = tam == 'celular'
    ctx = await b.new_context(viewport={'width': w, 'height': h}, is_mobile=movil, has_touch=movil)
    pg = await ctx.new_page()
    api = []
    pg.on('response', lambda r: api.append((r.url, r.status)) if '/api/v1/' in r.url else None)
    errores = []
    pg.on('pageerror', lambda e: errores.append(str(e)))
    P = f'[{tam}]'

    # 1. Inicio de sesión
    await pg.goto(BASE + '/#/login'); await pg.wait_for_timeout(800)
    await pg.fill('input[type=email]', 'admin@afronexia.com'); await pg.fill('input[type=password]', 'clave-equivocada')
    await pg.click('form.auth-unified-form button[type=submit]'); await pg.wait_for_timeout(1200)
    err = await pg.locator('.alert-error-box').first.inner_text() if await pg.locator('.alert-error-box').count() else ''
    ok(f'{P} Login con contraseña incorrecta muestra error', err, err[:70])
    for correo, rol in [('admin@afronexia.com', 'administrador'), ('chava@gastronomia.com', 'emprendedor'), ('visitante@afronexia.com', 'visitante')]:
        await pg.goto(BASE + '/#/login'); await pg.wait_for_timeout(600)
        await pg.fill('input[type=email]', correo); await pg.fill('input[type=password]', PASS)
        await pg.click('form.auth-unified-form button[type=submit]'); await pg.wait_for_timeout(1500)
        tok = await pg.evaluate("Object.keys(localStorage).filter(k=>/token|sesion|user/i.test(k)).length")
        await abrir_menu(pg, movil); await pg.wait_for_timeout(200)
        badge = await pg.locator('.user-nav-badge').inner_text() if await pg.locator('.user-nav-badge').count() else ''
        ok(f'{P} Login {rol}', rol.split('_')[0] in badge.lower() and tok, f'barra: «{badge.strip()}», hash {await pg.evaluate("location.hash")}')
        if rol == 'administrador':
            await pg.screenshot(path=f'pruebas/capturas/{tam}-login-admin.png')
        await pg.click('button.text-danger'); await pg.wait_for_timeout(600)
        if movil and await pg.is_visible('.nav-menu-toggle[aria-expanded=true]'): await pg.click('.nav-menu-toggle')
        ok(f'{P} Cierre de sesión {rol}', await pg.locator('.user-nav-badge').count() == 0)

    # 2. Exploración de la oferta cultural y turística
    await pg.goto(BASE + '/#/explorador'); await pg.wait_for_timeout(1500)
    total = await pg.locator('.cards-grid-afro .card-afro').count()
    await pg.click('button.filter-pill:has-text("Sitio natural")'); await pg.wait_for_timeout(400)
    filt = await pg.locator('.cards-grid-afro .card-afro').count()
    ok(f'{P} Explorador lista lugares y filtra', total >= 8 and 0 < filt < total, f'{total} lugares, {filt} con «Sitio natural»')
    await pg.screenshot(path=f'pruebas/capturas/{tam}-explorador.png')
    await pg.click('button.filter-pill:has-text("Todas")')
    await pg.click('button.filter-pill:has-text("Mapa de todos")'); await pg.wait_for_timeout(800)
    ok(f'{P} Explorador cambia a vista de mapa', await pg.locator('.cards-grid-afro').is_hidden())
    for vista, sel in [('agenda', '[class*=agenda] [class*=card], .agenda-grid-cards > *'), ('emprendimientos', '[class*=emp] [class*=card], [class*=card-afro]'), ('rutas', '[class*=ruta]'), ('experiencias', '[class*=card]')]:
        await pg.goto(BASE + f'/#/{vista}'); await pg.wait_for_timeout(1000)
        n = await pg.locator(sel).count()
        ok(f'{P} Vista {vista} muestra contenido', n > 0, f'{n} elementos')

    # 3. Chatbot NexIA
    await pg.goto(BASE + '/#/asistente'); await pg.wait_for_timeout(1000)
    previos = await pg.locator('.nx-msg.nx-bot').count()
    await pg.fill('.nx-footer input', 'Quiero un plan cultural afro para esta tarde')
    await pg.click('.nx-footer button[type=submit]')
    await pg.wait_for_function(f"document.querySelectorAll('.nx-msg.nx-bot:not(:has(.nx-typing))').length > {previos}", timeout=20000)
    await pg.wait_for_timeout(600)
    resp = await pg.locator('.nx-msg.nx-bot').last.inner_text()
    paradas = await pg.locator('.nx-it-parada').count(); tarjetas = await pg.locator('.nx-card').count()
    ok(f'{P} NexIA arma un itinerario', paradas > 0 or tarjetas > 0, f'{paradas} paradas, {tarjetas} tarjetas; «{resp.strip()[:60]}…»')
    await pg.screenshot(path=f'pruebas/capturas/{tam}-nexia.png', full_page=False)
    previos = await pg.locator('.nx-msg.nx-bot').count()
    await pg.fill('.nx-footer input', '¿Dónde puedo comer sancocho de bocachico?')
    await pg.click('.nx-footer button[type=submit]')
    await pg.wait_for_function(f"document.querySelectorAll('.nx-msg.nx-bot:not(:has(.nx-typing))').length > {previos}", timeout=20000)
    resp2 = await pg.locator('.nx-msg.nx-bot').last.inner_text()
    ok(f'{P} NexIA responde una pregunta de gastronomía', len(resp2) > 20, f'«{resp2.strip()[:60]}…»')
    # Botón flotante desde otro módulo
    await pg.goto(BASE + '/#/rutas'); await pg.wait_for_timeout(800)
    await pg.click('.nx-btn-abrir'); await pg.wait_for_timeout(500)
    ok(f'{P} NexIA flotante se abre desde otro módulo', await pg.locator('.nx-flotante').is_visible())
    await pg.screenshot(path=f'pruebas/capturas/{tam}-nexia-flotante.png')

    ancho = await pg.evaluate('document.documentElement.scrollWidth')
    ok(f'{P} Sin desplazamiento horizontal', ancho <= w, f'{ancho}px')
    fallos = [u for u, s in api if s >= 500]
    ok(f'{P} API sin errores 5xx durante la sesión', not fallos, f'{len(api)} llamadas')
    ok(f'{P} Sin errores de JavaScript', not errores, '; '.join(errores)[:100])
    await ctx.close()

async def main():
    os.makedirs('pruebas/capturas', exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox'])
        await flujo(b, 'computador', 1440, 900)
        await flujo(b, 'celular', 390, 844)
        await b.close()
    json.dump(R, open('pruebas/capturas/resultados.json', 'w'), ensure_ascii=False, indent=1)
    print(f"\n{sum(1 for r in R if r[1])}/{len(R)} pruebas aprobadas")
asyncio.run(main())
