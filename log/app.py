from datetime import datetime, timezone
from flask import Flask, jsonify, request
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

log_attempts_total = Counter("log_attempts_total", "Total number of log attempts", ["found"])

@app.post("/log")
def log_attempt():
    data = request.get_json(silent=True) or {}
    found = bool(data.get("found"))
    entry = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "hash_prefix": str(data.get("hash_prefix", ""))[:5],
        "found": found,
    }
    print(f"log: {entry}", flush=True)
    log_attempts_total.labels(found=found).inc()
    return jsonify({"status": "logged"}), 201

@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

@app.get("/health")
def health():
    return jsonify({"status": "ok"})
