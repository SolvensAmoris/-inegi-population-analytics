# Diccionario de datos | ITER Censo 2020

**Estado: PARCIAL.** Basado en el descriptor oficial de cuarta edición. La correspondencia exacta con los encabezados de los 32 XLSX aún debe cotejarse después de descargarlos.

Fuente principal: INEGI, *Principales resultados por localidad (ITER), Cuarta edición* (2022):  
https://www.inegi.org.mx/app/scitel/doc/descriptor/fd_iter_cpv2020.pdf

El descriptor de cuarta edición describe **276 indicadores**. El catálogo RNM conserva una ficha anterior que menciona 221; no mezclar cifras de ediciones/documentos distintos.

## Identificación geográfica

| Campo | Tipo de tratamiento | Descripción |
|---|---|---|
| `ENTIDAD` | string, 2 caracteres | Clave de entidad federativa |
| `NOM_ENT` | string | Nombre de entidad |
| `MUN` | string, 3 caracteres | Clave de municipio/demarcación |
| `NOM_MUN` | string | Nombre de municipio/demarcación |
| `LOC` | string, 4 caracteres | Clave de localidad o clave especial |
| `NOM_LOC` | string | Nombre de localidad/registro |
| `LONGITUD` | string inicialmente | Coordenada en formato documentado por INEGI |
| `LATITUD` | string inicialmente | Coordenada en formato documentado por INEGI |
| `ALTITUD` | string inicialmente | Altitud; validar unidad y codificación |

No asumir que existe una columna `CVEGEO`. Si se deriva, concatenar claves como texto con anchos oficiales: 2 + 3 + 4 caracteres. Nunca convertir las claves a enteros.

## Indicadores de población

| Campo | Tipo destino | Descripción |
|---|---|---|
| `POBTOT` | nullable long | Población total |
| `POBFEM` | nullable long | Población femenina |
| `POBMAS` | nullable long | Población masculina |
| `P_0A2` y variantes | nullable long | Indicador de población por intervalo; confirmar etiqueta, universo y variantes en descriptor |

`POBTOT` incluye las consideraciones de cobertura y no especificación indicadas por el descriptor. No asumir que `POBFEM + POBMAS = POBTOT`; los casos no especificados pueden explicar diferencias.

## Claves de registros resumen

| ENTIDAD | MUN | LOC | Clasificación |
|---|---|---|---|
| 00 | 000 | 0000 | Total nacional |
| 00 | 000 | 9998 | Total nacional de localidades de una vivienda |
| 00 | 000 | 9999 | Total nacional de localidades de dos viviendas |
| distinta de 00 | 000 | 0000 | Total entidad |
| distinta de 00 | distinto de 000 | 0000 | Total municipio/demarcación |
| según nivel | según nivel | 9998 | Acumulado de localidades de una vivienda |
| según nivel | según nivel | 9999 | Acumulado de localidades de dos viviendas |

Los registros anteriores no son localidades ordinarias. Se clasifican como controles y se excluyen de la agregación Gold de localidades para evitar doble conteo.

## Confidencialidad y valores no disponibles

Para localidades con una o dos viviendas, el descriptor limita la publicación de indicadores por confidencialidad. Entre los indicadores disponibles se encuentran `POBTOT`, `VIVTOT` y `TVIVHAB`; otros pueden aparecer como asteriscos. No convertir `*`, vacío o códigos especiales a cero. Mantener el valor original en Bronze y mapearlo a NULL únicamente en Silver con una regla documentada.

## Reglas de tipado

- Claves geográficas: texto, preservar ceros a la izquierda.
- Indicadores: entero nullable de 64 bits; validar separadores y marcadores.
- Coordenadas: preservar texto en Bronze; parsear solo después de verificar formato.
- No asumir grupos de edad exhaustivos, mutuamente excluyentes ni sumables sin leer sus definiciones.
- Registrar alias reales de cada columna después de inspeccionar los XLSX.
