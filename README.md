# SmartWeather Lab Series

SmartWeather is a compact collection of four AI-Augmented Software Engineering / Smart Water Lab
experiments. The repository focuses on practical hydrology workflows: rainfall alerting, SCS-CN
runoff estimation, reservoir dispatch optimization, and DEM-based flood inundation analysis.

Each experiment lives in its own directory and includes runnable Python code, generated coursework
artifacts, and an honest `prompt_log.md` describing how the implementation was planned and verified.

## Repository Layout

```text
SmartWeather/
├── experiment1_rainfall_alert/
│   ├── weather_monitor.py
│   ├── sample_weather.json
│   ├── alert_log.txt
│   ├── prompt_log.md
│   └── screenshots/dashboard.png
├── experiment2_scscn_runoff/
│   ├── scscn_runoff.py
│   ├── sensitivity_analysis.py
│   ├── test_scscn.py
│   ├── runoff_comparison.png
│   └── prompt_log.md
├── experiment3_reservoir_optimization/
│   ├── reservoir_optimize.py
│   ├── optimal_schedule.csv
│   ├── tradeoff_analysis.png
│   ├── validation_report.txt
│   └── prompt_log.md
├── experiment4_flood_inundation/
│   ├── flood_inundation.py
│   ├── dem_data.npy
│   ├── flood_extent_40m.png
│   ├── flood_extent_50m.png
│   ├── flood_curve.png
│   └── prompt_log.md
├── requirements.txt
└── README.md
```

The original Word experiment manuals are intentionally not stored in the repository. The submitted
files are the implementation code, verification outputs, figures, reports, and prompt logs.

## Environment Setup

Use an isolated Python environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The project was verified with Python 3.14.5 in a local virtual environment. If scientific packages
are not available for your Python version, use Python 3.10, 3.11, or 3.12.

## Experiment 1: Rainfall Alert Dashboard

`experiment1_rainfall_alert/weather_monitor.py` implements a Streamlit rainfall dashboard with:

- OpenWeatherMap current-weather integration
- secure API key handling through `OPENWEATHER_API_KEY` or a password input
- demo/mock data for offline testing and no-rain conditions
- threshold alerts: Green `<10 mm/h`, Yellow `10-20 mm/h`, Red `>=20 mm/h`
- timestamped red-alert logging in `alert_log.txt`

Run with live OpenWeatherMap data:

```bash
export OPENWEATHER_API_KEY="your_key_here"
streamlit run experiment1_rainfall_alert/weather_monitor.py
```

Run without an API key by selecting demo data in the sidebar. Never commit API keys, `.env` files,
or Streamlit secrets files.

## Experiment 2: SCS-CN Runoff

`experiment2_scscn_runoff/scscn_runoff.py` implements the SCS-CN formula:

```text
S = 25400 / CN - 254
Ia = 0.2S
Q = (P - Ia)^2 / (P - Ia + S), when P > Ia
Q = 0, when P <= Ia
```

The implementation explicitly handles:

- `CN <= 0`: all water infiltrates, `Q = 0`
- `CN >= 100`: impervious surface, `Q = P`
- `P <= Ia`: no runoff
- `0 <= Q <= P` for scalar and NumPy array inputs

Run tests and generate the sensitivity figure:

```bash
pytest experiment2_scscn_runoff/test_scscn.py -v
python experiment2_scscn_runoff/sensitivity_analysis.py
```

Output: `experiment2_scscn_runoff/runoff_comparison.png`.

## Experiment 3: Reservoir Optimization

`experiment3_reservoir_optimization/reservoir_optimize.py` solves a seven-day reservoir dispatch
problem with:

- seven daily release decision variables in `m3/s`
- hard ecological release bounds
- storage bounds
- strict daily water-balance validation using `86400 seconds/day`
- a soft-ecology trade-off analysis for visualization

Run:

```bash
python experiment3_reservoir_optimization/reservoir_optimize.py
```

Outputs:

- `optimal_schedule.csv`
- `tradeoff_analysis.png`
- `validation_report.txt`

The validation report checks release bounds, storage bounds, ecological deficit, and day-by-day
mass-balance error.

## Experiment 4: Flood Inundation

`experiment4_flood_inundation/flood_inundation.py` performs DEM-based flood analysis:

- generates or loads a reproducible 100x100 synthetic DEM
- uses fixed random seed `42`
- defines flooded cells as `elevation < water_level`
- calculates inundation depth and flooded area percentage
- verifies flooded area is non-decreasing as water level rises

Run:

```bash
python experiment4_flood_inundation/flood_inundation.py
```

Outputs:

- `dem_data.npy`
- `flood_extent_40m.png`
- `flood_extent_50m.png`
- `flood_curve.png`

## Full Verification

Run the complete local check:

```bash
pytest -v
python experiment2_scscn_runoff/sensitivity_analysis.py
python experiment3_reservoir_optimization/reservoir_optimize.py
python experiment4_flood_inundation/flood_inundation.py
```

Before pushing, inspect the working tree and do a quick secret check:

```bash
git status --short
grep -R "appid\|OPENWEATHER\|api_key\|your_api_key" . \
  --exclude-dir=.git \
  --exclude-dir=.venv \
  --exclude-dir=.pytest_cache
```

The grep command may match variable names and placeholder text. It should not reveal a real API key.

## Notes on Generated Files

Generated figures, CSV reports, text validation reports, and `dem_data.npy` are intentionally kept
in Git because they are required coursework deliverables. Runtime caches, virtual environments,
Python bytecode, and local secrets are ignored by `.gitignore`.
