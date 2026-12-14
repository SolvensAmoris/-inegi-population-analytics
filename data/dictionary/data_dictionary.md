# Diccionario de datos | ITER Censo 2020

**Estado: PARCIAL - REQUIERE COTEJO CON EL ARCHIVO Y DICCIONARIO OFICIAL.**

Fuente documental: INEGI, *Principales resultados por localidad (ITER). Descripción de la base de datos*, catálogo 632: https://www.inegi.org.mx/rnm/index.php/catalog/632/related_materials

La documentación del producto refiere 222 categorías/indicadores y la base ITER contiene 221 indicadores. La lista siguiente es un contrato inicial, no una transcripción exhaustiva del diccionario.

| Campo canónico | Alias/columna esperada | Tipo destino | Descripción | Estado |
|---|---|---|---|---|
| `ENTIDAD` | `ENTIDAD` | string | Clave de entidad federativa | Pendiente cotejo |
| `NOM_ENT` | `NOM_ENT` | string | Nombre de entidad | Pendiente cotejo |
| `MUN` | `MUN` | string | Clave de municipio/demarcación | Pendiente cotejo |
| `NOM_MUN` | `NOM_MUN` | string | Nombre de municipio/demarcación | Pendiente cotejo |
| `LOC` | `LOC` | string | Clave de localidad | Pendiente cotejo |
| `NOM_LOC` | `NOM_LOC` | string | Nombre de localidad | Pendiente cotejo |
| `CVEGEO` | No asumir que existe | string | Clave geoestadística concatenada, si la fuente la incluye | Derivar solo con regla oficial |
| `LONGITUD` | `LONGITUD` | decimal/string | Coordenada longitud | Opcional; validar formato |
| `LATITUD` | `LATITUD` | decimal/string | Coordenada latitud | Opcional; validar formato |
| `ALTITUD` | `ALTITUD` | decimal | Altitud | Opcional; validar unidad |
| `POBTOT` | `POBTOT` | long | Población total | Alias observado en servicio INEGI; cotejo pendiente |
| `POBFEM` | `POBFEM` | long | Población femenina | Alias observado en servicio INEGI; cotejo pendiente |
| `POBMAS` | `POBMAS` | long | Población masculina | Alias observado en servicio INEGI; cotejo pendiente |
| `P_0A2` | `P_0A2` | long | Indicador poblacional de intervalo de edad | Alias observado en servicio; descripción exacta pendiente |

## Variables de edad

No se codificará todavía el conjunto `0-2, 3-5, 6-11, 12-14, 15-17, 18-24, 25-59, 60+` como si fuera una clasificación confirmada del ITER. El diccionario oficial debe confirmar para cada columna: nombre mnemónico, rango, longitud, universo, exclusiones, valores no especificados y posible solapamiento.

El servicio geográfico publicado por INEGI muestra campos como `P_0A2`, `P_0A2_F` y `P_0A2_M`; esto no autoriza a extrapolar automáticamente todos los nombres de campos ni a asumir que los grupos propuestos son exhaustivos y mutuamente excluyentes.

## Reglas de tipos

- Claves geográficas: texto, nunca entero; preservar ceros a la izquierda.
- Indicadores de población: entero de 64 bits, nullable si la fuente usa códigos especiales o valores no disponibles.
- Coordenadas: decimal solo después de verificar separador decimal y códigos de no disponibilidad.
- No convertir cadenas vacías, `N/A`, `*` o códigos especiales a cero sin una regla documentada.
- Mantener columnas originales en Bronze; registrar el mapeo aplicado en Silver.

## Fuentes

- Catálogo ITER y documentación: https://www.inegi.org.mx/rnm/index.php/catalog/632/related_materials
- Sistema de consulta SCITEL: https://www.inegi.org.mx/app/scitel/default?ev=3
- Servicio geográfico de campos ITER: https://lcidsig.inegi.org.mx/server/rest/services/Hosted/conjunto_de_datos_iter_01_2020/FeatureServer/0
