"""
Real-time dashboard: Flask + Chart.js.
Serves the latest risk status and recent score history as JSON; the
frontend polls every second. Runs in a background thread from main.py.
"""

from collections import deque
from flask import Flask, jsonify, render_template_string

app = Flask(__name__)
HISTORY = deque(maxlen=100)
STATE = {"latest": None}

PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>DeepSafe Dashboard</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js"></script>
<style>
  body { font-family: system-ui, sans-serif; background:#0f1115; color:#eee; margin:0; padding:20px;}
  h1 { color:#4fc3f7; }
  .grid { display:grid; grid-template-columns: repeat(auto-fit, minmax(160px,1fr)); gap:14px; margin-bottom:20px;}
  .card { background:#1a1d24; border-radius:10px; padding:14px; text-align:center; }
  .card .val { font-size:1.6em; font-weight:bold; }
  .risk-NORMAL { color:#4caf50; }
  .risk-WARNING { color:#ffca28; }
  .risk-DANGER { color:#ff9800; }
  .risk-CRITICAL { color:#f44336; }
  .alerts { background:#2a1518; border:1px solid #f44336; border-radius:8px; padding:10px; margin-bottom:16px; min-height:20px;}
  canvas { background:#1a1d24; border-radius:10px; padding:10px; }
</style>
</head>
<body>
<h1>DeepSafe — Edge AI Safety Co-Processor</h1>
<div class="grid" id="cards"></div>
<div class="alerts" id="alerts">No active alerts</div>
<canvas id="scoreChart" height="90"></canvas>

<script>
const ctx = document.getElementById('scoreChart');
const chart = new Chart(ctx, {
  type: 'line',
  data: { labels: [], datasets: [{ label: 'Risk Score', data: [], borderColor:'#4fc3f7', tension:0.3 }] },
  options: { animation:false, scales:{ y:{ min:0, max:15 } } }
});

async function poll() {
  const res = await fetch('/api/status');
  const data = await res.json();
  if (!data.latest) return;
  const r = data.latest;

  document.getElementById('cards').innerHTML = `
    <div class="card"><div>Risk Level</div><div class="val risk-${r.risk_level}">${r.risk_level}</div></div>
    <div class="card"><div>Score</div><div class="val">${r.score}</div></div>
    <div class="card"><div>Gas</div><div class="val">${r.raw.gas ? 'YES' : 'no'}</div></div>
    <div class="card"><div>Flame</div><div class="val">${r.raw.flame ? 'YES' : 'no'}</div></div>
    <div class="card"><div>Depth (cm)</div><div class="val">${r.raw.distance_cm}</div></div>
    <div class="card"><div>Temp (C)</div><div class="val">${r.raw.temp_c}</div></div>
    <div class="card"><div>Humidity (%)</div><div class="val">${r.raw.humidity_pct}</div></div>
  `;

  document.getElementById('alerts').innerHTML =
    r.alerts.length ? ('ACTIVE: ' + r.alerts.join(', ')) : 'No active alerts';

  chart.data.labels = data.history.map((_, i) => i);
  chart.data.datasets[0].data = data.history.map(h => h.score);
  chart.update();
}
setInterval(poll, 1000);
poll();
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(PAGE)


@app.route("/api/status")
def status():
    return jsonify({"latest": STATE["latest"], "history": list(HISTORY)})


def push_update(result: dict):
    STATE["latest"] = result
    HISTORY.append(result)


def run_server():
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
