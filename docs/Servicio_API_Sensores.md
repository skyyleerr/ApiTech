# Servicio API de sensores ApiTech MK6

`sensor_api` es un servicio FastAPI independiente de Django. Cada empresa tiene su propio registro en `companies`; la API impone unicidad de sensores por empresa y comprueba `X-Company-ID` en cada operación. Las bases de Django y FastAPI son independientes.

## Inicio local

Desde la carpeta que contiene `manage.py`, instala una vez:

```bat
python -m pip install -r requirements.txt
python -m pip install -r requirements-api.txt
```

Copia `.env.example` a `.env` solo si aún no tienes un `.env` configurado. No reemplaces un `.env` existente porque contiene la clave de Django y la configuración de base de datos. Para el servicio local, añade al `.env` raíz:

```dotenv
SENSOR_API_BASE_URL=http://127.0.0.1:8080
SENSOR_API_ALLOW_LOCAL=True
SENSOR_API_PROVISIONING_KEY=<secreto-aleatorio-largo-1>
SENSOR_API_TOKEN_SECRET=<secreto-aleatorio-largo-2>
SENSOR_API_DATABASE_URL=sqlite:///./sensor_api.sqlite3
```

Genera dos secretos aleatorios diferentes. FastAPI y Django leen el mismo `.env` raíz, por lo que ambos servicios comparten exactamente los valores de provisionamiento. Abre una segunda terminal:

```bat
.venv\Scripts\activate
python -m uvicorn sensor_api.app:app --host 127.0.0.1 --port 8080
```

Mantén esa terminal abierta y ejecuta Django en la primera. La documentación interactiva de la API queda en `http://127.0.0.1:8080/docs`. Para un despliegue remoto, publica FastAPI detrás de HTTPS y configura `SENSOR_API_BASE_URL` con la URL HTTPS. No habilites HTTP remoto.

## Provisionamiento automático multiempresa

Django llama a `POST /admin/companies/{company_id}` cuando necesita conectar una empresa. El endpoint exige `X-Provisioning-Key`; la API calcula una credencial exclusiva mediante HMAC-SHA256 con `SENSOR_API_TOKEN_SECRET` y guarda únicamente su hash. La misma credencial se deriva en Django. Así, una empresa nueva se registra automáticamente sin añadir variables por empresa ni reutilizar la identidad de otra. El endpoint es idempotente: si la empresa ya existe, sincroniza su credencial derivada.

Las variables heredadas `SENSOR_API_URL_<id>` y `SENSOR_API_TOKEN_<id>` siguen siendo compatibles. Si se usa el provisionamiento automático, los dos secretos deben coincidir en Django y FastAPI. Mantén ambos secretos fuera del repositorio y no los muestres en páginas ni logs.

## Aislamiento e identidad

- `companies` almacena el ID empresarial y el hash del token, nunca el token en claro.
- `sensors` impone unicidad por `(company_id, client_ref)` y `(company_id, sensor_code)`; el mismo código puede existir en empresas distintas.
- `associations` conserva el historial de asignaciones; `ended_at` cierra una asociación sin reasignar lecturas antiguas.
- `readings` conserva las lecturas y un orden de incorporación estable para cursores.
- `idempotency_keys` permite repetir operaciones sin duplicar sensores o comandos.
- Cada operación de sensores exige `Authorization: Bearer ...` y `X-Company-ID`. La API verifica que el sensor solicitado pertenezca a esa empresa.

## Persistencia

La base SQLite de la API usa por defecto `sensor_api.sqlite3` junto al proyecto, con WAL y espera de bloqueo. Para hosting, define `SENSOR_API_DATABASE_URL` con una ruta absoluta dentro de un volumen persistente. Django usa `SQLITE_PATH` para su propia base. No coloques ninguna de las dos bases en directorios temporales ni borres los archivos al reiniciar. Antes de actualizar, ejecuta `python scripts/backup_sqlite.py`; conserva las copias fuera del directorio público.

## Generación y proveedores

El hilo de FastAPI genera lecturas para sensores activos con asociación vigente, cada `SENSOR_API_GENERATOR_INTERVAL` segundos. Mockaroo y MockAPI.io son proveedores opcionales; sus credenciales se configuran en variables de entorno. Sin proveedor se utiliza el generador local de demostración incluido en este servicio. Django no genera lecturas periódicas: consume las páginas de `/readings` y conserva el cursor de cada sensor.
