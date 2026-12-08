"""Command-line entry point: ``gvr-demo [domain]``."""
import sys
from . import run_all, run_domain, _DOMAINS


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv or argv[0] in ("-h", "--help"):
        print("usage: gvr-demo [all|" + "|".join(_DOMAINS) + "]")
        return 0
    try:
        run_all() if argv[0] == "all" else run_domain(argv[0])
    except ValueError as e:
        print(e); return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
