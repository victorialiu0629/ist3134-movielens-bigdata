#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# IST3134 - Hadoop Streaming pipeline on Amazon EMR.
#
# Set BUCKET to your own S3 bucket before running:
#   export BUCKET=s3://ist3134-victoria-2026        # Victoria's lab account
#   export BUCKET=s3://ist3134-taixuiyiu-22038756   # Xui Yiu's lab account
#
# Each team member works in a separate AWS Academy account, so the bucket
# name differs; nothing else in the pipeline changes.
#
# Run on the EMR primary node after staging code and data through S3:
#   aws s3 cp $BUCKET/code/mapreduce/ . --recursive
#   aws s3 cp $BUCKET/data/ratings.dat .
#   aws s3 cp $BUCKET/data/movies.dat .
#   hdfs dfs -mkdir -p /user/hadoop/movielens
#   hdfs dfs -put ratings.dat /user/hadoop/movielens/
#
# Job 1 of this pipeline was executed on a three-node EMR cluster
# (1 primary + 2 core m5.xlarge, emr-7.3.0) on 13 August 2026 and completed
# in 48.83 s, producing the same 3,706 movie summaries and the same
# C = 3.581564, m = 350 as the single-node run.
#
# That run was submitted remotely from the development EC2 instance with
# `aws emr add-steps` and read/wrote S3 directly through EMRFS, rather than
# by SSH-ing to the primary node and staging into HDFS as described above.
# Both routes drive the same Hadoop Streaming job; the S3 route avoids the
# key-pair and security-group setup. The equivalent Job 1 step was:
#
#   aws emr add-steps --cluster-id <ID> --steps '[{
#     "Type":"CUSTOM_JAR","Jar":"command-runner.jar",
#     "Args":["hadoop-streaming",
#       "-files","$BUCKET/code/mapper1.py,$BUCKET/code/reducer1.py,$BUCKET/code/reducer1_combiner.py",
#       "-mapper","python3 mapper1.py",
#       "-combiner","python3 reducer1_combiner.py",
#       "-reducer","python3 reducer1.py",
#       "-input","$BUCKET/data/ratings.dat",
#       "-output","$BUCKET/out/job1-1m"]}]'
#
# The cluster run above used BUCKET=s3://ist3134-taixuiyiu-22038756.
# Job 2 and the Spark program were validated on a single node only.
# ---------------------------------------------------------------------------
set -euo pipefail

BUCKET="${BUCKET:?set BUCKET to your S3 bucket, e.g. export BUCKET=s3://your-bucket}"

STREAMING_JAR=/usr/lib/hadoop/hadoop-streaming.jar   # standard EMR path
IN=/user/hadoop/movielens
OUT1=/user/hadoop/movielens_out/job1
OUT2=/user/hadoop/movielens_out/job2

# ---------------- Job 1: per-movie aggregation -----------------------------
# -files ships the three scripts to every node via the distributed cache.
# -combiner registers the local pre-aggregator, cutting shuffle traffic ~270x.
hdfs dfs -rm -r -f "$OUT1"
hadoop jar "$STREAMING_JAR" \
  -D mapreduce.job.name="IST3134 Job1 movie aggregation" \
  -files mapper1.py,reducer1.py,reducer1_combiner.py \
  -mapper   "python3 mapper1.py" \
  -combiner "python3 reducer1_combiner.py" \
  -reducer  "python3 reducer1.py" \
  -input    "$IN/ratings.dat" \
  -output   "$OUT1"

# ---------------- Driver step: derive C and m ------------------------------
# Job 1 output is only ~3,700 rows, so this global-scalar step runs cheaply
# on the primary node rather than as a third MapReduce job.
hdfs dfs -cat "$OUT1/part-*" > job1_movie_stats.tsv
read -r GLOBAL_MEAN MIN_VOTES <<< "$(python3 derive_params.py job1_movie_stats.tsv)"
echo "Derived parameters: C=$GLOBAL_MEAN  m=$MIN_VOTES"

# ---------------- Job 2: map-side join + top-10 per genre ------------------
# movies.dat is included in -files: that IS the map-side (broadcast) join,
# replicating the 170 KB catalogue to every mapper instead of shuffling it.
# -cmdenv passes the derived parameters into the mapper/reducer processes.
hdfs dfs -rm -r -f "$OUT2"
hadoop jar "$STREAMING_JAR" \
  -D mapreduce.job.name="IST3134 Job2 top10 per genre" \
  -files mapper2.py,reducer2.py,movies.dat \
  -cmdenv MOVIES_FILE=movies.dat \
  -cmdenv GLOBAL_MEAN="$GLOBAL_MEAN" \
  -cmdenv MIN_VOTES="$MIN_VOTES" \
  -cmdenv TOP_N=10 \
  -mapper  "python3 mapper2.py" \
  -reducer "python3 reducer2.py" \
  -input   "$OUT1" \
  -output  "$OUT2"

# ---------------- Inspect and persist results ------------------------------
hdfs dfs -cat "$OUT2/part-*" | awk -F'\t' '$1=="Drama" && $2<=3'
hdfs dfs -cat "$OUT2/part-*" > emr_job2_output.tsv
aws s3 cp emr_job2_output.tsv "$BUCKET/output/"
