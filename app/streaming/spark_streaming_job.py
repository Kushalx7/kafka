from pyspark.sql import SparkSession
from pyspark.sql.functions import from_json, col, avg, stddev, window, expr
from pyspark.sql.types import StructType, StringType, DoubleType, IntegerType

schema = StructType() \
    .add("symbol", StringType()) \
    .add("timestamp", StringType()) \
    .add("price", DoubleType()) \
    .add("volume", IntegerType()) \
    .add("open", DoubleType()) \
    .add("high", DoubleType()) \
    .add("low", DoubleType()) \
    .add("close", DoubleType())

spark = SparkSession.builder \
    .appName("StockStreamingJob") \
    .getOrCreate()

spark.sparkContext.setLogLevel("WARN")

df = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "kafka:9092") \
    .option("subscribe", "stock-prices") \
    .option("startingOffsets", "latest") \
    .load()

json_df = df.selectExpr("CAST(value AS STRING) as json_string")
parsed_df = json_df.select(from_json(col("json_string"), schema).alias("data")).select("data.*")

clean_df = parsed_df.filter(col("price").isNotNull())

moving_avg_df = clean_df \
    .withWatermark("timestamp", "10 minutes") \
    .groupBy(
        window(col("timestamp"), "5 minutes"),
        col("symbol")
    ) \
    .agg(
        avg("price").alias("avg_price"),
        stddev("price").alias("price_std")
    )

spike_df = clean_df.withColumn(
    "price_change_pct",
    expr("CASE WHEN open > 0 THEN ((price - open) / open) * 100 ELSE 0 END")
).filter(col("price_change_pct") > 5)

query1 = moving_avg_df.writeStream \
    .format("console") \
    .outputMode("complete") \
    .option("truncate", False) \
    .start()

query2 = spike_df.writeStream \
    .format("console") \
    .outputMode("append") \
    .option("truncate", False) \
    .start()

spark.streams.awaitAnyTermination()
