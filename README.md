# ApiTech MK6 · Python y Django

Migración del sistema apícola MK5 de Java/Spring Boot. Conserva su identidad visual, módulos empresariales, gestión de dispositivos, monitoreo, producción, suscripciones y reportes. Añade detalle por colmena, numeración independiente por empresa, importación persistente y API FastAPI multiempresa, conexión automática de empresas y gestión de sensores.

**Empieza por [Ejecutar](Ejecutar)**: instrucciones completas para Windows CMD, instalación rápida, MariaDB/MySQL, traslado MK5, respaldos y solución de problemas.

## Inicio local

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m pip install -r requirements-mysql.txt
python -m pip install -r requirements-api.txt
copy .env.example .env
```

El archivo `.env` real no se distribuye por seguridad. Crea uno a partir del ejemplo y vuelve a ingresar la contraseña de MySQL y las credenciales privadas que utilizabas. No reemplaces la base `apitech_mk6` que ya contiene tus datos.

Genera tu clave con `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"` y ponla en `.env`. El `.env.example` conserva la configuración del ZIP para MySQL/MariaDB local en `127.0.0.1:3307`; vuelve a introducir la contraseña existente de la base. Si solo quieres una demostración vacía, cambia `DB_ENGINE=sqlite`.

```bat
python manage.py migrate
python manage.py cargar_demo --password "Demo-Apitech-2026!"
python manage.py runserver
```

Abre http://127.0.0.1:8000/. Para que el monitoreo manual funcione con sensores simulados, inicia tres procesos: Django, FastAPI y el sincronizador. En `.env` configura `SENSOR_API_BASE_URL=http://127.0.0.1:8080`, `SENSOR_API_ALLOW_LOCAL=True`, `SENSOR_API_GENERATOR_INTERVAL=5`, `SENSOR_API_PROVISIONING_KEY` y `SENSOR_API_TOKEN_SECRET` (dos secretos largos distintos). En la aplicación entra a **Conectar API externa** y habilita la conexión de la empresa. Después inicia `Iniciar_Monitoreo.bat` o ejecuta `python manage.py sincronizar_sensores --continuo --intervalo 10` en una tercera terminal. Solo entonces, al pulsar **Iniciar monitoreo** en Sensores, Django enviará la orden; FastAPI generará lecturas y el sincronizador las guardará en Django. La asociación por sí sola NO inicia lecturas. La primera lectura puede tardar unos segundos. Cliente demo: NIT `900123456-7`, correo `admin@demo-cliente.invalid`; interno: `admin.apitech@demo.invalid`. Contraseña del ejemplo: `Demo-Apitech-2026!`. Son cuentas ficticias de uso local. Para una base real, omite la carga demo y sigue la instalación/migración de `Ejecutar`.

## Cambios principales

- Dashboard general y detalle con sensores, gráficos, lecturas, producción y alertas de **cada colmena**.
- Empresa obtenida de la sesión; validaciones de relaciones y restricciones SQL.
- Número de colmena por empresa reutilizable al archivar; identidad interna e historial permanentes.
- CSV/XLSX con vista previa, revalidación, lotes, detección de repetidos y errores descargables.
- Exportación CSV/XLSX/PDF, filtros multicriterio y estadísticas.
- Pagos **simulados**, revisión, renovación sin duplicaciones, estados y vigencias.
- Integración externa con órdenes persistentes, idempotencia, reintentos y cursor por sensor.

Django **no genera lecturas artificiales periódicamente**. El servicio FastAPI incluido (`sensor_api/`) genera lecturas únicamente para sensores activados manualmente durante la ejecución actual del servicio y separa sensores por empresa. Si se reinicia FastAPI, hay que volver a iniciar el monitoreo desde la interfaz. También puede conectarse un proveedor externo mediante el contrato. Los datos demo se cargan una sola vez y están marcados como tales.

## Documentación

| Archivo | Contenido |
|---|---|
| [Requisitos_Historias_MK6.md](Requisitos_Historias_MK6.md) | 49 HU, 51 RF y 19 RNF activos; cambios respecto a MK5. |
| [docs/Trazabilidad_MK5_MK6.md](docs/Trazabilidad_MK5_MK6.md) | Correspondencia de las 43 historias originales. |
| [docs/Contrato_API_Karen.md](docs/Contrato_API_Karen.md) | Protocolo implementado, ejemplos y pruebas que faltan con el proveedor. |
| [docs/Mensaje_para_Karen.md](docs/Mensaje_para_Karen.md) | Texto para trabajar con su propio ChatGPT. |
| [docs/Manual_Usuario.md](docs/Manual_Usuario.md) | Flujo de cada rol y módulo. |
| [docs/Arquitectura_Manual_Tecnico.md](docs/Arquitectura_Manual_Tecnico.md) | Estructura, servicios, despliegue y diagramas. |
| [docs/Modelo_Datos.md](docs/Modelo_Datos.md) | Cambios SQL, identidades, origen y migración. |
| [docs/Casos_Uso_MK6.md](docs/Casos_Uso_MK6.md) | Casos de uso y diagramas de secuencia/estados. |
| [docs/Permisos.md](docs/Permisos.md) | Matriz única de autorización. |
| [docs/Pruebas.md](docs/Pruebas.md) | Validaciones ejecutadas y límites. |
| [docs/Equipo_y_Backlog.md](docs/Equipo_y_Backlog.md) | Responsables, entregables y aceptación de tareas. |
| [database/schema_mk6.sql](database/schema_mk6.sql) | Estructura completa y semillas para base vacía. |

## Verificación

```bat
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test tests
```

Python 3.12; Django 5.2.19. Destino SQL: MySQL 8.0.16+ o MariaDB 10.5+; comprobado con MariaDB 11.8.6. SQLite sirve para la demostración local. No se certifica XAMPP con MariaDB 10.4. No se necesita Java ni Node para ejecutar.

## Cambios de mantenimiento y persistencia (MK6)

- Las empresas pueden provisionarse en la API de sensores sin crear tokens manuales: configura `SENSOR_API_BASE_URL`, `SENSOR_API_PROVISIONING_KEY` y `SENSOR_API_TOKEN_SECRET` con los mismos secretos en Django y FastAPI. La credencial se deriva por ID de empresa y la API separa sensores por `company_id`.
- Para conservar datos entre reinicios, configura `SQLITE_PATH` y `SENSOR_API_DATABASE_URL` con rutas absolutas en almacenamiento persistente. No uses directorios temporales del hosting. Las bases existentes `db.sqlite3` y `sensor_api.sqlite3` no deben borrarse ni recrearse.
- Antes de actualizar, ejecuta `python scripts/backup_sqlite.py` para copiar las dos bases SQLite. Guarda la carpeta `backups/` fuera del directorio público y conserva copias periódicas.
- Las colmenas y sensores se retiran del listado activo mediante archivo lógico: se conservan mediciones, asociaciones e historial para evitar pérdida de datos.

## Inicio automático de monitoreo y lecturas (Windows)

Después de instalar dependencias y configurar el archivo `.env`, ejecuta `Iniciar_Todo.bat`. El programa prepara secretos aleatorios para el provisionamiento multiempresa (sin imprimirlos), conserva el resto de `.env` y abre tres ventanas: FastAPI, Django y el sincronizador continuo. Mantén las tres ventanas abiertas. El portal queda en `http://127.0.0.1:8000/` y la documentación de la API en `http://127.0.0.1:8080/docs`.

Al pulsar **Iniciar monitoreo**, Django transmite la orden a FastAPI después de guardar el cambio local. El sincronizador importa lecturas automáticamente cada 10 segundos. Asociar un sensor no activa su generación de lecturas. FastAPI restaura al arrancar los sensores que ya tenían estado ACTIVE y una asociación abierta.

`Iniciar_Todo.bat` no instala dependencias ni modifica la base de datos Django. Si cambias de equipo o aún no has creado `.env`, sigue primero la instalación de este README y configura la conexión a tu base existente. No compartas `.env` ni `.env.backup`.
