# Plan de validación

**Estado general: NOT_STARTED.**

## Controles técnicos

| ID | Control | Criterio de aceptación | Estado |
|---|---|---|---|
| V-001 | Archivo fuente | Archivo y metadatos registrados; hash reproducible | NOT_STARTED |
| V-002 | Esquema | Campos requeridos cotejados con diccionario oficial | NOT_STARTED |
| V-003 | Claves | ENTIDAD/MUN/LOC preservadas como texto y con formato válido | NOT_STARTED |
| V-004 | Nulos | Nulos clasificados; sin reemplazo automático por cero | NOT_STARTED |
| V-005 | Duplicados | Clave natural duplicada investigada y puesta en cuarentena | NOT_STARTED |
| V-006 | Población | Conteos enteros no negativos; rechazos trazables | NOT_STARTED |
| V-007 | Grano | Una fila por localidad válida en Silver | NOT_STARTED |
| V-008 | Gold | Agregación no duplica localidades ni suma niveles jerárquicos | NOT_STARTED |
| V-009 | Control externo | Total nacional conciliado con 126,014,024 y universo documentado | NOT_STARTED |
| V-010 | Power BI | KPI coincide con Gold consultada en Databricks SQL | NOT_STARTED |

## Control nacional

La cifra 126,014,024 es un valor de referencia, no un permiso para forzar el resultado. La conciliación requiere identificar el indicador oficial, el nivel de agregación y el universo exacto. Los registros de totales, claves especiales o categorías no especificadas deben tratarse según documentación oficial.

## Registro de ejecución

Agregar por ejecución:

- fecha/hora UTC;
- commit del código;
- nombre y SHA-256 de la fuente;
- catálogo/esquema/tablas;
- filas de entrada, aceptadas y rechazadas;
- conteo de claves únicas;
- agregación y filtros;
- resultado de cada control;
- responsable de revisión.

No cambiar `NOT_STARTED` a `VALIDATED` sin evidencia verificable.
