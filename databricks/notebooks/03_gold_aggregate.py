# Databricks notebook source
# MAGIC %md
# MAGIC # 03 - Agregación Gold
# MAGIC **Estado: NOT_STARTED.** No ejecutar conciliación nacional hasta definir el universo geográfico.
# MAGIC Gold produce agregados por entidad y municipio desde localidades Silver.

# COMMAND ----------
from pyspark.sql import functions as F

CATALOG = "main"                 # TODO: reemplazar
SCHEMA = "inegi_population"      # TODO: reemplazar
SILVER_TABLE = f"{CATALOG}.{SCHEMA}.silver_iter_locality"
GOLD_TABLE = f"{CATALOG}.{SCHEMA}.gold_population_by_municipality"
EXPECTED_NATIONAL_POPULATION = 126_014_024

# COMMAND ----------
silver = spark.table(SILVER_TABLE)

required = {"ENTIDAD", "MUN", "POBTOT"}
missing = sorted(required - set(silver.columns))
if missing:
    raise ValueError(f"Silver table missing required columns: {missing}")

# IMPORTANTE: este agregado supone una fila válida por localidad en Silver.
# Si la fuente contiene registros resumen o claves especiales, documentar y filtrar
# explícitamente antes de agregar. No aplicar un filtro inventado.
group_cols = ["ENTIDAD", "MUN"]
aggregations = [F.sum("POBTOT").cast("long").alias("POBTOT")]
if "POBFEM" in silver.columns:
    aggregations.append(F.sum("POBFEM").cast("long").alias("POBFEM"))
if "POBMAS" in silver.columns:
    aggregations.append(F.sum("POBMAS").cast("long").alias("POBMAS"))

gold = silver.groupBy(*group_cols).agg(*aggregations)

# Reglas de coherencia: sexo puede no sumar exactamente el total por no especificados.
if {"POBFEM", "POBMAS"}.issubset(set(gold.columns)):
    gold = gold.withColumn(
        "_sex_sum_difference",
        F.col("POBTOT") - (F.col("POBFEM") + F.col("POBMAS"))
    )

(gold.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(GOLD_TABLE))

# COMMAND ----------
# Control preliminar. No declara validez si el universo aún no está confirmado.
national_total = gold.agg(F.sum("POBTOT").alias("population")).first()["population"]
difference = None if national_total is None else int(national_total) - EXPECTED_NATIONAL_POPULATION

print(f"Gold table: {GOLD_TABLE}")
print(f"Gold population sum: {national_total}")
print(f"Difference vs reference: {difference}")
print("CONTROL STATUS: NOT VALIDATED")
print(
    "A zero difference is necessary but not sufficient: confirm that input rows "
    "represent the correct non-overlapping geographic universe and that no summary "
    "records were double-counted before marking the control VALIDATED."
)
