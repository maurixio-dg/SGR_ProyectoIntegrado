from django.apps import AppConfig
class CalidadConfig(AppConfig):
    name = 'calidad'
    def ready(self):
        from . import auditoria
