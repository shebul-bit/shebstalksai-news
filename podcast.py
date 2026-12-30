"""Writes the podcast: podcast/episodes.json (remembers every episode), podcast/files.json and podcast/feed.xml. Run by deliver.py.
The website's own podcast/feed.php copies the recordings to DreamHost, keeps them for good, and serves the feed.
To change presenter later: set VOICE to 'shebs' and replace podcast/cover.jpg."""
import hashlib, html, json, os, re
from datetime import datetime
from email.utils import format_datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://www.shebstalksai.com/'
VOICE, PRESENTER = 'heart', 'Grace, an AI presenter'
SLOTS = {('news', 7), ('explained', 21)}           # 7am news and 9pm AI explained, UK time
SPOKEN = re.compile(r'\bAI voice\b')                # Apple needs the AI voice to be named in the audio of every episode
ID = re.compile(r'^\d{4}-\d\d-\d\d-\d{4}$')
NOTE = f'This podcast is made with AI. The stories are found, checked and written by AI, and read by {PRESENTER}.'
ABOUT = ('AI news in plain English, for everyday people in the UK. The news every morning, and one AI idea explained every evening, '
         'in a few minutes each. ' + NOTE + ' Every story lists its sources, so you can check it. Read or listen to more at www.shebstalksai.com')
x = lambda s: html.escape(str(s), quote=True)

def uk(at): return datetime.fromisoformat(at.replace('Z', '+00:00')).astimezone(ZoneInfo('Europe/London'))

def build(rows):
    folder = os.path.join(HERE, 'podcast'); os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, 'episodes.json')
    eps = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}
    newest = max(rows, key=lambda b: b['airAt'])['id']
    for b in rows:
        i, t = b['id'], uk(b['airAt']); mp3 = os.path.join(HERE, 'audio', f'{i}-{VOICE}.mp3'); tj = os.path.join(HERE, 'audio', f'{i}.json')
        if not ID.match(i) or (b.get('type', 'news'), t.hour) not in SLOTS or not (os.path.exists(mp3) and os.path.exists(tj)): continue
        if i in eps: continue
        if not SPOKEN.search(b['segments'][0].get('text', '')):
            if i == newest: print('PODCAST: LEFT OUT', i, '(the opening does not say it is read by an AI voice)')
            continue
        parts = [s for s in b['segments'] if s.get('kind') not in ('intro', 'outro')]
        src, seen = [], set()
        for s in parts:
            for q in s.get('sources') or []:
                if str(q.get('url', '')).startswith('https://') and q['url'] not in seen: seen.add(q['url']); src.append([q['name'], q['url']])
        data = open(mp3, 'rb').read()
        eps[i] = {'title': (f'AI explained: {b["title"]}' if b.get('type') == 'explained' else f'{b["title"]} | {t.day} {t:%B}'), 'airAt': b['airAt'],
                  'parts': [s.get('headline', '') for s in parts], 'sources': src, 'from': f'audio/{i}-{VOICE}.mp3',
                  'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'seconds': round(json.load(open(tj))[VOICE]['d'])}
    order = sorted(eps, key=lambda i: eps[i]['airAt'], reverse=True)
    items = []
    for i in order:
        p = eps[i]; t = uk(p['airAt']); page = p.get('link') or f'{SITE}programmes/{i}.html'
        notes = p.get('notes') or ('<p>In this episode:</p><ul>' + ''.join(f'<li>{x(h)}</li>' for h in p['parts']) + '</ul>'
                 + (('<p>Sources: ' + ', '.join(f'<a href="{x(u)}">{x(n)}</a>' for n, u in p['sources']) + '</p>') if p['sources'] else '')
                 + f'<p><a href="{page}">Read this episode</a></p><p>{x(NOTE)}</p>')
        items.append(f'''<item><!-- {i} {int(t.timestamp())} -->
<title>{x(p["title"])}</title><itunes:title>{x(p["title"])}</itunes:title>
<description><![CDATA[{notes.replace("]]>", "]] >")}]]></description>
<link>{page}</link><guid isPermaLink="false">shebstalksai-{i}</guid><pubDate>{format_datetime(t)}</pubDate>
<enclosure url="{SITE}podcast/{i}.mp3" length="{p["bytes"]}" type="audio/mpeg"/>
<itunes:duration>{p["seconds"]}</itunes:duration><itunes:explicit>false</itunes:explicit><itunes:episodeType>{p.get("kind", "full")}</itunes:episodeType></item>
''')
    cover = open(os.path.join(folder, 'cover.jpg'), 'rb').read(); ver = hashlib.sha256(cover).hexdigest()
    feed = f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>ShebsTalksAI News</title><link>{SITE}</link><language>en-gb</language>
<atom:link href="{SITE}podcast/feed.php" rel="self" type="application/rss+xml"/>
<description>{x(ABOUT)}</description><copyright>ShebsTalksAI</copyright>
<itunes:author>ShebsTalksAI</itunes:author><itunes:type>episodic</itunes:type><itunes:explicit>false</itunes:explicit>
<itunes:owner><itunes:name>ShebsTalksAI</itunes:name><itunes:email>hello@shebstalksai.com</itunes:email></itunes:owner>
<itunes:image href="{SITE}podcast/cover-{ver[:8]}.jpg"/><image><url>{SITE}podcast/cover-{ver[:8]}.jpg</url><title>ShebsTalksAI News</title><link>{SITE}</link></image>
<itunes:category text="News"><itunes:category text="Tech News"/></itunes:category><itunes:category text="Technology"/>
{"".join(items)}</channel></rss>
'''
    files = {f'cover-{ver[:8]}.jpg': {'from': 'podcast/cover.jpg', 'bytes': len(cover), 'sha256': ver}}
    for i in order: files[f'{i}.mp3'] = {k: eps[i][k] for k in ('from', 'bytes', 'sha256')}
    for name, text in (('episodes.json', json.dumps(eps, ensure_ascii=False, indent=1, sort_keys=True) + '\n'), ('feed.xml', feed),
                       ('files.json', json.dumps({'feed': hashlib.sha256(feed.encode()).hexdigest(), 'files': files}, indent=1) + '\n')):
        f = os.path.join(folder, name)
        if not os.path.exists(f) or open(f, encoding='utf-8').read() != text: open(f, 'w', encoding='utf-8').write(text)
    print('podcast episodes', len(eps), '| newest', order[0] if order else 'none yet')
