"""Ollama /api/chat + OpenAI /v1/chat/completions protocol server that replays Claude-authored responses.

Scenario is selected via POST /control {"scenario": id, "responses": [...], "repairs": {...}}.
Call 0 serves the initial response; call n>=1 serves repairs[str(n)] if Claude has authored it,
otherwise logs the repair prompt to repair_prompts/ and returns HTTP 503 (backend must fall back).
"""
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STATE = {"scenario": None, "initial": None, "repairs": {}, "calls": 0, "log": []}
LOCK = threading.Lock()
OUT = sys.argv[2] if len(sys.argv) > 2 else "repair_prompts"
os.makedirs(OUT, exist_ok=True)


def wrap(content_or_env, openai):
    kind, val = content_or_env
    if kind == "envelope":
        return val
    content = val if kind == "content" else json.dumps({"segments": val}, ensure_ascii=False)
    if openai:
        return {"id": "chatcmpl-replay", "object": "chat.completion", "model": "replay",
                "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}]}
    return {"model": "replay", "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "message": {"role": "assistant", "content": content}, "done_reason": "stop", "done": True,
            "total_duration": 0, "eval_count": 0}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/control":
            with LOCK:
                STATE.update(scenario=payload["scenario"], initial=payload["initial"],
                             repairs=payload.get("repairs", {}), calls=0, log=[])
            return self._send(200, {"ok": True})
        if self.path == "/stats":
            with LOCK:
                return self._send(200, {"calls": STATE["calls"], "log": STATE["log"]})
        openai = self.path == "/v1/chat/completions"
        if self.path not in ("/api/chat", "/v1/chat/completions"):
            return self._send(404, {"error": "not found"})
        # protocol conformance checks on the request the backend sent
        problems = []
        if not openai and (payload.get("stream") is not False or not isinstance(payload.get("format"), dict)):
            problems.append("ollama request missing stream:false or format schema")
        if openai and payload.get("response_format", {}).get("type") != "json_schema":
            problems.append("openai request missing json_schema response_format")
        with LOCK:
            n = STATE["calls"]
            STATE["calls"] += 1
            prompt = payload["messages"][-1]["content"]
            STATE["log"].append({"call": n, "problems": problems})
            if n == 0:
                return self._send(200, wrap(STATE["initial"], openai))
            r = STATE["repairs"].get(str(n))
            if r is None:
                with open(os.path.join(OUT, f"{STATE['scenario']}__call{n}.json"), "w") as fh:
                    fh.write(prompt)
                return self._send(503, {"error": "model unavailable (repair not authored)"})
            return self._send(200, wrap(r, openai))


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
