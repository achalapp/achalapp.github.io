# achalapp.github.io

El sitio de Achalapp, laboratorio de servicios digitales de Córdoba, publicado en https://achalapp.github.io. Cada push a main lo publica.

## Cambiarlo
`index.fuente.html` es la fuente del inicio y `productos/textos.json` la de las páginas de producto. Después de editarlas:
```bash
python3 armar.py
(cd productos && python3 armar.py)
```

Hacen falta `cwebp` y Pillow (`brew install webp`, `pip3 install pillow`): las piedras se achican a `piedras/web/` y `piedras/chica/`. `python3 armar.py --inline` arma un inicio de un solo archivo, para abrirlo sin servidor.

## Buscadores y redes
`seo.py` escribe canonical, Open Graph, datos estructurados y `sitemap.xml`. Las imágenes para compartir están en `og/`; si cambia un título o se suma un producto, se rehacen con `python3 og/armar.py` (usa Chrome sin ventana).
