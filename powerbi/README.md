# Modelo Power BI

**Estado: NOT_STARTED.** No existe PBIX validado en este scaffold.

## Modelo propuesto

- `Fact_Population`: población e indicadores agregados al grano geográfico definido.
- `Dim_Geography`: claves y nombres de entidad, municipio y localidad.
- `Dim_Sex`: opcional; solo si se deriva una tabla larga de indicadores por sexo comparables.
- `Dim_AgeGroup`: opcional; solo después de cotejar intervalos, universos y exclusiones del diccionario ITER.

Relación esperada: `Dim_Geography[GeographyKey]` (1) → `Fact_Population[GeographyKey]` (*), filtro en una dirección.

No usar relación muchos-a-muchos para ocultar una clave geográfica mal definida. La tabla de hechos debe tener un grano único.

## Construcción

1. Conectar a Databricks SQL Warehouse.
2. Importar o DirectQuery la tabla Gold elegida; documentar el modo.
3. Crear dimensión geográfica con clave única.
4. Crear medidas desde `measures.dax`.
5. Verificar KPI contra consulta SQL equivalente.
6. Guardar el proyecto PBIP/PBIX y capturas reales en `powerbi/screenshots/`.

No agregar capturas simuladas ni marcar el dashboard como terminado antes de una actualización real.
