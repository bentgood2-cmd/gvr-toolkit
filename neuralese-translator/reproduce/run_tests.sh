#!/bin/sh
# Run every neuralese-translator test, each from the folder it expects to start in, and report them all.
#
#   reproduce/run_tests.sh
#
# Needs the workspace that setup_workspace.py builds (the tests read /home/claude):
#   setup_workspace.py --data --models coconut_ckpt colar_ckpt --merge codi_gpt2
# which is about 6 GB, all public. The exit status is 0 only if every test that ran passed.
#
# Three tests re-run CODI-GPT2, whose weights are bfloat16, and require its frozen rows exactly, so they depend on the
# CPU's bfloat16 instructions. test_latent_runner reproduces only with AMX; test_a14 and test_a16 need native bfloat16
# (AVX512-BF16 or AMX). Without them PyTorch takes other code paths that round differently (and, with no native
# bfloat16, run about 12 times slower), so each test is skipped and named on a CPU that lacks what it needs.
# AMX=0|1 and BF16=0|1 override the detection. A ONEDNN_MAX_CPU_ISA limit is honoured: without AMX in it, AMX counts as
# absent; without BF16 or AMX in it, native bfloat16 does too.
set -u
NT=$(cd "$(dirname "$0")/.." && pwd)
LOGS=$(mktemp -d)
cd "$NT" || exit 2
NEEDS_AMX='coconut/test_latent_runner.py'
NEEDS_BF16='codi_gpt2/test_a14.py svamp/test_a16.py'
flags=$(grep -m1 '^flags' /proc/cpuinfo 2>/dev/null)
isa=$(echo "${ONEDNN_MAX_CPU_ISA:-}" | tr '[:lower:]' '[:upper:]')
has() { echo " $flags " | grep -q " $1 "; }
if [ -z "${AMX:-}" ]; then
    AMX=0; has amx_bf16 && AMX=1
    case "$isa" in ''|*AMX*|ALL) ;; *) AMX=0 ;; esac
fi
if [ -z "${BF16:-}" ]; then
    BF16=0; { has avx512_bf16 || has amx_bf16; } && BF16=1
    case "$isa" in ''|*BF16*|*AMX*|ALL) ;; *) BF16=0 ;; esac
fi
echo "CPU: $(grep -m1 '^model name' /proc/cpuinfo 2>/dev/null | sed 's/.*: //') | AMX: $AMX | native bfloat16: $BF16"
n=0; bad=0; skipped=0; failed=''
for t in $(find . -name 'test_*.py' -not -path './reproduce/*' | sed 's#^\./##' | sort); do
    need=''
    case " $NEEDS_AMX " in *" $t "*) [ "$AMX" = 1 ] || need='needs a CPU with AMX (see the header)' ;; esac
    case " $NEEDS_BF16 " in *" $t "*) [ "$BF16" = 1 ] || need='needs a CPU with native bfloat16 (see the header)' ;; esac
    if [ -n "$need" ]; then
        printf '%-38s %-4s %5s  %s\n' "$t" skip - "$need"; skipped=$((skipped + 1)); continue
    fi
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
