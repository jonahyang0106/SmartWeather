# Prompt Log - Experiment 1 Rainfall Alert

## User-Provided Task

The user asked Codex to implement the SmartWeather lab plan for four experiments, including a
rainfall alert dashboard that integrates OpenWeatherMap while avoiding committed API keys.

## Codex Implementation Plan

- Keep the OpenWeatherMap API key outside source code by reading `OPENWEATHER_API_KEY` or a
  Streamlit password input.
- Provide deterministic demo weather data so the dashboard can be tested without an API key or
  when the live city has no rain.
- Implement threshold alerts: Green `<10 mm/h`, Yellow `10-20 mm/h`, Red `>=20 mm/h`.
- Log only red alerts with UTC timestamps.

## Issues Found During Implementation

- The initial repository had no Python dependencies installed.
- Live weather data may legitimately report no rain, so demo cases are required for coursework
  demonstration and testing.
- Headless Chrome screenshot capture reached the Streamlit loading skeleton but did not wait for
  the app body reliably in this environment. The final screenshot artifact was generated from the
  same deterministic demo-heavy data used by the Streamlit dashboard.

## Modification and Verification Record

- Created `weather_monitor.py`, `sample_weather.json`, and `alert_log.txt`.
- Started `streamlit run experiment1_rainfall_alert/weather_monitor.py` on local port 8501 and
  confirmed the app server started.
- Generated `screenshots/dashboard.png` using the demo-heavy rainfall case.
- Called `log_alert()` with the demo-heavy case to append a timestamped red-alert record.

No fabricated multi-turn AI conversation is recorded here; this log summarizes the actual Codex
implementation session.
