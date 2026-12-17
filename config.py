"""
DeepSafe Configuration
Register map (from your teammate's PL/AXI design) and all thresholds/weights.
"""

# ---- AXI Register / GPIO Map ----
# Update offsets/channels once your teammate's overlay (.bit/.hwh) is generated.
REGISTER_MAP = {
    "MQ2_GAS":           {"type": "gpio", "channel": 0},       # digital: 1 = gas detected
    "FLAME":             {"type": "gpio", "channel": 1},       # digital: 1 = flame detected
    "ULTRASONIC_CM":     {"type": "axi_lite", "offset": 0x00}, # distance in cm (uint16)
    "TEMP_C":            {"type": "axi_lite", "offset": 0x04}, # temp *10 (int16)
    "HUMIDITY":          {"type": "axi_lite", "offset": 0x08}, # RH% *10 (uint16)
    "MPU_ACCEL_MAG":     {"type": "axi_lite", "offset": 0x0C}, # accel magnitude *100
    "MPU_STATIONARY_MS": {"type": "axi_lite", "offset": 0x10}, # ms since last motion
}

# Below this depth (cm), worker is considered inside the manhole/confined space
UNDERGROUND_DEPTH_THRESHOLD_CM = 150

# Risk weights (per problem statement)
RISK_WEIGHTS = {
    "gas": 4,
    "flame": 5,
    "temp": 2,
    "humidity": 1,
    "underground": 2,
    "fall": 6,
}

# (low, high, label) inclusive ranges
RISK_LEVELS = [
    (9, float("inf"), "CRITICAL"),
    (6, 8, "DANGER"),
    (3, 5, "WARNING"),
    (0, 2, "NORMAL"),
]

FALL_STATIONARY_MS_THRESHOLD = 10_000  # 10s no movement after a fall spike
TEMP_HIGH_C = 40.0
HUMIDITY_HIGH_PCT = 80.0

SAMPLE_INTERVAL_S = 0.5     # pipeline tick rate
ANOMALY_WINDOW = 20         # rolling window (samples) for z-score
ANOMALY_Z_THRESHOLD = 2.5   # |z| beyond this = anomalous
