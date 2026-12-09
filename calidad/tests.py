from django.test import TestCase
from django.core.exceptions import PermissionDenied
from django.db import transaction
from gestion.models import Actividad
from .models import EventoAuditoria, ComentarioActividad

class CalidadTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        from usuarios.test_seguridad import SeguridadTests
        SeguridadTests.setUpTestData.__func__(cls)

    def datos_edicion(self):
        return {'fecha_actividad':self.actividad.fecha_actividad.isoformat(),'delegacion':self.actividad.delegacion_id,'funcionario':self.funcionario.pk,'tipo_accion':'EJEC','titulo':'Actualización controlada','accion_realizada':'Acción completada','version':self.actividad.actualizado_en.isoformat()}

    def test_busqueda_codigo(self):
        """Funcionalidad: búsqueda exacta por SGR-ACT y aislamiento de ámbito."""
        self.client.force_login(self.propietario)
        r=self.client.get('/actividades/',{'buscar':self.actividad.codigo})
        self.assertEqual([x.pk for x in r.context['pagina']], [self.actividad.pk])
        self.client.force_login(self.ajeno)
        self.assertEqual(len(self.client.get('/actividades/',{'buscar':self.actividad.codigo}).context['pagina']),0)

    def test_conflicto_edicion(self):
        """Integridad: una segunda edición con versión antigua recibe 409."""
        self.client.force_login(self.propietario)
        datos=self.datos_edicion()
        url=f'/actividades/{self.actividad.pk}/editar/'
        self.assertEqual(self.client.post(url,datos).status_code,302)
        datos['titulo']='Sobrescritura indebida'
        self.assertEqual(self.client.post(url,datos).status_code,409)
        self.actividad.refresh_from_db()
        self.assertEqual(self.actividad.titulo,'Actualización controlada')

    def test_correccion_y_reenvio(self):
        """Funcionalidad: solicitar corrección y reenviar conserva revisión."""
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(f'/actividades/{self.actividad.pk}/resolver/',{'decision':'CORR','observacion':'Adjuntar respaldo legible y completar el detalle.'}).status_code,302)
        self.actividad.refresh_from_db()
        self.assertEqual(self.actividad.estado,'CORR')
        self.assertEqual(self.actividad.revisiones_eva3.count(),1)
        self.client.force_login(self.propietario)
        self.assertEqual(self.client.post(f'/actividades/{self.actividad.pk}/editar/',self.datos_edicion()).status_code,302)
        self.actividad.refresh_from_db()
        self.assertEqual(self.actividad.estado,'REG')
        self.assertEqual(self.actividad.revisiones_eva3.count(),1)

    def test_archivo_ausente_no_error_500(self):
        """Confiabilidad: respaldo ausente produce 404 y no un error 500."""
        self.actividad.evidencia='no-existe-prueba.pdf'
        self.actividad.save()
        self.client.force_login(self.propietario)
        self.assertEqual(self.client.get(f'/actividades/{self.actividad.pk}/evidencia/').status_code,404)

    def test_auditoria_actor_cambio(self):
        """Trazabilidad: registra actor, estado anterior y estado nuevo."""
        self.client.force_login(self.admin)
        self.client.post(f'/actividades/{self.actividad.pk}/resolver/',{'decision':'CORR','observacion':'Es necesario completar los antecedentes.'})
        evento=EventoAuditoria.objects.filter(entidad='gestion.actividad',accion='MODIFICAR').first()
        self.assertEqual(evento.actor,self.admin)
        self.assertEqual(evento.antes['estado'],'REG')
        self.assertEqual(evento.despues['estado'],'CORR')

    def test_auditoria_solo_lectura(self):
        """Seguridad: historial no editable por vistas ni métodos ORM públicos."""
        e=EventoAuditoria.objects.first()
        for accion in [lambda:e.delete(),lambda:e.save(),lambda:EventoAuditoria.objects.filter(pk=e.pk).update(accion='FALSO')]:
            with self.assertRaises(PermissionDenied): accion()
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post('/calidad/auditoria/',{}).status_code,405)
        self.client.force_login(self.propietario)
        self.assertEqual(self.client.get('/calidad/auditoria/').status_code,403)

    def test_conversacion_privada(self):
        """Colaboración: comentarios conservan autor y no admiten usuarios ajenos."""
        self.client.force_login(self.propietario)
        url=f'/calidad/actividad/{self.actividad.pk}/comentar/'
        self.assertEqual(self.client.post(url,{'texto':'Consulta sobre el respaldo.'}).status_code,302)
        self.assertEqual(ComentarioActividad.objects.get().autor,self.propietario)
        self.client.force_login(self.ajeno)
        self.assertEqual(self.client.post(url,{'texto':'Intento ajeno'}).status_code,404)
        self.assertEqual(ComentarioActividad.objects.count(),1)

    def test_exportacion_identificada(self):
        """Calidad de informes: fecha de generación, filtros y ámbito en CSV."""
        from django.urls import reverse
        self.client.force_login(self.admin)
        r=self.client.get(reverse('gestion:exportar_informe_csv'),{'delegacion':self.actividad.delegacion_id})
        texto=r.content.decode('utf-8')
        self.assertIn('Generado',texto)
        self.assertIn('delegacion='+str(self.actividad.delegacion_id),texto)
        self.assertIn('Solo registros autorizados',texto)

    def test_transaccion_revierte_datos_y_auditoria(self):
        """Integridad: rollback revierte tanto el cambio como su auditoría."""
        inicial=EventoAuditoria.objects.count()
        with transaction.atomic():
            self.actividad.estado='CORR'
            self.actividad.save()
            transaction.set_rollback(True)
        self.actividad.refresh_from_db()
        self.assertEqual(self.actividad.estado,'REG')
        self.assertEqual(EventoAuditoria.objects.count(),inicial)

    def test_calidad_restringida(self):
        """Seguridad: panel de calidad exclusivo de Administración."""
        self.client.force_login(self.admin)
        self.assertContains(self.client.get('/calidad/'),'Calidad del sistema')
        self.client.force_login(self.propietario)
        self.assertEqual(self.client.get('/calidad/').status_code,403)

    def test_supervisor_consulta_global_sin_escritura(self):
        """Perfiles: Supervisor consulta otras delegaciones sin editar ni aprobar."""
        from django.contrib.auth import get_user_model
        from django.urls import reverse
        u=get_user_model().objects.create_user(username='supervisor_calidad',rol='SUP')
        self.client.force_login(u)
        r=self.client.get('/actividades/')
        self.assertIn(self.actividad.pk,[a.pk for a in r.context['pagina']])
        for url in ['/calidad/', '/agenda/', '/indicadores/', '/informes/', reverse('gestion:exportar_informe_csv')]:
            self.assertEqual(self.client.get(url).status_code,200,url)
        for url in [f'/actividades/{self.actividad.pk}/editar/',f'/actividades/{self.actividad.pk}/resolver/',f'/calidad/actividad/{self.actividad.pk}/comentar/']:
            self.assertEqual(self.client.post(url,{}).status_code,403,url)
        self.assertEqual(self.client.get('/calidad/auditoria/').status_code,403)
        self.assertEqual(self.client.get('/usuarios/nuevo/').status_code,403)

    def test_auditor_lectura_sin_privilegios_admin(self):
        """Perfiles: Auditor lee bitácora y seguridad; no administra ni modifica."""
        from django.contrib.auth import get_user_model
        u=get_user_model().objects.create_user(username='auditor_calidad',rol='AUD')
        self.client.force_login(u)
        for url in ['/calidad/auditoria/','/seguridad/','/calidad/',f'/actividades/{self.actividad.pk}/detalle/']:
            self.assertEqual(self.client.get(url).status_code,200,url)
        for url in ['/usuarios/nuevo/','/admin/','/actividades/registrar/']:
            self.assertEqual(self.client.get(url).status_code,403,url)
        self.assertEqual(self.client.post('/calidad/auditoria/',{}).status_code,403)
        self.assertEqual(self.client.post('/logout/').status_code,302)

    def test_perfil_lector_con_funcionario_no_edita(self):
        """Perfiles: asociar un funcionario al Auditor no concede escritura."""
        self.propietario.rol='AUD'
        self.propietario.save()
        self.client.force_login(self.propietario)
        url=f'/actividades/{self.actividad.pk}/editar/'
        self.assertEqual(self.client.get(url).status_code,403)
        self.assertEqual(self.client.post(url,self.datos_edicion()).status_code,403)
