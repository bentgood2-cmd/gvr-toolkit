#!/bin/sh
# Run every neuralese-translator test, each from the folder it expects to start in, and report them all.
#
#   reproduce/run_tests.sh
#
# Needs the workspace that setup_workspace.py builds (the tests read /home/claude):
#   setup_workspace.py --data --models coconut_ckpt colar_ckpt --merge codi_gpt2
# which is about 6 GB, all public. The exit status is 0 only if every test passed.
set -u
NT=$(cd "$(dirname "$0")/.." && pwd)
LOGS=$(mktemp -d)
cd "$NT" || exit 2
n=0; bad=0; failed=''
for t in $(find . -name 'test_*.py' -not -path './reproduce/*' | sed 's#^\./##' | sort); do
    d=$(dirname "$t"); f=$(basename "$t"); log="$LOGS/$(echo "$t" | tr / _).log"; s=$(date +%s)
    case "$d" in
        harness) (timeout 1800 python3 "$t" > "$log" 2>&1) ;;              # these start from neuralese-translator/
        *) (cd "$d" && timeout 1800 python3 "$f" > "$log" 2>&1) ;;        # these import their folder's modules
    esac
    rc=$?; n=$((n + 1))
    printf '%-38s %-4s %4ss  %s\n' "$t" "$([ $rc -eq 0 ] && echo ok || echo FAIL)" "$(( $(date +%s) - s ))" \
        "$(grep -v '^[[:space:]]*$' "$log" | tail -1 | cut -c1-70)"
    if [ $rc -ne 0 ]; then bad=$((bad + 1)); failed="$failed $log"; fi
done
for log in $failed; do echo "---- $log"; tail -20 "$log"; done
echo "$((n - bad)) of $n tests passed"
[ $bad -eq 0 ]
