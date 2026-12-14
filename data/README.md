# Datos fuente

## Producto

ITER 2020, Principales resultados por localidad. INEGI documenta 32 archivos Excel, uno por entidad federativa.

- Descarga SCITEL: https://www.inegi.org.mx/app/scitel/Default?ev=9
- Descriptor (cuarta edición): https://www.inegi.org.mx/app/scitel/doc/descriptor/fd_iter_cpv2020.pdf

En la página del evento 2020 (`ev=9`), SCITEL presenta un XLSX por entidad. Los enlaces individuales entregan paquetes ZIP; conserva el ZIP original y extrae el XLSX sin modificarlo. La ruta directa debe verificarse por contenido, no solo por extensión.

## Aterrizaje

Conservar los 32 ZIP originales fuera de Git y colocar los 32 XLSX extraídos en una carpeta exclusiva del Unity Catalog Volume, por ejemplo:

`/Volumes/main/inegi_population/landing/iter_2020/`

No editar, renombrar ni sobrescribir los originales. El notebook Bronze procesa los libros encontrados y registra el nombre de cada uno como procedencia.

Antes de ejecutar:
1. Confirmar que estén presentes los 32 libros esperados.
2. Abrir una muestra y verificar título, edición, hoja y encabezados.
3. Registrar nombre, tamaño, fecha de descarga y SHA-256 en un manifiesto.
4. Comprobar que el clúster tenga `pandas` y `openpyxl`.
5. Inspeccionar hoja, encabezados y estructura de cada archivo.

No convertir manualmente a CSV como paso implícito. Si se genera un derivado, conservar el original y registrar herramienta, versión, parámetros y hash del derivado.
