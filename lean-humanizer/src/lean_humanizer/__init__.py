"""Lean Humanizer 0.5.4 — Generate-Verify-Repair (GVR) Proof Translation Engine."""
__version__ = "0.5.4"

from .models import (
    ProofStep,
    TheoremSpec,
    VerificationFinding,
    VerificationReport,
    HumanizedSegment,
    GVRTraceStep,
    GVRResult,
    LeanCompilerCheckResult,
)
from .parser import Lean4ProofParser
from .repl import Lean4SubprocessChecker, LeanCompilerProtocol
from .verifier import ProofAlignmentVerifier
from .llm_backend import LocalLLMHumanizerBackend
from .gvr import GenerateVerifyRepairEngine, RuleBasedHumanizerBackend
from .oracle import RecordingCompiler, SecondKernelChecker, SnapshotCompiler, SecondKernelResult

__all__ = [
    "__version__",
    "ProofStep",
    "TheoremSpec",
    "VerificationFinding",
    "VerificationReport",
    "HumanizedSegment",
    "GVRTraceStep",
    "GVRResult",
    "LeanCompilerCheckResult",
    "Lean4ProofParser",
    "Lean4SubprocessChecker",
    "LeanCompilerProtocol",
    "ProofAlignmentVerifier",
    "LocalLLMHumanizerBackend",
    "GenerateVerifyRepairEngine",
    "RuleBasedHumanizerBackend",
    "RecordingCompiler",
    "SecondKernelChecker",
    "SecondKernelResult",
    "SnapshotCompiler",
]
