#!/bin/sh
# Run every neuralese-translator test, each from the folder it expects to start in, and report them all.
#
#   reproduce/run_tests.sh
#
# Needs the workspace that setup_workspace.py builds (the tests read /home/claude):
#   setup_workspace.py --data --models coconut_ckpt colar_ckpt --merge codi_gpt2
# which is about 6 GB, all public. The exit status is 0 only if every test that ran passed.
#
# Three tests re-run CODI-GPT2, whose weights are bfloat16, and require its frozen rows exactly. They reproduce on a CPU
# with native bfloat16 (AMX, AVX512-BF16); without it PyTorch's fallback rounds differently and is about 12 times slower,
# so on such a CPU those three are skipped and named. BF16=1 runs them anyway; BF16=0 skips them on any CPU.
set -u
NT=$(cd "$(dirname "$0")/.." && pwd)
LOGS=$(mktemp -d)
cd "$NT" || exit 2
NEEDS_BF16='coconut/test_latent_runner.py codi_gpt2/test_a14.py svamp/test_a16.py'
if [ -z "${BF16:-}" ]; then
    if grep -qwE 'amx_bf16|avx512_bf16' /proc/cpuinfo 2>/dev/null; then BF16=1; else BF16=0; fi
fi
n=0; bad=0; skipped=0; failed=''
for t in $(find . -name 'test_*.py' -not -path './reproduce/*' | sed 's#^\./##' | sort); do
    case " $NEEDS_BF16 " in
        *" $t "*) if [ "$BF16" != 1 ]; then
                      printf '%-38s %-4s %5s  %s\n' "$t" skip - 'needs a CPU with native bfloat16 (see the header)'
                      skipped=$((skipped + 1)); continue
                  fi ;;
    esac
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
echo "$((n - bad)) of $n tests passed$([ $skipped -gt 0 ] && echo ", $skipped skipped on this CPU")"
[ $bad -eq 0 ]
