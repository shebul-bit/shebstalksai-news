"""Prepare a delivery: python3 deliver.py <bulletins.json> <folder with the new audio files>
Copies them in, keeps the newest 12 recordings here, and rewrites manifest.json."""
import glob, hashlib, json, os, re, shutil, sys
here = os.path.dirname(os.path.abspath(__file__))
src, folder = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else None)
rows = json.load(open(src, encoding='utf-8'))
assert isinstance(rows, list) and rows and all(r.get('id') and r.get('airAt') and r.get('segments') for r in rows), 'bad bulletins file'
dest = os.path.join(here, 'bulletins.json')
if os.path.abspath(src) != dest: shutil.copyfile(src, dest)
ids = [r['id'] for r in sorted(rows, key=lambda r: r['airAt'], reverse=True)]
audio = os.path.join(here, 'audio'); os.makedirs(audio, exist_ok=True)
NAME = re.compile(r'^(\d{4}-\d\d-\d\d-\d{4})(-heart\.mp3|-michael\.mp3|\.json)$')
# The website's collector only accepts names ending in -heart.mp3 or -michael.mp3, so the recording in
# the voice of Shebs for 2026-12-29-0700 travels as 2026-12-29-0701-heart.mp3 (the last digit is 1). index.html knows this.
OWN = re.compile(r'^(\d{4}-\d\d-\d\d-\d{3})\d-shebs\.mp3$')
own = lambda i: i[:-1] + '1-heart.mp3'
if folder:
    for f in os.listdir(folder):
        m = NAME.match(f)
        if m and m[1] in ids: shutil.copyfile(os.path.join(folder, f), os.path.join(audio, f))
        if OWN.match(f) and f[:15] in ids: shutil.copyfile(os.path.join(folder, f), os.path.join(audio, own(f[:15])))
have = {}
for f in os.listdir(audio):
    m = NAME.match(f)
    if m and not m[1].endswith('1'): have.setdefault(m[1], []).append(f)
whole = [i for i in ids if len(have.get(i, [])) == 3][:12]
for i, fs in have.items():
    if i not in whole:
        for f in fs: os.remove(os.path.join(audio, f))
for f in os.listdir(audio):
    if f.endswith('-shebs.mp3') or (f.endswith('1-heart.mp3') and f[:14] + '0' not in whole): os.remove(os.path.join(audio, f))
voiced = [i for i in whole if os.path.exists(os.path.join(audio, own(i)))]
site = ['sg.woff2', 'shebs-2.webp', 'thumb.jpg', 'icon.svg', 'index.html', 'bulletins.json']
names = ['audio/' + own(i) for i in voiced] + ['audio/' + f for i in whole for f in sorted(have[i])] + [f for f in site if os.path.exists(os.path.join(here, f))]
files = {n: hashlib.sha256(open(os.path.join(here, n), 'rb').read()).hexdigest() for n in names}
json.dump({'newest': ids[0], 'files': files}, open(os.path.join(here, 'manifest.json'), 'w'), indent=1)
print('newest programme', ids[0], '| recordings', len(whole), '| newest has recording', ids[0] in whole, '| in the voice of Shebs', ids[0] in voiced)
