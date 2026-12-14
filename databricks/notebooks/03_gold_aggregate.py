# Databricks notebook source
# MAGIC %md
# MAGIC # 03 - Gold: agregación y conciliación independiente
# MAGIC **Estado: SCAFFOLD - NOT EXECUTED.**
# MAGIC Gold agrega solo localidades Silver. Los totales oficiales se leen desde la tabla de resumen.

# COMMAND ----------
from pyspark.sql import functions as F

CATALOG = "main"
SCHEMA = "inegi_population"
SILVER_TABLE = f"{CATALOG}.{SCHEMA}.silver_iter_locality"
SUMMARY_TABLE = f"{CATALOG}.{SCHEMA}.silver_iter_summary"
GOLD_TABLE = f"{CATALOG}.{SCHEMA}.gold_population_by_municipality"
EXPECTED_NATIONAL_POPULATION = 126_014_024

# COMMAND ----------
localities = spark.table(SILVER_TABLE)
summaries = spark.table(SUMMARY_TABLE)

required = {"ENTIDAD", "MUN", "LOC", "POBTOT"}
missing = sorted(required - set(localities.columns))
if missing:
    raise ValueError(f"Silver locality table missing: {missing}")

# Defensive assertion: summary codes must never enter locality aggregation.
if localities.filter(
    (F.col("LOC") == "0000") | (F.col("LOC") == "9998") | (F.col("LOC") == "9999")
).limit(1).count():
    raise ValueError("Silver locality table contains summary/special LOC codes. Stop.")

# Coverage gate before publishing Gold: require all 32 state/territorial codes.
state_rows = summaries.filter(F.col("_record_type") == "STATE_TOTAL")
state_codes = state_rows.select("ENTIDAD").distinct().count()
if state_codes != 32:
    raise ValueError(
        f"Expected 32 distinct entity codes in state summaries; found {state_codes}. "
        "Check missing/duplicate workbooks and source edition."
    )

aggregations = [F.sum("POBTOT").cast("long").alias("POBTOT")]
for c in ["POBFEM", "POBMAS"]:
    if c in localities.columns:
        aggregations.append(F.sum(c).cast("long").alias(c))

gold = localities.groupBy("ENTIDAD", "MUN").agg(*aggregations)

# Official national total: allow replicated copies across entity workbooks only
# if they all agree. Never sum the replicated national row across 32 files.
national_rows = summaries.filter(F.col("_record_type") == "NATIONAL_TOTAL")
national_values = [r["POBTOT"] for r in national_rows.select("POBTOT").distinct().collect()]
if len(national_values) != 1 or national_values[0] is None:
    raise ValueError(
        f"Expected exactly one distinct official national POBTOT value; found {national_values}. "
        "Inspect workbook coverage and summary-row consistency."
    )
official_national = int(national_values[0])

# Publish Gold only after source coverage and national control checks pass.
(gold.write.format("delta").mode("overwrite").option("overwriteSchema", "true")
 .saveAsTable(GOLD_TABLE))

# Optional external benchmark is a comparison, not a value to force.
locality_sum = localities.agg(F.sum("POBTOT").alias("total")).first()["total"]
locality_sum = None if locality_sum is None else int(locality_sum)
benchmark_difference = official_national - EXPECTED_NATIONAL_POPULATION
locality_difference = None if locality_sum is None else official_national - locality_sum

print(f"Gold table: {GOLD_TABLE}")
print(f"Distinct entity summary codes: {state_codes}")
print(f"Official national summary POBTOT: {official_national}")
print(f"Reference benchmark: {EXPECTED_NATIONAL_POPULATION}")
print(f"Official summary minus benchmark: {benchmark_difference}")
print(f"Sum of ordinary localities: {locality_sum}")
print(f"Official summary minus locality sum: {locality_difference}")
print("CONTROL STATUS: NOT VALIDATED")
print("A difference requires explanation of coverage, confidentiality and source universe; do not force a match.")
