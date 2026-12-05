#!/usr/bin/env python3
"""Arma index.html a partir de index.fuente.html, con todo adentro: las fotos de las piedras
como data URI y el paquete de las piezas de "Trabajos" (piezas/) en línea.
Queda afuera solo Google Fonts. El nombre del estudio sale de ESTUDIO. Uso: python3 armar.py"""
import base64, pathlib, re

# El nombre del estudio se cambia acá y en ningún otro lado.
ESTUDIO = 'Achalapp'

aqui = pathlib.Path(__file__).parent
html = (aqui / 'index.fuente.html').read_text(encoding='utf-8')
html, n_nombre = re.subn(r'\{\{estudio\}\}', ESTUDIO, html)
assert n_nombre >= 4, n_nombre

def foto(m):
    datos = base64.b64encode((aqui / m.group(1)).read_bytes()).decode('ascii')
    return "'data:image/" + m.group(2) + ";base64," + datos + "'"
html, n_fotos = re.subn(r"'(piedras/[^']+\.(png|webp))'", foto, html)

css = (aqui / 'piezas/piezas.css').read_text(encoding='utf-8')
html, n_css = re.subn(r'<link rel="stylesheet" href="piezas/piezas\.css">', lambda m: '<style>' + css + '</style>', html)

js = (aqui / 'piezas/piezas.js').read_text(encoding='utf-8').replace('</script', '<\\/script')
html, n_js = re.subn(r'<script src="piezas/piezas\.js"></script>', lambda m: '<script>' + js + '</script>', html)

mat = (aqui / 'vendor/matter.min.js').read_text(encoding='utf-8').replace('</script', '<\\/script')
html, n_mat = re.subn(r'<script src="vendor/matter\.min\.js"></script>', lambda m: '<script>' + mat + '</script>', html)
assert (n_fotos, n_css, n_js, n_mat) == (8, 1, 1, 1), (n_fotos, n_css, n_js)
(aqui / 'index.html').write_text(html, encoding='utf-8')
print('index.html:', round(len(html.encode('utf-8')) / 1024), 'KB')
