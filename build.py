#!/usr/bin/env python3
"""src.html + img/ -> index.html (one self-contained file). Fails if a phone, link or anchor is wrong."""
import base64, json, pathlib, re
here = pathlib.Path(__file__).parent
h = (here / 'src.html').read_text(encoding='utf8')
MIME = {'.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg'}
def inline(m):
    f = here / 'img' / m.group(2)
    return f'{m.group(1)}="data:{MIME[f.suffix]};base64,{base64.b64encode(f.read_bytes()).decode()}"'
out = re.sub(r'\b(src|href)="img/([^"]+)"', inline, h)
assert '"img/' not in out, 'image left outside the file'
assert set(re.findall(r'tel:(\+\d+)', h)) == {'+17866700947'}
assert set(re.findall(r'wa\.me/(\d+)', h)) == {'17866700947'}
assert "TEL = '17866700947'" in h
ids = set(re.findall(r'\bid="([^"]+)"', h))
missing = [a for a in re.findall(r'href="#([^"]+)"', h) if a not in ids]
assert not missing, missing
hosts = set(re.findall(r'https?://([^/"\'\s]+)', h)) - {'schema.org', 'fonts.googleapis.com', 'fonts.gstatic.com', 'wa.me', 'www.instagram.com', 'www.google.com', 'revupag.github.io', 'www.example.com', 'www.w3.org'}
assert not hosts, f'unexpected outbound link: {hosts}'
assert 'Rev Up Agency Group' in h and 'noindex' in h
json.loads(re.search(r'ld\+json">(.*?)</script>', h, re.S).group(1))
(here / 'index.html').write_text(out, encoding='utf8')
print('index.html', round(len(out) / 1024), 'KB')

# ---- the proposal: English at /propuesta/ (default), Spanish at /propuesta/es/. Every text is written [[English||Español]].
# Each "today" was checked on their Google Business Profile and Instagram, December 2026.
ROWS = [('[[Website||Sitio web]]', '[[None: Google shows “Add website”||No tiene: Google muestra “Agregar sitio web”]]', '[[Your own site, English and Spanish||Su propio sitio, en inglés y español]]'),
        ('[[Where people see your work||Dónde ven su trabajo]]', '[[Only on Instagram||Solo en Instagram]]', '[[Website, Google Maps and Instagram||Sitio web, Google Maps e Instagram]]'),
        ('[[Your 43 Google reviews||Sus 43 reseñas de Google]]', '[[Only on Google Maps||Solo en Google Maps]]', '[[On your site, plus a simple way to ask for more||En su sitio, más una forma simple de pedir más]]'),
        ('[[How quotes come in||Cómo llegan las cotizaciones]]', '[[Instagram DMs and calls||Mensajes de Instagram y llamadas]]', '[[WhatsApp, with the vehicle and the design||WhatsApp, con el carro y el diseño]]'),
        ('[[Shipping to USA &amp; Canada||Envíos a USA y Canadá]]', '[[Mentioned in posts||Mencionado en publicaciones]]', '[[Its own page and campaign for out-of-state buyers||Su propia página y campaña para compradores de otros estados]]')]
X = '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="m4 4 10 10M14 4 4 14"/></svg>'
V = '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="m3.5 9.5 3.5 3.5 7.5-8"/></svg>'
rows = '\n          '.join(f'<div class="row"><h3>{f}</h3><div class="was">{X}<span><span class="sr">[[Today:||Hoy:]] </span>{a}</span></div><div class="now">{V}<span><span class="sr">[[With the plan:||Con el plan:]] </span>{n}</span></div></div>' for f, a, n in ROWS)
prop = (here / 'proposal.html').read_text(encoding='utf8').replace('{{rows}}', rows)
for a in re.findall(r'href="#([^"]+)"', prop): assert f'id="{a}"' in prop, a
for f in re.findall(r'(?:src|href)="((?:p/|img/)[^"]+)"', prop) + re.findall(r'url\((p/[^)]+)\)', prop):
    for f2 in {f.replace('[[en||es]]', 'en'), f.replace('[[en||es]]', 'es')}: assert (here / f2).exists(), f2
assert '<s>$750</s><b>$550</b>' in prop and '$500' in prop, 'price: $750 struck, $550 for 3 months; $500 minimum ad spend'
LANG = '<a class="lang" href="{h}" hreflang="{l}" lang="{l}" aria-label="{a}">{t}</a>'
def page(i, up, site, sw):
    pg = re.sub(r'\[\[(.*?)\|\|(.*?)\]\]', lambda m: m.group(i + 1), prop, flags=re.S)
    assert '[[' not in pg and '||' not in pg and ']]' not in pg, 'unpaired [[English||Español]] text'
    pg = pg.replace('{{site}}', site).replace('{{lang}}', sw)
    assert '{{' not in pg
    pg = re.sub(r'((?:src|href)=")((?:p|img)/)', r'\1' + up + r'\2', pg)
    return re.sub(r'url\((p/)', 'url(' + up + r'\1', pg)
# English is the default at /propuesta/, Spanish at /propuesta/es/
for f, pg in {'propuesta/index.html': page(0, '../', '../?lang=en', LANG.format(h='es/', l='es', a='Ver en español', t='ES')),
              'propuesta/es/index.html': page(1, '../../', '../../?lang=es', LANG.format(h='../', l='en', a='View in English', t='EN'))}.items():
    (here / f).parent.mkdir(parents=True, exist_ok=True); (here / f).write_text(pg, encoding='utf8')
    print(f, round(len(pg) / 1024), 'KB')
