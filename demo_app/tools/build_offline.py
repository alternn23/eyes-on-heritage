"""Build one self-contained HTML file of the Change Explorer (data + imagery embedded) that opens by double-click,
offline, on any computer. Output: heritage/share/Heritage_Change_Explorer.html"""
import base64, glob, json, os
APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(os.path.dirname(APP), 'share')
os.makedirs(OUT, exist_ok=True)
src = open(os.path.join(APP, 'index.html'), encoding='utf-8').read()
data = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(os.path.join(APP, 'data', '*.json')))}
img = {f'img/{os.path.basename(f)}': 'data:image/jpeg;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
       for f in sorted(glob.glob(os.path.join(APP, 'img', '*.jpg')))}
blob = json.dumps({'data': data, 'img': img}, separators=(',', ':'))
assert '</script' not in blob
anchor = '<script>\n(() => {'
assert src.count(anchor) == 1
body = src.replace(anchor, f'<script>window.__OFFLINE__={blob};</script>\n{anchor}')
html = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n</head>\n<body>\n'
        + body + '\n</body>\n</html>\n')
path = os.path.join(OUT, 'Heritage_Change_Explorer.html')
open(path, 'w', encoding='utf-8').write(html)
print(path, f'{os.path.getsize(path) / 1e6:.1f} MB', len(img), 'images', len(data), 'sites')
