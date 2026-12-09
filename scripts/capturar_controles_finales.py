import os,json
from pathlib import Path
os.environ['PLAYWRIGHT_BROWSERS_PATH']='C:/workspace/sgr-browsers'
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent;D=R/'evidencias_calidad';BASE='http://127.0.0.1:8002'
registro=json.loads((D/'capturas.json').read_text(encoding='utf-8'))
registro=[r for r in registro if int(r['archivo'][:2])<21]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True);c=b.new_context(viewport={'width':1440,'height':1000},locale='es-CL');page=c.new_page()
    def login(u):
        c.clear_cookies();page.goto(BASE+'/login/');page.locator('#id_username').fill(u);page.locator('#id_password').fill('Demo.Pruebas.12345');page.get_by_role('button',name='Ingresar al SGR').click();page.wait_for_url(BASE+'/')
    def foto(n,d):
        page.screenshot(path=str(D/n),full_page=True);registro.append({'archivo':n,'descripcion':d,'url':page.url})
    login('demo_admin');page.goto(BASE+'/seguridad/');page.screenshot(path=str(D/'02_seguridad_mysql.png'),full_page=True)
    seccion=page.locator('section').filter(has=page.get_by_role('heading',name='Privacidad, ética y confiabilidad'))
    seccion.screenshot(path=str(D/'21_privacidad_etica.png'))
    registro.append({'archivo':'21_privacidad_etica.png','descripcion':'Privacidad, confidencialidad, referencias y límites de continuidad; captura real de la sección.','url':page.url})
    login('demo_propietario');page.goto(BASE+'/actividades/1/detalle/')
    r=c.request.get(BASE+'/actividades/1/evidencia/');assert r.status==200
    cabeceras={k:r.headers.get(k) for k in ['content-disposition','cache-control','x-content-type-options']}
    assert 'attachment' in cabeceras['content-disposition'] and 'no-store' in cabeceras['cache-control'] and cabeceras['x-content-type-options']=='nosniff'
    foto('22_sesion_evidencia_propia.png','Propietario autenticado; descarga comprobada con HTTP 200, attachment, no-store y nosniff.')
    login('demo_ajeno');r=page.goto(BASE+'/actividades/1/evidencia/');assert r.status==404
    foto('23_evidencia_ajena_denegada.png','La misma URL de evidencia devuelve 404 a un funcionario ajeno.')
    (D/'descarga_verificada.json').write_text(json.dumps({'usuario':'demo_propietario','status':200,'cabeceras':cabeceras,'usuario_ajeno':'demo_ajeno','status_ajeno':404},ensure_ascii=False,indent=2),encoding='utf-8')
    b.close()
(D/'capturas.json').write_text(json.dumps(registro,ensure_ascii=False,indent=2),encoding='utf-8')
informe=json.loads((D/'calidad_resultados.json').read_text(encoding='utf-8'));informe['capturas']=len(registro)
(D/'calidad_resultados.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2),encoding='utf-8')
print('Total:',len(registro),'capturas; descarga privada verificada.')
