"""
Edge AI - Anomaly Detection
Lightweight rolling mean/std + z-score anomaly detection per sensor channel.
Fully explainable: every flag traces back to a specific statistic crossing
a specific threshold -- exactly what you want for judge Q&A on "explainable AI".
"""

from collections import deque
from config import ANOMALY_WINDOW, ANOMALY_Z_THRESHOLD


class RollingZScore:
    def __init__(self, window=ANOMALY_WINDOW):
        self.window = window
        self.buffer = deque(maxlen=window)

    def mean(self):
        return sum(self.buffer) / len(self.buffer) if self.buffer else 0.0

    def std(self):
        if len(self.buffer) < 2:
            return 0.0
        m = self.mean()
        var = sum((x - m) ** 2 for x in self.buffer) / (len(self.buffer) - 1)
        return var ** 0.5

    def is_anomaly(self, value: float, threshold=ANOMALY_Z_THRESHOLD):
        s = self.std()
        z = 0.0 if s == 0 else (value - self.mean()) / s
        self.buffer.append(value)
        return abs(z) >= threshold, z


class AnomalyDetector:
    """Runs independent rolling z-score trackers per channel and reports
    which channels are anomalous, plus the z-score for explainability."""

    def __init__(self):
        self.trackers = {
            "temp_c": RollingZScore(),
            "humidity_pct": RollingZScore(),
            "distance_cm": RollingZScore(),
            "accel_mag": RollingZScore(),
        }

    def evaluate(self, reading) -> dict:
        result = {}
        for field, tracker in self.trackers.items():
            value = getattr(reading, field)
            is_anom, z = tracker.is_anomaly(value)
            result[field] = {"value": value, "z_score": round(z, 2), "anomaly": is_anom}
        return result
