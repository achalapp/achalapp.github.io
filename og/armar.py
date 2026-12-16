#!/usr/bin/env python3
"""Arma las imágenes para compartir (og/*.jpg, 1200x630) con el mismo aspecto del sitio:
fondo negro, Inter, la piedra de cada página y una pantalla clara de demo.
Saca los textos de index.fuente.html y de productos/textos.json, así no se escriben dos veces.
Necesita Chrome (o Chrome Canary) para sacar las capturas sin abrir ventanas. Uso: python3 og/armar.py"""
import html, json, pathlib, re, shutil, subprocess, tempfile

aqui = pathlib.Path(__file__).parent
raiz = aqui.parent
ESTUDIO = 'Achalapp'

CHROMES = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
           '/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary',
           shutil.which('chromium') or '', shutil.which('google-chrome') or '']
CHROME = next(c for c in CHROMES if c and pathlib.Path(c).exists())

# La piedra y la pantalla de cada producto: las mismas de su página.
PRODUCTOS = {
    'quadra': {'nombre': 'Quadra', 'piedra': 'piedras/piedra-20-hd.webp', 'pantalla': 'productos/capturas/quadra/conductor-sesion-claro.webp'},
    'toka':   {'nombre': 'Toka',   'piedra': 'piedras/piedra-07-hd.webp', 'pantalla': 'productos/capturas/toka/telefono-turno-claro.webp'},
    'bondix': {'nombre': 'Bondix', 'piedra': 'piedras/piedra-23-hd.webp', 'pantalla': 'productos/capturas/bondix/inicio-claro.webp'},
    'reclamapp': {'nombre': 'ReclamApp', 'piedra': 'piedras/piedra-19-hd.webp', 'pantalla': 'productos/capturas/reclamapp/donde-claro.webp'},
    'vamo': {'nombre': 'Vamo', 'piedra': 'piedras/piedra-10-hd.webp', 'pantalla': 'productos/capturas/vamo/pedir-claro.webp'},
    'veci': {'nombre': 'Veci', 'piedra': 'piedras/piedra-05-hd.webp', 'pantalla': 'productos/capturas/veci/ficha-claro.webp'},
    'yacta': {'nombre': 'Yacta', 'piedra': 'piedras/piedra-26-hd.webp', 'pantalla': 'productos/capturas/yacta/credencial-claro.webp'},
}

BASE = '''<!doctype html><html lang="es-AR"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=block" rel="stylesheet">
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; width: 1200px; height: 630px; overflow: hidden; background: #111; color: #fff;
    font-family: Inter, "Helvetica Neue", Arial, sans-serif; }
  .lienzo { position: relative; width: 1200px; height: 630px; padding: 64px 72px; }
  .marca { position: absolute; left: 72px; bottom: 56px; font-size: 30px; font-weight: 600; letter-spacing: -.02em; }
  h1 { margin: 0; font-weight: 600; letter-spacing: -.045em; line-height: .98; text-wrap: balance; }
  .piedra { display: block; height: 104px; width: auto; margin-bottom: 30px; }
  .telefono { position: absolute; right: 88px; top: 64px; width: 330px; border-radius: 40px; background: #fff;
    padding: 10px 10px 0; overflow: hidden; height: 600px; }
  .telefono img { display: block; width: 100%; border-radius: 32px 32px 0 0; }
  .pila { position: absolute; right: 64px; bottom: 40px; display: flex; align-items: flex-end; gap: 18px; }
  .pila img { display: block; width: auto; }
  .somos { margin: 28px 0 0; font-size: 34px; letter-spacing: -.02em; }
</style></head><body><div class="lienzo">%s</div></body></html>'''

def foto(ruta):
    return (raiz / ruta).resolve().as_uri()

def inicio():
    fuente = (raiz / 'index.fuente.html').read_text(encoding='utf-8')
    frase = re.search(r'<h1[^>]*>(.*?)</h1>', fuente, re.S).group(1).strip()
    somos = re.search(r'<p class="somos">(.*?)</p>', fuente, re.S).group(1).replace('{{estudio}}', ESTUDIO).strip()
    pila = ''.join(f'<img src="{foto(p)}" style="height:{h}px" alt="">' for p, h in
                   [('piedras/piedra-20-hd.webp', 92), ('piedras/piedra-07-hd.webp', 106), ('piedras/piedra-23-hd.webp', 44), ('piedras/piedra-19-hd.webp', 100), ('piedras/piedra-17-hd.webp', 80)])
    return (f'<h1 style="font-size:92px;max-width:15ch">{frase}</h1>'
            f'<p class="somos">{html.escape(somos)}</p><div class="pila">{pila}</div>')

def producto(slug, textos):
    p = PRODUCTOS[slug]
    frase = html.escape(textos[slug]['frase'])
    return (f'<img class="piedra" src="{foto(p["piedra"])}" alt="">'
            f'<h1 style="font-size:{72 if len(frase) < 46 else 62}px;max-width:{11 if len(frase) < 46 else 14}ch">{p["nombre"]} {frase}</h1>'
            f'<div class="marca">{ESTUDIO}</div>'
            f'<div class="telefono"><img src="{foto(p["pantalla"])}" alt=""></div>')

def sacar(nombre, cuerpo, tmp):
    hoja = tmp / f'{nombre}.html'
    hoja.write_text(BASE.replace("%s", cuerpo), encoding='utf-8')
    png = tmp / f'{nombre}.png'
    subprocess.run([CHROME, '--headless=new', f'--user-data-dir={tmp / "perfil"}', '--hide-scrollbars',
                    '--allow-file-access-from-files', '--window-size=1200,630', '--virtual-time-budget=8000',
                    f'--screenshot={png}', hoja.as_uri()], check=True, capture_output=True, timeout=120)
    # PNG a JPEG de buena calidad: las redes la aceptan igual y pesa mucho menos.
    destino = aqui / f'{nombre}.jpg'
    subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '82', str(png), '--out', str(destino)],
                   check=True, capture_output=True)
    print(destino.relative_to(raiz), round(destino.stat().st_size / 1024), 'KB')

textos = json.loads((raiz / 'productos/textos.json').read_text(encoding='utf-8'))
with tempfile.TemporaryDirectory() as t:
    tmp = pathlib.Path(t)
    sacar('inicio', inicio(), tmp)
    for slug in PRODUCTOS:
        assert slug in textos, f'{slug} no está en productos/textos.json'
        sacar(slug, producto(slug, textos), tmp)
