#!/usr/bin/env python3
"""Arma las páginas de producto de /e (quadra, toka, bondix, reclamapp) con textos.json y el diseño de /e. Uso: python3 armar.py"""
import html, json, pathlib, re

ESTUDIO = 'Achalapp'
aqui = pathlib.Path(__file__).parent

PRODUCTOS = {
    'quadra': {'muestra': 'estacionamiento', 'acento': '#8e4315'},
    'toka':   {'muestra': 'turnero',         'acento': '#4c6013'},
    'bondix': {'muestra': 'transporte',      'acento': '#2d5d81', 'portada': 'capturas/bondix/inicio-claro.webp'},
    'reclamapp': {'acento': '#74530c', 'portada': 'capturas/reclamapp/donde-claro.webp'},
}
# La piedra de cada producto es la de su ficha en el carrusel de la portada (PIEZAS y FOTOS en index.fuente.html).
_portada = (aqui.parent / 'index.fuente.html').read_text(encoding='utf-8')
_fotos = dict(re.findall(r"(\w+):\s*\{\s*src:\s*'(piedras/[^']+)'", _portada))
for _clave, _pagina in re.findall(r"\{\s*piedra:\s*'(\w+)'[^}]*?pagina:\s*'(\w+)'", _portada):
    if _pagina in PRODUCTOS: PRODUCTOS[_pagina]['piedra'] = '../' + _fotos[_clave]
assert all('piedra' in p for p in PRODUCTOS.values()), PRODUCTOS
# Colores de las piedras, los mismos de la grilla de servicios de /e
TINTAS = ['#8e4315', '#3452ad', '#4c6013', '#9f3042', '#2d5d81', '#9f3318', '#5c4aa4', '#74530c']

def texto(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s)).strip()

def seccion(fuente, ident):
    m = re.search(r'<section[^>]*aria-labelledby="%s"[^>]*>(.*?)</section>' % ident, fuente, re.S)
    return m.group(1) if m else ''

def items(bloque):
    return [(texto(h), texto(p)) for h, p in re.findall(r'<li[^>]*>\s*<h3>(.*?)</h3>\s*<p>(.*?)</p>\s*</li>', bloque, re.S)]

# El texto vive en textos.json, de vos (Argentina): se tomó de las páginas de D y se pasó del usted al vos.
CAPTURAS = json.loads((aqui / 'capturas/indice.json').read_text(encoding='utf-8'))
TEXTOS = json.loads((aqui / 'textos.json').read_text(encoding='utf-8'))
NOMBRES = {'quadra': 'Quadra', 'toka': 'Toka', 'bondix': 'Bondix', 'reclamapp': 'ReclamApp'}

def leer(slug):
    t, c, n = TEXTOS[slug], TEXTOS['_comun'], NOMBRES[slug]
    con = lambda par: [par[0].replace('{nombre}', n), par[1].replace('{nombre}', n)]
    incluido = [con(c['marca']), ['Tus datos, en tu propia base.', c['datos'] + ' ' + t['datos_extra']]] + [con(x) for x in c['incluido']]
    otros = [(s, NOMBRES[s], TEXTOS[s]['otro']) for s in NOMBRES if s != slug]
    return dict(nombre=n, frase=t['frase'], entrada=t['entrada'], reciben=t['reciben'], 
                incluido=incluido, marcha=c['marcha'], otros=otros)

# Las pantallas que se muestran: una de demo por cada versión del producto. Las demás capturas quedan fuera.
DEMO = {
    'quadra': ['App del conductor', 'Pago por QR', 'Inspector', 'Panel'],
    'toka':   ['Turno en el teléfono', 'Tablet de la entrada', 'Puesto de atención', 'Pantalla del local', 'Panel'],
    'bondix': ['Cerca tuyo', 'Viaje', 'Panel'],
    'reclamapp': ['Reclamar', 'Seguimiento', 'Bandeja', 'Panel'],
}

def pantallas(slug):
    # Cada versión del producto, en su pantalla clara.
    e = html.escape
    claras = [c for c in CAPTURAS.get(slug, []) if c['modo'] == 'claro' and c['superficie'] in DEMO[slug]]
    faltan = set(DEMO[slug]) - {c['superficie'] for c in claras}
    if faltan: raise SystemExit(f'{slug}: faltan capturas de {sorted(faltan)}')
    def figura(c):
        return (f'      <figure class="pantalla-{c["formato"]}"><img src="capturas/{c["archivo"]}" alt="{e(c["superficie"])}" loading="lazy" decoding="async"><figcaption>{e(c["superficie"])}</figcaption></figure>')
    telefonos = '\n'.join(figura(c) for c in claras if c['formato'] == 'telefono')
    otras = [c for c in claras if c['formato'] != 'telefono']
    # Si las de escritorio quedan impares, la última ocupa toda la fila (la TV ya la ocupa siempre).
    sueltas = [c for c in otras if c['formato'] == 'escritorio']
    grandes = '\n'.join(figura(c).replace('<figure class="pantalla-escritorio">', '<figure class="pantalla-escritorio ancha">') if (len(sueltas) % 2 and c is sueltas[-1]) else figura(c) for c in otras)
    return f'''  <section class="banda versiones" aria-labelledby="t-pantallas">
    <div class="versiones-cab">
      <h2 id="t-pantallas">Cada versión</h2>
    </div>
    <div class="telefonos">
{telefonos}
    </div>
    <div class="grandes">
{grandes}
    </div>
  </section>
'''

def pagina(slug, d):
    e = html.escape
    p = PRODUCTOS[slug]
    reciben = '\n'.join(f'      <li><h3>{e(h)}</h3><p>{e(t)}</p></li>' for h, t in d['reciben'])
    incluido = '\n'.join(f'      <li><h3>{e(h)}</h3><p>{e(t)}</p></li>' for h, t in d['incluido'])
    marcha = '\n'.join(f'      <li><h3>{e(h)}</h3><p>{e(t)}</p></li>' for h, t in d['marcha'])
    otros = '\n'.join(f'    <a href="{s}.html" data-interno style="--fondo:{PRODUCTOS[s]["acento"]}"><img src="{PRODUCTOS[s]["piedra"]}" alt="" decoding="async"><b>{e(n)}</b><span>{e(t)}</span></a>' for s, n, t in d['otros'])
    return f'''<!doctype html>
<html lang="es-AR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(d['nombre'])}, de {ESTUDIO}</title>
<meta name="description" content="{e(d['nombre'])} {e(d['frase'])}">
<link rel="icon" href="../favicon.png" type="image/png">
<link rel="apple-touch-icon" href="../apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../piezas/piezas.css">
<link rel="stylesheet" href="productos.css">
</head>
<body style="--acento:{p['acento']}">
<header class="cabecera"><a class="marca" href="../" data-interno>{ESTUDIO}</a></header>
<main>
  <section class="hero" aria-labelledby="titular">
    <div class="hero-texto">
      <img class="piedra" src="{p['piedra']}" alt="" decoding="async">
      <h1 id="titular"><span class="nombre">{e(d['nombre'])}</span> {e(d['frase'])}</h1>
      <p class="entrada">{e(d['entrada'])}</p>
    </div>
    {f'<div class="portada-telefono"><img src="{p["portada"]}" alt="Pantalla de {e(d["nombre"])}." decoding="async"></div>' if p.get('portada') else f'<div class="pantalla"><div class="escena" data-muestra="{p["muestra"]}" role="img" aria-label="Pantalla de {e(d["nombre"])}."></div></div>'}
  </section>
{pantallas(slug)}  <section class="banda blanca" aria-labelledby="t-reciben">
    <h2 id="t-reciben">Lo que recibís</h2>
    <ul class="tejas">
{reciben}
    </ul>
  </section>
  <section class="banda blanca" aria-labelledby="t-incluido">
    <h2 id="t-incluido">Incluido en el servicio</h2>
    <ul class="incluido">
{incluido}
    </ul>
  </section>
  <section class="banda" aria-labelledby="t-marcha">
    <h2 id="t-marcha">Cómo lo ponemos en marcha</h2>
    <ol class="marcha">
{marcha}
    </ol>
  </section>
  <nav class="otros" aria-label="Otros productos">
{otros}
  </nav>
  <section class="cierre" aria-labelledby="cierre-t">
    <h2 id="cierre-t">¿Nos juntamos?</h2>
    <p class="linea">Córdoba, Argentina</p>
  </section>
</main>
<script src="../piezas/piezas.js"></script>
<script>
(() => {{
  // La pantalla del producto, andando.
  const hueco = document.querySelector('[data-muestra]');
  if (window.PiezasTrabajos && hueco) window.PiezasTrabajos.montar(hueco, hueco.dataset.muestra);
  // El destinatario del enlace sigue en cada página.
  const para = new URLSearchParams(location.search).get('para');
  if (para) document.querySelectorAll('a[data-interno]').forEach(a => {{ const u = new URL(a.getAttribute('href'), location.href); u.searchParams.set('para', para); a.href = u.pathname + u.search; }});
}})();
</script>
</body>
</html>
'''

for slug in PRODUCTOS:
    d = leer(slug)
    assert d['reciben'] and d['incluido'] and d['marcha'] and d['otros'], slug
    (aqui / f'{slug}.html').write_text(pagina(slug, d), encoding='utf-8')
    print(slug, len(d['reciben']), len(d['incluido']), len(d['marcha']))
