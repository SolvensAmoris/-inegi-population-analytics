# Datos fuente

## Producto

ITER 2020, Principales resultados por localidad. INEGI documenta 32 archivos XLSX, uno por entidad federativa.

- Descarga SCITEL: https://www.inegi.org.mx/app/scitel/Default?ev=3
- Descriptor (cuarta edición): https://www.inegi.org.mx/app/scitel/doc/descriptor/fd_iter_cpv2020.pdf

## Aterrizaje

Guardar los 32 libros originales en una carpeta exclusiva del Unity Catalog Volume, por ejemplo:

`/Volumes/main/inegi_population/landing/iter_2020/`

No editar, renombrar ni sobrescribir los originales. El notebook Bronze procesa los XLSX encontrados en esa carpeta y registra el nombre de cada libro como procedencia.

Antes de ejecutar:
1. Confirmar que estén presentes los 32 libros esperados.
2. Registrar nombre, tamaño, fecha de descarga y SHA-256 en un manifiesto.
3. Comprobar que el clúster tenga `pandas` y `openpyxl`.
4. Inspeccionar hoja, encabezados y estructura de cada archivo.

No convertir manualmente a CSV como paso implícito. Si se genera un derivado, conservar el original y registrar herramienta, versión, parámetros y hash del derivado.
