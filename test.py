import re
#!/usr/bin/env python3
"""Pruebas del sitio: arma la portada y las páginas de producto y mira lo que queda publicado.
Las que corren el script de la portada usan Chrome sin ventana. Uso: python3 test.py"""
import json, os, pathlib, re, shutil, subprocess, tempfile, unittest, urllib.parse

raiz = pathlib.Path(__file__).parent
CHROMES = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
           '/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary',
           shutil.which('chromium') or '', shutil.which('google-chrome') or '']
CHROME = next((c for c in CHROMES if c and pathlib.Path(c).exists()), None)


def armar():
    subprocess.run(['python3', 'armar.py'], cwd=raiz, check=True, capture_output=True)
    subprocess.run(['python3', 'armar.py'], cwd=raiz / 'productos', check=True, capture_output=True)


def leer(ruta):
    return (raiz / ruta).read_text(encoding='utf-8')


def dom(html, para=None):
    """El DOM de la portada después de correr su script, con ?para= si se pasa."""
    with tempfile.TemporaryDirectory() as tmp:
        pagina = pathlib.Path(tmp) / 'index.html'
        pagina.write_text(html.replace('<head>', f'<head><base href="{raiz.as_uri()}/">', 1), encoding='utf-8')
        url = pagina.as_uri() + ('?para=' + urllib.parse.quote(para) if para else '')
        r = subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--mute-audio', '--no-first-run',
                            f'--user-data-dir={tmp}/perfil', '--virtual-time-budget=3000', '--dump-dom', url],
                           capture_output=True, text=True, timeout=60)
        return r.stdout


class Sitio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        armar()

    def test_66_cierre_sin_formulario(self):
        portada = leer('index.html')
        self.assertEqual(portada.count('formulario'), 0)
        self.assertEqual(portada.count('{{mail}}'), 0)
        # Sin dirección cargada, el cierre se ve como antes y "A medida" sigue bajando a él.
        self.assertEqual(portada.count('class="mail"'), 0)
        self.assertEqual(portada.count('<section class="cierre" id="contacto"'), 1)

    @unittest.skipUnless(CHROME, 'hace falta Chrome')
    def test_66_enlace_con_el_nombre_en_el_asunto(self):
        portada = leer('index.html').replace(
            '<h2 id="cierre-t">¿Nos juntamos?</h2>',
            '<h2 id="cierre-t">¿Nos juntamos?</h2>\n    <p class="mail"><a href="mailto:hola@ejemplo.com">hola@ejemplo.com</a></p>', 1)
        enlace = lambda para=None: re.search(r'<p class="mail"><a href="([^"]*)"', dom(portada, para)).group(1)
        self.assertEqual(enlace('Municipalidad de Villa María'), 'mailto:hola@ejemplo.com?subject=Municipalidad%20de%20Villa%20Mar%C3%ADa')
        self.assertEqual(enlace(), 'mailto:hola@ejemplo.com')

    def test_73_pedido_de_demo_solo_con_formulario(self):
        for slug in ('quadra', 'toka', 'bondix', 'reclamapp', 'vamo', 'veci'):
            pagina = leer(f'productos/{slug}.html')
            self.assertNotIn('formulario', pagina, slug)
            self.assertIn('<h2 id="cierre-t">¿Nos juntamos?</h2>', pagina, slug)
        with tempfile.TemporaryDirectory() as tmp:
            copia = pathlib.Path(tmp) / 'sitio'
            shutil.copytree(raiz, copia, ignore=shutil.ignore_patterns('.git'))
            subprocess.run(['python3', 'armar.py'], cwd=copia / 'productos', check=True, capture_output=True,
                           env={**os.environ, 'FORMULARIO': 'https://formspree.io/f/prueba'})
            for slug, nombre in (('toka', 'Toka'), ('reclamapp', 'ReclamApp'), ('vamo', 'Vamo')):
                pagina = (copia / f'productos/{slug}.html').read_text(encoding='utf-8')
                self.assertIn('<a class="boton" href="#demo">', pagina.split('</section>')[0])
                self.assertIn('<section class="cierre" id="demo"', pagina)
                self.assertIn('action="https://formspree.io/f/prueba"', pagina)
                self.assertIn(f'value="Acceso a la demo de {nombre}"', pagina)

    def test_67_bondix_con_seis_tarjetas_como_los_demas(self):
        for slug in ('quadra', 'toka', 'bondix', 'reclamapp', 'vamo', 'veci'):
            seccion = leer(f'productos/{slug}.html').split('id="t-reciben"')[1].split('</ul>')[0]
            self.assertEqual(seccion.count('<li>'), 5 if slug == 'quadra' else 6, slug)

    def test_68_marcha_termina_en_acompanamos_y_el_resumen_va_al_servicio(self):
        for slug in ('quadra', 'toka', 'bondix', 'reclamapp', 'vamo', 'veci'):
            pagina = leer(f'productos/{slug}.html')
            marcha = pagina.split('id="t-marcha"')[1].split('</ol>')[0]
            self.assertEqual(marcha.count('<li>'), 4, slug)
            self.assertIn('<h3>Acompañamos.</h3>', marcha.split('<li>')[-1])
            incluido = pagina.split('id="t-incluido"')[1].split('</ul>')[0]
            self.assertNotIn('resumen de uso', incluido)

    def test_69_incluido_sin_repetir_las_copias_ni_la_informacion(self):
        for slug in ('quadra', 'toka', 'bondix', 'reclamapp', 'vamo', 'veci'):
            incluido = leer(f'productos/{slug}.html').split('id="t-incluido"')[1].split('</ul>')[0]
            for fuera in ('copia', 'abono', 'reunión', 'al instante', 'descargás', 'recaudado'):
                self.assertNotIn(fuera, incluido.lower(), slug)
            self.assertEqual(incluido.count('La información'), 0, slug)
            self.assertIn('Tu información queda separada de la de los demás clientes.', incluido)

    def test_70_bondix_no_repite_la_pantalla_de_arriba(self):
        pagina = leer('productos/bondix.html')
        arriba = re.search(r'<div class="portada-telefono"><img src="([^"]+)"', pagina).group(1)
        versiones = pagina.split('id="t-pantallas"')[1].split('</section>')[0]
        self.assertNotIn(arriba, versiones)
        self.assertEqual(re.findall(r'<figcaption>([^<]+)', versiones), ['Viaje', 'Panel'])

    def test_71_capacitamos_vale_para_los_cuatro(self):
        for slug in ('quadra', 'toka', 'bondix', 'reclamapp', 'vamo', 'veci'):
            marcha = leer(f'productos/{slug}.html').split('id="t-marcha"')[1].split('</ol>')[0]
            self.assertIn('<h3>Capacitamos.</h3><p>Enseñamos a usarlo a cada persona de tu equipo.</p>', marcha, slug)

    def test_75_que_ofrecemos_es_el_carrusel_y_servicios_sin_bajada(self):
        portada = leer('index.html')
        self.assertIn('<h2 id="muestrario-t">Qué ofrecemos</h2>', portada)
        self.assertNotIn('id="ofrecemos"', portada)
        resolvemos = portada.split('id="resolvemos"')[1].split('</section>')[0]
        self.assertEqual(resolvemos.count('role="tabpanel"'), 6)
        # Cada tema es un beneficio para el municipio con un título corto, como la página de CENIT.
        for problema in re.findall(r'<strong>(.*?)</strong>', resolvemos):
            self.assertLessEqual(len(problema.split()), 5, problema)
        self.assertNotIn('parquímetros', resolvemos)
        para = portada.split('id="para-quien"')[1].split('</section>')[0]
        self.assertEqual(para.count('<li><strong>'), 3)
        self.assertNotIn('class="mas"', portada)
        self.assertNotIn('tarjetero', portada)
        servicios = portada.split('<section class="seccion s-blanco servicios-s"')[1].split('</section>')[0]
        self.assertEqual(len(re.findall(r'<li>[^<]+</li>', servicios)), 8)
        for fuera in ('antes de dibujar', 'copia completa', 'incluidas en el abono', 'directo a tu cuenta', 'tótem', 'CiDi'):
            self.assertNotIn(fuera, portada)

    def test_74_quienes_hacemos_fuera_de_trabajos(self):
        portada = leer('index.html')
        quienes = portada.split('<section class="seccion s-verde quienes" id="quienes"')[1].split('</section>')[0]
        self.assertIn('<h2 id="quienes-t">Nuestra experiencia</h2>', quienes)
        # Solo los logos, en blanco, sin texto.
        self.assertEqual(re.findall(r'<img (?:class="[^"]+" )?src="(quienes/[^"]+)" alt="([^"]+)"', quienes),
                         [('quienes/bancor.svg', 'Bancor'), ('quienes/lavoz.svg', 'La Voz')])
        self.assertNotIn('<p', quienes)
        for logo in ('bancor', 'lavoz'):
            svg = leer(f'quienes/{logo}.svg')
            self.assertEqual(set(re.findall(r'fill="([^"]+)"', svg)), {'#fff'}, logo)
        # El trabajo previo de las personas no se mezcla con los trabajos del estudio.
        muestrario = portada.split('id="muestrario"')[1].split('</section>')[0]
        for nombre in ('Bancor', 'La Voz'):
            self.assertNotIn(nombre, muestrario)
        # Cifras de alcance que el dueño no reclama como suyas.
        for cifra in ('418', '680', '845', '18.200', '81%'):
            self.assertNotIn(cifra, quienes)

    @unittest.skipUnless(CHROME, 'hace falta Chrome')
    def test_72_a_una_persona_la_saluda(self):
        portada = leer('index.html')
        frase = lambda para=None: re.sub(r'<[^>]+>', '', re.search(r'id="frase">(.*?)</h1>', dom(portada, para), re.S).group(1))
        self.assertEqual(frase('Marta'), 'Hola, Marta: pensamos, diseñamos y construimos tu producto digital.')
        self.assertEqual(frase('Municipalidad de Villa María'), 'A la Municipalidad de Villa María: pensamos, diseñamos y construimos tu producto digital.')
        self.assertEqual(frase(), 'Pensamos, diseñamos y construimos tu producto digital.')
        self.assertTrue(frase('Marta ' + 'Fernández ' * 8).endswith('… pensamos, diseñamos y construimos tu producto digital.'))

    def test_75_las_tarjetas_de_productos_entran_en_una_fila(self):
        css = leer('productos/productos.css')
        for ruta in ['productos/quadra.html', '404.html']:
            html = leer(ruta)
            nav = re.search(r'<nav class="otros".*?</nav>', html, re.S).group(0)
            tarjetas = nav.count('<a ')
            columnas = re.findall(r'\.otros \{\{? grid-template-columns: repeat\((\d+), 1fr\)', html) or \
                re.findall(r'@media \(min-width: 1000px\) \{ \.otros \{ grid-template-columns: repeat\((\d+), 1fr\)', css)
            self.assertEqual(int(columnas[-1]), tarjetas, ruta)

    def test_76_robots_apunta_al_sitemap_del_dominio(self):
        sys_path = str(raiz)
        import sys; sys.path.insert(0, sys_path)
        import seo
        self.assertIn(f'Sitemap: {seo.SITIO}sitemap.xml', leer('robots.txt'))
        armar_productos = leer('productos/armar.py')
        self.assertIn('seo.robots()', armar_productos)


    def test_77_lo_que_va_sobre_la_piedra_gira_con_ella(self):
        fuente = leer('index.fuente.html')
        for cosa, n in [('taxi', 3), ('colectivo', 6)]:
            bloque = re.search(cosa + r': \{ foto: .*?\] \}', fuente, re.S).group(0)
            self.assertEqual(bloque.count("['trazo pegado'") + bloque.count("['tapa pegado'") + bloque.count("['trazo fino pegado'"), n, cosa)
        self.assertIn("t[0].includes('pegado')", fuente)

if __name__ == '__main__':
    unittest.main()
