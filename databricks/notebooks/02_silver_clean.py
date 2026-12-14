# Databricks notebook source
# MAGIC %md
# MAGIC # 02 - Limpieza Silver
# MAGIC **Estado: NOT_STARTED.** Requiere cotejar los nombres reales de columna contra el diccionario oficial.
# MAGIC Las claves se conservan como texto; los indicadores se convierten de forma controlada.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T
from functools import reduce

CATALOG = "main"                 # TODO: reemplazar
SCHEMA = "inegi_population"      # TODO: reemplazar
BRONZE_TABLE = f"{CATALOG}.{SCHEMA}.bronze_iter_raw"
SILVER_TABLE = f"{CATALOG}.{SCHEMA}.silver_iter_locality"
QUARANTINE_TABLE = f"{CATALOG}.{SCHEMA}.silver_iter_quarantine"

# Mapeo inicial. Confirmar alias y nombres antes de ejecutar.
COLUMN_MAP = {
    "ENTIDAD": "ENTIDAD",
    "NOM_ENT": "NOM_ENT",
    "MUN": "MUN",
    "NOM_MUN": "NOM_MUN",
    "LOC": "LOC",
    "NOM_LOC": "NOM_LOC",
    "POBTOT": "POBTOT",
    "POBFEM": "POBFEM",
    "POBMAS": "POBMAS",
}
REQUIRED = ["ENTIDAD", "MUN", "LOC", "POBTOT"]

# COMMAND ----------
bronze = spark.table(BRONZE_TABLE)
source_columns = set(bronze.columns)
missing = [c for c in REQUIRED if c not in source_columns]
if missing:
    raise ValueError(
        f"Missing required source columns: {missing}. "
        "Inspect Bronze and update COLUMN_MAP using the official ITER dictionary."
    )

selected = []
for source_name, canonical_name in COLUMN_MAP.items():
    if source_name in source_columns:
        selected.append(F.trim(F.col(f"`{source_name}`").cast("string")).alias(canonical_name))

for metadata_col in ["_source_file", "_source_path", "_ingest_timestamp_utc", "_ingest_date"]:
    if metadata_col in source_columns:
        selected.append(F.col(metadata_col))

mapped = bronze.select(*selected)

# COMMAND ----------
# Preserve geography keys as strings. Numeric fields are nullable on parse failure.
key_cols = [c for c in ["ENTIDAD", "MUN", "LOC"] if c in mapped.columns]
name_cols = [c for c in ["NOM_ENT", "NOM_MUN", "NOM_LOC"] if c in mapped.columns]
measure_cols = [c for c in ["POBTOT", "POBFEM", "POBMAS"] if c in mapped.columns]

typed = mapped
for c in key_cols + name_cols:
    typed = typed.withColumn(c, F.col(c).cast("string"))

for c in measure_cols:
    cleaned = F.regexp_replace(F.col(c), r"[,\s]", "")
    typed = typed.withColumn(c, cleaned.cast(T.LongType()))

# Construct CVEGEO only if all three components exist and the official key widths
# have been verified. Widths below are a configuration gate, not silently assumed.
ENTITY_WIDTH = None  # TODO: fill from official geography key specification
MUNICIPALITY_WIDTH = None
LOCALITY_WIDTH = None

if all(v is not None for v in [ENTITY_WIDTH, MUNICIPALITY_WIDTH, LOCALITY_WIDTH]):
    typed = typed.withColumn(
        "CVEGEO",
        F.concat(
            F.lpad("ENTIDAD", ENTITY_WIDTH, "0"),
            F.lpad("MUN", MUNICIPALITY_WIDTH, "0"),
            F.lpad("LOC", LOCALITY_WIDTH, "0"),
        )
    )

# COMMAND ----------
# Reject null keys and invalid/negative population counts; do not silently turn them into zero.
invalid_condition = (
    F.col("ENTIDAD").isNull()
    | F.col("MUN").isNull()
    | F.col("LOC").isNull()
    | F.col("POBTOT").isNull()
    | (F.col("POBTOT") < 0)
)
if "POBFEM" in typed.columns:
    invalid_condition = invalid_condition | (F.col("POBFEM").isNotNull() & (F.col("POBFEM") < 0))
if "POBMAS" in typed.columns:
    invalid_condition = invalid_condition | (F.col("POBMAS").isNotNull() & (F.col("POBMAS") < 0))

quarantine = typed.filter(invalid_condition).withColumn("_reject_reason", F.lit("NULL_KEY_OR_INVALID_POPULATION"))
valid = typed.filter(~invalid_condition)

# Duplicate natural keys are quarantined as a group; no arbitrary dropDuplicates().
key = ["ENTIDAD", "MUN", "LOC"]
duplicate_keys = (
    valid.groupBy(*key).count()
    .filter(F.col("count") > 1)
    .select(*key)
)
duplicate_rows = valid.join(duplicate_keys, on=key, how="inner").withColumn(
    "_reject_reason", F.lit("DUPLICATE_GEOGRAPHIC_KEY")
)
clean = valid.join(duplicate_keys, on=key, how="left_anti")

quarantine_all = quarantine.unionByName(duplicate_rows, allowMissingColumns=True)

# COMMAND ----------
(quarantine_all.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(QUARANTINE_TABLE))
(clean.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(SILVER_TABLE))

print(f"Silver rows accepted: {clean.count()}")
print(f"Rows quarantined: {quarantine_all.count()}")
print(f"Silver table: {SILVER_TABLE}")
print("Execution status: NOT VALIDATED until source schema, key widths and rejects are reviewed.")
