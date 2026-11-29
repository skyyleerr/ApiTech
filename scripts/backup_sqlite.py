"""Copia consistente de las bases SQLite de Django y de la API de sensores.
Uso: python scripts/backup_sqlite.py
"""
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
DEST = ROOT / "backups" / STAMP
DEST.mkdir(parents=True, exist_ok=False)

def sqlite_path(value, default):
    if not value:
        return default
    if value.startswith("sqlite:///" ):
        raw = value[len("sqlite:///"): ]
        path = Path("/" + raw.lstrip("/")) if value.startswith("sqlite:////") else Path(raw)
    else:
        path = Path(value)
    return path if path.is_absolute() else ROOT / path

def backup(source, target):
    source = Path(source)
    if not source.exists():
        print(f"Omitida (no existe): {source}")
        return
    with sqlite3.connect(source) as src, sqlite3.connect(target) as dst:
        src.backup(dst)
    print(f"Copia creada: {target}")

django_db = sqlite_path(os.getenv("SQLITE_PATH"), ROOT / "db.sqlite3")
api_db = sqlite_path(os.getenv("SENSOR_API_DATABASE_URL"), ROOT / "sensor_api.sqlite3")
backup(django_db, DEST / "django.sqlite3")
backup(api_db, DEST / "sensor_api.sqlite3")
print(f"Respaldos en: {DEST}")
