from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, lit
import sys
import os

def process_silver(execution_date):
    spark = SparkSession.builder \
        .appName("Bronze_to_Silver_BCB") \
        .master("local[*]") \
        .getOrCreate()
    
    for serie in ["selic", "ipca"]:
        bronze_path = f"/opt/airflow/data/bronze/bcb/{serie}/dt={execution_date}/"
        silver_path = f"/opt/airflow/data/silver/bcb/dt={execution_date}/"
        
        if not os.path.exists(bronze_path):
            print(f"Sem dados para {serie} na data {execution_date}")
            continue

        df = spark.read.json(bronze_path)
        
        if df.count() == 0:
            continue

        df_silver = df.select(
            to_date(col("data"), "dd/MM/yyyy").alias("data_referencia"),
            col("valor").cast("double").alias("valor"),
            col("serie"),
            col("extracted_at").cast("date").alias("partition_date")
        )

        df_silver = df_silver.dropDuplicates()

        df_silver.write \
            .mode("append") \
            .parquet(silver_path)
        
        print(f"Camada Silver atualizada para {serie} em {execution_date}")

    spark.stop()

if __name__ == "__main__":
    exec_date = sys.argv[1] 
    process_silver(exec_date)