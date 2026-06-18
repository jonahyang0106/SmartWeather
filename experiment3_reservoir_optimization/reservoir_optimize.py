"""Seven-day reservoir dispatch optimization for Experiment 3."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).resolve().parents[1] / ".matplotlib_cache"))
os.environ.setdefault("XDG_CACHE_HOME", str(Path(__file__).resolve().parents[1] / ".cache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.optimize import linprog


SECONDS_PER_DAY = 86_400.0


@dataclass(frozen=True)
class ReservoirParams:
    initial_storage_m3: float = 500_000.0
    min_storage_m3: float = 100_000.0
    max_storage_m3: float = 1_000_000.0
    ecological_release_m3_s: float = 10.0
    max_release_m3_s: float = 100.0
    inflow_m3_s: tuple[float, ...] = (15, 12, 10, 8, 12, 15, 18)
    price_per_kwh: tuple[float, ...] = (0.08, 0.08, 0.08, 0.08, 0.10, 0.12, 0.10)


PARAMS = ReservoirParams()
BASE_DIR = Path(__file__).resolve().parent
SCHEDULE_PATH = BASE_DIR / "optimal_schedule.csv"
TRADEOFF_PATH = BASE_DIR / "tradeoff_analysis.png"
REPORT_PATH = BASE_DIR / "validation_report.txt"


def storage_trajectory(releases_m3_s: np.ndarray, params: ReservoirParams = PARAMS) -> np.ndarray:
    """Return storage at day 0 through day 7 using m3/s to m3/day conversion."""
    inflow = np.asarray(params.inflow_m3_s, dtype=float)
    releases = np.asarray(releases_m3_s, dtype=float)
    daily_delta = (inflow - releases) * SECONDS_PER_DAY
    return np.concatenate([[params.initial_storage_m3], params.initial_storage_m3 + np.cumsum(daily_delta)])


def revenue_score(releases_m3_s: np.ndarray, params: ReservoirParams = PARAMS) -> float:
    """Teaching-model revenue score based on release times price."""
    prices = np.asarray(params.price_per_kwh, dtype=float)
    releases = np.asarray(releases_m3_s, dtype=float)
    return float(np.sum(releases * prices))


def ecological_deficit(releases_m3_s: np.ndarray, params: ReservoirParams = PARAMS) -> float:
    releases = np.asarray(releases_m3_s, dtype=float)
    deficit = np.maximum(params.ecological_release_m3_s - releases, 0.0)
    return float(np.sum(deficit))


def _prefix_storage_inequalities(params: ReservoirParams = PARAMS) -> tuple[np.ndarray, np.ndarray]:
    """Return A_ub and b_ub for release-only storage constraints."""
    inflow = np.asarray(params.inflow_m3_s, dtype=float)
    rows: list[np.ndarray] = []
    bounds: list[float] = []
    for day in range(1, len(inflow) + 1):
        prefix = np.zeros(len(inflow))
        prefix[:day] = 1.0
        inflow_prefix = float(np.sum(inflow[:day]))

        # V_t >= V_min -> sum(q_i) <= sum(in_i) + (V0 - V_min) / dt
        rows.append(prefix.copy())
        bounds.append(inflow_prefix + (params.initial_storage_m3 - params.min_storage_m3) / SECONDS_PER_DAY)

        # V_t <= V_max -> sum(q_i) >= sum(in_i) - (V_max - V0) / dt
        rows.append(-prefix.copy())
        bounds.append(-(inflow_prefix - (params.max_storage_m3 - params.initial_storage_m3) / SECONDS_PER_DAY))
    return np.vstack(rows), np.asarray(bounds)


def solve_hard_ecology(params: ReservoirParams = PARAMS):
    """Optimize release revenue while enforcing Q_release >= Q_eco."""
    days = len(params.inflow_m3_s)
    prices = np.asarray(params.price_per_kwh, dtype=float)
    a_ub, b_ub = _prefix_storage_inequalities(params)
    result = linprog(
        c=-prices,
        A_ub=a_ub,
        b_ub=b_ub,
        bounds=[(params.ecological_release_m3_s, params.max_release_m3_s)] * days,
        method="highs",
    )
    if not result.success:
        raise RuntimeError(f"Hard ecology optimization failed: {result.message}")
    return result


def solve_soft_ecology_tradeoff(params: ReservoirParams = PARAMS) -> pd.DataFrame:
    """Create a non-degenerate teaching trade-off between storage preservation and ecology.

    The handout's release-based revenue and ecological minimum are aligned: larger releases both
    increase the simple revenue score and reduce ecological deficit. For trade-off visualization,
    this soft scenario relaxes the ecological lower bound and balances final storage preservation
    against ecological deficit. The hard-constraint solution remains the official schedule.
    """
    days = len(params.inflow_m3_s)
    records: list[dict[str, float]] = []
    weights = np.array([0.0, 0.02, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0])
    release_a_ub, release_b_ub = _prefix_storage_inequalities(params)
    zeros = np.zeros((release_a_ub.shape[0], days))
    a_ub = np.hstack([release_a_ub, zeros])
    b_ub = release_b_ub.copy()

    deficit_rows: list[np.ndarray] = []
    deficit_bounds: list[float] = []
    for day in range(days):
        # d_i >= Q_eco - q_i -> -q_i - d_i <= -Q_eco
        row = np.zeros(days * 2)
        row[day] = -1.0
        row[days + day] = -1.0
        deficit_rows.append(row)
        deficit_bounds.append(-params.ecological_release_m3_s)
    a_ub = np.vstack([a_ub, np.vstack(deficit_rows)])
    b_ub = np.concatenate([b_ub, np.asarray(deficit_bounds)])

    for deficit_weight in weights:
        objective = np.concatenate([np.ones(days), np.full(days, deficit_weight)])
        result = linprog(
            c=objective,
            A_ub=a_ub,
            b_ub=b_ub,
            bounds=[(0.0, params.max_release_m3_s)] * days + [(0.0, params.ecological_release_m3_s)] * days,
            method="highs",
        )
        if result.success:
            releases = result.x[:days]
            records.append(
                {
                    "deficit_weight": deficit_weight,
                    "revenue_score": revenue_score(releases, params),
                    "ecological_deficit_m3_s_days": ecological_deficit(releases, params),
                    "final_storage_m3": storage_trajectory(releases, params)[-1],
                }
            )
    return pd.DataFrame.from_records(records)


def validate_solution(releases_m3_s: np.ndarray, params: ReservoirParams = PARAMS) -> tuple[pd.DataFrame, str]:
    inflow = np.asarray(params.inflow_m3_s, dtype=float)
    prices = np.asarray(params.price_per_kwh, dtype=float)
    releases = np.asarray(releases_m3_s, dtype=float)
    storage = storage_trajectory(releases, params)
    expected_next = storage[:-1] + (inflow - releases) * SECONDS_PER_DAY
    balance_error = storage[1:] - expected_next

    schedule = pd.DataFrame(
        {
            "day": np.arange(1, len(releases) + 1),
            "inflow_m3_s": inflow,
            "release_m3_s": releases,
            "price_per_kwh": prices,
            "storage_start_m3": storage[:-1],
            "storage_end_m3": storage[1:],
            "daily_delta_m3": (inflow - releases) * SECONDS_PER_DAY,
            "revenue_score": releases * prices,
            "balance_error_m3": balance_error,
        }
    )

    checks = {
        "release_min_ok": bool(np.all(releases >= params.ecological_release_m3_s - 1e-6)),
        "release_max_ok": bool(np.all(releases <= params.max_release_m3_s + 1e-6)),
        "storage_min_ok": bool(np.all(storage >= params.min_storage_m3 - 1e-4)),
        "storage_max_ok": bool(np.all(storage <= params.max_storage_m3 + 1e-4)),
        "mass_balance_ok": bool(np.all(np.abs(balance_error) <= 1e-6)),
        "ecological_deficit": ecological_deficit(releases, params),
        "total_revenue_score": revenue_score(releases, params),
        "final_storage_m3": float(storage[-1]),
    }
    report_lines = [
        "Reservoir Optimization Validation Report",
        "========================================",
        f"Unit conversion: 1 day = {SECONDS_PER_DAY:.0f} seconds",
        f"Release bounds ok: {checks['release_min_ok']} and {checks['release_max_ok']}",
        f"Storage bounds ok: {checks['storage_min_ok']} and {checks['storage_max_ok']}",
        f"Mass balance ok: {checks['mass_balance_ok']}",
        f"Ecological deficit under hard constraint: {checks['ecological_deficit']:.6f} m3/s-days",
        f"Total teaching revenue score: {checks['total_revenue_score']:.6f}",
        f"Final storage: {checks['final_storage_m3']:.2f} m3",
        "",
        "Daily mass-balance errors (m3):",
        schedule[["day", "balance_error_m3"]].to_string(index=False),
    ]
    return schedule, "\n".join(report_lines) + "\n"


def plot_tradeoff(tradeoff: pd.DataFrame, output_path: Path = TRADEOFF_PATH) -> Path:
    fig, ax = plt.subplots(figsize=(7, 5), constrained_layout=True)
    scatter = ax.scatter(
        tradeoff["ecological_deficit_m3_s_days"],
        tradeoff["final_storage_m3"],
        c=tradeoff["deficit_weight"],
        cmap="viridis",
        s=70,
    )
    ax.set_title("Soft Ecology Trade-off: Deficit vs Final Storage")
    ax.set_xlabel("Ecological deficit (m3/s-days)")
    ax.set_ylabel("Final storage (m3)")
    ax.grid(True, alpha=0.3)
    cbar = fig.colorbar(scatter, ax=ax)
    cbar.set_label("Ecological deficit penalty weight")
    fig.savefig(output_path, dpi=180)
    plt.close(fig)
    return output_path


def main() -> None:
    result = solve_hard_ecology()
    releases = np.asarray(result.x, dtype=float)
    schedule, report = validate_solution(releases)
    tradeoff = solve_soft_ecology_tradeoff()

    schedule.to_csv(SCHEDULE_PATH, index=False)
    REPORT_PATH.write_text(report, encoding="utf-8")
    plot_tradeoff(tradeoff)

    print(f"Saved optimal schedule to {SCHEDULE_PATH}")
    print(f"Saved validation report to {REPORT_PATH}")
    print(f"Saved trade-off plot to {TRADEOFF_PATH}")
    print(report)


if __name__ == "__main__":
    main()
