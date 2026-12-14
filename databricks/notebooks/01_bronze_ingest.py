# Databricks notebook source
# MAGIC %md
# MAGIC # 01 - Ingesta Bronze: ITER 2020 (32 libros Excel)
# MAGIC **Estado: SCAFFOLD - NOT EXECUTED.**
# MAGIC Lee libros originales como texto, conserva procedencia y calcula SHA-256.
# MAGIC Requiere pandas y xlrd (XLS) / openpyxl (XLSX) en el clúster.

# COMMAND ----------
from pathlib import Path
from hashlib import sha256
import pandas as pd
from pyspark.sql import functions as F

CATALOG = "main"  # configurar
SCHEMA = "inegi_population"
VOLUME = "landing"
SOURCE_DIR = f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}/iter_2020"
BRONZE_TABLE = f"{CATALOG}.{SCHEMA}.bronze_iter_raw"
STAGING_TABLE = f"{CATALOG}.{SCHEMA}.bronze_iter_raw_staging"
MANIFEST_TABLE = f"{CATALOG}.{SCHEMA}.source_manifest"

SHEET_NAME = 0
EXPECTED_WORKBOOKS = 32

# COMMAND ----------
files = sorted(
    str(p) for p in Path(SOURCE_DIR).iterdir()
    if p.is_file()
    and p.suffix.lower() in {".xls", ".xlsx"}
    and not p.name.startswith("~$")
)
if len(files) != EXPECTED_WORKBOOKS:
    raise ValueError(
        f"Se esperaban {EXPECTED_WORKBOOKS} libros XLS/XLSX en {SOURCE_DIR}; "
        f"encontrados: {len(files)}. No continuar con cobertura parcial."
    )

def file_sha256(path):
    digest = sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

# COMMAND ----------
manifest_rows = []
for index, file_path in enumerate(files):
    file_name = Path(file_path).name
    file_size = Path(file_path).stat().st_size
    file_hash = file_sha256(file_path)
    extension = Path(file_path).suffix.lower()
    engine = "xlrd" if extension == ".xls" else "openpyxl"

    pdf = pd.read_excel(
        file_path,
        sheet_name=SHEET_NAME,
        dtype=str,
        keep_default_na=False,
        engine=engine
    )
    if pdf.empty or len(pdf.columns) == 0:
        raise ValueError(f"Libro vacío o sin encabezados: {file_name}")

    pdf.columns = [str(c).strip() for c in pdf.columns]
    if len(set(pdf.columns)) != len(pdf.columns):
        raise ValueError(f"Encabezados duplicados en {file_name}: {list(pdf.columns)}")

    sdf = spark.createDataFrame(pdf)
    sdf = (
        sdf.withColumn("_source_file", F.lit(file_name))
           .withColumn("_source_path", F.lit(file_path))
           .withColumn("_source_sheet", F.lit(str(SHEET_NAME)))
           .withColumn("_source_sha256", F.lit(file_hash))
           .withColumn("_source_size_bytes", F.lit(file_size).cast("long"))
           .withColumn("_ingest_timestamp_utc", F.current_timestamp())
    )
    mode = "overwrite" if index == 0 else "append"
    (
        sdf.write.format("delta")
        .mode(mode)
        .option("overwriteSchema", "true" if index == 0 else "false")
        .saveAsTable(STAGING_TABLE)
    )
    manifest_rows.append((file_name, file_path, int(file_size), file_hash))
    print(f"Loaded {file_name}: {len(pdf)} rows, {len(pdf.columns)} columns, SHA-256={file_hash}")

# COMMAND ----------
spark.sql(f"CREATE OR REPLACE TABLE {BRONZE_TABLE} USING DELTA AS SELECT * FROM {STAGING_TABLE}")
spark.sql(f"DROP TABLE {STAGING_TABLE}")

manifest = spark.createDataFrame(
    manifest_rows,
    ["source_file", "source_path", "size_bytes", "sha256"]
).withColumn("ingest_timestamp_utc", F.current_timestamp())

(manifest.write.format("delta").mode("overwrite").option("overwriteSchema", "true")
 .saveAsTable(MANIFEST_TABLE))

bronze = spark.table(BRONZE_TABLE)
print(f"Bronze table: {BRONZE_TABLE}")
print(f"Manifest table: {MANIFEST_TABLE}")
print(f"Rows loaded: {bronze.count()}")
print(f"Source workbooks: {bronze.select('_source_file').distinct().count()}")
print("Execution status: NOT VALIDATED; inspect schema, manifest and workbook coverage.")
