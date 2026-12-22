import streamlit as st
import pandas as pd
import numpy as np
import json, time, random
from datetime import datetime, timedelta
from pathlib import Path

st.set_page_config(page_title="Smart Waste Management", page_icon="🗑️", layout="wide")
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
DATA_FILE = DATA_DIR / "bin_readings.csv"

st.title("🗑️ Smart Waste Management & Bin Level Detection")
st.caption("IoT prototype dashboard • simulated sensor readings for demonstration")

with st.sidebar:
    st.header("Controls")
    mode = st.radio("Data source", ["Simulation", "CSV history"])
    threshold = st.slider("Almost-full alert threshold (%)", 50, 95, 80)
    st.markdown("---")
    st.info("This portfolio-ready build runs without ESP32 hardware or cloud credentials.")

def generate_readings():
    now = datetime.now()
    rows = []
    configs = [("BIN-001", "Main Gate", 76), ("BIN-002", "Cafeteria", 91), ("BIN-003", "Library", 42),
               ("BIN-004", "Hostel Block", 67), ("BIN-005", "Sports Ground", 24)]
    for bin_id, location, base in configs:
        level = float(np.clip(base + random.uniform(-8, 8), 0, 100))
        distance = 30 * (1 - level / 100)
        rows.append({"timestamp": now, "bin_id": bin_id, "location": location, "level": round(level,1),
                     "distance_cm": round(distance,1), "temperature_c": round(random.uniform(24,37),1),
                     "humidity_pct": round(random.uniform(35,75),1)})
    return pd.DataFrame(rows)

if mode == "CSV history":
    if DATA_FILE.exists():
        df = pd.read_csv(DATA_FILE, parse_dates=["timestamp"])
        if df.empty:
            st.warning("CSV is empty. Switch to Simulation.")
            df = generate_readings()
    else:
        st.warning("No history CSV found yet. Showing demonstration readings.")
        df = generate_readings()
else:
    df = generate_readings()
    if st.button("💾 Save current readings to CSV"):
        old = pd.read_csv(DATA_FILE) if DATA_FILE.exists() else pd.DataFrame()
        combined = pd.concat([old, df], ignore_index=True)
        combined.to_csv(DATA_FILE, index=False)
        st.success(f"Saved {len(df)} readings to {DATA_FILE.name}")

df["status"] = np.where(df["level"] >= threshold, "ALERT", np.where(df["level"] >= 50, "WARNING", "NORMAL"))
alerts = df[df["level"] >= threshold]
c1,c2,c3,c4 = st.columns(4)
c1.metric("Bins monitored", len(df))
c2.metric("Almost full", len(alerts), delta="Requires pickup" if len(alerts) else "All below threshold")
c3.metric("Average fill level", f"{df['level'].mean():.1f}%")
c4.metric("Threshold", f"{threshold}%")

st.subheader("Bin status")
for _, row in df.iterrows():
    color = "🔴" if row["level"] >= threshold else ("🟡" if row["level"] >= 50 else "🟢")
    with st.container(border=True):
        a,b,c,d = st.columns([2,2,3,2])
        a.markdown(f"**{color} {row['bin_id']}**")
        a.caption(row["location"])
        b.metric("Fill level", f"{row['level']:.1f}%")
        c.progress(int(row["level"]), text=f"Estimated fill: {row['level']:.1f}%")
        d.metric("Distance", f"{row['distance_cm']:.1f} cm")
        if row["level"] >= threshold:
            st.warning(f"Pickup alert: {row['bin_id']} at {row['location']} is almost full.")

st.subheader("Fill level comparison")
chart = df.set_index("bin_id")["level"]
st.bar_chart(chart, y_label="Fill level (%)")
st.subheader("Sensor table")
st.dataframe(df, use_container_width=True, hide_index=True)

st.download_button("⬇️ Download readings CSV", df.to_csv(index=False).encode("utf-8"),
                   file_name="smart_bin_readings.csv", mime="text/csv")

with st.expander("How level is calculated"):
    st.latex(r"Fill\\ Level(\\%) = 100 \\times \\frac{Bin\\ Depth - Measured\\ Distance}{Bin\\ Depth}")
    st.write("Demo assumption: bin depth = 30 cm. Calibrate this value for a real bin. Readings here are simulated, not actual measurements.")
