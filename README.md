# Analítica demográfica de México | Censo 2020 (INEGI)

<sub>Proyecto de portafolio para PL-300, Power BI, Databricks y PySpark.</sub>

> **Estado: SCAFFOLD - NOT COMPLETED**  
> Ninguna ingesta, transformación, prueba, conciliación ni visualización se declara ejecutada o validada en esta versión.

## 1. Problema

Construir un flujo reproducible para explorar la distribución territorial de la población mexicana a partir de los Principales Resultados por Localidad (ITER) del Censo de Población y Vivienda 2020. El proyecto separa la preservación de la fuente, la normalización, la agregación analítica y la presentación en Power BI.

El grano de la fuente ITER es geográfico (localidad). **No es un microdato de personas**. Por ello, las variables de sexo y edad se tratarán como indicadores agregados publicados por INEGI. No se crearán personas ficticias ni se inferirán categorías de edad que no estén confirmadas en el diccionario oficial.

## 2. Fuente de datos

- Institución: Instituto Nacional de Estadística y Geografía (INEGI).
- Operación: Censo de Población y Vivienda 2020.
- Producto: Principales resultados por localidad (ITER).
- Cobertura documentada: 2,453 municipios de 31 entidades y 16 demarcaciones territoriales de Ciudad de México; 189,432 localidades y 221 indicadores.
- Portal oficial: https://www.inegi.org.mx/programas/ccpv/2020/
- Sistema de consulta territorial: https://www.inegi.org.mx/app/scitel/default?ev=3
- Catálogo/metadatos ITER: https://www.inegi.org.mx/rnm/index.php/catalog/632/related_materials

Los archivos de datos no se versionan en Git. Descarga el producto oficial, conserva el archivo original y registra nombre, fecha, tamaño y SHA-256 en el manifiesto local. El formato y la distribución disponibles pueden variar por producto/entidad; el notebook de Bronze parte de un CSV delimitado configurable. No renombres ni alteres el archivo original para hacerlo encajar.

## 3. Arquitectura propuesta

```text
INEGI ITER 2020 (archivo oficial)
        |
        v
Databricks Volume / landing
        |
        v
BRONZE: copia tabular cruda + metadatos de ingesta
        |
        v
SILVER: nombres normalizados, claves como texto,
        tipos numéricos, cuarentena y control de duplicados
        |
        v
GOLD: agregados analíticos con grano declarado
        |
        +--------------------+
        |                    |
        v                    v
Power BI semantic model   Databricks SQL Warehouse
        |
        v
Dashboard demográfico
```

Las tablas Delta se publicarán en Unity Catalog. Los nombres de catálogo, esquema, volumen y tablas se configuran en los notebooks; no se incluyen credenciales.

## 4. Modelo analítico

### Grano de origen

Una fila por unidad geográfica ITER según la estructura del archivo oficial seleccionado. Antes de agregar, se debe determinar si el archivo contiene únicamente localidades o también registros resumen. La clave geográfica propuesta es `CVEGEO` si existe en el archivo; de lo contrario se construye a partir de claves oficiales ENT, MUN y LOC, preservando ceros a la izquierda.

### Tablas objetivo

- `silver.iter_locality`: una fila por localidad, con claves y atributos territoriales, además de indicadores censales validados.
- `gold.population_by_geography`: población agregada al nivel geográfico declarado. La primera entrega debe ser por entidad y municipio.
- Dimensiones Power BI propuestas: `Dim_Geography`, `Dim_Sex` y `Dim_AgeGroup`.

**Decisión de modelado pendiente:** ITER publica indicadores agregados por sexo y grupos/intervalos de edad. No hay una fila individual por persona que permita relacionar una dimensión de sexo y otra de edad como si fueran atributos individuales. En la primera versión, `POBFEM` y `POBMAS` serán medidas/columnas agregadas. `Dim_Sex` y `Dim_AgeGroup` solo se incorporarán si se implementa una tabla de hechos larga derivada de indicadores comparables y confirmados en el diccionario. No se fabricarán combinaciones ni se sumarán intervalos solapados.

## 5. Indicadores y medidas DAX propuestas

Las medidas siguientes presuponen que el modelo contiene las columnas validadas `POBTOT`, `POBFEM` y `POBMAS`, y que la tabla de hechos está al grano de localidad o de una agregación geográfica no duplicada.

```DAX
Población total =
SUM ( Fact_Population[POBTOT] )

Población femenina =
SUM ( Fact_Population[POBFEM] )

Población masculina =
SUM ( Fact_Population[POBMAS] )

Participación femenina % =
DIVIDE ( [Población femenina], [Población total] )

Participación masculina % =
DIVIDE ( [Población masculina], [Población total] )

Ranking municipal =
RANKX (
    ALLSELECTED ( Dim_Geography[Municipio] ),
    [Población total],
    ,
    DESC,
    DENSE
)
```

No se propone variación interanual: el Censo 2020 es un corte censal y no una serie anual comparable por sí mismo.

## 6. Validación y control nacional

Valor de referencia comunicado para población nacional: **126,014,024**. Es un control externo que debe contrastarse con la tabla/indicador oficial correspondiente y con el universo geográfico correcto.

No se debe sumar indiscriminadamente un archivo que mezcle localidades con totales municipales/estatales/nacionales. La conciliación se ejecutará únicamente después de documentar:
1. el nivel de cada registro;
2. el filtro exacto de localidades/unidades válidas;
3. el tratamiento de claves especiales, registros sin desglose y valores no especificados;
4. la correspondencia del universo con el total nacional de referencia.

El proyecto no declarará `VALIDATED` hasta que el total reproducido, el universo y la regla de agregación estén documentados y conciliados. Una diferencia no se corregirá con un factor arbitrario.

## 7. Estructura del repositorio

```text
.
├── README.md
├── data/
│   ├── README.md
│   └── dictionary/
│       └── data_dictionary.md
├── databricks/
│   └── notebooks/
│       ├── 01_bronze_ingest.py
│       ├── 02_silver_clean.py
│       └── 03_gold_aggregate.py
├── docs/
│   ├── lineage.md
│   └── validation.md
└── powerbi/
    ├── README.md
    └── measures.dax
```

## 8. Cómo reproducir (cuando se complete la configuración)

1. Descarga el ITER 2020 desde el portal oficial de INEGI y conserva el archivo fuente sin modificar.
2. Sube el archivo a un Unity Catalog Volume con acceso de lectura para el job/notebook.
3. Configura catálogo, esquema, volumen y ruta del archivo en los notebooks.
4. Revisa el diccionario oficial y completa el mapeo de columnas. Los notebooks deben detenerse si faltan campos obligatorios.
5. Ejecuta Bronze, Silver y Gold en ese orden.
6. Registra los conteos, rechazos, duplicados, claves geográficas y conciliación nacional.
7. Conecta Power BI a las tablas Gold mediante Databricks SQL Warehouse.
8. Guarda el proyecto Power BI y evidencia visual solo después de una actualización real.

## 9. Estado de entregables

| Entregable | Estado |
|---|---|
| Estructura del repositorio | `IN_PROGRESS` |
| Fuente oficial seleccionada | `IN_PROGRESS` |
| Diccionario completo cotejado contra archivo | `NOT_STARTED` |
| Ingesta Bronze ejecutada | `NOT_STARTED` |
| Limpieza Silver ejecutada | `NOT_STARTED` |
| Agregación Gold ejecutada | `NOT_STARTED` |
| Conciliación con total nacional | `NOT_STARTED` |
| Modelo Power BI | `NOT_STARTED` |
| Dashboard y capturas | `NOT_STARTED` |
| Conexión Databricks SQL → Power BI | `NOT_STARTED` |

## 10. Licencia y uso

Consulta los términos de libre uso publicados por INEGI para la fuente. La licencia de este código del proyecto deberá definirse por separado antes de conceder permisos de reutilización.
