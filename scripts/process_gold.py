from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg, max, min, year, month
import sys

def process_gold():
    spark = SparkSession.builder \
        .appName("Silver_to_Gold_BCB") \
        .master("local[*]") \
        .getOrCreate()

    silver_path = "/opt/airflow/data/silver/bcb/"
    gold_path = "/opt/airflow/data/gold/indicadores_macroeconomicos/"

    try:
        df_silver = spark.read.parquet(silver_path)

        df_gold = df_silver.withColumn("ano", year("data_referencia")) \
                           .withColumn("mes", month("data_referencia")) \
                           .groupBy("ano", "mes", "serie") \
                           .agg(
                               avg("valor").alias("media_valor"),
                               max("valor").alias("max_valor"),
                               min("valor").alias("min_valor")
                           ) \
                           .orderBy(col("ano").desc(), col("mes").desc())

        df_gold.write \
            .mode("overwrite") \
            .parquet(gold_path)

        print("Camada Gold processada com sucesso.")
    except Exception as e:
        print(f"Erro ao processar Gold: {e}")
        
    spark.stop()

if __name__ == "__main__":
    process_gold()