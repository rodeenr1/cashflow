"""Build the website copy of Cashflow from the source in this folder.

_source/index.html is the single source of the app. The Claude artifact uses it as it is.
This script writes the website copy to the repository root, which GitHub Pages serves:

- index.html: the source plus the app manifest and icon links that make it installable
- sw.js: the service worker, stamped with a new version so installed apps update

Run it from anywhere with `python3 _source/build.py`, then commit the root index.html and
sw.js along with your changes here. The manifest, icons and qrcode.min.js sit in the root
and are edited there directly; make_icons.py redraws the icons.

GitHub Pages builds with Jekyll, which skips folders that start with an underscore, so
nothing in this folder is served on the website.
"""
import hashlib, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

src = open(os.path.join(HERE, 'index.html'), encoding='utf-8').read()

head = '''<meta name="theme-color" content="#ffffff">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Cashflow">
<meta name="description" content="See where your money goes. Import bank CSV, OFX or QFX files for charts, budgets, recurring charges and projections. Your data stays on your device.">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
'''

old_vp = '<meta name="viewport" content="width=device-width, initial-scale=1">'
assert src.count(old_vp) == 1
page = src.replace(old_vp, '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">')
assert page.count('<title>Cashflow dashboard</title>') == 1
page = page.replace('<title>Cashflow dashboard</title>', '<title>Cashflow</title>\n' + head.rstrip('\n'))

build = hashlib.sha256(page.encode()).hexdigest()[:10]

with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(page)
with open(os.path.join(HERE, 'sw.js'), encoding='utf-8') as f:
    sw = f.read()
assert sw.count('__BUILD__') == 1
with open(os.path.join(ROOT, 'sw.js'), 'w', encoding='utf-8') as f:
    f.write(sw.replace('__BUILD__', build))

print('built version', build)
for name in ('index.html', 'sw.js'):
    print(f'  {name:12} {os.path.getsize(os.path.join(ROOT, name)):>8,} bytes')
