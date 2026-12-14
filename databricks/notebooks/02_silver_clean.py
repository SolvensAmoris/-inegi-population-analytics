# Databricks notebook source
# MAGIC %md
# MAGIC # 02 - Silver: tipado y clasificación de registros ITER
# MAGIC **Estado: SCAFFOLD - NOT EXECUTED.**
# MAGIC Separa localidades ordinarias de totales/acumulados. No elimina silenciosamente filas.

# COMMAND ----------
from pyspark.sql import functions as F
from pyspark.sql import types as T

CATALOG = "main"
SCHEMA = "inegi_population"
BRONZE_TABLE = f"{CATALOG}.{SCHEMA}.bronze_iter_raw"
SILVER_TABLE = f"{CATALOG}.{SCHEMA}.silver_iter_locality"
SUMMARY_TABLE = f"{CATALOG}.{SCHEMA}.silver_iter_summary"
QUARANTINE_TABLE = f"{CATALOG}.{SCHEMA}.silver_iter_quarantine"

KEYS = ["ENTIDAD", "MUN", "LOC"]
REQUIRED = KEYS + ["POBTOT"]

# COMMAND ----------
bronze = spark.table(BRONZE_TABLE)
source_columns = set(bronze.columns)
missing = sorted(set(REQUIRED) - source_columns)
if missing:
    raise ValueError(
        f"Faltan columnas ITER requeridas: {missing}. "
        "Inspecciona encabezados reales y documenta aliases antes de mapear."
    )

# Normalización conservadora: no inventar alias ni cambiar valores originales en Bronze.
df = bronze
for c in KEYS + ["NOM_ENT", "NOM_MUN", "NOM_LOC", "POBTOT", "POBFEM", "POBMAS"]:
    if c in source_columns:
        df = df.withColumn(c, F.trim(F.col(f"`{c}`").cast("string")))

# Clasificación oficial de niveles. 9998/9999 son acumulados especiales.
df = df.withColumn(
    "_record_type",
    F.when(
        (F.col("ENTIDAD") == "00") & (F.col("MUN") == "000") & (F.col("LOC") == "0000"),
        "NATIONAL_TOTAL"
    ).when(
        (F.col("ENTIDAD") == "00") & (F.col("MUN") == "000") & (F.col("LOC") == "9998"),
        "NATIONAL_ONE_HOUSE_SUMMARY"
    ).when(
        (F.col("ENTIDAD") == "00") & (F.col("MUN") == "000") & (F.col("LOC") == "9999"),
        "NATIONAL_TWO_HOUSE_SUMMARY"
    ).when(
        (F.col("ENTIDAD") != "00") & (F.col("MUN") == "000") & (F.col("LOC") == "0000"),
        "STATE_TOTAL"
    ).when(
        (F.col("ENTIDAD") != "00") & (F.col("MUN") != "000") & (F.col("LOC") == "0000"),
        "MUNICIPAL_TOTAL"
    ).when(F.col("LOC") == "9998", "ONE_HOUSE_SUMMARY")
     .when(F.col("LOC") == "9999", "TWO_HOUSE_SUMMARY")
     .otherwise("LOCALITY")
)

# Conversión numérica estricta: marcadores como '*' quedan NULL, no cero.
def as_long(column_name):
    cleaned = F.regexp_replace(F.col(column_name), r"[,\\s]", "")
    return F.when(cleaned.rlike(r"^-?\\d+$"), cleaned.cast(T.LongType())).otherwise(F.lit(None).cast(T.LongType()))

for c in ["POBTOT", "POBFEM", "POBMAS"]:
    if c in df.columns:
        df = df.withColumn(c, as_long(c))

# Validar claves de localidad ordinaria y POBTOT disponible/no negativo.
bad_key = (
    F.col("ENTIDAD").isNull() | (F.length("ENTIDAD") != 2)
    | F.col("MUN").isNull() | (F.length("MUN") != 3)
    | F.col("LOC").isNull() | (F.length("LOC") != 4)
)
bad_population = F.col("POBTOT").isNull() | (F.col("POBTOT") < 0)

locality_candidates = df.filter(F.col("_record_type") == "LOCALITY")
invalid = locality_candidates.filter(bad_key | bad_population).withColumn(
    "_reject_reason", F.when(bad_key, "INVALID_GEOGRAPHIC_KEY").otherwise("INVALID_OR_UNAVAILABLE_POBTOT")
)
valid = locality_candidates.filter(~(bad_key | bad_population))

# Duplicate locality key groups are quarantined in full, not arbitrarily deduplicated.
duplicate_keys = (
    valid.groupBy(*KEYS).count()
    .filter(F.col("count") > 1)
    .select(*KEYS)
)
duplicate_rows = valid.join(duplicate_keys, on=KEYS, how="inner").withColumn(
    "_reject_reason", F.lit("DUPLICATE_LOCALITY_KEY")
)
localities = valid.join(duplicate_keys, on=KEYS, how="left_anti")

summaries = df.filter(F.col("_record_type") != "LOCALITY")

# Preserve summary rows, including repeated national rows across workbooks.
# The source file column allows verification that replicated controls agree.
(invalid.unionByName(duplicate_rows, allowMissingColumns=True)
 .write.format("delta").mode("overwrite").option("overwriteSchema", "true")
 .saveAsTable(QUARANTINE_TABLE))
(localities.write.format("delta").mode("overwrite").option("overwriteSchema", "true")
 .saveAsTable(SILVER_TABLE))
(summaries.write.format("delta").mode("overwrite").option("overwriteSchema", "true")
 .saveAsTable(SUMMARY_TABLE))

print(f"Localities accepted: {localities.count()}")
print(f"Summary/control rows preserved: {summaries.count()}")
print(f"Quarantined locality rows: {invalid.count() + duplicate_rows.count()}")
print("Execution status: NOT VALIDATED; inspect duplicate controls and row classifications.")
