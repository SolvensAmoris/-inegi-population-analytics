# Linaje de datos

**Estado: ESPECIFICADO - NO EJECUTADO.**

| Etapa | Entrada | Transformación | Salida | Evidencia |
|---|---|---|---|---|
| Fuente | 32 libros XLS/XLSX ITER 2020 de INEGI | Descarga sin alterar | Libros originales + manifiesto | URL, nombre, tamaño, fecha, SHA-256 |
| Bronze | libros XLS/XLSX en Unity Catalog Volume | Lectura por libro/hoja como texto; metadatos de procedencia | `bronze_iter_raw` Delta | 32 archivos, esquema, conteos, logs |
| Silver localidades | Bronze | Tipado, claves, validación, duplicados | `silver_iter_locality` | Conteos y cuarentena |
| Silver resumen | Bronze | Clasificación de totales y acumulados | `silver_iter_summary` | Distribución por `_record_type`, coherencia entre libros |
| Gold | Localidades Silver | Agregación por entidad/municipio | `gold_population_by_municipality` | Grano, suma y cobertura |
| Control | Resumen Silver | Comparación del total nacional oficial y suma de localidades | Reporte de conciliación | Diferencias explicadas, sin ajuste artificial |
| Power BI | Gold | Modelo semántico y medidas | PBIX/PBIP | Refresh y KPI contrastado con SQL |

## Invariantes

- Bronze conserva todas las filas y la procedencia de cada libro.
- No se suman filas resumen junto con localidades.
- `LOC=0000`, `9998` y `9999` se clasifican como registros especiales según nivel.
- La posible repetición del total nacional en los 32 libros se verifica por valor distinto; nunca se suma 32 veces.
- Las claves geográficas son texto.
- Marcadores de confidencialidad no se convierten en cero.
- Los duplicados se investigan y se ponen en cuarentena; no se descartan arbitrariamente.
- Gold agrega exclusivamente localidades aceptadas.
