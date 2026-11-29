# Cambios MK5 → MK6

- Backend Django con sesiones, autorización por cuatro roles y hashes compatibles.
- Portada, autenticación, identidad visual y módulos heredados adaptados a templates.
- Retirado el generador periódico Java; contrato y consumidor REST del servicio externo.
- Cola de órdenes, claves idempotentes, cursors, reintentos y metadatos de origen.
- Detalle por colmena; número visible independiente de empresa e identidad histórica.
- Archivo lógico y cierre de intervalos sin eliminar evidencia.
- Aislamiento de vistas, servicios, importaciones y relaciones SQL.
- Importación persistente con preview/confirmación, datos existentes y errores descargables.
- Estadísticas, producción y exportaciones PDF/XLSX/CSV; números de Excel preservados.
- Pagos simulados y renovaciones sin doble activación, cupos explícitos y cierre al vencer.
- Bandeja de notificaciones, umbrales, auditoría y formularios de perfil/contraseña.
- Base inicial SQL, migraciones, traslado MK5 verificable y guía Windows CMD.
- Documentación revisada: 49 HU, 51 RF, 19 RNF activos y trazabilidad de las 43 HU.

Pendiente externo: servicio definitivo de Karen y prueba conjunta con su URL/token.
No se incluye una pasarela de cobro bancario real ni se certifica despliegue productivo.

## 29-11-2026 — Automatización del monitoreo

- Las órdenes de activar/detener se transmiten a FastAPI después de confirmar el cambio local.
- El arranque de FastAPI restaura sensores ACTIVE que conservan una asociación abierta.
- Nuevo `Iniciar_Todo.bat`: prepara secretos locales multiempresa y abre FastAPI, Django y el sincronizador continuo.
- El sincronizador importa lecturas cada 10 segundos; la generación local del simulador se configura a 5 segundos por defecto.
- El script de preparación respalda `.env` antes de reemplazar valores de ejemplo y nunca incluye secretos en el ZIP.
