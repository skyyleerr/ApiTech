from pathlib import Path
import secrets
import shutil

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".env"
EXAMPLE = ROOT / ".env.example"
if not ENV.exists():
    if not EXAMPLE.exists():
        raise SystemExit("No existe .env ni .env.example. No se modificó nada.")
    shutil.copy2(EXAMPLE, ENV)
    print("Se creó .env desde .env.example. Revisa la configuración de base de datos antes de iniciar.")

text = ENV.read_text(encoding="utf-8")
lines = text.splitlines()
values = {}
for line in lines:
    stripped = line.strip()
    if not stripped or stripped.startswith("#") or "=" not in stripped:
        continue
    key, value = stripped.split("=", 1)
    values[key.strip()] = value.strip().strip("\"'")

changed = False
for key in ("SENSOR_API_PROVISIONING_KEY", "SENSOR_API_TOKEN_SECRET"):
    current = values.get(key, "")
    if not current or "GENERAR" in current.upper() or "SECRETO_ALEATORIO" in current.upper() or "OTRO_SECRETO" in current.upper():
        backup = ENV.parent / ".env.backup"
        if not backup.exists():
            shutil.copy2(ENV, backup)
        generated = secrets.token_urlsafe(48)
        prefix = key + "="
        found = False
        for i, line in enumerate(lines):
            if line.strip().startswith(prefix):
                lines[i] = prefix + generated
                found = True
                break
        if not found:
            lines.append(prefix + generated)
        changed = True

# HTTP queda permitido únicamente para localhost/127.0.0.1 por la validación
# de configuracion(); las URL remotas siguen exigiendo HTTPS.
prefix = "SENSOR_API_ALLOW_LOCAL="
found = False
for i, line in enumerate(lines):
    if line.strip().startswith(prefix):
        if line.strip().split("=", 1)[1].strip().lower() != "true":
            lines[i] = prefix + "True"
            changed = True
        found = True
        break
if not found:
    lines.append(prefix + "True")
    changed = True
if values.get("SENSOR_API_GENERATOR_INTERVAL", "").strip() in ("", "60"):
    prefix = "SENSOR_API_GENERATOR_INTERVAL="
    found = False
    for i, line in enumerate(lines):
        if line.strip().startswith(prefix):
            lines[i] = prefix + "5"
            found = True
            break
    if not found:
        lines.append(prefix + "5")
    changed = True
if changed:
    ENV.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Configuración multiempresa creada en .env. Se conservó el resto de la configuración.")
else:
    print("Los secretos multiempresa ya están configurados; no se modificaron.")
print("No compartas .env ni sus respaldos. Reinicia los tres servicios después de ejecutar este programa.")
