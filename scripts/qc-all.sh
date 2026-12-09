#!/bin/zsh
# Run qc.py on every mp4 in a folder and print one line per file.
cd "$(dirname $0)/.." || exit 1
for f in "$1"/*.mp4; do
  j=$(${PYTHON:-python3} scripts/qc.py "$f" build/base-9x16.mp4 data/benchmilk.json 2>/dev/null)
  echo "$(basename $f)|$(echo $j | python3 -c 'import json,sys; d=json.load(sys.stdin); l=d["loudness"]; f=d["flicker"]; c=d.get("contrast_worst"); print("%s LUFS|%s dBTP|%s|%s|%s" % (l["integrated_LUFS"], l["true_peak_dBTP"], "ok" if f["ok"] else "FLICKER %s" % f["mean_luma_jumps_not_at_cuts"], f["max_large_changes_per_second"], ("min white %.1f:1" % min(v for g in c.values() for k,v in g.items() if "white" in k)) if c else "-"))')"
done
