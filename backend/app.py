"""Multi-Hazard Early Warning & Detection System — Flask Backend + Hazard Risk Fusion + MQTT."""

from __future__ import annotations

import json
import os
import random
import threading
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_from_directory

STATIC_DIR = Path(__file__).resolve().parent / "static"
app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="")

LOCK = threading.Lock()
HISTORY: deque[dict[str, Any]] = deque(maxlen=120)
WARNINGS: deque[dict[str, Any]] = deque(maxlen=80)
STATE = {
    "station_id": "TN-DIS-01",
    "mqtt_connected": False,
    "mqtt_topic": os.getenv("MQTT_TOPIC", "disaster/station01/telemetry"),
}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def evaluate_hazards(reading: dict[str, Any]) -> dict[str, Any]:
    water = float(reading.get("water_level_cm", 85.0))
    rain = float(reading.get("rainfall_mm_hr", 12.0))
    quake = float(reading.get("vibration_mag", 1.1))

    flood_status = "EVACUATE" if water >= 350 else "WARNING" if water >= 240 else "NORMAL"
    rain_status = "EXTREME" if rain >= 110 else "HEAVY" if rain >= 55 else "NORMAL"
    quake_status = "SEVERE" if quake >= 5.5 else "TREMOR" if quake >= 3.5 else "NORMAL"

    hazards: list[str] = []
    overall = "NORMAL"

    if flood_status != "NORMAL":
        hazards.append(f"FLOOD {flood_status}: River water level {water:.0f} cm")
        overall = "CRITICAL" if flood_status == "EVACUATE" else "WARNING"
    if rain_status != "NORMAL":
        hazards.append(f"RAINFALL {rain_status}: {rain:.1f} mm/hr cloudburst risk")
        if rain_status == "EXTREME":
            overall = "CRITICAL"
        elif overall == "NORMAL":
            overall = "WARNING"
    if quake_status != "NORMAL":
        hazards.append(f"EARTHQUAKE {quake_status}: Vibration index {quake:.2f}")
        if quake_status == "SEVERE":
            overall = "CRITICAL"
        elif overall == "NORMAL":
            overall = "WARNING"

    # Composite flash-flood / landslide risk index (0-100)
    risk_score = min(100, int((water / 500.0) * 40 + (rain / 200.0) * 35 + (quake / 8.5) * 25))

    rec = {
        "timestamp": reading.get("timestamp") or utc_now(),
        "station_id": str(reading.get("station_id") or STATE["station_id"]),
        "water_level_cm": round(water, 1),
        "rainfall_mm_hr": round(rain, 1),
        "vibration_mag": round(quake, 2),
        "flood_status": flood_status,
        "rain_status": rain_status,
        "quake_status": quake_status,
        "overall": overall,
        "risk_score": risk_score,
        "hazards": hazards,
    }

    with LOCK:
        HISTORY.appendleft(rec)
        for h in hazards:
            WARNINGS.appendleft({"timestamp": rec["timestamp"], "overall": overall, "message": h})
    return rec


def seed_initial() -> None:
    if not HISTORY:
        evaluate_hazards({"water_level_cm": 92, "rainfall_mm_hr": 8.5, "vibration_mag": 0.9})


def start_mqtt_if_enabled() -> None:
    if os.getenv("ENABLE_MQTT", "0") != "1":
        return
    try:
        import paho.mqtt.client as mqtt

        def on_connect(c, _u, _f, rc, _p=None):
            STATE["mqtt_connected"] = rc == 0
            if rc == 0:
                c.subscribe(STATE["mqtt_topic"])

        def on_message(_c, _u, msg):
            try:
                evaluate_hazards(json.loads(msg.payload.decode("utf-8")))
            except Exception:
                pass

        cli = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        cli.on_connect = on_connect
        cli.on_message = on_message
        cli.connect_async(os.getenv("MQTT_BROKER", "broker.hivemq.com"), 1883, 60)
        cli.loop_start()
    except Exception:
        STATE["mqtt_connected"] = False


@app.get("/")
def index():
    return send_from_directory(str(STATIC_DIR), "index.html")


@app.get("/favicon.ico")
def favicon():
    return ("", 204)


@app.get("/api/dashboard")
def dashboard():
    seed_initial()
    with LOCK:
        return jsonify({"state": STATE, "latest": HISTORY[0], "history": list(HISTORY)[:40], "warnings": list(WARNINGS)[:30]})


@app.post("/api/simulate")
def simulate():
    body = request.get_json(force=True, silent=True) or {}
    scenario = body.get("scenario", "clear")
    presets = {
        "clear": {"water_level_cm": 95, "rainfall_mm_hr": 6.0, "vibration_mag": 0.8},
        "flood": {"water_level_cm": 395, "rainfall_mm_hr": 78.0, "vibration_mag": 1.3},
        "cloudburst": {"water_level_cm": 265, "rainfall_mm_hr": 148.0, "vibration_mag": 1.6},
        "earthquake": {"water_level_cm": 115, "rainfall_mm_hr": 14.0, "vibration_mag": 6.4},
    }
    return jsonify(evaluate_hazards(presets.get(scenario, body)))


@app.post("/api/clear")
def clear():
    with LOCK:
        WARNINGS.clear()
    return jsonify({"ok": True})


if __name__ == "__main__":
    seed_initial()
    start_mqtt_if_enabled()
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5005")), debug=False)
