# Herramientas (solo para regenerar desde el PDF)

**No hacen falta para cambiar marca, logo o fotos**: eso se hace en `assets/config.js` (ver el README principal).

Estos scripts en Python (PyMuPDF + Pillow + Playwright) convirtieron el PDF "FASTER (ES)" en los archivos de `assets/`. Sirven si cambian otros textos o el diseño del PDF. Las rutas están escritas para el entorno donde se generaron (`/home/claude/...`), así que hay que ajustarlas arriba de cada script.

Orden de uso:

1. `mark.py`, `recolor.py`, `redtext.py`, `layout.py`, `gray.py`: ediciones del PDF (Faster→Marca, amarillo→verde #00db61, rojo→blanco, reordenar textos, fondos grises).
2. `split.py`: separa cada página en fondo sin texto (`sN-bg.jpg`) y textos en alta resolución (`sN-tx.png`) y anota la posición de cada línea (`manifest_raw.json`).
3. `brandify.py`: deja transparente el gris de las slides con foto (`sN-bg.png`), quita los recuadros "LOGO" y anota las líneas con la palabra Marca (`brand.json`).
4. `mkdata.py`: junta todo en `assets/deck-data.js` (tipo de entrada de cada slide, líneas, marca, logos, fotos).
5. `finals.py` y `record2.py`: capturas del estado final de cada slide y video de toda la presentación, para revisar.

Dependencias: `pip install pymupdf pillow playwright` y `playwright install chromium`; para el video, `ffmpeg`.
