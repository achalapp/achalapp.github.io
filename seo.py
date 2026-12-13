"""Lo que leen los buscadores y las redes: etiquetas del <head>, datos estructurados (JSON-LD),
sitemap.xml y las piedras achicadas al tamaño en que se ven. Lo usan armar.py y productos/armar.py."""
import html, json, pathlib, re, subprocess

SITIO = 'https://achalapp.github.io/'
raiz = pathlib.Path(__file__).parent
e = html.escape

# Lado mayor de cada piedra servida. La más grande se ve a ~290 px CSS en escritorio (2x = 580)
# y la de producto a 120 px CSS (3x = 360).
TAMANOS = {'web': 640, 'chica': 360}


def cabeza(url, titulo, descripcion, imagen, alt, estudio):
    """canonical, Open Graph, Twitter Card y theme-color. `url` e `imagen` van relativas a SITIO."""
    assert (raiz / imagen).exists(), f'falta {imagen}: correr python3 og/armar.py'
    pagina, foto = SITIO + url, SITIO + imagen
    return '\n'.join([
        f'<link rel="canonical" href="{pagina}">',
        '<meta name="theme-color" content="#111111">',
        '<meta property="og:type" content="website">',
        '<meta property="og:locale" content="es_AR">',
        f'<meta property="og:site_name" content="{e(estudio)}">',
        f'<meta property="og:url" content="{pagina}">',
        f'<meta property="og:title" content="{e(titulo)}">',
        f'<meta property="og:description" content="{e(descripcion)}">',
        f'<meta property="og:image" content="{foto}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{e(alt)}">',
        '<meta name="twitter:card" content="summary_large_image">',
    ])


def _ld(grafo):
    datos = json.dumps({'@context': 'https://schema.org', '@graph': grafo}, ensure_ascii=False, indent=1)
    return '<script type="application/ld+json">\n' + datos.replace('</', '<\\/') + '\n</script>'


def organizacion(estudio, descripcion=None):
    org = {'@type': 'Organization', '@id': SITIO + '#organizacion', 'name': estudio, 'url': SITIO,
           'logo': {'@type': 'ImageObject', 'url': SITIO + 'apple-touch-icon.png', 'width': 180, 'height': 180}}
    if descripcion:
        org['description'] = descripcion
        org['address'] = {'@type': 'PostalAddress', 'addressLocality': 'Córdoba', 'addressRegion': 'Córdoba', 'addressCountry': 'AR'}
    return org


def ld_inicio(estudio, descripcion):
    return _ld([organizacion(estudio, descripcion),
                {'@type': 'WebSite', '@id': SITIO + '#sitio', 'name': estudio, 'url': SITIO, 'inLanguage': 'es-AR',
                 'publisher': {'@id': SITIO + '#organizacion'}}])


def ld_producto(estudio, slug, nombre, descripcion, servicio, captura):
    # Service y no SoftwareApplication: Google exige precio y reseñas para SoftwareApplication y
    # marcaría cada página como inválida en Search Console; Service describe lo mismo sin eso.
    url = f'{SITIO}productos/{slug}.html'
    return _ld([organizacion(estudio),
                {'@type': 'Service', '@id': url + '#servicio', 'name': nombre, 'url': url, 'description': descripcion,
                 'serviceType': servicio, 'image': SITIO + captura, 'inLanguage': 'es-AR',
                 'provider': {'@id': SITIO + '#organizacion'}},
                {'@type': 'BreadcrumbList', 'itemListElement': [
                    {'@type': 'ListItem', 'position': 1, 'name': estudio, 'item': SITIO},
                    {'@type': 'ListItem', 'position': 2, 'name': nombre, 'item': url}]}])


def sitemap(rutas):
    filas = '\n'.join(f'  <url><loc>{SITIO}{r}</loc></url>' for r in rutas)
    (raiz / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + filas + '\n</urlset>\n', encoding='utf-8')


def piedra(ruta, tamano):
    """'piedras/piedra-03-hd.webp' -> 'piedras/web/piedra-03.webp', achicada si falta o si la original cambió."""
    origen = raiz / ruta
    destino = raiz / 'piedras' / tamano / re.sub(r'-hd(?=\.webp$)', '', origen.name)
    if not destino.exists() or destino.stat().st_mtime < origen.stat().st_mtime:
        destino.parent.mkdir(exist_ok=True)
        lado = TAMANOS[tamano]
        subprocess.run(['cwebp', '-quiet', '-q', '82', '-alpha_q', '90', '-resize', *(
            [str(lado), '0'] if _ancho_mayor(origen) else ['0', str(lado)]), str(origen), '-o', str(destino)], check=True)
    return destino.relative_to(raiz).as_posix()


def _ancho_mayor(foto):
    from PIL import Image
    w, h = Image.open(foto).size
    return w >= h


def medidas(foto):
    from PIL import Image
    return Image.open(foto).size


def robots():
    (raiz / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITIO}sitemap.xml\n', encoding='utf-8')
