"""
Probability Calibration & Reliability Diagnostics (Platt Scaling)
================================================================
Fits sigmoid calibration P(Y=1 | f(x)) = sigmoid(A * f(x) + B) using
out-of-fold cross-validation predictions.
Computes Brier Score and Expected Calibration Error (ECE).
"""

import numpy as np
import pandas as pd

class PlattCalibrator:
    """Performs Platt scaling to calibrate raw probability predictions using logistic regression on logits."""

    def __init__(self, max_iter: int = 150, lr: float = 0.05):
        """
        Initializes the PlattCalibrator.

        Args:
            max_iter (int): Maximum number of gradient descent iterations.
            lr (int): Learning rate for gradient descent.
        """
        self.max_iter = max_iter
        self.lr = lr
        self.a = 1.0
        self.b = 0.0

    def fit(self, probs: np.ndarray, y: np.ndarray) -> "PlattCalibrator":
        """
        Fits the scaling parameters A and B using gradient descent.

        Args:
            probs (np.ndarray): Raw uncalibrated probabilities.
            y (np.ndarray): Ground truth binary labels.

        Returns:
            PlattCalibrator: The fitted instance.
        """
        # Convert raw probabilities to log-odds (logits)
        eps = 1e-4
        p_clipped = np.clip(probs, eps, 1.0 - eps)
        logits = np.log(p_clipped / (1.0 - p_clipped))
        
        # Target optimization using gradient descent
        a, b = 1.0, 0.0
        n = len(y)
        for _ in range(self.max_iter):
            lin = a * logits + b
            p_cal = np.where(lin >= 0, 1.0 / (1.0 + np.exp(-lin)), np.exp(lin) / (1.0 + np.exp(lin)))
            err = p_cal - y
            
            da = np.mean(err * logits)
            db = np.mean(err)
            
            a -= self.lr * da
            b -= self.lr * db
            
        self.a = a
        self.b = b
        return self

    def predict_proba(self, probs: np.ndarray) -> np.ndarray:
        """
        Applies the fitted Platt scaling parameters to compute calibrated probabilities.

        Args:
            probs (np.ndarray): Raw uncalibrated probabilities.

        Returns:
            np.ndarray: Calibrated probabilities.
        """
        eps = 1e-4
        p_clipped = np.clip(probs, eps, 1.0 - eps)
        logits = np.log(p_clipped / (1.0 - p_clipped))
        lin = self.a * logits + self.b
        return np.where(lin >= 0, 1.0 / (1.0 + np.exp(-lin)), np.exp(lin) / (1.0 + np.exp(lin)))

def compute_calibration_metrics(y_true: np.ndarray, probs_raw: np.ndarray, probs_cal: np.ndarray) -> dict:
    """
    Computes calibration metrics including Brier score and Expected Calibration Error (ECE).

    Args:
        y_true (np.ndarray): Ground truth binary labels.
        probs_raw (np.ndarray): Raw uncalibrated probabilities.
        probs_cal (np.ndarray): Calibrated probabilities.

    Returns:
        dict: Dictionary containing raw and calibrated Brier scores, improvement percentage, and ECE values.
    """
    brier_raw = np.mean((probs_raw - y_true)**2)
    brier_cal = np.mean((probs_cal - y_true)**2)
    
    # Expected Calibration Error (ECE) across 10 bins
    bins = np.linspace(0, 1, 11)
    ece_raw, ece_cal = 0.0, 0.0
    
    for i in range(len(bins) - 1):
        # Raw
        mask_r = (probs_raw >= bins[i]) & (probs_raw < bins[i+1])
        if np.sum(mask_r) > 0:
            acc_r = np.mean(y_true[mask_r])
            conf_r = np.mean(probs_raw[mask_r])
            ece_raw += (np.sum(mask_r) / len(y_true)) * np.abs(acc_r - conf_r)
            
        # Calibrated
        mask_c = (probs_cal >= bins[i]) & (probs_cal < bins[i+1])
        if np.sum(mask_c) > 0:
            acc_c = np.mean(y_true[mask_c])
            conf_c = np.mean(probs_cal[mask_c])
            ece_cal += (np.sum(mask_c) / len(y_true)) * np.abs(acc_c - conf_c)
            
    brier_improvement = float(np.where(brier_raw > 0, (brier_raw - brier_cal) / brier_raw * 100, 0.0))
    return {
        "Brier Score (Raw)": round(brier_raw, 4),
        "Brier Score (Calibrated)": round(brier_cal, 4),
        "Brier Improvement (%)": round(brier_improvement, 2),
        "ECE (Raw)": round(ece_raw, 4),
        "ECE (Calibrated)": round(ece_cal, 4)
    }
