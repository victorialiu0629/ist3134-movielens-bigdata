#!/usr/bin/env bash
set -euo pipefail

DATA_DIR="${1:-../../data}"
OUT_DIR="${2:-../../output}"
mkdir -p "$OUT_DIR"

echo "== Job 1: per-movie rating aggregation =="
time (cat "$DATA_DIR/ratings.dat" | python3 mapper1.py | sort -k1,1 | python3 reducer1.py > "$OUT_DIR/job1_movie_stats.tsv")
echo "Job 1 rows: $(wc -l < "$OUT_DIR/job1_movie_stats.tsv")"

read -r GLOBAL_MEAN MIN_VOTES <<< "$(python3 derive_params.py "$OUT_DIR/job1_movie_stats.tsv")"
echo "Derived parameters: C=$GLOBAL_MEAN  m=$MIN_VOTES"

echo "== Job 2: map-side join + weighted rating + top-10 per genre =="
time (cat "$OUT_DIR/job1_movie_stats.tsv" | MOVIES_FILE="$DATA_DIR/movies.dat" GLOBAL_MEAN="$GLOBAL_MEAN" MIN_VOTES="$MIN_VOTES" python3 mapper2.py | sort -k1,1 | TOP_N=10 python3 reducer2.py > "$OUT_DIR/job2_top10_per_genre.tsv")
echo "Job 2 rows: $(wc -l < "$OUT_DIR/job2_top10_per_genre.tsv")"
echo "Done. Outputs in $OUT_DIR"
