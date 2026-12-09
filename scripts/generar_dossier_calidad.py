from pathlib import Path
from io import BytesIO
import json,html,math
from PIL import Image as PILImage
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,PageBreak,Table,TableStyle,KeepTogether
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape,A4
R=Path(__file__).resolve().parent.parent;E=R/'evidencias_calidad';D=Path('C:/workspace/SGR_entrega_calidad');D.mkdir(exist_ok=True)
informe=json.loads((E/'calidad_resultados.json').read_text(encoding='utf-8'))
capturas=json.loads((E/'capturas.json').read_text(encoding='utf-8'))
S=getSampleStyleSheet();S['Title'].textColor=colors.HexColor('#173e32');S['Title'].fontSize=28;S['Title'].leading=34
S['BodyText'].fontSize=10;S['BodyText'].leading=14;S['Heading1'].textColor=colors.HexColor('#173e32')
story=[]
def t(s):story.append(Paragraph(s,S['BodyText']));story.append(Spacer(1,8))
def h(s):story.append(Paragraph(s,S['Heading1']));story.append(Spacer(1,6))
def page():story.append(PageBreak())
def table(rows,widths):
    tb=Table([[Paragraph(html.escape(str(c)),S['BodyText']) for c in row] for row in rows],colWidths=widths,repeatRows=1)
    tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e3eee9')),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#cbd8d2')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]));story.append(tb)
story.append(Paragraph('SGR · Calidad y seguridad',S['Title']))
t('Evidencias del sistema funcionando localmente con MySQL de Wamp · 8 de diciembre de 2026, Chile')
t('<b>152 pruebas aprobadas · 23 capturas reales · Supervisor y Auditor implementados.</b> El delegado valida felicitaciones y reconocimientos de su propia delegación. Los reclamos mantienen revisión administrativa.')
t('Las pruebas y capturas usan datos ficticios, separados de la base original. La suite completa está registrada en pruebas_mysql.txt; el informe estructurado conserva la fecha UTC de ejecución: '+html.escape(informe['fecha'])+'.')
t('<b>Calidad demostrada:</b> validación funcional y de permisos, trazabilidad, integridad transaccional, control de edición desactualizada, recuperación SQL local y una comprobación móvil. No se presume el cumplimiento total de todas las historias del PPT.')
t('<b>Qué sigue pendiente:</b> calendario de feriados, versión histórica de metas, cierre y reapertura transversal, aceptación con usuarios, carga concurrente y despliegue externo. El detalle está al final y en la guía incluida.')
t('<b>Aplicación real:</b> http://127.0.0.1:8001/ · <b>Demostración:</b> http://127.0.0.1:8002/. Django sirve la web; Wamp proporciona MySQL. Las capturas corresponden a la demostración local.')
page();h('Calidad del sistema: explicación con evidencia')
table([['Dimensión','Qué se comprobó','Límite práctico'],['Funcionalidad','Búsqueda por código, corrección, reenvío, conversación y validación delegada.','No cubre todas las HU del PPT.'],['Seguridad','Sesión/hash, permisos, CSRF, contenido de archivos, descarga privada.','HTTP local; sin auditoría completa de producción.'],['Integridad y confiabilidad','InnoDB, claves foráneas, rollback conjunto de datos y auditoría; edición antigua rechazada con 409.','El control de versión se aplica a actividades.'],['Recuperabilidad','42 tablas sintéticas restauradas y comparadas por huella de contenido.','No incluye adjuntos ni recuperación AWS.'],['Rendimiento','60 solicitudes HTTP locales, mediana y percentil 95.','Prueba secuencial; no mide usuarios concurrentes ni SLA.'],['Usabilidad','Detalle de actividad a 390 px sin desborde horizontal.','No acredita accesibilidad o aceptación integral.'],['Mantenibilidad y trazabilidad','Módulos, migraciones, pruebas; actor y estados antes/después.','La auditoría no es inmutable frente al administrador SQL.']],[125,335,310])
page();h('Perfiles y reglas aplicadas')
table([['Perfil','Permisos demostrados'],['Administrador','Gestión y revisión; consulta de seguridad, calidad y bitácora.'],['Delegado','Ámbito de su delegación; valida felicitaciones y reconocimientos propios. Otra delegación recibe 404. La revisión no asigna puntos automáticos.'],['Supervisor','Consulta global de actividades, agenda, indicadores, informes y calidad. Sin administración de usuarios ni escritura de registros.'],['Auditor','Consulta global y lectura de seguridad, bitácora y documentos formales. Sin edición ni validación.'],['Funcionario','Acceso a sus registros según el alcance del sistema; no abre calidad global ni evidencia ajena.']],[140,630])
t('Los nuevos perfiles se controlan en servidor por rutas y métodos permitidos. Cambiar su propia contraseña y cerrar sesión siguen permitidos. Ocultar un botón no reemplaza el permiso del servidor.')
t('La base original tenía tablas MyISAM. Se respaldó localmente antes de convertir 42 tablas a InnoDB y restaurar 87 relaciones de clave foránea. El respaldo real contiene datos personales y no se incluye en la entrega.')
page();h('Mediciones y recuperación')
r=informe['recuperacion'];t(f"Restauración sintética: <b>{r['restauracion']}</b>. {r['tablas_comparadas']} tablas con contenido idéntico; exportación e importación en {r['segundos_dump_y_restore']} segundos. Se comparó el contenido por tabla con huellas SHA-256. Resultado de una ejecución local, no un objetivo contractual de recuperación.")
t(r['alcance'])
table([['Ruta','Mediana (ms)','p95 (ms)']]+[[x['pagina'],x['mediana'],x['p95']] for x in informe['rendimiento']['paginas']],[400,185,185])
t(informe['rendimiento']['metodo']+'. Estas mediciones corresponden a la ejecución registrada antes de añadir los perfiles; no constituyen un benchmark de producción ni una prueba de carga.')
t('Visualización móvil: viewport de 390 px y contenido de 390 px. Se comprobó la pantalla de detalle; no se extrapola a todo el sistema.')
t('Un archivo de evidencia referenciado por la base original no venía en la carpeta del proyecto. La aplicación informa el faltante y devuelve 404; restaurarlo requiere el archivo original.')
page();h('SaaS, IaaS, PaaS y uso responsable')
t('<b>SaaS:</b> software administrado que usa el usuario final. El SGR muestra acceso web y perfiles; la demostración no acredita un servicio comercial multicliente.')
t('<b>IaaS:</b> recursos de servidor, red y almacenamiento. El proyecto contiene preparación para EC2, pero esta entrega no verifica una instancia AWS activa.')
t('<b>PaaS:</b> plataforma que administra la infraestructura de ejecución. Existe preparación de despliegue; no se ha desplegado ni acreditado una plataforma externa. Wamp local no es evidencia de IaaS o PaaS.')
t('<b>Privacidad y ética:</b> las capturas son ficticias; se evita publicar contraseñas, hashes completos y archivos reales. ACM 1.6 y 1.7 orientan privacidad y confidencialidad. La Ley 21.459 se cita como marco sobre delitos informáticos, no como certificación jurídica. OWASP y Django sirven de referencia técnica.')
t('<b>Hash:</b> se muestra el algoritmo que Django identifica en la cuenta de prueba. No es cifrado reversible. <b>CSRF:</b> una petición sin token se rechaza. <b>ORM:</b> las pruebas comprueban que texto con forma de inyección se trata como dato y conserva el ámbito autorizado.')
t('<b>HTTP local:</b> el panel presenta honestamente Secure, redirección HTTPS y DEBUG. Estos valores no deben presentarse como configuración de producción.')
page();h('Casos específicos registrados')
t('La suite completa contiene 152 pruebas aprobadas. Esta tabla selecciona seguridad, calidad y revisión documental; el log adjunto incluye todos los módulos.')
table([['Comprobación','Estado']]+[[c['descripcion'],c['resultado']] for c in informe['casos']],[710,60])
page();h('Guion breve para exponer')
for x in ['1. Abrir Calidad y explicar funcionalidad, seguridad, confiabilidad, rendimiento y mantenibilidad con sus pruebas.','2. Abrir Seguridad: identificar usuario, rol, hash y sesión; mostrar el rechazo CSRF y del PDF falso.','3. Mostrar descarga propia y 404 para el usuario ajeno. Cerrar sesión y comprobar la redirección al login.','4. Mostrar corrección, conversación y reenvío. Enseñar el error 409 del segundo formulario desactualizado.','5. Mostrar Supervisor consultando informes y Auditor consultando bitácora; ambos reciben 403 al intentar acciones no autorizadas.','6. Mostrar al Delegado validando su reconocimiento y felicitación, con fecha y fundamento en el historial.','7. Presentar recuperación SQL, tiempos locales y pantalla móvil, diciendo exactamente qué se midió.','8. Distinguir acceso web local de despliegue SaaS/IaaS/PaaS externo; cerrar con privacidad y pendientes.']:t(x)
page()
for cap in capturas:
    im=PILImage.open(E/cap['archivo']).convert('RGB');w,alto=im.size
    # División editorial de capturas largas, sin modificar sus píxeles de contenido.
    tramo=1000 if w>700 else 1100
    total=math.ceil(alto/tramo)
    for n,arriba in enumerate(range(0,alto,tramo),1):
        h(cap['archivo'].replace('.png','').replace('_',' ')+(f' · parte {n}/{total}' if total>1 else ''))
        t(html.escape(cap['descripcion']))
        recorte=im.crop((0,arriba,w,min(arriba+tramo,alto)));memoria=BytesIO();recorte.save(memoria,format='PNG');memoria.seek(0)
        escala=min(770/recorte.width,405/recorte.height)
        story.append(Image(memoria,width=recorte.width*escala,height=recorte.height*escala))
        page()
h('Pendientes y referencias')
for x in ['Calendario de feriados, reglas completas de frecuencia/inactividad y ciclo de alertas.','Versionado histórico de metas; cierre/reapertura y bloqueos uniformes entre módulos.','Historial y motivos de reasignación de agenda; filtros completos y aceptación transversal de catálogos, contactos y organizaciones.','Aceptación con usuarios, accesibilidad integral, carga concurrente, respaldo de adjuntos, monitoreo, HTTPS y operación externa.']:t('• '+x)
t('La evidencia adjunta respalda los resultados concretos descritos. No constituye certificación ISO, auditoría integral OWASP ni garantía de una calificación académica.')
for label,url in [('Django','https://docs.djangoproject.com/en/stable/topics/security/'),('ACM','https://www.acm.org/code-of-ethics'),('AWS: modelos de servicio','https://aws.amazon.com/types-of-cloud-computing/'),('Ley 21.459: BCN','https://www.bcn.cl/leychile/navegar?idNorma=1177743'),('OWASP','https://owasp.org/www-project-top-ten/')]:t(f'<a href="{url}" color="#1b5e68">{label}: {html.escape(url)}</a>')
def pie(c,d):
    c.setFont('Helvetica',8);c.setFillColor(colors.HexColor('#52665d'));c.drawString(35,19,'SGR | Capturas locales y datos ficticios | Calidad y seguridad');c.drawRightString(806,19,str(d.page))
SimpleDocTemplate(str(D/'SGR_Calidad_Seguridad_Evidencias.pdf'),pagesize=landscape(A4),leftMargin=35,rightMargin=35,topMargin=25,bottomMargin=35).build(story,onFirstPage=pie,onLaterPages=pie)
import fitz
pdf=fitz.open(D/'SGR_Calidad_Seguridad_Evidencias.pdf')
for i in [0,1,2,10,len(pdf)-1]:pdf[i].get_pixmap(matrix=fitz.Matrix(1,1)).save(D/f'revision_pdf_{i+1}.png')
print('PDF:',len(pdf),'páginas;',len(capturas),'capturas.')
