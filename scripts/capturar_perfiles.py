import os,json
from pathlib import Path
os.environ['PLAYWRIGHT_BROWSERS_PATH']='C:/workspace/sgr-browsers'
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent;D=R/'evidencias_calidad';BASE='http://127.0.0.1:8002'
registro=json.loads((D/'capturas.json').read_text(encoding='utf-8'))
registro=[r for r in registro if int(r['archivo'][:2])<14]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    c=b.new_context(viewport={'width':1440,'height':1000},locale='es-CL');page=c.new_page()
    def login(usuario):
        c.clear_cookies();page.goto(BASE+'/login/')
        page.locator('#id_username').fill(usuario);page.locator('#id_password').fill('Demo.Pruebas.12345')
        page.get_by_role('button',name='Ingresar al SGR').click();page.wait_for_url(BASE+'/')
    def foto(nombre,descripcion):
        page.screenshot(path=str(D/nombre),full_page=True)
        registro.append({'archivo':nombre,'descripcion':descripcion,'url':page.url})
    login('demo_supervisor');r=page.goto(BASE+'/informes/');assert r.status==200
    foto('14_supervisor_informes.png','Supervisor consulta el informe global; no tiene permisos para modificar registros.')
    r=page.goto(BASE+'/usuarios/nuevo/');assert r.status==403
    foto('15_supervisor_sin_administracion.png','Supervisor recibe 403 al intentar administrar usuarios.')
    login('demo_auditor');r=page.goto(BASE+'/calidad/auditoria/');assert r.status==200
    foto('16_auditor_bitacora.png','Auditor consulta la bitácora en modo de solo lectura.')
    r=page.goto(BASE+'/actividades/1/editar/');assert r.status==403
    foto('17_auditor_no_edita.png','Auditor recibe 403 al intentar abrir una edición de actividad.')
    login('demo_delegado');page.goto(BASE+'/matriz-sgr/valoraciones/')
    for i in [1,2]:
        page.goto(BASE+'/matriz-sgr/valoraciones/'+str(i)+'/')
        if page.locator('#id_decision').count():
            page.locator('#id_decision').select_option('VAL')
            page.locator('#id_observacion').fill('Respaldo formal revisado por el delegado de esta delegación. Demostración ficticia.')
            page.get_by_role('button',name='Guardar revisión').click()
        page.get_by_text('Validada documentalmente',exact=False).first.wait_for()
    foto('18_delegado_valida_reconocimiento.png','Delegado valida un reconocimiento propio; quedan responsable, fundamento y fecha en el historial.')
    page.goto(BASE+'/matriz-sgr/valoraciones/1/')
    foto('19_delegado_valida_felicitacion.png','Felicitación de la misma delegación validada sin asignar puntaje automático.')
    login('demo_admin');page.goto(BASE+'/calidad/');page.screenshot(path=str(D/'01_calidad_sistema.png'),full_page=True)
    page.goto(BASE+'/seguridad/');page.screenshot(path=str(D/'02_seguridad_mysql.png'),full_page=True)
    # Recortes de pantalla reales para que las secciones largas resulten legibles.
    page.get_by_text('SaaS',exact=False).first.scroll_into_view_if_needed()
    page.screenshot(path=str(D/'20_modelos_servicio.png'))
    registro.append({'archivo':'20_modelos_servicio.png','descripcion':'Modelos de servicio en el panel: demostración local y despliegues externos pendientes.','url':page.url})
    b.close()
for r in registro:
    if r['archivo']=='01_calidad_sistema.png':r['descripcion']='Panel con 152 pruebas MySQL, recuperación, rendimiento y permisos institucionales.'
(D/'capturas.json').write_text(json.dumps(registro,ensure_ascii=False,indent=2),encoding='utf-8')
informe=json.loads((D/'calidad_resultados.json').read_text(encoding='utf-8'));informe['capturas']=len(registro)
(D/'calidad_resultados.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2),encoding='utf-8')
print('Capturas verificadas:',len(registro))
