import os,json,time,statistics,math,html
from pathlib import Path
os.environ['PLAYWRIGHT_BROWSERS_PATH']='C:/workspace/sgr-browsers'
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent.parent;D=R/'evidencias_calidad';BASE='http://127.0.0.1:8002'
informe=json.loads((D/'calidad_resultados.json').read_text(encoding='utf-8'))
informe['recuperacion']=json.loads((D/'restauracion.json').read_text(encoding='utf-8'))
registro=[]
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    c=b.new_context(viewport={'width':1440,'height':1000},locale='es-CL')
    page=c.new_page()
    def login(usuario):
        c.clear_cookies();page.goto(BASE+'/login/')
        page.locator('#id_username').fill(usuario);page.locator('#id_password').fill('Demo.Pruebas.12345')
        page.get_by_role('button',name='Ingresar al SGR').click();page.wait_for_url(BASE+'/')
    def foto(nombre,descripcion):
        page.screenshot(path=str(D/nombre),full_page=True)
        registro.append({'archivo':nombre,'descripcion':descripcion,'url':page.url})
    login('demo_admin')
    tiempos=[]
    for ruta in ['/actividades/','/seguridad/','/calidad/']:
        medidas=[]
        for i in range(20):
            inicio=time.perf_counter();r=c.request.get(BASE+ruta);assert r.status==200
            medidas.append((time.perf_counter()-inicio)*1000)
        tiempos.append({'pagina':ruta,'mediana':round(statistics.median(medidas),2),'p95':round(sorted(medidas)[math.ceil(.95*len(medidas))-1],2)})
    informe['rendimiento']={'muestras':60,'paginas':tiempos,'metodo':'HTTP local, 20 GET secuenciales por ruta; sin concurrencia y con datos sintéticos'}
    (D/'calidad_resultados.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2),encoding='utf-8')
    page.goto(BASE+'/calidad/');foto('01_calidad_sistema.png','Panel de calidad con resultados de 144 pruebas MySQL, rendimiento y restauración.')
    page.goto(BASE+'/seguridad/');foto('02_seguridad_mysql.png','Sesiones, hash, CSRF y modelos SaaS/IaaS/PaaS en MySQL local.')
    page.goto(BASE+'/actividades/evidencias/')
    page.locator('input[name=observacion]').first.fill('Completar el respaldo y precisar la acción realizada.')
    page.get_by_role('button',name='Solicitar corrección').first.click()
    login('demo_propietario');page.goto(BASE+'/actividades/1/detalle/')
    page.locator('#comentario').fill('Recibí la observación. Actualizaré el detalle y enviaré el registro nuevamente.')
    page.get_by_role('button',name='Agregar comentario').click()
    foto('03_correccion_y_conversacion.png','Estado Corrección solicitada y conversación con autor y fecha.')
    page.goto(BASE+'/actividades/1/editar/')
    otra=c.new_page();otra.goto(BASE+'/actividades/1/editar/')
    page.locator('#id_titulo').fill('Actividad de calidad actualizada')
    page.get_by_role('button',name='Guardar actividad').click()
    otra.locator('#id_titulo').fill('Intento de sobrescritura de versión antigua')
    with otra.expect_navigation() as nav: otra.get_by_role('button',name='Guardar actividad').click()
    assert nav.value.status==409
    otra.screenshot(path=str(D/'04_conflicto_edicion_409.png'),full_page=True)
    registro.append({'archivo':'04_conflicto_edicion_409.png','descripcion':'Dos formularios abiertos: el segundo recibe HTTP 409; no sobrescribe la primera edición.','url':otra.url})
    otra.close();page.goto(BASE+'/actividades/?buscar=SGR-ACT-000001');foto('05_busqueda_codigo.png','Búsqueda por código devuelve el registro autorizado.')
    page.goto(BASE+'/actividades/1/detalle/');foto('06_reenvio_revision.png','La edición reenviada vuelve a Registrada y conserva revisión y conversación.')
    page.set_viewport_size({'width':390,'height':844});page.goto(BASE+'/actividades/1/detalle/')
    ancho=page.evaluate('({vista:innerWidth,contenido:document.documentElement.scrollWidth})')
    foto('07_interfaz_movil.png','Comprobación visual de detalle en viewport móvil 390 x 844.')
    informe['movil']={'viewport':390,'ancho_contenido':ancho['contenido'],'sin_desborde_horizontal':ancho['contenido']<=391}
    page.set_viewport_size({'width':1440,'height':1000})
    r=page.goto(BASE+'/calidad/');assert r.status==403;foto('08_calidad_acceso_denegado.png','Un funcionario no puede consultar el panel global de calidad.')
    page.goto(BASE+'/actividades/registrar/')
    page.locator('input[type=file]').set_input_files({'name':'falso.pdf','mimeType':'application/pdf','buffer':b'MZ archivo incompatible'})
    page.get_by_role('button',name='Guardar actividad').click()
    page.get_by_text('El contenido no coincide con la extensión del archivo.',exact=False).wait_for()
    foto('09_validacion_archivo.png','El formulario rechaza una extensión PDF que no coincide con el contenido.')
    login('demo_admin');page.goto(BASE+'/calidad/auditoria/?entidad=gestion.actividad&accion=MODIFICAR')
    foto('10_auditoria_cambios.png','Historial persistente con actor, fecha y estado antes/después.')
    page.goto(BASE+'/calidad/auditoria/?accion=DENEGADO');foto('11_auditoria_denegaciones.png','Registro persistente de accesos denegados, sin tokens ni datos de formulario.')
    c.clear_cookies();page.goto(BASE+'/login/');page.locator('#id_username').fill('demo_admin');page.locator('#id_password').fill('incorrecta');page.locator('input[name=csrfmiddlewaretoken]').evaluate('(e)=>e.remove()')
    with page.expect_navigation() as nav: page.get_by_role('button',name='Ingresar al SGR').click()
    assert nav.value.status==403;foto('12_csrf_403.png','Solicitud POST sin token CSRF rechazada por Django.')
    login('demo_propietario');page.locator('form[action="/logout/"]').locator('button').click();page.goto(BASE+'/actividades/')
    assert '/login/' in page.url;foto('13_cierre_sesion.png','Tras logout, la vista protegida exige iniciar sesión.')
    informe['capturas']=len(registro)
    (D/'calidad_resultados.json').write_text(json.dumps(informe,ensure_ascii=False,indent=2),encoding='utf-8')
    (D/'capturas.json').write_text(json.dumps(registro,ensure_ascii=False,indent=2),encoding='utf-8')
    b.close()
print(json.dumps({'capturas':len(registro),'rendimiento':informe['rendimiento'],'movil':informe['movil']},ensure_ascii=False))
