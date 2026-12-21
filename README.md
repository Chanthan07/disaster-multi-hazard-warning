<p align="center"><img src="./assets/banner.svg" alt="Disaster Management – Multi-Hazard Early Warning & Detection System" width="100%" /></p>

# Disaster Management – Multi-Hazard Early Warning & Detection System

Wokwi ESP32 • Water Level • Rainfall • Seismic Vibration • MQTT • Flask

## Download & Run Locally (Standalone)

**1. Download ZIP** from GitHub (`<> Code` → `Download ZIP`) and extract, or clone:
```powershell
git clone https://github.com/Chanthan07/disaster-multi-hazard-warning.git
cd disaster-multi-hazard-warning
```

**2. Install & Run:**
```powershell
pip install -r requirements.txt
python backend/app.py
```
*(Or run `.\start.ps1` directly on Windows)* — then open **`http://127.0.0.1:5005`**

## Wokwi Simulation
- Paste `wokwi/sketch.ino` and `wokwi/diagram.json` into **https://wokwi.com**.
- Optional live MQTT bridge: set `$env:ENABLE_MQTT = "1"` before running `python backend/app.py`.

## Run Automated Test
```powershell
python -m pytest tests/test_project.py -v
```
