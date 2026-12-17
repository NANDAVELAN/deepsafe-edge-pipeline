# DeepSafe: Edge Safety Pipeline

The Python side of DeepSafe, a hackathon project that watches over workers in confined spaces such as manholes and tunnels. It reads sensor values, detects anomalies, scores the risk and shows it on a live dashboard.

It is designed for the ARM cores of a PYNQ-Z2 (Zynq-7020). The FPGA side (Verilog sensor interfaces, filters and a tiny neural network) is in the [team repository](https://github.com/omsharma-18/RoboChipX-Hackathon---Team-Hazard-Hunters).

## Try it without hardware

```bash
pip install -r requirements.txt
python main.py
```

Open http://localhost:5000. A built-in simulator generates readings and occasionally injects gas, flame and fall events.

## How it works

```mermaid
flowchart LR
    A[FPGA registers<br/>or simulator] --> B[Sensor interface]
    B --> C[Anomaly detection]
    C --> D[Fusion and risk score]
    D --> E[CSV and JSONL logs]
    D --> F[Flask dashboard]
```

- **Anomaly detection:** a rolling z-score over the last 20 samples for temperature, humidity, distance and acceleration.
- **Risk score:** fixed weights, so every score lists the reasons behind it.

| Condition | Points |
|---|---|
| Fall, then 10 s without movement | 6 |
| Flame | 5 |
| Gas | 4 |
| Temperature above 40 °C | 2 |
| Worker underground | 2 |
| Humidity above 80% | 1 |

| Score | Level |
|---|---|
| 0 to 2 | NORMAL |
| 3 to 5 | WARNING |
| 6 to 8 | DANGER |
| 9 or more | CRITICAL |

## Run on a PYNQ-Z2

1. Copy the `.bit` and `.hwh` files next to these scripts.
2. Match the IP block names in `sensor_interface.py` and the offsets in `config.py` to your overlay. `overlay.ip_dict.keys()` lists the real names.
3. Run `python main.py --bitstream deepsafe.bit`.

## Files

| File | Role |
|---|---|
| `config.py` | Register map, thresholds and weights |
| `sensor_interface.py` | Reads the FPGA or the simulator |
| `anomaly_detection.py` | Rolling z-score |
| `fusion_engine.py` | Hazard rules and risk score |
| `logger.py` | CSV and JSONL logs |
| `dashboard.py` | Flask and Chart.js dashboard |
| `main.py` | Runs the loop |

## Limitations

- The register map and IP names are placeholders until they are matched to the final bitstream.
- The dashboard has no login and listens on all network interfaces.
- This is a hackathon prototype, not certified safety equipment.
