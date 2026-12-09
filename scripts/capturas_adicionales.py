import os,json
from pathlib import Path
os.environ['PLAYWRIGHT_BROWSERS_PATH']='C:/workspace/sgr-browsers'
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent.parent/'evidencias_seguridad'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    c=b.new_context(viewport={'width':1440,'height':1000})
    page=c.new_page()
    page.goto('http://127.0.0.1:8000/login/')
    page.locator('#id_username').fill('demo_propietario')
    page.locator('#id_password').fill('incorrecta')
    page.locator('input[name=csrfmiddlewaretoken]').evaluate('(e)=>e.remove()')
    with page.expect_navigation() as nav:
        page.get_by_role('button',name='Ingresar al SGR').click()
    assert nav.value.status==403
    page.screenshot(path=str(D/'08_csrf_rechazado_403.png'),full_page=True)
    page.goto('http://127.0.0.1:8000/login/')
    page.locator('#id_username').fill('demo_admin')
    page.locator('#id_password').fill('Demo.Pruebas.12345')
    page.get_by_role('button',name='Ingresar al SGR').click()
    page.wait_for_url('http://127.0.0.1:8000/')
    page.goto('http://127.0.0.1:8000/seguridad/')
    page.locator('section').filter(has=page.get_by_role('heading',name='SaaS, IaaS y PaaS')).screenshot(path=str(D/'09_saas_iaas_paas.png'))
    page.locator('section').filter(has=page.get_by_role('heading',name='Privacidad, ética y confiabilidad')).screenshot(path=str(D/'10_privacidad_etica.png'))
    b.close()
print('Tres capturas adicionales verificadas.')
