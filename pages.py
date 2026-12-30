"""Writes one page per programme, the list of programmes, sitemap.xml and robots.txt from bulletins.json. Run by deliver.py."""
import html, json, os, re
from datetime import datetime
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://www.shebstalksai.com/'
NAMES = {'news': 'News', 'tool': 'AI tool of the day', 'explained': 'AI explained'}
EMAIL = r'''<section id="email" aria-labelledby="eh"><style>#email{background:#8ed1f7;color:#06263a;padding:clamp(36px,5vw,60px) clamp(20px,5vw,64px)}#email h2{margin:0}#email p{margin:8px 0 0;max-width:60ch}#email form{display:flex;flex-wrap:wrap;gap:10px 12px;margin:20px 0 0;max-width:620px}#email label{flex:1 0 100%;font-weight:700}#email input{flex:1 1 240px;min-width:0;min-height:52px;padding:0 18px;border:2px solid #06263a;border-radius:12px;background:#fff;color:#06263a;font:inherit}#email button{flex:0 0 auto;min-height:52px;padding:0 28px;border:0;border-radius:99px;background:#06263a;color:#fff;font:inherit;font-weight:700;cursor:pointer}#email button:hover{background:#0f4568}#email button:disabled{opacity:.7;cursor:default}#email a{color:inherit}#email .sm{font-size:15px;margin-top:14px}#email .say{font-weight:700;margin-top:14px}#email .say:empty{display:none}#email [hidden]{display:none}@media(max-width:520px){#email button{flex:1 0 100%}}</style><div class="in"><h2 id="eh">The week in AI, by email</h2><p>One short email a week with the stories that matter, in plain English. Free.</p><form action="https://app.kit.com/forms/10406327/subscriptions" method="post"><label for="em">Your email address</label><input id="em" name="email_address" type="email" autocomplete="email" required><button>Sign up</button></form><p class="say" role="status"></p><p class="sm">By signing up you agree to get this weekly email from ShebsTalksAI. You can unsubscribe at any time. <a href="/privacy.html">How we use your email</a>. Sent with <a href="https://kit.com" target="_blank" rel="noopener">Kit</a>.</p></div><script>(function(){var s=document.getElementById('email'),f=s.querySelector('form'),b=f.querySelector('button'),m=s.querySelector('.say');f.addEventListener('submit',function(v){v.preventDefault();b.disabled=true;b.textContent='Signing up';m.textContent='';fetch(f.action,{method:'POST',headers:{Accept:'application/json'},body:new FormData(f)}).then(function(r){return r.json()}).then(function(d){if(d.status==='success'){f.hidden=true;m.textContent='Nearly done. Check your inbox and press the button in the email to confirm.'}else if(d.status==='quarantined'&&/^https:\/\/([a-z0-9-]+\.)*(kit|convertkit)\.com\//.test(d.url||'')){location.href=d.url}else{b.disabled=false;b.textContent='Sign up';m.textContent='That did not work. Please check your email address and try again.'}}).catch(function(){b.disabled=false;b.textContent='Sign up';f.submit()})})})()</script></section>'''
FOLLOW = '''<section id="follow" aria-label="Follow ShebsTalksAI"><div class="in"><h2>Follow ShebsTalksAI</h2><p>AI explained in short videos.</p><div class="fl"><a href="https://www.tiktok.com/@shebstalksai" target="_blank" rel="noopener">TikTok</a><a href="https://www.instagram.com/shebstalksai" target="_blank" rel="noopener">Instagram</a><a href="https://www.youtube.com/@shebstalksai" target="_blank" rel="noopener">YouTube</a><a href="https://www.facebook.com/share/1HbXNKgBsw/" target="_blank" rel="noopener">Facebook</a></div></div></section>'''
COUNT = '''<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "e0e808feb70d4ea89df751979bd53166"}'></script><!-- End Cloudflare Web Analytics -->'''
ID = re.compile(r'^\d{4}-\d\d-\d\d-\d{4}$')
FOOT = ['about.html', 'privacy.html']
# Pages that rarely change: name: (title, description, colour, heading, text)
FIXED = {'about.html': ('About', 'Who makes ShebsTalksAI News, how AI is used, and how stories are checked.', 'evening', 'About ShebsTalksAI News', '''<p>ShebsTalksAI News explains AI in plain English, for everyday people in the UK. You can listen or read, and it is free.</p>
<h2>What is on, and when</h2><p>News at 7am and 6pm, an AI tool of the day at 1pm, and AI explained at 9pm. All UK time.</p>
<h2>Who is behind it</h2><p>Shebs created ShebsTalksAI and is its Technology Editor. He sets the rules for what gets covered and how it is checked.</p>
<h2>How each programme is made</h2><p>AI finds the stories, checks them against their sources, writes the script and reads it aloud. The voice of Shebs is an AI copy of his own voice, made with his permission. Grace and Michael are AI presenters, and their pictures are AI-made too.</p>
<p>A person does not check every programme before it goes out, so mistakes can happen.</p>
<h2>The rules it follows</h2><p>Every news story needs an original source and at least one independent report. Rumours are left out. Older stories are labelled as older. Sources are listed under every story, so you can check them.</p>
<h2>Contact and corrections</h2><p>Spotted a mistake, or want to say hello? Email <a href="mailto:hello@shebstalksai.com">hello@shebstalksai.com</a>. If something is wrong, please say which programme it was in.</p>'''),
 'privacy.html': ('Privacy', 'What ShebsTalksAI News does and does not know about its visitors.', 'lunch', 'Privacy', '''<p>You can listen and read without giving any personal details. This site does not use advertising cookies.</p>
<h2>If you sign up for the weekly email</h2><p>We use your email address to send you one email a week about AI news from ShebsTalksAI. We only do this because you asked us to, and you confirm it from your inbox first. We do not sell your address.</p><p>Kit, an email company in the United States, stores the list and sends the emails for us. Kit can tell us whether an email was opened and which links were pressed.</p><p>Every email has an unsubscribe link. You can also email <a href="mailto:hello@shebstalksai.com">hello@shebstalksai.com</a> to be taken off the list or have your details deleted. If you are unhappy with how we use your details, you can complain to the <a href="https://ico.org.uk" rel="noopener">Information Commissioner's Office</a>.</p>
<h2>What is saved on your device</h2><p>If you choose a presenter, your browser remembers that choice. It stays on your device, and you can clear it in your browser settings.</p>
<h2>Who receives technical details</h2><p>Like most websites, the company that hosts this site, DreamHost, may log your internet address and browser type to keep it running and secure. Some recordings and pictures load from GitHub, or from jsDelivr if GitHub is unavailable, so those services also receive your internet address.</p>
<h2>Counting visits</h2><p>Cloudflare Web Analytics counts visits, so we can see which pages are read, roughly where visitors are and which sites sent them. It does not use cookies or follow you around the web. Your browser contacts Cloudflare when a page opens.</p><h2>Links to other sites</h2><p>Sources and other links lead to websites with their own privacy rules.</p>
<h2>If you email us</h2><p>We use your email address and message only to reply to you or to fix a mistake. To ask what we hold, or to have it deleted, email <a href="mailto:hello@shebstalksai.com">hello@shebstalksai.com</a>.</p>''')}
e = lambda s: html.escape(str(s), quote=True)
CSS = """@font-face{font-family:'Schibsted Grotesk';src:url(/sg.woff2) format('woff2');font-weight:400 900;font-display:swap}
:root{color-scheme:light dark;--page:light-dark(#fff,#10132a);--text:light-dark(#14172b,#eef0fb);--soft:light-dark(#565b75,#b3b8d4);--line:light-dark(#cfd2e2,#383e66);--link:light-dark(#16204f,#c3ccff)}
.morning{--bg:#ffc93c;--ink:#2b1a00;--chat:#d5370f;--chatink:#fff}.lunch{--bg:#8ed1f7;--ink:#06263a;--chat:#d5370f;--chatink:#fff}.evening{--bg:#ff7f5c;--ink:#2e0a02;--chat:#2e0a02;--chatink:#fff}.night{--bg:#1b2466;--ink:#fff;--chat:#ff5a3d;--chatink:#111538}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--page);color:var(--text);font:18px/1.6 'Schibsted Grotesk','Helvetica Neue',Arial,sans-serif;overflow-wrap:break-word}
a{color:var(--link)}:focus-visible{outline:3px solid currentColor;outline-offset:3px}
.in{max-width:760px;margin:auto}header,main,footer{padding:28px clamp(20px,5vw,64px)}
header{background:var(--bg);color:var(--ink);padding-bottom:44px}header a{color:inherit}
.brand{display:inline-flex;align-items:center;gap:.16em;font-size:26px;font-weight:800;letter-spacing:-.04em;line-height:1;text-decoration:none;min-height:44px}
.brand em{position:relative;font-style:normal;background:var(--chat);color:var(--chatink);border-radius:.22em;padding:.12em .2em .16em}.brand em::after{content:"";position:absolute;left:.2em;top:calc(100% - 1px);width:.32em;height:.32em;background:inherit;clip-path:polygon(0 0,100% 0,0 100%)}
h1{font-size:clamp(34px,6vw,54px);line-height:1.05;letter-spacing:-.035em;margin:12px 0 22px;text-wrap:balance}.when{margin:32px 0 0;font-weight:700}
.listen{display:inline-flex;align-items:center;gap:12px;min-height:56px;padding:0 28px;border-radius:99px;background:#fff;color:#14172b!important;font-weight:800;font-size:20px;text-decoration:none}
h2{font-size:27px;line-height:1.15;letter-spacing:-.02em;margin:44px 0 10px}main p{margin:0 0 14px;max-width:66ch}main>.in>:first-child{margin-top:12px}
.src{font-size:15px;color:var(--soft)}nav{display:flex;flex-wrap:wrap;gap:8px 28px;justify-content:space-between;border-top:2px solid var(--line);margin-top:44px;padding-top:20px}nav a{flex:0 1 46%}
ul{list-style:none;margin:0;padding:0}li a{display:flex;gap:16px;padding:12px 0;border-top:1px solid var(--line);text-decoration:none;color:var(--text)}li a:hover span{text-decoration:underline}li b{flex:0 0 52px}
#follow{background:#ff7f5c;color:#2e0a02;padding:clamp(36px,5vw,60px) clamp(20px,5vw,64px)}#follow h2{margin:0}#follow p{margin:8px 0 20px}.fl{display:flex;flex-wrap:wrap;gap:12px}.fl a{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 26px;border-radius:99px;background:#2e0a02;color:#fff;font-weight:700;text-decoration:none}.fl a:hover{background:#5a1a0a}@media(max-width:520px){.fl{display:grid;grid-template-columns:1fr 1fr}.fl a{padding:0 10px}}
footer{background:#1b2466;color:#fff}footer a{color:#fff;margin-right:20px;display:inline-block;padding:8px 0}footer p{margin:0 0 8px;max-width:66ch}
"""
BRAND = '<a class="brand" href="/" aria-label="ShebsTalksAI News home">ShebsTalks<em>AI</em></a>'

def shell(title, desc, path, look, head, body, extra=''):
    links = '<a href="/">Listen</a><a href="/programmes/">All programmes</a>' + ''.join(
        f'<a href="/{p}">{p[:-5].title()}</a>' for p in FOOT if os.path.exists(os.path.join(HERE, p)))
    links += '<a href="mailto:hello@shebstalksai.com">hello@shebstalksai.com</a>'
    return f'''<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><title>{e(title)} | ShebsTalksAI News</title>
<meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}{path}">
<meta property="og:site_name" content="ShebsTalksAI News"><meta property="og:type" content="{'article' if extra else 'website'}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}thumb.jpg?v=4"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon.svg"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>{CSS}</style>{extra}</head><body>
<header class="{look}"><div class="in">{BRAND}{head}</div></header>
<main><div class="in">{body}</div></main>
{EMAIL}
{FOLLOW}
<footer><div class="in"><p>Stories are found, written and read by AI. Every story lists its sources, so you can check it.</p>{links}</div></footer>
{COUNT}</body></html>
'''

def info(b):
    t = datetime.fromisoformat(b['airAt'].replace('Z', '+00:00')).astimezone(ZoneInfo('Europe/London'))
    h = t.hour
    return {'day': f'{t:%A} {t.day} {t:%B %Y}', 'time': (f'{h % 12 or 12}' + (f':{t:%M}' if t.minute else '') + ('pm' if h > 11 else 'am')),
            'look': 'morning' if h < 11 else 'lunch' if h < 16 else 'evening' if h < 20 else 'night', 'kind': NAMES.get(b.get('type'), 'News'), 'iso': t.isoformat()}

def short(s, n=155):
    s = ' '.join(s.split())
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0].rstrip('.,;:') + '...'

def save(name, text):
    p = os.path.join(HERE, name)
    if os.path.exists(p) and open(p, encoding='utf-8').read() == text: return
    with open(p, 'w', encoding='utf-8') as f: f.write(text)

def build(rows):
    os.makedirs(os.path.join(HERE, 'programmes'), exist_ok=True)
    for name in FIXED: open(os.path.join(HERE, name), 'a').close()
    for name, (title, desc, look, h1, text) in FIXED.items():
        save(name, shell(title, desc, name, look, f'<h1 style="margin-top:32px">{h1}</h1>', text))
    # list.json remembers every programme, so older ones stay in the list after they leave bulletins.json
    lp = os.path.join(HERE, 'programmes', 'list.json')
    known = json.load(open(lp, encoding='utf-8')) if os.path.exists(lp) else {}
    good = [b for b in rows if ID.match(b['id'])]
    for b in good: known[b['id']] = {'title': b['title'], 'airAt': b['airAt'], 'type': b.get('type', 'news')}
    order = sorted(known, key=lambda i: known[i]['airAt'])
    save('programmes/list.json', json.dumps(known, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    for b in good:
        i, d = b['id'], info(b); k = order.index(i); path = f'programmes/{i}.html'
        st = [s for s in b['segments'] if s.get('kind') not in ('intro', 'outro')]
        out = []
        for s in st:
            src = [x for x in s.get('sources') or [] if str(x.get('url', '')).startswith('https://')]
            out.append(f'<h2>{e(s.get("headline", ""))}</h2><p>{e(s.get("text", ""))}</p>' + (
                '<p class="src">Sources: ' + ', '.join(f'<a href="{e(x["url"])}" rel="noopener">{e(x["name"])}</a>' for x in src) + '</p>' if src else ''))
        nav = [f'<a href="/programmes/{j}.html">{w}: {e(known[j]["title"])}</a>' for w, j in
               (('Earlier', order[k - 1] if k else None), ('Next', order[k + 1] if k + 1 < len(order) else None)) if j]
        desc = short(st[0]['text'] if st else b['title'])
        ld = json.dumps({'@context': 'https://schema.org', '@type': 'NewsArticle' if b.get('type', 'news') == 'news' else 'Article', 'headline': b['title'], 'description': desc,
                         'datePublished': d['iso'], 'image': SITE + 'thumb.jpg', 'mainEntityOfPage': SITE + path, 'inLanguage': 'en-GB',
                         'author': {'@type': 'Organization', 'name': 'ShebsTalksAI News', 'url': SITE}, 'publisher': {'@type': 'Organization', 'name': 'ShebsTalksAI News', 'url': SITE}}, ensure_ascii=False).replace('<', '\\u003c')
        head = f'<p class="when">{d["kind"]}, {d["day"]}, {d["time"]}</p><h1>{e(b["title"])}</h1><a class="listen" href="/#{i}">Listen to this</a>'
        save(path, shell(b['title'], desc, path, d['look'], head, ''.join(out) + (f'<nav aria-label="More programmes">{"".join(nav)}</nav>' if nav else ''),
                         f'<script type="application/ld+json">{ld}</script>'))
    days = {}
    for i in reversed(order): days.setdefault(info(known[i])['day'], []).append(i)
    body = ''.join(f'<h2>{day}</h2><ul>' + ''.join(f'<li><a href="/programmes/{i}.html"><b>{info(known[i])["time"]}</b><span>{e(known[i]["title"])}</span></a></li>' for i in ids) + '</ul>' for day, ids in days.items())
    save('programmes/index.html', shell('All programmes', 'Every ShebsTalksAI News programme to read or listen to: AI news, AI tools and AI explained in plain English.', 'programmes/', 'night', '<h1 style="margin-top:32px">All programmes</h1>', body))
    urls = [('', known[order[-1]]['airAt']), ('programmes/', known[order[-1]]['airAt'])] + [(p, None) for p in FOOT if os.path.exists(os.path.join(HERE, p))] + [(f'programmes/{i}.html', known[i]['airAt']) for i in reversed(order)]
    save('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc>' + (f'<lastmod>{m}</lastmod>' if m else '') + '</url>\n' for u, m in urls) + '</urlset>\n')
    save('robots.txt', f'User-agent: *\nAllow: /\nDisallow: /collect.php\n\nSitemap: {SITE}sitemap.xml\n')
    return [f'programmes/{i}.html' for i in reversed(order)] + ['programmes/index.html', 'sitemap.xml', 'robots.txt'] + [p for p in FOOT if os.path.exists(os.path.join(HERE, p))]
