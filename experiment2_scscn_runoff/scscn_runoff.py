"""SCS-CN runoff calculation utilities."""

from __future__ import annotations

import numpy as np


def _return_scalar_if_scalar(value, rainfall_mm, curve_number):
    if np.isscalar(rainfall_mm) and np.isscalar(curve_number):
        return float(np.asarray(value))
    return value


def calculate_runoff(rainfall_mm, curve_number):
    """Calculate direct runoff depth with the SCS-CN method.

    Parameters
    ----------
    rainfall_mm:
        Rainfall depth P in millimeters. Scalars and NumPy-compatible arrays
        are supported.
    curve_number:
        Curve Number CN. Values at and below 0 infiltrate all water. Values at
        and above 100 are treated as impervious and return Q=P.

    Returns
    -------
    float or numpy.ndarray
        Runoff depth Q in millimeters, clipped so 0 <= Q <= P.
    """
    rainfall, cn = np.broadcast_arrays(
        np.asarray(rainfall_mm, dtype=float),
        np.asarray(curve_number, dtype=float),
    )
    rainfall = np.maximum(rainfall, 0.0)
    runoff = np.zeros_like(rainfall, dtype=float)

    impervious = cn >= 100.0
    runoff = np.where(impervious, rainfall, runoff)

    valid = (cn > 0.0) & (cn < 100.0)
    if np.any(valid):
        retention = (25400.0 / cn[valid]) - 254.0
        initial_abstraction = 0.2 * retention
        effective_rainfall = rainfall[valid] - initial_abstraction
        valid_runoff = np.where(
            effective_rainfall > 0.0,
            (effective_rainfall**2) / (effective_rainfall + retention),
            0.0,
        )
        runoff[valid] = valid_runoff

    runoff = np.clip(runoff, 0.0, rainfall)
    return _return_scalar_if_scalar(runoff, rainfall_mm, curve_number)
