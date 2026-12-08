"""gvr -- Generate -> Verify -> Repair.

A tiered-verifier framework for trustworthy automated improvement, with studies across
four domains of decreasing oracle strength (code, physics, epidemiology, ethics).

Public API::

    from gvr import (Verdict, Verifier, ReferenceVerifier, MetamorphicVerifier,
                     ConsensusVerifier, Generator, repair, gate, triage)
    # added in 0.2.0 (tested in experiments/vpvnp):
    from gvr import estimate_strength, probe_invariance, certify_affine, ablate_relations
    # added in 0.4.0 (tested in experiments/fused_oracle):
    from gvr import CascadeVerifier, Stage, ratio_order, empirical_order
    # added in 0.5.0 (tested in experiments/fused_oracle, Study 7):
    from gvr import Param, Limit, mechanical_limits, check_limits, LimitVerifier

Run the domain studies::

    from gvr import run_domain, run_all
    run_all()                 # all four
    run_domain("physics")     # one
"""
from .core import (
    Verdict, Verifier, ReferenceVerifier, MetamorphicVerifier, ConsensusVerifier,
    Generator, RepairResult, repair,
)
from .gate import GateResult, gate, triage
from .strength import StrengthEstimate, estimate_strength, clopper_pearson, sample_combinations
from .invariance import InvarianceReport, probe_invariance
from .impossibility import Certificate, certify_affine
from .spec_gate import AblationReport, ablate_relations
from .llm import LLMGenerator, extract_code
from .cascade import Stage, CascadeVerifier, ratio_order, empirical_order, expected_cost
from .limits import Param, Limit, LimitReport, mechanical_limits, check_limits, LimitVerifier

__version__ = "0.5.1"

__all__ = [
    "Verdict", "Verifier", "ReferenceVerifier", "MetamorphicVerifier",
    "ConsensusVerifier", "Generator", "RepairResult", "repair",
    "GateResult", "gate", "triage",
    "StrengthEstimate", "estimate_strength", "clopper_pearson", "sample_combinations",
    "InvarianceReport", "probe_invariance", "Certificate", "certify_affine",
    "AblationReport", "ablate_relations", "LLMGenerator", "extract_code",
    "Stage", "CascadeVerifier", "ratio_order", "empirical_order", "expected_cost",
    "Param", "Limit", "LimitReport", "mechanical_limits", "check_limits", "LimitVerifier",
    "run_domain", "run_all", "__version__",
]

_DOMAINS = ("code_repair", "physics", "epidemiology", "ethics")


def run_domain(name: str) -> None:
    """Run one domain study by name (code_repair | physics | epidemiology | ethics)."""
    if name not in _DOMAINS:
        raise ValueError(f"unknown domain {name!r}; choose from {_DOMAINS}")
    import importlib
    importlib.import_module(f"gvr.domains.{name}").run()


def run_all() -> None:
    """Run all four domain studies in order of decreasing oracle strength."""
    for d in _DOMAINS:
        print("\n" + "#" * 78 + f"\n# DOMAIN: {d}\n" + "#" * 78)
        run_domain(d)
