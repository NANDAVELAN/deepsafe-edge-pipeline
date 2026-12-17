"""
Sensor Fusion + Risk Scoring Engine
Implements the exact rule-based fusion logic and weighted risk scoring
from your problem statement. Deterministic and explainable: every alert
and score component can be traced to a specific rule/reading.
"""

from config import (
    RISK_WEIGHTS,
    RISK_LEVELS,
    UNDERGROUND_DEPTH_THRESHOLD_CM,
    FALL_STATIONARY_MS_THRESHOLD,
    TEMP_HIGH_C,
    HUMIDITY_HIGH_PCT,
)


def classify_risk(score: int) -> str:
    for low, high, label in RISK_LEVELS:
        if low <= score <= high:
            return label
    return "UNKNOWN"


def fuse(reading, anomalies: dict) -> dict:
    underground = reading.distance_cm <= UNDERGROUND_DEPTH_THRESHOLD_CM
    fall_spike = anomalies["accel_mag"]["anomaly"] and reading.accel_mag > 2.0
    no_movement = reading.stationary_ms >= FALL_STATIONARY_MS_THRESHOLD
    fall_detected = fall_spike and no_movement
    temp_high = reading.temp_c > TEMP_HIGH_C
    humidity_high = reading.humidity_pct > HUMIDITY_HIGH_PCT

    score = 0
    reasons = []

    if reading.gas:
        score += RISK_WEIGHTS["gas"]
        reasons.append("Gas detected (+4)")
    if reading.flame:
        score += RISK_WEIGHTS["flame"]
        reasons.append("Flame detected (+5)")
    if temp_high:
        score += RISK_WEIGHTS["temp"]
        reasons.append("Temperature > 40C (+2)")
    if humidity_high:
        score += RISK_WEIGHTS["humidity"]
        reasons.append("Humidity > 80% (+1)")
    if underground:
        score += RISK_WEIGHTS["underground"]
        reasons.append("Worker underground (+2)")
    if fall_detected:
        score += RISK_WEIGHTS["fall"]
        reasons.append("Fall detected + no movement 10s (+6)")

    risk_level = classify_risk(score)

    alerts = []
    if reading.gas and underground:
        alerts.append("HAZARD_WARNING")
    if reading.gas and reading.flame:
        alerts.append("FIRE_ALERT")
    if temp_high and humidity_high and underground:
        alerts.append("HEAT_STRESS")
    if fall_detected:
        alerts.append("EMERGENCY_FALL")
    if reading.gas and reading.flame and fall_detected and underground:
        alerts.append("CRITICAL_EMERGENCY")

    return {
        "timestamp": reading.timestamp,
        "underground": underground,
        "fall_detected": fall_detected,
        "score": score,
        "risk_level": risk_level,
        "reasons": reasons,
        "alerts": alerts,
        "anomalies": anomalies,
        "raw": {
            "gas": reading.gas,
            "flame": reading.flame,
            "distance_cm": round(reading.distance_cm, 1),
            "temp_c": round(reading.temp_c, 1),
            "humidity_pct": round(reading.humidity_pct, 1),
            "accel_mag": round(reading.accel_mag, 2),
            "stationary_ms": round(reading.stationary_ms, 0),
        },
    }
