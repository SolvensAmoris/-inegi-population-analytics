# Analítica demográfica de México | Censo 2020 (INEGI)

<sub>Proyecto reproducible de analítica demográfica con Databricks, PySpark y Power BI.</sub>

> **Estado: SCAFFOLD - NOT EXECUTED**  
> No se han descargado los archivos fuente ni ejecutado notebooks, pruebas, conciliaciones o visualizaciones.

## 1. Objetivo y unidad estadística

Construir un flujo trazable sobre los **Principales resultados por localidad (ITER), Censo 2020**. ITER contiene indicadores agregados por unidad geográfica; no son microdatos individuales ni registros de personas.

La unidad de análisis de Silver será una localidad identificada por `ENTIDAD + MUN + LOC`. Los registros de totales nacionales, estatales, municipales y acumulados de localidades pequeñas se conservarán como controles separados, nunca como localidades sumables.

## 2. Fuente oficial

- Producto: Principales resultados por localidad (ITER), Censo de Población y Vivienda 2020.
- Descarga: https://www.inegi.org.mx/app/scitel/Default?ev=3
- Portal Censo 2020: https://www.inegi.org.mx/programas/ccpv/2020/
- Descriptor, cuarta edición: https://www.inegi.org.mx/app/scitel/doc/descriptor/fd_iter_cpv2020.pdf
- Catálogo RNM: https://www.inegi.org.mx/rnm/index.php/catalog/632/related_materials

La ficha de INEGI documenta **32 archivos Excel, uno por entidad federativa**. El descriptor de cuarta edición describe **276 indicadores**. Una ficha de catálogo más antigua menciona 221; para definiciones y estructura prevalece el descriptor de cuarta edición, sin asumir que todas las ediciones son intercambiables.

## 3. Registros especiales: regla crítica

El descriptor define registros resumen mediante claves geográficas:

| Nivel | ENTIDAD | MUN | LOC |
|---|---|---|---|
| Total nacional | 00 | 000 | 0000 |
| Nacional, localidades de una vivienda | 00 | 000 | 9998 |
| Nacional, localidades de dos viviendas | 00 | 000 | 9999 |
| Total entidad | distinta de 00 | 000 | 0000 |
| Total municipio | distinta de 00 | distinto de 000 | 0000 |
| Acumulados de una/dos viviendas | según nivel | según nivel | 9998 / 9999 |

**No sumar indiscriminadamente `POBTOT`.** Los XLSX pueden incluir niveles jerárquicos y acumulados. El pipeline clasifica los registros resumen y los separa de las localidades. Los códigos 9998/9999 no son claves de localidad ordinaria.

El descriptor también indica que, por confidencialidad, las localidades con una o dos viviendas solo exponen determinados indicadores, entre ellos `POBTOT`, `VIVTOT` y `TVIVHAB`. Los asteriscos/no disponibles no se convierten en cero.

## 4. Arquitectura

```text
32 XLSX oficiales (uno por entidad)
          |
          v
BRONZE: filas originales + archivo de procedencia
          |
          v
SILVER: tipado + clasificación geográfica
        |                         |
        v                         v
localidades válidas         registros resumen
        |                         |
        v                         v
GOLD: agregación municipal  controles oficiales
        |
        v
Power BI
```

Bronze conserva todas las filas y la procedencia. Silver separa localidades y resúmenes. Gold agrega únicamente localidades válidas. Los controles oficiales se contrastan por separado.

## 5. Control nacional

Referencia externa de trabajo: **126,014,024**. No es un valor que deba forzarse.

Se evaluarán por separado:
1. El registro nacional oficial `00/000/0000`.
2. La suma de localidades ordinarias.
3. La diferencia entre ambos universos, explicada con evidencia.
4. La repetición del registro nacional entre los 32 libros, que debe comprobarse y no multiplicarse por 32.

Una diferencia no se corrige con factores arbitrarios. El proyecto no se declara validado hasta documentar universo, cobertura, reglas y conciliación.

## 6. Ejecución propuesta

1. Descargar los 32 XLSX desde SCITEL y conservarlos sin modificar.
2. Registrar nombre, tamaño, fecha y SHA-256 de cada archivo.
3. Colocarlos en un Unity Catalog Volume, en una carpeta exclusiva.
4. Verificar dependencias de lectura XLSX (pandas/openpyxl) en el clúster.
5. Ejecutar Bronze, Silver y Gold en orden.
6. Revisar conteos, archivos faltantes, esquema, claves, duplicados y cuarentena.
7. Conciliar el total oficial y la suma de localidades antes de Power BI.

Los notebooks son especificaciones de trabajo; no se afirma que estén ejecutados ni que el entorno Databricks esté configurado.

## 7. Entregables y estado

| Entregable | Estado |
|---|---|
| Estructura y documentación | IMPLEMENTADO (scaffold) |
| Fuente oficial identificada | VERIFICADO |
| 32 archivos descargados y hasheados | PENDIENTE |
| Diccionario cotejado contra XLSX reales | PENDIENTE |
| Bronze ejecutado | NO EJECUTADO |
| Silver y clasificación de registros | NO EJECUTADO |
| Gold y conciliación | NO EJECUTADO |
| Modelo y dashboard Power BI | NO IMPLEMENTADO |

## 8. Licencia

Consultar los términos de uso de INEGI. La licencia del código del proyecto se definirá por separado.
