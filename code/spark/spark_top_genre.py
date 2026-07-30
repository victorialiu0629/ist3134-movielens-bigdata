#!/usr/bin/env python3
"""
IST3134 - Apache Spark implementation.

Same analysis as the two-job Hadoop Streaming pipeline, as one Spark
DataFrame program.

EC2  :  python3 spark_top_genre.py ../../data ../../output/spark
EMR  :  spark-submit spark_top_genre.py s3://BUCKET/data s3://BUCKET/output/spark
"""
import sys
import time

from pyspark.sql import SparkSession, functions as F, Window

DATA_DIR = sys.argv[1] if len(sys.argv) > 1 else "../../data"
OUT_DIR = sys.argv[2] if len(sys.argv) > 2 else "../../output/spark"
TOP_N = 10

t0 = time.time()
spark = SparkSession.builder.appName("IST3134-MovieLens-TopGenre").getOrCreate()
spark.sparkContext.setLogLevel("WARN")

# --- 1. Load ---------------------------------------------------------------
# MovieLens uses "::" - Spark's CSV reader only accepts single-character
# separators, so read as text and split explicitly.
ratings = (
    spark.read.text(f"{DATA_DIR}/ratings.dat")
    .select(F.split("value", "::").alias("f"))
    .select(
        F.col("f")[0].cast("int").alias("userId"),
        F.col("f")[1].cast("int").alias("movieId"),
        F.col("f")[2].cast("float").alias("rating"),
    )
    .where(F.col("rating").isNotNull())
)

movies = (
    spark.read.text(f"{DATA_DIR}/movies.dat")
    .select(F.split("value", "::").alias("f"))
    .select(
        F.col("f")[0].cast("int").alias("movieId"),
        F.col("f")[1].alias("title"),
        F.split(F.col("f")[2], r"\|").alias("genres"),
    )
)

# --- 2. Per-movie aggregation (== MapReduce Job 1) -------------------------
movie_stats = ratings.groupBy("movieId").agg(
    F.count("rating").alias("v"),
    F.avg("rating").alias("R"),
)

# --- Bayesian parameters derived from the data (== driver step) ------------
C = ratings.agg(F.avg("rating")).first()[0]
m = movie_stats.approxQuantile("v", [0.75], 0.0)[0]

# --- 3-4. Join + explode + weighted rating (== Job 2 map) ------------------
# The movies table is tiny, so Spark broadcast-joins it.
scored = (
    movie_stats.join(F.broadcast(movies), "movieId")
    .withColumn("genre", F.explode("genres"))
    .withColumn(
        "weighted_rating",
        (F.col("v") / (F.col("v") + m)) * F.col("R")
        + (m / (F.col("v") + m)) * F.lit(C),
    )
)

# --- 5. Top-N per genre via ranking window (== Job 2 reduce) ---------------
w = Window.partitionBy("genre").orderBy(F.desc("weighted_rating"))
top_per_genre = (
    scored.withColumn("rank", F.row_number().over(w))
    .where(F.col("rank") <= TOP_N)
    .select(
        "genre", "rank",
        F.round("weighted_rating", 4).alias("weighted_rating"),
        "v", F.round("R", 4).alias("mean_rating"), "movieId", "title",
    )
    .orderBy("genre", "rank")
)

rows = top_per_genre.collect()          # 180 rows - safe to collect
elapsed = time.time() - t0

top_per_genre.coalesce(1).write.mode("overwrite").option("sep", "\t").csv(OUT_DIR)

print(f"\nC (global mean) = {C:.6f}   m (min-votes prior) = {m:.0f}")
print(f"Rows produced   = {len(rows)}   Elapsed = {elapsed:.1f}s\n")
for r in rows[:10]:
    print(r)

spark.stop()
