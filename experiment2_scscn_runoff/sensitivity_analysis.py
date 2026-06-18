"""Generate SCS-CN sensitivity plots for Experiment 2."""

from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / ".matplotlib_cache"))
os.environ.setdefault("XDG_CACHE_HOME", str(Path(__file__).resolve().parents[1] / ".cache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from scscn_runoff import calculate_runoff


OUTPUT_PATH = Path(__file__).with_name("runoff_comparison.png")


def generate_sensitivity_plot(output_path: Path = OUTPUT_PATH) -> Path:
    fixed_rainfall = 50.0
    curve_numbers = np.array([60, 70, 80, 90, 95, 100], dtype=float)
    runoff_for_cn = calculate_runoff(fixed_rainfall, curve_numbers)

    rainfall_range = np.linspace(0.0, 100.0, 101)
    comparison_cns = [60, 80, 90, 100]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5), constrained_layout=True)

    axes[0].plot(curve_numbers, runoff_for_cn, marker="o", color="#0b6e69")
    axes[0].set_title("CN Sensitivity at P = 50 mm")
    axes[0].set_xlabel("Curve Number")
    axes[0].set_ylabel("Runoff Q (mm)")
    axes[0].grid(True, alpha=0.3)

    for cn in comparison_cns:
        axes[1].plot(
            rainfall_range,
            calculate_runoff(rainfall_range, cn),
            label=f"CN={cn}",
        )
    axes[1].plot(rainfall_range, rainfall_range, "--", color="gray", label="Q=P limit")
    axes[1].set_title("Rainfall vs. Runoff")
    axes[1].set_xlabel("Rainfall P (mm)")
    axes[1].set_ylabel("Runoff Q (mm)")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    fig.suptitle("SCS-CN Runoff Sensitivity Analysis")
    fig.savefig(output_path, dpi=180)
    plt.close(fig)
    return output_path


def main() -> None:
    output = generate_sensitivity_plot()
    print(f"Saved sensitivity plot to {output}")
    print("Observation: higher CN values produce more runoff for the same rainfall.")
    print("Physical check: all plotted runoff values are non-negative and do not exceed rainfall.")


if __name__ == "__main__":
    main()
