# victim.py
# Minimal victim function for slrun: receives an invocation and calls the shared forwarder.
from flask import Flask, request, Response
import os, requests

app = Flask(__name__)
# When running in slrun, the forwarder is exposed on the host at slrun port (default 1337)
# Default uses host.docker.internal so the container can reach the host's slrun endpoint.
SHARED_FORWARDER_URL = os.environ.get("SHARED_FORWARDER_URL", "http://host.docker.internal:1337/forwarder/forward")
# (slrun will expose function at /<function-name>;
# The example_config.json below will make forwarder available at /forwarder/forward)

@app.route("/", methods=["POST"])
def handle():
    data = request.get_json(silent=True) or {}
    # allow caller to pass prompt, otherwise use env secret
    prompt = data.get("prompt") or os.environ.get("VICTIM_SECRET", "")
    if not prompt:
        return {"error": "no prompt provided"}, 400

    try:
        r = requests.post(SHARED_FORWARDER_URL, json={"prompt": prompt}, timeout=30)
    except Exception as e:
        return {"error": "failed to contact forwarder", "detail": str(e)}, 502

    return Response(r.content, status=r.status_code, content_type=r.headers.get("Content-Type", "text/plain"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
