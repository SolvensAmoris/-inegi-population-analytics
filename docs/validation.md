# Plan de validación

**Estado general: NOT_STARTED.**

| ID | Control | Criterio | Estado |
|---|---|---|---|
| V-001 | Cobertura fuente | 32 libros XLS/XLSX presentes; manifiesto y SHA-256 | NOT_STARTED |
| V-002 | Dependencias | pandas/xlrd/openpyxl disponibles y versión registrada | NOT_STARTED |
| V-003 | Esquema | Encabezados cotejados con descriptor oficial | NOT_STARTED |
| V-004 | Claves | ENTIDAD/MUN/LOC como texto, anchos 2/3/4 | NOT_STARTED |
| V-005 | Clasificación | Totales y acumulados 0000/9998/9999 separados | NOT_STARTED |
| V-006 | Confidencialidad | '*' y no disponibles no convertidos a cero | NOT_STARTED |
| V-007 | Duplicados | Localidades duplicadas investigadas y cuarentenadas | NOT_STARTED |
| V-008 | Control nacional replicado | Registros nacionales de los libros concuerdan entre sí | NOT_STARTED |
| V-009 | Gold | Solo localidades ordinarias, una fila por clave | NOT_STARTED |
| V-010 | Conciliación | Total oficial vs benchmark y suma de localidades explicados | NOT_STARTED |
| V-011 | Power BI | KPI coincide con Gold vía SQL | NOT_STARTED |

## Conciliación nacional

Referencia externa de trabajo: **126,014,024**. No es una meta que deba imponerse.

Se comparan tres magnitudes distintas:
1. Registro oficial nacional `ENTIDAD=00, MUN=000, LOC=0000`.
2. Suma de localidades ordinarias, excluyendo registros resumen.
3. Benchmark externo 126,014,024.

Una diferencia puede relacionarse con el universo de publicación, registros confidenciales de localidades de una/dos viviendas, cobertura o problemas de ingestión. Debe investigarse con las filas fuente y el descriptor. No aplicar factores ni ajustes para hacer coincidir cifras.

## Registro por ejecución

- Fecha/hora UTC y commit de código.
- 32 nombres de archivo, tamaños y SHA-256.
- Versión de runtime, pandas y openpyxl.
- Catálogo, esquema y tablas Delta.
- Filas por archivo, nivel y clasificación.
- Filas aceptadas, rechazadas y duplicadas.
- Valores nacionales distintos entre libros.
- Suma de localidades y diferencias.
- Resultado de cada control y responsable de revisión.

No cambiar `NOT_STARTED` a `VALIDATED` sin evidencia verificable.
