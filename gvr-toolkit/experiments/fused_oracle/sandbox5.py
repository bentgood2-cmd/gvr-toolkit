"""Sandbox worker for study 5: run in a separate interpreter (python -I). Reads JSON
{"path", "func", "points"} on stdin, imports the module from path, evaluates the function at each
point, writes a JSON list of [status, value]. status: ok | raise | nonfloat."""
import json, sys, importlib.util, math
req = json.loads(sys.stdin.read())
try:
    spec = importlib.util.spec_from_file_location("cand", req["path"]); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    fn = getattr(mod, req["func"])
except Exception as e:
    print(json.dumps({"fatal": f"{type(e).__name__}: {e}"})); sys.exit(0)
out = []
for p in req["points"]:
    try:
        v = fn(*p)
        if isinstance(v, bool) or not isinstance(v, (int, float)): out.append(["nonfloat", type(v).__name__])
        else:
            v = float(v); out.append(["ok", v])
    except Exception as e:
        out.append(["raise", f"{type(e).__name__}: {e}"[:120]])
print(json.dumps({"results": out}))
