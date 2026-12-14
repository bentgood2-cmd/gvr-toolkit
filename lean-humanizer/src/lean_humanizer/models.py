from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any


@dataclass
class ProofStep:
    step_id: str
    line_no: int
    tactic: str
    raw: str
    introduced_symbols: List[str] = field(default_factory=list)
    referenced_symbols: List[str] = field(default_factory=list)
    goal_focus: Optional[str] = None
    branch_label: Optional[str] = None
    is_terminal: bool = False
    col: int = 0
    goals_before: Optional[List[str]] = None  # pretty-printed by Lean (None = not analysed)
    goals_after: Optional[List[str]] = None


@dataclass
class TheoremSpec:
    name: str
    signature: str
    hypotheses: List[str]
    conclusion: str
    steps: List[ProofStep]
    source_hash: str
    raw_source: str = ""


@dataclass
class LeanCompilerCheckResult:
    executed: bool
    passed: bool
    exit_code: int
    stdout: str = ""
    stderr: str = ""
    diagnostics: List[str] = field(default_factory=list)
    axioms: Optional[List[str]] = None  # axioms reported by `#print axioms` for audited theorems
    tactics: Optional[List[Dict[str, Any]]] = None  # per-tactic goal states from the extractor
    launches: int = 0  # Lean processes started for this result
    theorem_names: Optional[List[str]] = None  # theorems declared in the file, as Lean's environment names them


@dataclass
class VerificationFinding:
    code: str
    severity: str  # "ERROR" | "WARN"
    step_id: Optional[str]
    message: str
    repair_hint: str


@dataclass
class VerificationReport:
    passed: bool
    coverage_score: float
    hallucination_count: int
    order_violations: int
    findings: List[VerificationFinding] = field(default_factory=list)
    compiler_check: Optional[LeanCompilerCheckResult] = None
    claims: Optional[Dict[str, int]] = None  # formula-claim verdict counts (supported / refuted / open)


@dataclass
class HumanizedSegment:
    step_id: str
    tactic: str
    prose: str
    cited_symbols: List[str] = field(default_factory=list)


@dataclass
class GVRTraceStep:
    iteration: int
    phase: str  # "GENERATE+VERIFY" | "REPAIR+VERIFY"
    passed: bool
    coverage_score: float
    finding_codes: List[str]
    duration_ms: float


@dataclass
class GVRResult:
    theorem_name: str
    version: str
    converged: bool
    iterations: int
    final_narrative: str
    segments: List[HumanizedSegment]
    report: VerificationReport
    trace: List[GVRTraceStep]
    certificate_sha256: str
    kernel_verified: bool = False  # True only if a real Lean run passed type-checking + axiom audit
    second_kernel: Optional[Dict[str, Any]] = None  # independent re-check (nanoda), if run
    oracle_snapshot_sha256: Optional[str] = None  # pinned record of every Lean answer used (RecordingCompiler)
    oracle_snapshot: Optional[Dict[str, Any]] = None
    replayed: bool = False  # verdict reproduced offline from a snapshot (no Lean run)
