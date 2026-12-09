# SGR – Sistema de Gestión de Resultados

**Proyecto Integrado | Analista Programador – INACAP | 2026**  
**Caso de estudio:** Delegaciones Municipales de La Serena.

## Descripción

El SGR es una aplicación web desarrollada para apoyar el registro, la revisión y el seguimiento de actividades y gestiones de las delegaciones municipales. Permite organizar usuarios y funcionarios, llevar una agenda de compromisos, consultar indicadores y revisar el cumplimiento de metas según los permisos de cada perfil.

Se trata de un proyecto académico desarrollado en el marco de la asignatura **Proyecto Integrado**. No corresponde a un sistema oficial publicado o administrado por la Municipalidad de La Serena.

## Funcionalidades principales

- Inicio de sesión, administración de usuarios, roles y recuperación de contraseñas.
- Administración de delegaciones, funcionarios, cargos y funciones.
- Registro de actividades, evidencias y flujo de revisión.
- Agenda de compromisos municipales.
- Metas e indicadores con asignación por funcionario o cargo, ponderaciones y tope de cumplimiento del **120 %**.
- Dashboard, indicadores de avance y semáforos de cumplimiento.
- Tubo de seguimiento, cartas, vecinos y gestiones sociales.
- Organizaciones comunitarias y matriz de medición SGR.
- Informes y exportación CSV con controles de acceso.

Las funciones disponibles dependen del perfil con el que se inicia sesión.

## Tecnologías

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.12 (entorno utilizado en AWS) |
| Framework | Django 6.1.2 (según `requirements.txt` del proyecto) |
| Base de datos | MariaDB / conector `mysqlclient` |
| Interfaz | HTML, CSS y Bootstrap |
| Servidor de despliegue | Amazon Linux 2023 en AWS EC2 |
| Servidor web | Nginx (proxy inverso) |
| Conexión segura | HTTPS / Let's Encrypt |
| Control de versiones | Git y GitHub |

Las versiones de las bibliotecas de Python están fijadas en `requirements.txt`.

## Estructura del repositorio

```text
SGR_ProyectoIntegrado/
├── catalogos/           # Cargos y funciones
├── config/              # Configuración y rutas principales
├── delegaciones/        # Delegaciones municipales
├── funcionarios/        # Funcionarios
├── gestion/             # Actividades, agenda, metas, indicadores y dashboard
├── matriz_sgr/          # Matriz de medición y valoraciones
├── organizaciones/      # Organizaciones comunitarias
├── tubo/                # Gestiones sociales, vecinos y cartas
├── usuarios/            # Autenticación y administración de usuarios
├── static/              # Archivos estáticos del proyecto
├── templates/           # Plantillas HTML
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

## Instalación local

### 1. Requisitos

- Python compatible con las versiones fijadas en `requirements.txt` (en AWS se utilizó Python 3.12).
- MariaDB en funcionamiento y una cuenta con permisos sobre una base de datos propia.
- Herramientas de compilación y bibliotecas de desarrollo de MariaDB/MySQL necesarias para instalar `mysqlclient` en el sistema operativo elegido.
- Git.

### 2. Obtener el código

```bash
git clone https://github.com/maurixio-dg/SGR_ProyectoIntegrado.git
cd SGR_ProyectoIntegrado
```

### 3. Crear el entorno virtual e instalar dependencias

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Windows (PowerShell):**

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Si `mysqlclient` no puede instalarse, primero deben instalarse sus dependencias nativas correspondientes al sistema operativo.

### 4. Crear una base de datos local

Desde MariaDB, con una cuenta que tenga permisos para crear bases de datos:

```sql
CREATE DATABASE sgr_local CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Se recomienda crear una cuenta específica para esta base de datos con los permisos necesarios, en lugar de utilizar `root` en la aplicación.

### 5. Configurar las variables de entorno

Copiar el archivo de ejemplo:

```bash
cp .env.example .env
```

En Windows se puede copiar como `copy .env.example .env` desde CMD o duplicarlo manualmente.

Editar `.env` con los valores del entorno local. En particular:

- `DJANGO_SECRET_KEY`: clave secreta generada para la instalación.
- `DJANGO_DEBUG`: `True` solo durante desarrollo local.
- `DJANGO_ALLOWED_HOSTS`: nombres o direcciones autorizadas (separadas por comas).
- `SGR_DB_NAME`, `SGR_DB_USER`, `SGR_DB_PASSWORD`, `SGR_DB_HOST`, `SGR_DB_PORT`: conexión a MariaDB.

**Importante:** `config/settings.py` lee desde el archivo `.env` local estas variables de Django y MariaDB. La configuración del correo SMTP debe pasarse como **variables de entorno del proceso**, por ejemplo mediante un archivo `EnvironmentFile` de systemd en AWS. No se debe publicar ningún archivo con credenciales reales.

Para generar una nueva clave de Django con el entorno virtual activo:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 6. Preparar la base de datos y ejecutar

```bash
python manage.py check
python manage.py migrate
python manage.py createsuperuser
```

La configuración utilizada en AWS activa la redirección HTTPS y las cookies seguras. Para **probar localmente por HTTP, solo durante desarrollo**, puede iniciarse Django con estas opciones temporales (sin modificar el archivo de configuración ni el servidor de AWS):

```bash
python - <<'PYLOCAL'
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from django.conf import settings
from django.core.management import execute_from_command_line
settings.SECURE_SSL_REDIRECT = False
settings.SESSION_COOKIE_SECURE = False
settings.CSRF_COOKIE_SECURE = False
execute_from_command_line(['manage.py', 'runserver', '127.0.0.1:8000', '--noreload'])
PYLOCAL
```

Abrir `http://127.0.0.1:8000/login/` en el navegador. **No utilizar este modo HTTP para un despliegue público.**

En una instalación nueva, las tablas se crean mediante las migraciones. Los registros maestros y los datos de demostración deben cargarse o crearse según los requerimientos de la instalación; no se incluyen contraseñas ni usuarios reales.

## Recuperación de contraseña por correo

La aplicación permite dos modos:

- `SGR_EMAIL_MODE=console`: el correo de recuperación se muestra en la terminal. Es el modo predeterminado para desarrollo.
- `SGR_EMAIL_MODE=smtp`: se envía por SMTP y requiere configurar `SGR_SMTP_USER` y `SGR_SMTP_APP_PASSWORD` en el entorno del proceso. También se admiten `SGR_SMTP_HOST` y `SGR_SMTP_PORT`.

La configuración utilizada para el despliegue emplea Gmail mediante SMTP con TLS. **No se deben subir contraseñas de aplicación ni tokens al repositorio.**

## Despliegue utilizado en AWS

Para la evaluación se utilizó una instancia EC2 con Amazon Linux 2023, MariaDB, Nginx y un servicio systemd llamado `sgr-django.service`.

1. Instalar Python, MariaDB y las dependencias del proyecto.
2. Clonar el repositorio y crear el entorno virtual.
3. Configurar la base de datos y aplicar las migraciones.
4. Definir las variables de entorno del servicio sin incluir secretos en Git.
5. Configurar el servicio `sgr-django.service` para iniciar la aplicación en `127.0.0.1:8000`.
6. Configurar Nginx como proxy inverso y servir los archivos estáticos.
7. Habilitar HTTPS con el certificado correspondiente y configurar la renovación automática.
8. Comprobar el inicio de sesión, el acceso a la base de datos y la recuperación de contraseña.

El entorno de evaluación utiliza el servidor de desarrollo de Django detrás de Nginx. **Para una puesta en producción real se debe reemplazar por un servidor WSGI/ASGI adecuado** y realizar una revisión completa de endurecimiento, monitoreo y seguridad.

Para preparar los archivos estáticos:

```bash
python manage.py collectstatic --noinput
```

`staticfiles/` se genera en el despliegue y no debe versionarse.

## Pruebas automatizadas

El proyecto contiene pruebas de los módulos `gestion`, `tubo` y `matriz_sgr`.

En el servidor de evaluación se ejecutaron **95 pruebas automatizadas, con 95 resultados correctos en la ejecución final**. Se utilizó una base temporal creada por Django, sin modificar los datos de producción.

Como el entorno publicado exige HTTPS, el siguiente comando deshabilita la redirección **solo en el proceso de pruebas**:

```bash
python - <<'PY'
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from django.conf import settings
from django.core.management import call_command
settings.SECURE_SSL_REDIRECT = False
call_command('test', 'gestion', 'tubo', 'matriz_sgr', verbosity=1)
PY
```

Django necesita permisos para crear y eliminar su propia base de datos temporal de pruebas. Estos resultados corresponden a la ejecución realizada en el entorno de evaluación; se recomienda volver a correr las pruebas después de nuevos cambios.

## Respaldos

El código fuente se mantiene en GitHub. Para la base de datos se utilizaron respaldos SQL durante las pruebas de despliegue y actualización.

Ejemplo de respaldo desde un entorno autorizado:

```bash
mariadb-dump -u USUARIO -p NOMBRE_BASE_DATOS > respaldo_sgr.sql
```

Los archivos `.sql`, `.env`, evidencias privadas, certificados y demás archivos sensibles **no deben subirse a GitHub**. Antes de restaurar un respaldo se debe comprobar la base de destino para evitar sobrescribir datos por error.

## Estado y alcance

Este repositorio corresponde a una implementación académica del SGR. Los flujos incluidos en las pruebas automatizadas tuvieron resultados correctos en la ejecución indicada; esto no sustituye las verificaciones manuales ni una auditoría de seguridad completa.

## Equipo

Proyecto desarrollado en la asignatura **Proyecto Integrado**, carrera de Analista Programador, INACAP, año 2026.

## Seguridad y evidencias - revisión diciembre 2026

Se añadió el panel administrativo /seguridad/, validación de contenido para evidencias de actividades, protección de caché y opciones explícitas de sesión. Ver deploy/README.md para SaaS, IaaS, PaaS y preparación WSGI.

Pruebas de esta revisión: 134 aprobadas en SQLite local, incluidas 15 específicas de seguridad. Ejecutar python manage.py test --settings=config.settings_demo. El modo demo está separado de la configuración de producción. Las capturas, el dossier y los logs están en evidencias_seguridad en el paquete entregado. No se verificó AWS, MariaDB ni PaaS en esta revisión.
