# Casal Arena València – web

Web estática de 6 páginas (HTML + CSS + JS, sin dependencias ni servidor). Abrir `index.html` o servir con `python3 -m http.server`.

Páginas: `index.html`, `quienes-somos.html`, `carta.html`, `el-local.html`, `valencia-basket.html`, `contacto.html`.

## Qué editar
- `data/carta.js` – páginas originales de la carta (`paginas`, imágenes en `assets/img/carta/`) y versión en texto (`hojas`). La carta real (transcrita de la carta de Google Maps, sept 2026) con precios y alérgenos. Los iconos "huevo", "sesamo", "soja" y "frutos" no tienen nombre confirmado: revisar con la leyenda oficial.
- `data/partidos.js` – partidos del Valencia Basket (calendario oficial descargado el 2026-10-01). Los pasados se ocultan solos.
- `data/contacto.js` – dirección, horario y redes sociales. El estado «abierto ahora» se calcula con este horario.
- Cabecera, pie y textos de las páginas: `scripts/build.py`; después ejecutar `python3 scripts/build.py` para regenerar los HTML.
- `scripts/descargar-datos.sh` – descarga el calendario oficial para actualizarlo.

## Archivos
- `assets/` – imágenes, vídeo y fuentes (Instrument Serif, Manrope y EB Garamond para la carta, alojadas en el propio sitio).
- `originales/` – material original sin tocar.
- Logo: `logo-casal-arena.png` (dorado, fondos oscuros) y `logo-casal-arena-oscuro.png` (fondos claros). Transparentes.

## Publicación
La web se publica con GitHub Pages desde la rama `claude/inspiring-einstein-ezq7tr` en https://casalarena.com.
Si un cambio no aparece: pestaña Actions → "pages build and deployment" → comprobar que el último está en verde
(si falló, "Re-run all jobs"). Después, recarga forzada o ventana privada.

## Horario sincronizado con Google
- `data/contacto.js`: horario manual (respaldo). `data/horario-google.js`: horario leído de la ficha de Google (si no es `null`, manda este).
- `scripts/sync-horario-google.py` lo actualiza (Places API) y `.github/workflows/sync-horario.yml` lo ejecuta cada día.
- Requisitos: secreto `GOOGLE_MAPS_API_KEY` en GitHub (Settings → Secrets and variables → Actions) y que esta rama sea la predeterminada,
  porque GitHub solo lanza tareas programadas desde la rama predeterminada. Para probar: Actions → "Sincronizar horario con Google" → Run workflow.
- Distingue el horario habitual de los días especiales (festivos): estos salen como «Horario especial» bajo la tabla y en el aviso «Abierto ahora».
