#!/usr/bin/env python3
"""Arma index.html a partir de index.fuente.html. Las piedras salen achicadas a piedras/web/, el CSS de
las piezas de "Trabajos" va adentro, y su JS (piezas/) y matter.js quedan como archivos aparte, que el navegador guarda y
reusa en las páginas de producto. Suma las etiquetas para buscadores y redes (seo.py).
Con --inline arma un solo archivo con todo adentro (fotos como data URI), para abrirlo sin servidor.
El nombre del estudio sale de ESTUDIO. Uso: python3 armar.py [--inline]"""
import base64, pathlib, re, sys
import seo

# El nombre del estudio se cambia acá y en ningún otro lado.
ESTUDIO = 'Achalapp'
EN_LINEA = '--inline' in sys.argv

aqui = pathlib.Path(__file__).parent
html = (aqui / 'index.fuente.html').read_text(encoding='utf-8')
html, n_nombre = re.subn(r'\{\{estudio\}\}', ESTUDIO, html)
assert n_nombre >= 4, n_nombre

# La fuente queda publicada junto al sitio: lleva noindex, que el armado saca.
html, n_noindex = re.subn(r'<meta name="robots" content="noindex">\n', '', html)
assert n_noindex == 1, n_noindex

titulo = re.search(r'<title>(.*?)</title>', html).group(1)
descripcion = re.search(r'<meta name="description" content="([^"]*)">', html).group(1)
etiquetas = seo.cabeza('', titulo, descripcion, 'og/inicio.jpg', f'{ESTUDIO}, laboratorio de servicios digitales', ESTUDIO)
html = html.replace('</head>', etiquetas + '\n' + seo.ld_inicio(ESTUDIO, descripcion) + '\n</head>', 1)

def foto(m):
    if not EN_LINEA:
        return "'" + seo.piedra(m.group(1), 'web') + "'"
    datos = base64.b64encode((aqui / m.group(1)).read_bytes()).decode('ascii')
    return "'data:image/" + m.group(2) + ";base64," + datos + "'"
html, n_fotos = re.subn(r"'(piedras/[^'/]+\.(png|webp))'", foto, html)
assert n_fotos == 13, n_fotos
# Las que caen en el pie al tocar: las 26 de la colección, chicas (el pie las pide por número).
for hd in sorted((aqui / 'piedras').glob('piedra-??-hd.webp')):
    seo.piedra('piedras/' + hd.name, 'chica')
assert len(list((aqui / 'piedras/chica').glob('piedra-??.webp'))) == 26

# El CSS de las piezas va adentro: así el primer pintado no espera otro pedido.
css = (aqui / 'piezas/piezas.css').read_text(encoding='utf-8')
html, n_css = re.subn(r'<link rel="stylesheet" href="piezas/piezas\.css">', lambda m: '<style>' + css + '</style>', html)
assert n_css == 1, n_css
if EN_LINEA:
    js = (aqui / 'piezas/piezas.js').read_text(encoding='utf-8').replace('</script', '<\\/script')
    html, n_js = re.subn(r'<script src="piezas/piezas\.js"></script>', lambda m: '<script>' + js + '</script>', html)
    mat = (aqui / 'vendor/matter.min.js').read_text(encoding='utf-8').replace('</script', '<\\/script')
    html, n_mat = re.subn(r'<script src="vendor/matter\.min\.js"></script>', lambda m: '<script>' + mat + '</script>', html)
    assert (n_js, n_mat) == (1, 1), (n_js, n_mat)
(aqui / 'index.html').write_text(html, encoding='utf-8')
tamano = len(html.encode('utf-8'))
# Google lee solo los primeros 2 MB de cada página.
assert EN_LINEA or tamano < 1_000_000, tamano
print('index.html:', round(tamano / 1024), 'KB', '(todo adentro)' if EN_LINEA else '')
