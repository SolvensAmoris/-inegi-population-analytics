# Linaje de datos

**Estado: ESPECIFICADO - NO EJECUTADO.**

| Etapa | Entrada | Transformación | Salida | Evidencia requerida |
|---|---|---|---|---|
| Fuente | ITER Censo 2020 descargado de INEGI | Ninguna; conservar original | Archivo inmutable + manifiesto | URL, fecha, nombre, tamaño, SHA-256 |
| Bronze | CSV fuente en Unity Catalog Volume | Lectura como texto; metadatos de ingesta | `bronze_iter_raw` Delta | Ruta, esquema, conteo y ejecución |
| Silver | Bronze | Mapeo validado, tipos, claves, cuarentena, duplicados | `silver_iter_locality` Delta | Conteos entrada/aceptados/rechazados, reglas |
| Gold | Silver | Agregación al grano municipal/entidad | `gold_population_by_municipality` Delta | Grano, filtros, conteos y reconciliación |
| Power BI | Gold | Modelo semántico, medidas y visuales | PBIX/PBIP y capturas | Refresh real y KPI conciliado |

## Invariantes

- Bronze no sustituye el archivo original.
- Claves geográficas permanecen como texto.
- No se eliminan duplicados silenciosamente.
- Toda fila rechazada debe poder rastrearse a su fuente y razón.
- Gold declara su grano y su universo.
- Power BI y Databricks SQL deben consultar el mismo conjunto Gold para comparar KPI.
