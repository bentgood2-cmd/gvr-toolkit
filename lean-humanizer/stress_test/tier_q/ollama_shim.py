"""Ollama /api/chat on top of Ollama's own llama-server build (Tier Q, AMENDMENT_Q2).

Ollama v0.40.25 serves GGUF chat models by running llama.cpp's llama-server as a subprocess and forwarding each
/api/chat request to it. Its Go front end could not be built here (the Go module proxy is unreachable), so this
file does the forwarding instead. It builds the request the way llm/llama_server.go (llamaServerChatRequest,
llamaServerChatResponseFormat) does, with api.DefaultOptions() overridden by the request's options.

Every request and its token counts and timings are appended to LH_SHIM_LOG (JSON lines), so the report can say
how long prompts were and whether any exceeded the context.

Usage: python3 -I ollama_shim.py <llama_server_port> [listen_port=11434]
"""
import json
import os
import sys
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

UPSTREAM = f"http://127.0.0.1:{int(sys.argv[1])}/v1/chat/completions"
LISTEN = int(sys.argv[2]) if len(sys.argv) > 2 else 11434
LOG = os.environ.get("LH_SHIM_LOG", "shim_requests.jsonl")
NUM_CTX = int(os.environ.get("LH_NUM_CTX", "4096"))

# ollama api/types.go DefaultOptions() (v0.40.25); MinP and Stop are zero values there.
DEFAULTS = {"num_predict": -1, "num_keep": 4, "temperature": 0.8, "top_k": 40, "top_p": 0.9, "min_p": 0.0,
            "typical_p": 1.0, "repeat_last_n": 64, "repeat_penalty": 1.0, "presence_penalty": 0.0,
            "frequency_penalty": 0.0, "seed": -1, "stop": None}


def response_format(fmt):
    """llamaServerChatResponseFormat."""
    if fmt in (None, "", "null"):
        return None
    if fmt == "json":
        return {"type": "json_object"}
    if not isinstance(fmt, dict):
        raise ValueError(f"invalid format: {fmt!r}")
    return {"type": "json_schema", "json_schema": {"name": "schema", "schema": fmt}}


def chat_body(req):
    """llamaServerChatRequest."""
    o = dict(DEFAULTS)
    o.update(req.get("options") or {})
    body = {
        "messages": [{"role": m["role"], "content": m.get("content", "")} for m in req["messages"]],
        "stream": False,
        "cache_prompt": True,
        "n_predict": o["num_predict"],
        "n_keep": o["num_keep"],
        "temperature": o["temperature"],
        "top_k": o["top_k"],
        "top_p": o["top_p"],
        "min_p": o["min_p"],
        "stop": o["stop"],
        "repeat_penalty": o["repeat_penalty"],
        "repeat_last_n": NUM_CTX if o["repeat_last_n"] < 0 else o["repeat_last_n"],
        "frequency_penalty": o["frequency_penalty"],
        "presence_penalty": o["presence_penalty"],
        "typical_p": o["typical_p"],
        "seed": o["seed"],
    }
    fmt = response_format(req.get("format"))
    if fmt is not None:
        body["response_format"] = fmt
    return body


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        out = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def do_POST(self):
        if self.path != "/api/chat":
            return self._send(404, {"error": "not found"})
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        t0 = time.time()
        try:
            body = chat_body(req)
            up = urllib.request.Request(UPSTREAM, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(up, timeout=24 * 3600) as r:
                res = json.loads(r.read())
        except Exception as e:  # report like Ollama does: an HTTP error the client sees
            with open(LOG, "a") as fh:
                fh.write(json.dumps({"t": t0, "error": f"{type(e).__name__}: {e}"[:500]}) + "\n")
            return self._send(500, {"error": f"{type(e).__name__}: {e}"[:500]})
        choice = res["choices"][0]
        usage, timings = res.get("usage", {}), res.get("timings", {})
        with open(LOG, "a") as fh:
            fh.write(json.dumps({"t": t0, "seconds": round(time.time() - t0, 2), "finish_reason": choice.get("finish_reason"),
                                 "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
                                 "timings": timings}) + "\n")
        self._send(200, {"model": req.get("model"), "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                         "message": {"role": "assistant", "content": choice["message"].get("content", "")},
                         "done": True, "done_reason": choice.get("finish_reason"),
                         "prompt_eval_count": usage.get("prompt_tokens"), "eval_count": usage.get("completion_tokens")})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", LISTEN), Handler).serve_forever()
