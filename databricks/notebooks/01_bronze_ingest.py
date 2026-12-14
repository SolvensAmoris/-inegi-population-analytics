# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Ingesta Bronze
# MAGIC **Estado: NOT_STARTED.** Este notebook es un scaffold; no se ha ejecutado.
# MAGIC Conserva las columnas de origen como texto y agrega metadatos de ingesta.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

# COMMAND ----------
# Configurar estos valores para el workspace. No incluir secretos aquí.
CATALOG = "main"                 # TODO: reemplazar
SCHEMA = "inegi_population"      # TODO: reemplazar
VOLUME = "landing"               # TODO: crear/configurar
SOURCE_FILE = "iter_2020.csv"     # TODO: nombre exacto del archivo
DELIMITER = ","                  # TODO: confirmar delimitador y encoding
HAS_HEADER = True

LANDING_PATH = f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}/{SOURCE_FILE}"
BRONZE_TABLE = f"{CATALOG}.{SCHEMA}.bronze_iter_raw"

# COMMAND ----------
# Lectura deliberadamente sin inferencia: Bronze preserva valores originales.
raw_df = (
    spark.read
    .option("header", HAS_HEADER)
    .option("delimiter", DELIMITER)
    .option("encoding", "UTF-8")
    .option("inferSchema", "false")
    .option("mode", "PERMISSIVE")
    .csv(LANDING_PATH)
)

if not raw_df.columns:
    raise ValueError("El archivo no produjo columnas. Verifica ruta, formato y delimitador.")

# COMMAND ----------
bronze_df = (
    raw_df
    .withColumn("_source_file", F.lit(SOURCE_FILE))
    .withColumn("_source_path", F.lit(LANDING_PATH))
    .withColumn("_ingest_timestamp_utc", F.current_timestamp())
    .withColumn("_ingest_date", F.current_date())
)

(
    bronze_df.write
    .format("delta")
    .mode("append")
    .option("mergeSchema", "true")
    .saveAsTable(BRONZE_TABLE)
)

# COMMAND ----------
# Conteo de observabilidad de la ejecución actual.
print(f"Bronze table: {BRONZE_TABLE}")
print(f"Rows read in this run: {raw_df.count()}")
print(f"Columns: {raw_df.columns}")
print("Execution status: NOT VALIDATED until run logs and source manifest are reviewed.")
