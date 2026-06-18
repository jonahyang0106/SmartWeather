# SmartWeather Lab Series

This repository contains four AI-Augmented Software Engineering / Smart Water Lab experiments.
Each experiment is isolated in its own directory and can be run independently after installing
the Python dependencies.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The system Python on this machine is 3.14.5. If scientific packages are unavailable for that
version, use Python 3.10, 3.11, or 3.12 for the virtual environment.

## Experiment 1: Rainfall Alert

Run with real OpenWeatherMap data:

```bash
export OPENWEATHER_API_KEY="your_key_here"
streamlit run experiment1_rainfall_alert/weather_monitor.py
```

Run without an API key by selecting demo mode in the sidebar. The API key must never be written
into source code, prompt logs, or Git history.

## Experiment 2: SCS-CN Runoff

```bash
pytest experiment2_scscn_runoff/test_scscn.py -v
python experiment2_scscn_runoff/sensitivity_analysis.py
```

## Experiment 3: Reservoir Optimization

```bash
python experiment3_reservoir_optimization/reservoir_optimize.py
```

This generates `optimal_schedule.csv`, `tradeoff_analysis.png`, and
`validation_report.txt`.

## Experiment 4: Flood Inundation

```bash
python experiment4_flood_inundation/flood_inundation.py
```

The DEM uses a fixed random seed, so `dem_data.npy` and the generated figures are reproducible.

## Full Verification

```bash
pytest -v
python experiment2_scscn_runoff/sensitivity_analysis.py
python experiment3_reservoir_optimization/reservoir_optimize.py
python experiment4_flood_inundation/flood_inundation.py
```

Before pushing, inspect the working tree and confirm no API key or `.env` file is staged:

```bash
git status --short
grep -R "appid\|OPENWEATHER\|api_key\|your_api_key" .
```
