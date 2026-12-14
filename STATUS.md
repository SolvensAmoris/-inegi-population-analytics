# Estado del proyecto

**SCAFFOLD - NOT EXECUTED**

## Verificado
- Repositorio público y rama `main`.
- Fuente ITER 2020 identificada en INEGI.
- Distribución documentada: 32 archivos Excel por entidad.
- SCITEL para el evento 2020 (`ev=9`) presenta XLSX por entidad, distribuidos en paquetes ZIP.
- Descriptor de cuarta edición: 276 indicadores.
- Claves de registros resumen: `LOC=0000`, `9998`, `9999`.

## Implementado
- Estructura inicial del repositorio.
- Documentación y notebooks de referencia.
- Clasificación separada de localidades y registros resumen.
- Ingesta diseñada para calcular SHA-256 y guardar manifiesto.

## Pendiente
- Descargar los 32 paquetes y comprobar que los XLSX extraídos correspondan a ITER 2020.
- Registrar manifiesto y SHA-256.
- Cotejar columnas reales y tipos contra cada libro.
- Configurar y ejecutar Databricks.
- Revisar cuarentena, duplicados y cobertura.
- Conciliar el total nacional y la suma de localidades.
- Construir y validar el modelo Power BI.

**No demostrado:** ejecución, tablas Delta, conciliación, PBIX o dashboard. No presentar el scaffold como pipeline validado.
