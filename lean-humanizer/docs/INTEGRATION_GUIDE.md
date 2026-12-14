# Integration Guide (Jetson Orin Nano & CI/CD)

## Edge Deployment with Ollama / llama.cpp
```python
from lean_humanizer import (
    GenerateVerifyRepairEngine,
    LocalLLMHumanizerBackend,
    Lean4SubprocessChecker,
    ProofAlignmentVerifier,
)

backend = LocalLLMHumanizerBackend(
    endpoint="http://127.0.0.1:11434/api/chat",
    model="qwen2.5-coder:7b",
    api_style="ollama",
)
verifier = ProofAlignmentVerifier(
    compiler=Lean4SubprocessChecker(project_dir="./my_lake_workspace")
)
engine = GenerateVerifyRepairEngine(backend=backend, verifier=verifier, max_repairs=3)
result = engine.run(open("Theorem.lean").read())
```
