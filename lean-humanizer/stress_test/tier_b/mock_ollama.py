"""Stand-in for Ollama in the smoke test: answers /api/chat with a plain narration built from the prompt."""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_POST(self):
        p = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        prompt = json.loads(p["messages"][-1]["content"])
        segs = [{"step_id": s["step_id"], "tactic": s["tactic"],
                 "prose": f"Apply `{s['raw']}`" + (f", introducing {', '.join(s['introduced_symbols'])}" if s["introduced_symbols"] else "") + ".",
                 "cited_symbols": s["introduced_symbols"]} for s in prompt["steps"]]
        body = json.dumps({"model": "mock", "message": {"role": "assistant", "content": json.dumps({"segments": segs})}, "done": True}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
