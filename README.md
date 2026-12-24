# Spring Step · Radar de búsquedas en Colombia

Dashboard de demanda de búsqueda en Google (Colombia) para Spring Step, las marcas que vende, su competencia y las temporadas de calzado.

**Dashboard:** https://sebastianromero-rebold.github.io/SearchSpringStep/
**Datos:** los CSV de `data/`. El dashboard no usa Google Sheets.

## Capítulos
1. **Spring Step:** marca, variantes y búsquedas asociadas.
2. **Marcas vendidas:** marcas y submarcas de la tienda.
3. **Competencia:** los competidores definidos por el cliente y otros del sector, marcados con `*`. Desde el 24 de diciembre de 2026 incluye CalzAcosta y ya no incluye Bosi ni Vélez.
4. **Temporada:** keywords del calendario 2027.

## Share of Search
Búsquedas de Spring Step ÷ (búsquedas de Spring Step + búsquedas de sus competidores), mes a mes. Las marcas vendidas tienen su propio share: búsquedas de la marca ÷ búsquedas de todas las marcas vendidas. El dashboard permite calcularlo con todos los competidores o solo con la lista inicial del cliente (sin los marcados con `*`).

## Qué hay que saber de los datos
- Fuente: Planificador de palabras clave de Google Ads. Google publica **por mes** y con cifras redondeadas. La revisión se hace cada día hábil, pero los números cambian cuando sale un mes nuevo.
- `config/seguimiento.json` congela las keywords seguidas para que los totales sean comparables. Para volver a elegirlas, se borra ese archivo.
- Los meses que Google deja de ofrecer se conservan desde `data/datos.csv`.
- Las variantes con la misma serie se cuentan una sola vez.

## Actualización
**Antes de publicar:** ejecutar `git status`. Si faltan archivos (por ejemplo `app.js`, `config.js` o `scripts/`), detenerse y avisar: nunca subir esas eliminaciones, porque el sitio dejaría de funcionar. Agregar al commit solo los archivos que cambiaron, uno por uno, sin `git add -A` ni `commit -a`.

1. Consultar el Planificador (solo lectura) con todos los lotes de `config/lotes.json` (48; el último es CalzAcosta), Colombia, español y todo el histórico. `scripts/planificador.js` ayuda a recorrerlos.
2. `python -X utf8 -I scripts/procesar.py <carpeta_csv> .`
3. Actualizar `REVISADO` en `config.js` y publicar los archivos de `data/`. No se sube ningún Google Sheet.
4. Si no hay mes nuevo, basta con actualizar `REVISADO` en `config.js`.
