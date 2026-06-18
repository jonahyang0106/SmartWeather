"""DEM-based flood inundation analysis for Experiment 4."""

from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / ".matplotlib_cache"))
os.environ.setdefault("XDG_CACHE_HOME", str(Path(__file__).resolve().parents[1] / ".cache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


BASE_DIR = Path(__file__).resolve().parent
DEM_PATH = BASE_DIR / "dem_data.npy"
FLOOD_40_PATH = BASE_DIR / "flood_extent_40m.png"
FLOOD_50_PATH = BASE_DIR / "flood_extent_50m.png"
CURVE_PATH = BASE_DIR / "flood_curve.png"


def load_dem(filepath: str | Path | None = DEM_PATH, seed: int = 42) -> np.ndarray:
    """Load a DEM or generate a reproducible 100x100 synthetic terrain."""
    path = Path(filepath) if filepath is not None else None
    if path is not None and path.exists():
        return np.load(path)

    rng = np.random.default_rng(seed)
    x = np.linspace(0.0, 1.0, 100)
    y = np.linspace(0.0, 1.0, 100)
    xx, yy = np.meshgrid(x, y)
    slope = 30.0 + 35.0 * xx + 10.0 * yy
    basin = -8.0 * np.exp(-(((xx - 0.35) ** 2) + ((yy - 0.65) ** 2)) / 0.035)
    texture = rng.normal(0.0, 1.8, size=(100, 100))
    dem = np.clip(slope + basin + texture, 30.0, 80.0)

    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        np.save(path, dem)
    return dem


def calculate_flood(dem: np.ndarray, water_level: float) -> tuple[np.ndarray, np.ndarray, float]:
    """Calculate flooded cells, inundation depth, and flooded area percentage."""
    flooded_mask = dem < water_level
    depth = np.where(flooded_mask, water_level - dem, 0.0)
    percentage = float(flooded_mask.sum() / flooded_mask.size * 100.0)
    return flooded_mask, depth, percentage


def visualize_flood(dem: np.ndarray, water_level: float, output_path: Path) -> Path:
    flooded_mask, depth, percentage = calculate_flood(dem, water_level)

    fig, axes = plt.subplots(1, 3, figsize=(13, 4), constrained_layout=True)
    dem_image = axes[0].imshow(dem, cmap="gray")
    axes[0].set_title("Original DEM (m)")
    fig.colorbar(dem_image, ax=axes[0], fraction=0.046)

    axes[1].imshow(dem, cmap="gray")
    overlay = np.ma.masked_where(~flooded_mask, flooded_mask)
    axes[1].imshow(overlay, cmap="Blues", alpha=0.65)
    axes[1].set_title(f"Flood Extent at {water_level:.0f} m\n{percentage:.1f}% flooded")

    depth_image = axes[2].imshow(depth, cmap="Blues")
    axes[2].set_title("Inundation Depth (m)")
    fig.colorbar(depth_image, ax=axes[2], fraction=0.046)

    for ax in axes:
        ax.set_xticks([])
        ax.set_yticks([])

    fig.savefig(output_path, dpi=180)
    plt.close(fig)
    return output_path


def simulate_rising_water(dem: np.ndarray, levels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    percentages = np.array([calculate_flood(dem, level)[2] for level in levels])
    if np.any(np.diff(percentages) < -1e-9):
        raise ValueError("Flooded area percentage must be non-decreasing as water level rises.")
    return levels, percentages


def plot_flood_curve(dem: np.ndarray, output_path: Path = CURVE_PATH) -> Path:
    levels, percentages = simulate_rising_water(dem, np.arange(40.0, 51.0, 1.0))
    fig, ax = plt.subplots(figsize=(7, 5), constrained_layout=True)
    ax.plot(levels, percentages, marker="o", color="#1565c0")
    ax.set_title("Water Level vs Flooded Area")
    ax.set_xlabel("Water level (m)")
    ax.set_ylabel("Flooded area (%)")
    ax.set_ylim(0, 100)
    ax.grid(True, alpha=0.3)
    fig.savefig(output_path, dpi=180)
    plt.close(fig)
    return output_path


def validate_physics(dem: np.ndarray) -> str:
    below_mask, below_depth, below_percentage = calculate_flood(dem, float(np.min(dem) - 1.0))
    above_mask, above_depth, above_percentage = calculate_flood(dem, float(np.max(dem) + 1.0))
    level = 50.0
    _, depth, percentage = calculate_flood(dem, level)
    expected_max_depth = max(level - float(np.min(dem)), 0.0)
    _, percentages = simulate_rising_water(dem, np.arange(40.0, 51.0, 1.0))

    checks = {
        "below_min_area_zero": below_percentage == 0.0 and not below_mask.any() and below_depth.max() == 0.0,
        "above_max_area_full": above_percentage == 100.0 and above_mask.all(),
        "percentage_range_ok": 0.0 <= percentage <= 100.0,
        "max_depth_ok": np.isclose(float(depth.max()), expected_max_depth),
        "monotonic_area_ok": bool(np.all(np.diff(percentages) >= -1e-9)),
    }
    lines = ["Flood Inundation Physical Validation", "===================================="]
    lines.extend(f"{name}: {value}" for name, value in checks.items())
    lines.append(f"DEM min/max elevation: {dem.min():.2f} m / {dem.max():.2f} m")
    return "\n".join(lines)


def main() -> None:
    dem = load_dem()
    visualize_flood(dem, 40.0, FLOOD_40_PATH)
    visualize_flood(dem, 50.0, FLOOD_50_PATH)
    plot_flood_curve(dem)
    print(validate_physics(dem))
    print(f"Saved DEM to {DEM_PATH}")
    print(f"Saved flood maps to {FLOOD_40_PATH} and {FLOOD_50_PATH}")
    print(f"Saved flood curve to {CURVE_PATH}")


if __name__ == "__main__":
    main()
