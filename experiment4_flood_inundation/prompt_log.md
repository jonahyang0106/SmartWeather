# Prompt Log - Experiment 4 Flood Inundation

## User-Provided Task

The user asked Codex to implement the SmartWeather lab plan, with special attention to fixed random
seeds for DEM reproducibility and validation that flooded area is non-decreasing with water level.

## Codex Implementation Plan

- Generate a reproducible synthetic 100x100 DEM with `np.random.default_rng(42)`.
- Implement flood logic as `elevation < water_level`.
- Calculate depth as `max(water_level - elevation, 0)`.
- Generate flood maps at 40 m and 50 m plus a water-level curve from 40 m to 50 m.

## Issues Found During Implementation

- Random DEM generation must be seeded and saved as `dem_data.npy` so plots can be reproduced.
- The monotonicity check is essential because an accidental inverted comparison would look plausible
  in a single map but fail over rising water levels.

## Modification and Verification Record

- Added `flood_inundation.py`.
- Planned/generated outputs: `dem_data.npy`, `flood_extent_40m.png`, `flood_extent_50m.png`, and
  `flood_curve.png`.

No fabricated multi-turn AI conversation is recorded here; this log summarizes the actual Codex
implementation session.
