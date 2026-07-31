#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# IST3134 - Measure the runtime of all three implementations.
#
# Runs each implementation REPEATS times, records wall-clock seconds for every
# run, and writes the raw timings plus the median to report/runtimes.tsv.
#
# make_figures.py reads that file. No runtime is typed by hand, so the figure
# cannot disagree with the measurement.
#
# Usage:  ./measure_runtimes.sh
#         REPEATS=5 ./measure_runtimes.sh
# ---------------------------------------------------------------------------
set -euo pipefail

REPEATS="${REPEATS:-3}"
ROOT="$(cd "$(dirname "$0")" && pwd)"
DATA="$ROOT/data"
OUT="$ROOT/output"
RESULTS="$ROOT/report/runtimes.tsv"

mkdir -p "$ROOT/report" "$OUT"

for f in "$DATA/ratings.dat" "$DATA/movies.dat"; do
  [ -f "$f" ] || { echo "ERROR: missing $f"; exit 1; }
done

elapsed_seconds() {
  local start end
  start=$(date +%s.%N)
  "$@" > /dev/null 2>&1
  end=$(date +%s.%N)
  echo "$end - $start" | bc
}

median() {
  printf '%s\n' "$@" | sort -n | awk '{a[NR]=$1} END {
    if (NR % 2) printf "%.2f", a[(NR+1)/2];
    else        printf "%.2f", (a[NR/2] + a[NR/2+1]) / 2
  }'
}

echo "Measuring each implementation $REPEATS times on MovieLens 1M"
echo "Machine: $(uname -m)  $(nproc) vCPU"
echo

echo "== Hadoop Streaming MapReduce =="
mr_runs=()
for i in $(seq 1 "$REPEATS"); do
  t=$(printf "%.2f" "$(cd "$ROOT/code/mapreduce" && elapsed_seconds ./run_local.sh "$DATA" "$OUT")")
  printf "  run %d: %s s\n" "$i" "$t"
  mr_runs+=("$t")
done
MR=$(median "${mr_runs[@]}")
echo "  median: $MR s"
echo

echo "== pandas (single machine) =="
pd_runs=()
for i in $(seq 1 "$REPEATS"); do
  t=$(printf "%.2f" "$(cd "$ROOT/code/baseline" && elapsed_seconds python3 pandas_baseline.py "$DATA" "$OUT")")
  printf "  run %d: %s s\n" "$i" "$t"
  pd_runs+=("$t")
done
PD=$(median "${pd_runs[@]}")
echo "  median: $PD s"

PD_LOAD=$(cd "$ROOT/code/baseline" && python3 pandas_baseline.py "$DATA" "$OUT" 2>/dev/null \
          | awk '/Load time/ {gsub("s","",$3); print $3}')
echo "  of which parsing: $PD_LOAD s"
echo

echo "== Apache Spark (DataFrame API) =="
sp_runs=()
for i in $(seq 1 "$REPEATS"); do
  t=$(printf "%.2f" "$(cd "$ROOT/code/spark" && elapsed_seconds python3 spark_top_genre.py "$DATA" "$OUT/spark")")
  printf "  run %d: %s s\n" "$i" "$t"
  sp_runs+=("$t")
done
SP=$(median "${sp_runs[@]}")
echo "  median: $SP s"
echo

{
  echo -e "# IST3134 runtime measurements"
  echo -e "# measured: $(date -u '+%Y-%m-%d %H:%M UTC')"
  echo -e "# host: $(uname -sm), $(nproc) vCPU"
  echo -e "# dataset: MovieLens 1M (1,000,209 ratings)"
  echo -e "# repeats: $REPEATS (value below is the median)"
  echo -e "implementation\tseconds\truns"
  echo -e "mapreduce\t$MR\t$(IFS=,; echo "${mr_runs[*]}")"
  echo -e "pandas\t$PD\t$(IFS=,; echo "${pd_runs[*]}")"
  echo -e "spark\t$SP\t$(IFS=,; echo "${sp_runs[*]}")"
  echo -e "pandas_parsing\t$PD_LOAD\t-"
} > "$RESULTS"

echo "Written to $RESULTS"
echo
cat "$RESULTS"
