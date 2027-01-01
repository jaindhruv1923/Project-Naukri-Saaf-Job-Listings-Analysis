"""
Unit Tests for Platt Probability Calibration and Calibration Metrics
"""

import pytest
import numpy as np
from src.models.calibration import PlattCalibrator, compute_calibration_metrics

def test_platt_calibrator_bounds_and_monotonicity():
    y_raw = np.array([0.05, 0.15, 0.35, 0.65, 0.85, 0.95])
    y_true = np.array([0, 0, 0, 1, 1, 1])
    
    calibrator = PlattCalibrator()
    calibrator.fit(y_raw, y_true)
    
    cal_probs = calibrator.predict_proba(y_raw)
    
    assert cal_probs is not None
    assert isinstance(cal_probs, np.ndarray)
    assert cal_probs.shape == y_raw.shape
    assert np.all(np.isfinite(cal_probs))
    
    # 1. Bounds check: all in [0, 1]
    assert np.all(cal_probs >= 0.0)
    assert np.all(cal_probs <= 1.0)
    
    # 2. Monotonicity: higher raw risk produces higher calibrated risk
    assert np.all(np.diff(cal_probs) >= 0)

def test_calibration_metrics_brier_and_ece():
    y_true = np.array([0, 0, 1, 1])
    y_raw = np.array([0.1, 0.2, 0.8, 0.9])
    y_cal = np.array([0.05, 0.1, 0.9, 0.95])
    
    metrics = compute_calibration_metrics(y_true, y_raw, y_cal)
    
    assert isinstance(metrics, dict)
    required_keys = [
        "Brier Score (Raw)",
        "Brier Score (Calibrated)",
        "ECE (Raw)",
        "ECE (Calibrated)",
    ]
    for key in required_keys:
        assert key in metrics
        assert isinstance(metrics[key], (float, int, np.number))
        assert np.isfinite(metrics[key])
        
    assert metrics["Brier Score (Calibrated)"] < metrics["Brier Score (Raw)"]
