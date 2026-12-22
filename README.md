# Smart Waste Management & Bin Level Detection System

A quick-start portfolio project: Streamlit dashboard with simulated multi-bin ultrasonic readings, threshold alerts, CSV history/export, and ESP32 Arduino firmware reference. **Simulation data is not real sensor data.**

## Folder structure
```
Smart-Waste-Management-Bin-Level-Detection-System/
├── app.py
├── requirements.txt
├── README.md
├── firmware/
│   └── esp32_smart_bin.ino
├── data/
│   └── .gitkeep
├── tests/
│   └── test_logic.py
└── screenshots/
    └── .gitkeep
```

## Run on Windows 10/11 (PowerShell)

1. Extract ZIP to `D:\\IOT\\Smart-Waste-Management-Bin-Level-Detection-System` (or your preferred folder).
2. Open VS Code → File → Open Folder → select that project folder.
3. In VS Code Terminal (PowerShell), run each command separately:

```powershell
cd D:\IOT\Smart-Waste-Management-Bin-Level-Detection-System
py -3.13 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

4. Browser should open at `http://localhost:8501`. If not, open that URL yourself.
5. Press **Save current readings to CSV** to build a local history. Use the download button to export readings.

> If Python 3.13 is unavailable, use `py -3 -m venv .venv`.

## Dashboard features
- Five sample bins with site/location labels
- Fill-level progress indicators and status colors
- Configurable almost-full threshold (default 80%)
- Distance, temperature, humidity demonstration fields
- Save/read CSV history and download CSV
- No hardware, MQTT broker, account, or API key needed for simulation

## ESP32 hardware option (not needed to run dashboard)
Components: ESP32 DevKit, HC-SR04, voltage divider for ECHO (5V → 3.3V), USB/regulated 5V supply.
- HC-SR04 VCC → 5V; GND → GND; TRIG → GPIO 5
- ECHO → GPIO 18 **through a voltage divider** (e.g. 1kΩ from ECHO to GPIO18 and 2kΩ from GPIO18 to GND; verify divider output)
- Sketch at `firmware/esp32_smart_bin.ino`
- Edit Wi-Fi and MQTT settings in sketch before flashing. Public MQTT broker is for demonstration only; avoid sensitive data and use a secured broker for deployments.

## Tests
```powershell
python -m pytest -q
```

## Calibration
Measure the internal bin depth (e.g. 30 cm). Fill% = `100 * (depth_cm - distance_cm) / depth_cm`, clamped to 0–100. Adjust alert threshold based on local collection needs. Ultrasonic readings can be inaccurate with irregular waste, moisture, and sensor angle.

## Screenshots for portfolio
Save screenshots in `screenshots/`:
1. `01-dashboard-overview.png` — top metrics and page title
2. `02-bin-status-cards.png` — all bin indicators
3. `03-almost-full-alert.png` — threshold and red alert bin
4. `04-sensor-table.png` — data table
5. `05-csv-export.png` — download button / CSV in Excel
6. `06-terminal-run.png` — successful Streamlit terminal

## Limitations
This is a prototype/simulation for learning and portfolio demonstration. It does not implement live MQTT reception, municipal routing, SMS/email dispatch, or real hardware telemetry. Firmware is provided as an integration starting point.
