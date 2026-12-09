from pathlib import Path
from io import BytesIO
import json
from PIL import Image as PILImage
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,PageBreak,Table,TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape,A4
R=Path(__file__).resolve().parent.parent
D=R/'evidencias_seguridad'
S=getSampleStyleSheet()
S['Title'].textColor=colors.HexColor('#173e32')
S['BodyText'].fontSize=11
S['BodyText'].leading=16
story=[]
def texto(t): story.append(Paragraph(t,S['BodyText'])); story.append(Spacer(1,10))
story.append(Paragraph('SGR - Evidencias de seguridad',S['Title']))
texto('Implementación y comprobaciones locales | 8 de diciembre de 2026, Chile')
texto('<b>134 pruebas aprobadas</b>, incluidas 15 pruebas específicas de seguridad. Django 6.1.2; SQLite temporal. Las capturas usan únicamente datos ficticios.')
texto('Se implementaron validación de contenido de evidencias, protección de caché, configuración explícita de sesión y un panel exclusivo para administradores. Se verificaron los controles existentes de autenticación, permisos, CSRF y ORM.')
texto('<b>Alcance:</b> estas capturas no acreditan un despliegue en AWS ni un certificado público. SaaS describe la aplicación web; EC2 es IaaS según el README original; PaaS es una alternativa preparada, todavía no desplegada.')
texto('<b>Cómo presentar:</b> mostrar el panel, identificar el usuario y el algoritmo del hash, abrir la evidencia propia, comprobar que otro usuario recibe 404, intentar abrir el panel como funcionario (403), cargar un PDF falso y mostrar el rechazo CSRF.')
texto('Cada captura conserva el resultado observado. La imagen 07 es un informe de pruebas ejecutadas; las demás muestran páginas o secciones de la aplicación local. Los archivos originales PNG y logs se incluyen en el paquete.')
story.append(PageBreak())
casos=json.loads((D/'resultados.json').read_text(encoding='utf-8'))
story.append(Paragraph('Resultados de las pruebas de seguridad',S['Heading1']))
filas=[[Paragraph('Caso ejecutado',S['BodyText']),Paragraph('Resultado',S['BodyText'])]]
for c in casos['casos']:
    filas.append([Paragraph(c['descripcion'],S['BodyText']),c['resultado']])
tabla=Table(filas,colWidths=[650,80],repeatRows=1)
tabla.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e3eee9')),('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#cbd8d2')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
story.append(tabla)
story.append(PageBreak())
descripciones={
'01_panel_seguridad.png':'Panel administrativo. El HTTP local muestra Secure y redirección HTTPS inactivos; no se oculta esta diferencia con producción.',
'02_sesion_y_evidencia.png':'Sesión del propietario y evidencia privada vinculada a una actividad ficticia. La descarga HTTP devolvió 200, attachment, no-store y nosniff.',
'03_archivo_disfrazado_rechazado.png':'Formulario real: el archivo falso.pdf contiene una cabecera incompatible y es rechazado.',
'04_panel_denegado_403.png':'El funcionario ajeno no puede abrir el panel administrativo: respuesta 403.',
'05_descarga_ajena_404.png':'La evidencia de otra delegación no está disponible para el usuario ajeno: respuesta 404.',
'06_logout_acceso_bloqueado.png':'Tras cerrar sesión, acceder a actividades redirige al formulario de login.',
'07_resultados_pruebas.png':'Informe generado a partir de la ejecución real: casos, entorno y registro de la suite completa.',
'08_csrf_rechazado_403.png':'POST real sin token CSRF: el middleware rechaza la solicitud con HTTP 403.',
'09_saas_iaas_paas.png':'Modelos de servicio y su alcance real: aplicación web, infraestructura descrita y alternativa PaaS pendiente.',
'10_privacidad_etica.png':'Privacidad, confidencialidad, referencias y limitaciones de continuidad.'}
for nombre,descripcion in descripciones.items():
    imagen=PILImage.open(D/nombre)
    w,h=imagen.size
    for arriba in range(0,h,1000):
        recorte=imagen.crop((0,arriba,w,min(arriba+1000,h)))
        memoria=BytesIO();recorte.save(memoria,format='PNG');memoria.seek(0)
        story.append(Paragraph(nombre.replace('.png','').replace('_',' '),S['Heading1']))
        texto(descripcion+(' (Continuación de la captura.)' if arriba else ''))
        escala=min(740/recorte.width,420/recorte.height)
        story.append(Image(memoria,width=recorte.width*escala,height=recorte.height*escala))
        story.append(PageBreak())
story.append(Paragraph('Referencias y pendientes',S['Heading1']))
texto('Fuentes: documentación oficial de Django sobre seguridad; AWS sobre modelos de nube; Código de Ética ACM; OWASP; Ley 21.459 en Biblioteca del Congreso Nacional. Se usan como orientación, no como certificación.')
for url in ['https://docs.djangoproject.com/en/6.1/topics/security/','https://aws.amazon.com/types-of-cloud-computing/','https://www.acm.org/code-of-ethics','https://owasp.org/www-project-top-ten/','https://www.bcn.cl/leychile/navegar?idNorma=1177743']:
    texto(url)
texto('Pendientes externos: comprobar AWS, HTTPS público, reglas de red, ejecución con Gunicorn, almacenamiento persistente PaaS, pruebas en MariaDB y restauración de respaldos. No se han implementado todas las HU pendientes del PPT; esta entrega se concentra en seguridad y modelos de nube solicitados.')
def pie(c,d):
    c.setFont('Helvetica',9);c.setFillColor(colors.HexColor('#52665d'));c.drawString(35,20,'SGR | Evidencia local con datos ficticios');c.drawRightString(805,20,str(d.page))
SimpleDocTemplate(str(D/'SGR_Evidencias_Seguridad.pdf'),pagesize=landscape(A4),rightMargin=35,leftMargin=35,topMargin=25,bottomMargin=35).build(story,onFirstPage=pie,onLaterPages=pie)
import fitz
doc=fitz.open(D/'SGR_Evidencias_Seguridad.pdf')
for i in [0,2,3]:
    doc[i].get_pixmap(matrix=fitz.Matrix(1,1)).save(D/f'revision_pdf_{i+1}.png')
print('PDF generado:',len(doc),'páginas')
