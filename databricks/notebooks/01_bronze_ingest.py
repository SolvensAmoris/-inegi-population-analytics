# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Ingesta Bronze: ITER 2020 (32 XLSX)
# MAGIC **Estado: SCAFFOLD - NOT EXECUTED.**
# MAGIC Lee libros originales como texto, conserva procedencia y no filtra registros resumen.
# MAGIC Requiere pandas y openpyxl instalados en el clúster.

# COMMAND ----------
from pathlib import Path
import pandas as pd
from pyspark.sql import functions as F

CATALOG = "main"  # configurar
SCHEMA = "inegi_population"
VOLUME = "landing"
SOURCE_DIR = f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}/iter_2020"
BRONZE_TABLE = f"{CATALOG}.{SCHEMA}.bronze_iter_raw"

# No asumir un nombre de hoja ni encabezados sin inspección. Por defecto, primera hoja.
SHEET_NAME = 0
EXPECTED_WORKBOOKS = 32

# COMMAND ----------
files = sorted(
    str(p) for p in Path(SOURCE_DIR).glob("*.xlsx")
    if not p.name.startswith("~$")
)
if len(files) != EXPECTED_WORKBOOKS:
    raise ValueError(
        f"Se esperaban {EXPECTED_WORKBOOKS} XLSX en {SOURCE_DIR}; encontrados: {len(files)}. "
        "No continuar con una cobertura parcial."
    )

# COMMAND ----------
# Cargar libro por libro para no concatenar los 32 en memoria de pandas.
# dtype=str y keep_default_na=False preservan claves, ceros iniciales y marcadores.
for index, file_path in enumerate(files):
    file_name = Path(file_path).name
    pdf = pd.read_excel(
        file_path,
        sheet_name=SHEET_NAME,
        dtype=str,
        keep_default_na=False,
        engine="openpyxl"
    )
    if pdf.empty or len(pdf.columns) == 0:
        raise ValueError(f"Libro vacío o sin encabezados: {file_name}")

    # Encabezados normalizados solo en espacios externos; no renombrar variables.
    pdf.columns = [str(c).strip() for c in pdf.columns]
    if len(set(pdf.columns)) != len(pdf.columns):
        raise ValueError(f"Encabezados duplicados en {file_name}: {list(pdf.columns)}")

    sdf = spark.createDataFrame(pdf)
    sdf = (
        sdf.withColumn("_source_file", F.lit(file_name))
           .withColumn("_source_path", F.lit(file_path))
           .withColumn("_source_sheet", F.lit(str(SHEET_NAME)))
           .withColumn("_ingest_timestamp_utc", F.current_timestamp())
    )
    mode = "overwrite" if index == 0 else "append"
    (
        sdf.write.format("delta")
        .mode(mode)
        .option("overwriteSchema", "true" if index == 0 else "false")
        .saveAsTable(BRONZE_TABLE)
    )
    print(f"Loaded {file_name}: {len(pdf)} rows, {len(pdf.columns)} columns")

# COMMAND ----------
bronze = spark.table(BRONZE_TABLE)
print(f"Bronze table: {BRONZE_TABLE}")
print(f"Rows loaded: {bronze.count()}")
print(f"Source workbooks: {bronze.select('_source_file').distinct().count()}")
print("Execution status: NOT VALIDATED; inspect schema, source manifest and workbook coverage.")
