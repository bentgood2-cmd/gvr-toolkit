#!/usr/bin/env bash
# One Tier Q chunk (AMENDMENT_Q2). Checks every manifest and the model file, starts Ollama's llama-server build
# with the flags Ollama v0.40.25 passes on a CPU machine, starts the /api/chat front end (ollama_shim.py), runs
# runner_q2.py until LH_STOP_AFTER, then stops both servers. Repeat until all 60 theorems are in the output.
# Usage (from anywhere): LH_LEAN_BIN=lean LH_PROJECT=<mathlib4> run_chunk.sh <out.json>
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LH_LLAMA_LIB:-/home/claude/ollama/ollama/build/lib/ollama}
MODEL=${LH_GGUF:-/home/claude/models/qwen2.5-coder-7b-instruct-q4_k_m.gguf}
GGUF_SHA=509287f78cb4d4cf6b3843734733b914b2c158e43e22a7f4bf5e963800894d3c
cd "$HERE" || exit 3

sha256sum -c --quiet MANIFEST_Q_pre.v3.sha256 MANIFEST_Q_corpus.sha256 || { echo "MANIFEST MISMATCH"; exit 3; }
(cd ../.. && sha256sum -c --quiet stress_test/tier_q/MANIFEST_Q_toolkit.sha256) || { echo "TOOLKIT MISMATCH"; exit 3; }
[ "$(sha256sum "$MODEL" | cut -c1-64)" = "$GGUF_SHA" ] || { echo "MODEL MISMATCH"; exit 3; }
echo "manifests, toolkit and model verified $(date -u +%FT%TZ)"

LD_LIBRARY_PATH=$LIB "$LIB/llama-server" --model "$MODEL" --port 11435 --host 127.0.0.1 --no-webui --offline \
  -c 4096 -np 1 --flash-attn auto -b 512 -ub 512 --context-shift --keep 4 >> llama_server.log 2>&1 &
LS=$!
until curl -s http://127.0.0.1:11435/health | grep -q '"ok"'; do
  sleep 5; kill -0 $LS 2>/dev/null || { echo "llama-server died"; exit 4; }
done
LH_SHIM_LOG=shim_requests.jsonl python3 -I ollama_shim.py 11435 11434 &
SH=$!
sleep 1

LH_LLM_ENDPOINT=http://127.0.0.1:11434/api/chat LH_LLM_TIMEOUT=3600 LH_STOP_AFTER=${LH_STOP_AFTER:-2400} \
  python3 -I runner_q2.py ../../src "$1"
RC=$?
kill $SH $LS 2>/dev/null; wait 2>/dev/null
echo "chunk done rc=$RC $(date -u +%FT%TZ)"
exit $RC
