cd /tmp && sha256sum -c /home/claude/a27/MANIFEST_A27.sha256 --quiet || { echo "FREEZE CHECK FAILED" > /home/claude/a27/heldout_runs.failed; exit 1; }
cd /home/claude/gvr-toolkit/neuralese-translator
for spec in "u1 results/model.pt chain" "u2 results/model_obf.pt chain" "u3 results/model_tree.pt tree" "u4 results/model_table.pt table" "u5 results/model_table2.pt table2" "u6 results/model_table3.pt table3" "u7 results/model_sig.pt chain" "u8 results/model_sigobf.pt chain"; do
  set -- $spec
  [ -f results/a7_heldout9_$1.json ] && continue
  python3 harness/score7.py heldout9 $2 $3 $1 > /home/claude/a27/score7_heldout9_$1.log 2>&1
done
echo done > /home/claude/a27/heldout_runs.done
