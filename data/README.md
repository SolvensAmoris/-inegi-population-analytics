# Datos

Los archivos originales de INEGI no se almacenan en Git para evitar duplicación, problemas de tamaño y pérdida de trazabilidad.

## Procedimiento

1. Descarga el producto ITER del Censo 2020 desde https://www.inegi.org.mx/programas/ccpv/2020/.
2. Conserva una copia inmutable del archivo descargado.
3. Registra nombre, formato, tamaño, fecha de descarga y SHA-256 en un manifiesto local (no subir datos restringidos ni credenciales).
4. Copia el archivo al volumen de aterrizaje de Unity Catalog.
5. Completa `data/dictionary/data_dictionary.md` cotejando los nombres reales de las columnas y el diccionario oficial.

El notebook Bronze acepta un CSV delimitado configurable. Si el archivo descargado es XLSX, conviértelo mediante un proceso documentado y reproducible, sin editar manualmente los valores. Registra el hash tanto del original como del CSV derivado.
