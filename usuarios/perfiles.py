"""Perfiles institucionales de consulta; denegación predeterminada por ruta."""
from django.core.exceptions import PermissionDenied
from django.utils.deprecation import MiddlewareMixin

def consulta_global(user):
    return user.is_superuser or getattr(user, 'rol', '') in ('ADMIN', 'SUP', 'AUD')

class PerfilesConsultaMiddleware(MiddlewareMixin):
    def process_view(self, request, view_func, view_args, view_kwargs):
        user = request.user
        if not user.is_authenticated or user.is_superuser or user.rol not in ('SUP', 'AUD'):
            return None
        nombre = request.resolver_match.view_name
        # Únicas escrituras admitidas: cerrar sesión y cambiar la contraseña propia.
        if nombre in ('logout', 'usuarios:cambiar_mi_password'):
            return None
        lectura = {
            'login', 'gestion:dashboard', 'usuarios:mi_perfil',
            'gestion:listar_actividades', 'gestion:detalle_actividad',
            'gestion:descargar_evidencia_actividad', 'gestion:agenda_colectiva',
            'gestion:detalle_compromiso', 'gestion:indicadores',
            'gestion:informes_gestion', 'gestion:exportar_informe_csv', 'calidad:panel',
        }
        if user.rol == 'AUD':
            lectura |= {'calidad:auditoria', 'panel_seguridad',
                        'matriz_sgr:valoraciones', 'matriz_sgr:valoracion_detalle',
                        'matriz_sgr:valoracion_respaldo'}
        if request.method not in ('GET', 'HEAD') or nombre not in lectura:
            raise PermissionDenied('Este perfil permite consulta; no autoriza modificar registros ni administrar usuarios.')
        return None
