"""
Sensor Interface Layer
Reads processed/filtered sensor streams from the FPGA (PL side) via the
PYNQ overlay. Falls back to a realistic simulator when no board is
connected, so you can build and demo the entire PS pipeline before your
teammate's bitstream is ready.
"""

import random
import time
from dataclasses import dataclass

from config import REGISTER_MAP

try:
    from pynq import Overlay
    PYNQ_AVAILABLE = True
except ImportError:
    PYNQ_AVAILABLE = False


@dataclass
class SensorReading:
    timestamp: float
    gas: bool
    flame: bool
    distance_cm: float
    temp_c: float
    humidity_pct: float
    accel_mag: float
    stationary_ms: float


class SensorInterface:
    def __init__(self, bitstream_path=None, simulate=None):
        self.simulate = (not PYNQ_AVAILABLE) if simulate is None else simulate
        if not self.simulate:
            self.overlay = Overlay(bitstream_path)
            self.overlay.download()
            # Adjust these names to match the IP block names your teammate
            # gives the blocks in Vivado (check overlay.ip_dict.keys()).
            self.gpio_ip = self.overlay.axi_gpio_0
            self.axi_lite = self.overlay.axi_sensor_fusion_0.mmio
        else:
            self._t = 0.0

    def read_raw(self) -> SensorReading:
        return self._simulate_reading() if self.simulate else self._read_hardware()

    def _read_hardware(self):
        gas = bool(self.gpio_ip.read(REGISTER_MAP["MQ2_GAS"]["channel"]))
        flame = bool(self.gpio_ip.read(REGISTER_MAP["FLAME"]["channel"]))
        dist_raw = self.axi_lite.read(REGISTER_MAP["ULTRASONIC_CM"]["offset"])
        temp_raw = self.axi_lite.read(REGISTER_MAP["TEMP_C"]["offset"])
        hum_raw = self.axi_lite.read(REGISTER_MAP["HUMIDITY"]["offset"])
        accel_raw = self.axi_lite.read(REGISTER_MAP["MPU_ACCEL_MAG"]["offset"])
        stat_raw = self.axi_lite.read(REGISTER_MAP["MPU_STATIONARY_MS"]["offset"])

        return SensorReading(
            timestamp=time.time(),
            gas=gas,
            flame=flame,
            distance_cm=dist_raw,
            temp_c=temp_raw / 10.0,
            humidity_pct=hum_raw / 10.0,
            accel_mag=accel_raw / 100.0,
            stationary_ms=stat_raw,
        )

    def _simulate_reading(self):
        """Generates realistic sensor data, including occasional hazard/fall
        events, so the whole pipeline + dashboard can be tested end to end."""
        self._t += 1
        gas = random.random() < 0.05
        flame = random.random() < 0.02
        distance = max(20, 300 - (self._t % 300) + random.uniform(-5, 5))
        temp = 28 + 12 * random.random()
        humidity = 50 + 35 * random.random()
        accel_mag = 1.0 + random.uniform(-0.05, 0.05)
        stationary_ms = random.uniform(0, 9000)

        if random.random() < 0.01:          # inject a fall event occasionally
            accel_mag = 3.5
            stationary_ms = 12000

        return SensorReading(
            timestamp=time.time(),
            gas=gas,
            flame=flame,
            distance_cm=distance,
            temp_c=temp,
            humidity_pct=humidity,
            accel_mag=accel_mag,
            stationary_ms=stationary_ms,
        )
