# Monitoreo manual y reinicio de FastAPI

## Comportamiento

- Registrar o asociar un sensor no inicia la generación de lecturas.
- FastAPI inicia su hilo generador con el conjunto de sensores habilitados en memoria vacío.
- La orden autenticada `POST /sensors/{sensor_id}/activate` habilita el sensor después de confirmar el cambio en la base de datos.
- La orden `POST /sensors/{sensor_id}/deactivate` lo deshabilita. La respuesta de detener espera a que termine cualquier escritura que ya estuviera dentro de la sección crítica.
- Al detener y volver a iniciar el mismo sensor, la API reabre la asociación existente de Django en vez de intentar insertar una fila con la misma clave primaria.
- Al reiniciar FastAPI, las activaciones temporales se descartan. No se borran sensores, asociaciones, empresas ni lecturas históricas.

## Después de reiniciar FastAPI

Django puede conservar el monitoreo local como activo aunque el generador de FastAPI haya quedado detenido. Para reanudarlo según la política elegida:

1. En Django, pulsa **Detener monitoreo**.
2. Después pulsa **Iniciar monitoreo**.

Esto envía una nueva orden manual de activación.

## Despliegue

El control de ejecución es local al proceso. Ejecutar esta API con un único proceso Uvicorn (sin `--workers` mayor que 1) es el modo soportado por este control en memoria.

## Verificación

Las pruebas `sensor_api/tests/test_api.py` verifican activación/desactivación, reuso de la asociación al reiniciar monitoreo, limpieza del control al iniciar FastAPI y generación solo cuando el sensor está habilitado en memoria.
