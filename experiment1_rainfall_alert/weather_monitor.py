"""Streamlit rainfall monitor with OpenWeatherMap and demo data support."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests


API_URL = "https://api.openweathermap.org/data/2.5/weather"
BASE_DIR = Path(__file__).resolve().parent
DEMO_DATA_PATH = BASE_DIR / "sample_weather.json"
ALERT_LOG_PATH = BASE_DIR / "alert_log.txt"


def fetch_weather(city: str, api_key: str) -> dict[str, Any]:
    """Fetch current weather from OpenWeatherMap for a city."""
    if not api_key:
        raise ValueError("OpenWeatherMap API key is required for live mode.")

    response = requests.get(
        API_URL,
        params={"q": city, "appid": api_key, "units": "metric"},
        timeout=10,
    )
    response.raise_for_status()
    payload = response.json()
    if str(payload.get("cod", "200")) != "200":
        message = payload.get("message", "Unknown OpenWeatherMap error")
        raise RuntimeError(f"OpenWeatherMap error: {message}")
    return payload


def parse_rainfall_mm_per_hour(payload: dict[str, Any]) -> float:
    """Extract rainfall intensity in mm/h from OpenWeatherMap-style payloads."""
    rain = payload.get("rain") or {}
    if "1h" in rain:
        return max(float(rain["1h"]), 0.0)
    if "3h" in rain:
        return max(float(rain["3h"]) / 3.0, 0.0)
    return 0.0


def check_alert(rainfall_mm_per_hour: float) -> tuple[str, str, str]:
    """Return alert level, label, and display color."""
    if rainfall_mm_per_hour >= 20.0:
        return "Red", "Heavy - ALERT", "#c62828"
    if rainfall_mm_per_hour >= 10.0:
        return "Yellow", "Moderate", "#f9a825"
    return "Green", "Normal", "#2e7d32"


def log_alert(rainfall_mm_per_hour: float, level: str, city: str, path: Path = ALERT_LOG_PATH) -> None:
    """Append red rainfall alerts to a timestamped text log."""
    if level != "Red":
        return
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"{timestamp} | {city} | {level} | {rainfall_mm_per_hour:.2f} mm/h\n")


def load_demo_weather(case: str = "heavy") -> dict[str, Any]:
    """Load deterministic demo weather for offline testing and no-rain situations."""
    with DEMO_DATA_PATH.open("r", encoding="utf-8") as handle:
        demo_cases = json.load(handle)
    return demo_cases[case]


def _dashboard_history(current_rainfall: float) -> pd.DataFrame:
    timestamps = pd.date_range(end=pd.Timestamp.now(), periods=6, freq="5min")
    values = [0.0, 3.0, 8.0, 12.0, 18.0, current_rainfall]
    return pd.DataFrame({"time": timestamps, "rainfall_mm_h": values})


def main() -> None:
    import streamlit as st

    try:
        from streamlit_autorefresh import st_autorefresh
    except Exception:  # pragma: no cover - optional dashboard enhancement
        st_autorefresh = None

    st.set_page_config(page_title="Rainfall Monitor", layout="centered")
    st.title("Rainfall Monitor")

    if st_autorefresh:
        st_autorefresh(interval=5 * 60 * 1000, key="rainfall_monitor_refresh")

    with st.sidebar:
        city = st.text_input("City", value="Beijing")
        env_key = os.getenv("OPENWEATHER_API_KEY", "")
        api_key = st.text_input(
            "OpenWeatherMap API Key",
            value=env_key,
            type="password",
            help="Read from OPENWEATHER_API_KEY by default. Do not commit keys.",
        )
        mode = st.radio("Data source", ["Demo data", "Live API"], index=0)
        demo_case = st.selectbox("Demo rainfall case", ["normal", "moderate", "heavy", "three_hour"], index=2)

    error_message = None
    if mode == "Live API":
        try:
            payload = fetch_weather(city, api_key)
        except Exception as exc:
            error_message = f"Live API unavailable: {exc}. Falling back to demo data."
            payload = load_demo_weather(demo_case)
    else:
        payload = load_demo_weather(demo_case)

    display_city = payload.get("name") or city
    rainfall = parse_rainfall_mm_per_hour(payload)
    level, label, color = check_alert(rainfall)
    log_alert(rainfall, level, display_city)

    st.subheader(f"Rainfall Monitor - {display_city}")
    if error_message:
        st.warning(error_message)

    st.metric("Current rainfall intensity", f"{rainfall:.2f} mm/h")
    st.markdown(
        f"<div style='padding: 0.8rem; border-radius: 0.4rem; background:{color}; color:white;'>"
        f"<strong>{level}</strong>: {label}</div>",
        unsafe_allow_html=True,
    )

    weather_desc = (payload.get("weather") or [{}])[0].get("description", "not reported")
    main_data = payload.get("main") or {}
    st.write(
        {
            "weather": weather_desc,
            "temperature_c": main_data.get("temp"),
            "humidity_percent": main_data.get("humidity"),
        }
    )

    st.line_chart(_dashboard_history(rainfall), x="time", y="rainfall_mm_h")
    if level == "Red":
        st.error("Heavy rainfall alert triggered. Event logged to alert_log.txt.")
    else:
        st.info("No heavy rainfall alert at the current threshold.")


if __name__ == "__main__":
    main()
