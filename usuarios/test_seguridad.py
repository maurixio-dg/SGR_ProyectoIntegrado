import tempfile
from io import BytesIO
from zipfile import ZipFile
from django.test import TestCase, Client, override_settings
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import identify_hasher
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone
from catalogos.models import Cargo
from delegaciones.models import Delegacion
from funcionarios.models import Funcionario
from gestion.models import Actividad
from gestion.validacion_archivos import validar_evidencia

class SeguridadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        U = get_user_model()
        cls.admin = U.objects.create_user(username='demo_admin', password='Demo.Pruebas.12345', rol='ADMIN')
        cls.propietario = U.objects.create_user(username='demo_propietario', password='Demo.Pruebas.12345', rol='FUNC')
        cls.ajeno = U.objects.create_user(username='demo_ajeno', password='Demo.Pruebas.12345', rol='FUNC')
        cls.delegado = U.objects.create_user(username='demo_delegado', password='Demo.Pruebas.12345', rol='DELEG')
        d = Delegacion.objects.create(nombre='Delegación DEMO A')
        otra = Delegacion.objects.create(nombre='Delegación DEMO B')
        cargo = Cargo.objects.create(nombre_cargo='Cargo ficticio')
        for i, (usuario, delegacion) in enumerate([(cls.propietario,d),(cls.ajeno,otra),(cls.delegado,d)]):
            f = Funcionario.objects.create(usuario=usuario,delegacion=delegacion,cargo=cargo,rut=f'9000000{i}-0',nombre=usuario.username,email=f'demo{i}@example.test')
            if i == 0:
                cls.funcionario = f
        cls.actividad = Actividad.objects.create(funcionario=cls.funcionario,delegacion=d,fecha_actividad=timezone.localdate(),tipo_accion='EJEC',titulo='Evidencia ficticia',accion_realizada='Prueba controlada',creado_por=cls.propietario)

    def test_01_hash(self):
        """Contraseña almacenada como hash; validación correcta e incorrecta."""
        self.assertNotEqual(self.propietario.password,'Demo.Pruebas.12345')
        self.assertTrue(self.propietario.check_password('Demo.Pruebas.12345'))
        self.assertFalse(self.propietario.check_password('incorrecta'))
        self.assertEqual(identify_hasher(self.propietario.password).algorithm,'pbkdf2_sha256')

    def test_02_sesion_y_logout(self):
        """Login crea sesión; logout invalida acceso a actividades."""
        self.assertTrue(self.client.login(username='demo_propietario',password='Demo.Pruebas.12345'))
        self.assertEqual(self.client.get('/actividades/').status_code,200)
        self.assertIn('_auth_user_id',self.client.session)
        self.assertEqual(self.client.post('/logout/').status_code,302)
        self.assertNotIn('_auth_user_id',self.client.session)
        self.assertEqual(self.client.get('/actividades/').status_code,302)

    def test_03_anonimo(self):
        """Anónimo redirigido al login en descarga privada."""
        self.assertEqual(self.client.get(f'/actividades/{self.actividad.pk}/evidencia/').status_code,302)

    def test_04_ajeno(self):
        """Otro ámbito no ve el detalle ni descarga evidencia: 404."""
        self.client.force_login(self.ajeno)
        for ruta in ['detalle','evidencia']:
            self.assertEqual(self.client.get(f'/actividades/{self.actividad.pk}/{ruta}/').status_code,404)

    def test_05_descarga_autorizada(self):
        """Propietario y delegado descargan; respuesta privada sin caché."""
        with tempfile.TemporaryDirectory() as directorio, override_settings(MEDIA_ROOT=directorio):
            self.actividad.evidencia.save('prueba.pdf',SimpleUploadedFile('prueba.pdf',b'%PDF-1.4\nDEMO'))
            for usuario in [self.propietario,self.delegado,self.admin]:
                self.client.force_login(usuario)
                r = self.client.get(f'/actividades/{self.actividad.pk}/evidencia/')
                self.assertEqual(r.status_code,200)
                self.assertIn('attachment',r['Content-Disposition'])
                self.assertIn('no-store',r['Cache-Control'])
                self.assertEqual(r['X-Content-Type-Options'],'nosniff')
                b''.join(r.streaming_content)  # consumir la descarga a través del cliente de pruebas

    def test_06_rol_panel(self):
        """Panel: administrador 200 y funcionario 403."""
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get('/seguridad/').status_code,200)
        self.client.force_login(self.propietario)
        with self.assertLogs('sgr.seguridad',level='WARNING') as registro:
            self.assertEqual(self.client.get('/seguridad/').status_code,403)
        self.assertIn('acceso_rechazado',registro.output[0])

    def test_07_csrf(self):
        """POST sin CSRF rechazado con 403; con token procesa el formulario."""
        c = Client(enforce_csrf_checks=True)
        self.assertEqual(c.post('/login/',{'username':'demo_propietario','password':'Demo.Pruebas.12345'}).status_code,403)
        c.get('/login/')
        token = c.cookies['csrftoken'].value
        self.assertEqual(c.post('/login/',{'username':'demo_propietario','password':'Demo.Pruebas.12345','csrfmiddlewaretoken':token}).status_code,302)

    def test_08_archivo_disfrazado(self):
        """Un ejecutable renombrado como PDF es rechazado."""
        with self.assertRaisesMessage(ValidationError,'contenido no coincide'):
            validar_evidencia(SimpleUploadedFile('falso.pdf',b'MZ ejecutable ficticio'))

    def test_09_tamano(self):
        """Archivo superior a 5 MB rechazado."""
        with self.assertRaisesMessage(ValidationError,'5 MB'):
            validar_evidencia(SimpleUploadedFile('grande.pdf',b'%PDF-'+b'x'*(5*1024*1024)))

    def test_10_extension(self):
        """Extensión ejecutable rechazada."""
        with self.assertRaisesMessage(ValidationError,'Tipo de archivo'):
            validar_evidencia(SimpleUploadedFile('programa.exe',b'MZ'))

    def test_11_archivos_validos(self):
        """Firmas permitidas y estructura Office aceptadas; posición preservada."""
        for nombre, contenido in [('a.pdf',b'%PDF-1.4'),('a.png',b'\x89PNG\r\n\x1a\n'),('a.jpg',b'\xff\xd8\xff')]:
            archivo=SimpleUploadedFile(nombre,contenido)
            validar_evidencia(archivo)
            self.assertEqual(archivo.tell(),0)
        datos=BytesIO()
        with ZipFile(datos,'w') as z:
            z.writestr('[Content_Types].xml','<Types/>')
            z.writestr('word/document.xml','<document/>')
        validar_evidencia(SimpleUploadedFile('a.docx',datos.getvalue()))

    def test_12_orm(self):
        """Texto de inyección tratado como dato; conserva registros y ámbito."""
        self.client.force_login(self.ajeno)
        r=self.client.get('/actividades/',{'buscar':"' OR 1=1 --"})
        self.assertEqual(r.status_code,200)
        self.assertEqual(len(r.context['pagina'].object_list),0)
        self.assertEqual(Actividad.objects.count(),1)

    @override_settings(SECURE_SSL_REDIRECT=True,SESSION_COOKIE_SECURE=True,CSRF_COOKIE_SECURE=True)
    def test_13_https(self):
        """Configuración HTTPS redirige HTTP; cookies Secure y HttpOnly."""
        self.assertEqual(self.client.get('/login/').status_code,301)
        self.client.get('/login/',secure=True)
        self.assertTrue(self.client.cookies['csrftoken']['secure'])
        r=self.client.post('/login/',{'username':'demo_propietario','password':'Demo.Pruebas.12345'},secure=True)
        self.assertEqual(r.status_code,302)
        self.assertTrue(r.cookies['sessionid']['secure'])
        self.assertTrue(r.cookies['sessionid']['httponly'])

    def test_14_sin_media_publica(self):
        """No existe una ruta pública para evidencias privadas."""
        self.assertEqual(self.client.get('/media/evidencias/prueba.pdf').status_code,404)

    def test_15_formulario_valida_contenido(self):
        """El formulario real rechaza un archivo con extensión falsa."""
        from gestion.actividades_eva3_forms import ActividadForm
        f=ActividadForm(files={'evidencia':SimpleUploadedFile('falso.pdf',b'MZ')},data={},usuario=self.propietario)
        self.assertFalse(f.is_valid())
        self.assertIn('evidencia',f.errors)
