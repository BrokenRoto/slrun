# forwarder.py
# Minimal forwarder: accepts POST /forward with JSON {"prompt": "..."} and forwards to SGLang.
from flask import Flask, request, Response
import os, requests, json

app = Flask(__name__)
# SGLANG API URL (persistent GPU server). Set env var before running slrun or in example_config.json.
SGLANG_API_URL = os.environ.get("SGLANG_API_URL", "http://host.docker.internal:1338/v1/generate")

@app.route("/forward", methods=["POST"])
def forward():
    data = request.get_json(silent=True) or {}
    prompt = data.get("prompt", "")
    if not prompt:
        return {"error": "no prompt provided"}, 400

    payload = {"prompt": prompt, "max_tokens": data.get("max_tokens", 64)}
    try:
        r = requests.post(SGLANG_API_URL, json=payload, timeout=30)
    except Exception as e:
        return {"error": "failed to contact SGLang", "detail": str(e)}, 502

    # Return SGLang's raw body and status code, preserving content-type
    return Response(r.content, status=r.status_code, content_type=r.headers.get("Content-Type", "text/plain"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
