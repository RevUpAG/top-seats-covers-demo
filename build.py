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
