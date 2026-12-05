# achalapp.github.io

El sitio de Achalapp, laboratorio de servicios digitales de Córdoba, publicado en https://achalapp.github.io. Cada push a main lo publica.

## Cambiarlo
`index.fuente.html` es la fuente del inicio y `productos/textos.json` la de las páginas de producto. Después de editarlas:
```bash
python3 armar.py
(cd productos && python3 armar.py)
```
