"""
Logging layer: timestamped CSV + JSON-lines logs for post-incident review
and for showing judges a clean audit trail (traceability = strong demo point).
"""

import csv
import json
import os
from datetime import datetime

LOG_DIR = "logs"
CSV_PATH = os.path.join(LOG_DIR, "deepsafe_log.csv")
JSON_PATH = os.path.join(LOG_DIR, "deepsafe_events.jsonl")

FIELDS = ["timestamp", "risk_level", "score", "gas", "flame",
          "distance_cm", "temp_c", "humidity_pct", "accel_mag",
          "stationary_ms", "alerts"]


class EventLogger:
    def __init__(self):
        os.makedirs(LOG_DIR, exist_ok=True)
        new_file = not os.path.exists(CSV_PATH)
        self.csv_file = open(CSV_PATH, "a", newline="")
        self.csv_writer = csv.DictWriter(self.csv_file, fieldnames=FIELDS)
        if new_file:
            self.csv_writer.writeheader()

    def log(self, fusion_result: dict):
        row = {
            "timestamp": datetime.fromtimestamp(fusion_result["timestamp"]).isoformat(),
            "risk_level": fusion_result["risk_level"],
            "score": fusion_result["score"],
            **fusion_result["raw"],
            "alerts": ";".join(fusion_result["alerts"]),
        }
        self.csv_writer.writerow(row)
        self.csv_file.flush()

        with open(JSON_PATH, "a") as f:
            f.write(json.dumps(fusion_result) + "\n")

    def close(self):
        self.csv_file.close()
