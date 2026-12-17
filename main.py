"""
DeepSafe main loop.
Orchestrates: sensor read -> anomaly detection -> fusion -> risk scoring
-> logging -> dashboard update.

Run (no hardware needed, uses the built-in simulator):
    python main.py

Run against real PYNQ-Z2 hardware:
    python main.py --bitstream deepsafe.bit
"""

import argparse
import threading
import time

import dashboard
from anomaly_detection import AnomalyDetector
from config import SAMPLE_INTERVAL_S
from fusion_engine import fuse
from logger import EventLogger
from sensor_interface import SensorInterface


def run_pipeline(bitstream=None):
    sensors = SensorInterface(bitstream_path=bitstream, simulate=(bitstream is None))
    detector = AnomalyDetector()
    logger = EventLogger()

    print("[DeepSafe] Pipeline started. Ctrl+C to stop. Dashboard: http://localhost:5000")
    try:
        while True:
            reading = sensors.read_raw()
            anomalies = detector.evaluate(reading)
            result = fuse(reading, anomalies)

            logger.log(result)
            dashboard.push_update(result)

            status = f"[{result['risk_level']:8s}] score={result['score']:2d}"
            if result["alerts"]:
                status += f"  ALERTS: {', '.join(result['alerts'])}"
            print(status)

            time.sleep(SAMPLE_INTERVAL_S)
    except KeyboardInterrupt:
        print("\n[DeepSafe] Stopping...")
    finally:
        logger.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bitstream", default=None, help="Path to .bit file (omit to run the simulator)")
    parser.add_argument("--no-dashboard", action="store_true")
    args = parser.parse_args()

    if not args.no_dashboard:
        threading.Thread(target=dashboard.run_server, daemon=True).start()

    run_pipeline(bitstream=args.bitstream)
