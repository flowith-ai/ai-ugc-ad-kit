#!/bin/zsh
# Render every hook x ratio x language variant, 3 at a time.
cd "$(dirname $0)/.." || exit 1
OUT=${1:-out}; mkdir -p "$OUT"
jobs_list=()
for hook in a b c; do for ratio in 9x16 1x1 16x9; do for lang in en zh; do
  jobs_list+=("$ratio $lang $hook")
done; done; done
# make shared assets once (base per ratio + audio) before going parallel
for r in 9x16 1x1 16x9; do node scripts/render.mjs --ratio $r --lang en --hook a --stills 0.5 --out build/warm >/dev/null; done
# the first full render also writes build/audio.m4a; do it alone so parallel jobs don't race on that file
node scripts/render.mjs --ratio 9x16 --lang en --hook a --out "$OUT/BENCHMILK_9x16_EN_hookA.mp4"
i=0
for j in "${jobs_list[@]}"; do
  set -- ${=j}
  H=${3:u}; L=${2:u}
  [ -f "$OUT/BENCHMILK_${1}_${L}_hook${H}.mp4" ] && continue
  node scripts/render.mjs --ratio $1 --lang $2 --hook $3 --out "$OUT/BENCHMILK_${1}_${L}_hook${H}.mp4" &
  i=$((i+1)); if (( i % 3 == 0 )); then wait; fi
done
wait
echo ALL DONE
