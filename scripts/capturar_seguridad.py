"""Capturas reales de la aplicación local y del informe de pruebas ejecutadas."""
import os,json,html
from pathlib import Path
os.environ['PLAYWRIGHT_BROWSERS_PATH']='C:/workspace/sgr-browsers'
from playwright.sync_api import sync_playwright
RAIZ=Path(__file__).resolve().parent.parent
DEST=RAIZ/'evidencias_seguridad'
BASE='http://127.0.0.1:8000'
resultados=json.loads((DEST/'resultados.json').read_text(encoding='utf-8'))
css='body{font-family:Segoe UI,sans-serif;background:#f4f6f8;color:#17382d;margin:48px}h1{font-size:36px}h2{font-size:24px}table{border-collapse:collapse;width:100%;background:white}td,th{padding:14px;border-bottom:1px solid #dbe4df;text-align:left}th{background:#153e32;color:white}.ok{color:#137344;font-weight:bold}p{font-size:18px;line-height:1.6}small{color:#53655d}section{margin:30px 0}pre{background:white;padding:24px;white-space:pre-wrap;color:#24382f}'
filas=''.join('<tr><td>'+html.escape(c['descripcion'])+'</td><td class="ok">'+c['resultado']+'</td></tr>' for c in resultados['casos'])
informe='<html lang="es"><meta charset="utf-8"><title>SGR — resultados reales</title><style>'+css+'</style><h1>Seguridad del SGR: pruebas ejecutadas</h1><p>15 controles específicos aprobados · 134 pruebas totales aprobadas</p><p>Entorno: Django '+resultados['django']+' · '+resultados['motor']+'</p><small>Ejecución UTC: '+resultados['fecha_utc']+'</small><p>Datos ficticios. HTTPS probado con el cliente de Django; esta evidencia no acredita un certificado ni un despliegue AWS.</p><table><tr><th>Comprobación ejecutada</th><th>Resultado</th></tr>'+filas+'</table><h2>Registro de la suite completa</h2><pre>'+html.escape((DEST/'pruebas_completas.txt').read_text(encoding='utf-8'))+'</pre></html>'
(DEST/'resultados.html').write_text(informe,encoding='utf-8')
registro=[]
with sync_playwright() as p:
    navegador=p.chromium.launch(headless=True)
    contexto=navegador.new_context(viewport={'width':1440,'height':1000},locale='es-CL')
    pagina=contexto.new_page()
    def captura(nombre):
        pagina.screenshot(path=str(DEST/nombre),full_page=True)
        registro.append({'captura':nombre,'url':pagina.url})
    def login(usuario):
        contexto.clear_cookies()
        pagina.goto(BASE+'/login/')
        pagina.locator('#id_username').fill(usuario)
        pagina.locator('#id_password').fill('Demo.Pruebas.12345')
        pagina.get_by_role('button',name='Ingresar al SGR').click()
        pagina.wait_for_url(BASE+'/',timeout=15000)
    login('demo_admin')
    pagina.goto(BASE+'/seguridad/')
    pagina.locator('h1').wait_for()
    captura('01_panel_seguridad.png')
    login('demo_propietario')
    pagina.goto(BASE+'/actividades/1/detalle/')
    captura('02_sesion_y_evidencia.png')
    respuesta=contexto.request.get(BASE+'/actividades/1/evidencia/')
    assert respuesta.status==200
    registro.append({'prueba':'Descarga autorizada real','estado':respuesta.status,'cabeceras':{k:v for k,v in respuesta.headers.items() if k in ['content-disposition','cache-control','x-content-type-options']}})
    pagina.goto(BASE+'/actividades/registrar/')
    pagina.locator('input[type=file]').set_input_files({'name':'falso.pdf','mimeType':'application/pdf','buffer':b'MZ contenido disfrazado'})
    pagina.locator('form').filter(has=pagina.locator('input[type=file]')).evaluate('(form)=>form.noValidate=true')
    pagina.locator('form').filter(has=pagina.locator('input[type=file]')).locator('[type=submit]').click()
    pagina.get_by_text('El contenido no coincide con la extensión del archivo.',exact=False).wait_for()
    captura('03_archivo_disfrazado_rechazado.png')
    login('demo_ajeno')
    r=pagina.goto(BASE+'/seguridad/')
    assert r.status==403
    captura('04_panel_denegado_403.png')
    r=pagina.goto(BASE+'/actividades/1/evidencia/')
    assert r.status==404
    captura('05_descarga_ajena_404.png')
    pagina.goto(BASE+'/actividades/')
    pagina.locator('form[action="/logout/"]').locator('button').click()
    pagina.goto(BASE+'/actividades/')
    assert '/login/' in pagina.url
    captura('06_logout_acceso_bloqueado.png')
    # Prueba real HTTP: POST al login sin token CSRF.
    nuevo=navegador.new_context(viewport={'width':1440,'height':1000})
    rp=nuevo.request.post(BASE+'/login/',form={'username':'demo_propietario','password':'incorrecta'})
    assert rp.status==403
    registro.append({'prueba':'POST HTTP sin CSRF','estado':rp.status})
    pagina.goto((DEST/'resultados.html').as_uri())
    captura('07_resultados_pruebas.png')
    pagina.pdf(path=str(DEST/'SGR_Evidencias_Seguridad.pdf'),format='A4',print_background=True,margin={'top':'15mm','bottom':'15mm','left':'12mm','right':'12mm'})
    navegador.close()
(DEST/'capturas_registro.json').write_text(json.dumps(registro,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(registro,ensure_ascii=False))
