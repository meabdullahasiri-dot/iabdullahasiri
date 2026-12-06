"""Install Thmanyah Sans locally (build machine only) for make_cv.py.

Pulls the two embedded weights out of index.html, converts them to OTF and
drops U+0640 (tatweel) from the cmap. Without a tatweel glyph LibreOffice
justifies Arabic by widening spaces instead of inserting kashida, which would
otherwise end up in the PDF text and break ATS keyword matching. The font
files stay in ~/.fonts and are never committed.

Run: python3 -I tools-src/prep_font.py   (needs: pip install fonttools brotli)
"""
import base64, io, pathlib, re, subprocess
from fontTools.ttLib import TTFont

root = pathlib.Path(__file__).resolve().parent.parent
dest = pathlib.Path.home() / '.fonts'; dest.mkdir(exist_ok=True)
html = (root / 'index.html').read_text(encoding='utf8')
for i, face in enumerate(re.findall(r'@font-face\{[^}]*\}', html)):
    data = re.search(r'base64,([A-Za-z0-9+/=]+)', face)
    if not data: continue
    f = TTFont(io.BytesIO(base64.b64decode(data.group(1)))); f.flavor = None
    for t in f['cmap'].tables: t.cmap.pop(0x640, None)
    f.save(dest / f'thmanyah-{i}.otf')
subprocess.run(['fc-cache', '-f'], check=True)
print('installed to', dest)
