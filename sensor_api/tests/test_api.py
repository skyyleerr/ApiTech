import os
import threading
import time
os.environ["SENSOR_API_DATABASE_URL"] = "sqlite:///./test_sensor_api.sqlite3"
os.environ["SENSOR_API_GENERATOR_INTERVAL"] = "5"

from fastapi.testclient import TestClient
from sensor_api.app import (
    app, Base, engine, create_company, runtime_active_sensors, lifespan,
    SessionLocal, Sensor, Association, Reading, generator_loop, runtime_active_lock,
)

Base.metadata.drop_all(engine); Base.metadata.create_all(engine)
TOKEN_1 = create_company("1")
TOKEN_2 = create_company("2")
client = TestClient(app)

def headers(token, company, key=None):
    h = {"Authorization": f"Bearer {token}", "X-Company-ID": company}
    if key: h["Idempotency-Key"] = key
    return h

def test_register_is_idempotent_and_isolated():
    body = {"client_ref":"8", "company_id":"1", "sensor_code":"TEMP-001", "type":"TEMPERATURA", "unit":"°C", "origin":"SIMULATED"}
    r = client.post("/sensors", json=body, headers=headers(TOKEN_1, "1", "reg-1")); assert r.status_code == 201
    r2 = client.post("/sensors", json=body, headers=headers(TOKEN_1, "1", "reg-1")); assert r2.status_code == 200
    assert r.status_code == 201 and r2.status_code == 200
    assert r.json()["sensor_id"] == r2.json()["sensor_id"]
    body_2 = {**body, "company_id": "2"}
    assert client.post("/sensors", json=body_2, headers=headers(TOKEN_2, "2", "reg-2")).status_code == 201

def test_activate_read_and_deactivate():
    body = {"client_ref":"9", "company_id":"1", "sensor_code":"HUM-001", "type":"HUMEDAD", "unit":"%", "origin":"SIMULATED"}
    sensor = client.post("/sensors", json=body, headers=headers(TOKEN_1, "1", "reg-9")).json()["sensor_id"]
    assoc = {"company_id":"1", "association_id":"a-9", "hive_id":"h-9", "effective_at":"2026-11-21T15:00:00Z"}
    r = client.post(f"/sensors/{sensor}/activate", json=assoc, headers=headers(TOKEN_1, "1", "act-9")); assert r.status_code == 201
    assert sensor in runtime_active_sensors
    assert client.get(f"/readings?sensor_id={sensor}", headers=headers(TOKEN_2, "2")).status_code == 404
    r = client.post(f"/sensors/{sensor}/deactivate", json=assoc, headers=headers(TOKEN_1, "1", "deact-9")); assert r.status_code == 200
    assert sensor not in runtime_active_sensors

    # La misma asociación de Django se reutiliza al detener e iniciar.
    r = client.post(f"/sensors/{sensor}/activate", json=assoc, headers=headers(TOKEN_1, "1", "act-9-again")); assert r.status_code == 200
    assert sensor in runtime_active_sensors
    r = client.post(f"/sensors/{sensor}/deactivate", json=assoc, headers=headers(TOKEN_1, "1", "deact-9-again")); assert r.status_code == 200
    assert sensor not in runtime_active_sensors

def test_bad_token_and_foreign_company_are_rejected():
    assert client.get("/readings?sensor_id=missing", headers=headers("bad", "1")).status_code == 401
    body = {"client_ref":"x", "company_id":"2", "sensor_code":"X", "type":"PESO", "unit":"kg", "origin":"SIMULATED"}
    assert client.post("/sensors", json=body, headers=headers(TOKEN_1, "1", "foreign")).status_code == 403


def test_provisionamiento_automatico_crea_credencial_por_empresa(monkeypatch):
    import importlib, hashlib, hmac
    api_module = importlib.import_module("sensor_api.app")
    monkeypatch.setattr(api_module, "PROVISIONING_KEY", "clave-provisionamiento-test")
    monkeypatch.setattr(api_module, "TOKEN_SECRET", "secreto-token-test")
    r = client.post(
        "/admin/companies/empresa-nueva",
        headers={"X-Provisioning-Key": "clave-provisionamiento-test"},
    )
    assert r.status_code == 201
    assert r.json()["company_id"] == "empresa-nueva"
    token = hmac.new(
        b"secreto-token-test", b"apitech-company:empresa-nueva", hashlib.sha256
    ).hexdigest()
    body = {
        "client_ref": "sensor-local-1", "company_id": "empresa-nueva",
        "sensor_code": "TEMP-EMPRESA-NUEVA", "type": "TEMPERATURA",
        "unit": "°C", "origin": "SIMULATED",
    }
    registered = client.post(
        "/sensors", json=body,
        headers=headers(token, "empresa-nueva", "registro-empresa-nueva"),
    )
    assert registered.status_code == 201
    assert registered.json()["company_id"] == "empresa-nueva"


def test_fastapi_restart_clears_runtime_activations():
    import asyncio
    runtime_active_sensors.add("sensor-que-estaba-activo")

    async def run_lifespan():
        async with lifespan(app):
            assert runtime_active_sensors == set()

    asyncio.run(run_lifespan())
    assert runtime_active_sensors == set()


def test_generator_only_creates_readings_after_manual_runtime_activation(monkeypatch):
    from datetime import datetime, timezone, timedelta
    from sqlalchemy import select, func
    import sensor_api.app as api_module

    sensor_id = "sensor-generator-control-test"
    db = SessionLocal()
    try:
        db.add(Sensor(
            id=sensor_id, company_id="1", client_ref="generator-control",
            sensor_code="GEN-CONTROL", type="TEMPERATURA", unit="°C",
            origin="SIMULATED", status="ACTIVE",
        ))
        db.add(Association(
            id="association-generator-control", sensor_id=sensor_id,
            company_id="1", hive_id="hive-generator-control",
            effective_at=datetime.now(timezone.utc) - timedelta(minutes=1),
        ))
        db.commit()
    finally:
        db.close()

    monkeypatch.setattr(api_module, "GENERATOR_INTERVAL", 0.02)
    stop = threading.Event()
    with runtime_active_lock:
        runtime_active_sensors.discard(sensor_id)
    thread = threading.Thread(target=generator_loop, args=(stop,), daemon=True)
    thread.start()
    try:
        time.sleep(0.08)
        db = SessionLocal()
        try:
            before = db.scalar(select(func.count(Reading.id)).where(Reading.sensor_id == sensor_id))
        finally:
            db.close()
        assert before == 0

        with runtime_active_lock:
            runtime_active_sensors.add(sensor_id)
        time.sleep(0.08)
        with runtime_active_lock:
            runtime_active_sensors.discard(sensor_id)

        db = SessionLocal()
        try:
            after_activation = db.scalar(select(func.count(Reading.id)).where(Reading.sensor_id == sensor_id))
        finally:
            db.close()
        assert after_activation > 0

        time.sleep(0.06)
        db = SessionLocal()
        try:
            after_stop = db.scalar(select(func.count(Reading.id)).where(Reading.sensor_id == sensor_id))
        finally:
            db.close()
        assert after_stop == after_activation
    finally:
        stop.set()
        thread.join(timeout=2)
        with runtime_active_lock:
            runtime_active_sensors.discard(sensor_id)
