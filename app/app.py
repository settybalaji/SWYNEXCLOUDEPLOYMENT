import os, time, logging
from flask import Flask, jsonify, request

app = Flask(__name__)
START = time.time()
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
VERSION = os.getenv("APP_VERSION", "1.0.0")
COUNTER = {"requests": 0}

@app.before_request
def count():
    COUNTER["requests"] += 1
    app.logger.info("%s %s", request.method, request.path)

@app.route("/")
def home():
    return ("<h1>Cloud Deployment Case Study</h1>"
            f"<p>Version {VERSION} running on AWS EC2 behind Nginx in Docker.</p>"
            "<p><a href='/health'>/health</a> | <a href='/metrics'>/metrics</a></p>")

@app.route("/health")
def health():
    return jsonify(status="ok", version=VERSION, uptime_seconds=round(time.time() - START, 1))

@app.route("/metrics")
def metrics():
    return jsonify(requests_total=COUNTER["requests"], uptime_seconds=round(time.time() - START, 1))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
