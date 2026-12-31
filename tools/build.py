#!/usr/bin/env python3
"""Checks site/data/*.json and writes the pages into site/. Run: python3 tools/build.py ; the output is committed."""
import html, json, os, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent / 'site'
DATA = ROOT / 'data'
MAP = json.loads((DATA / '_map.json').read_text())
FILMS = json.loads((DATA / '_films.json').read_text())
BASIS = {'several': 'taught in several lessons', 'once': 'taught once', 'published': 'published by a standard, service, plant or engineer', 'measured': 'measured by us on our own test audio', 'estimate': 'our estimate'}
WHERE = {s: sec for sec, slugs in MAP['pages'].items() for s in slugs}
SECT = {x: y for x, y, _ in MAP['sections']}
MUST = ['slug', 'title', 'section', 'summary', 'choose', 'why', 'steps', 'settings', 'right', 'faults', 'related', 'terms']
WORDS = os.environ.get('GUIDE_WORDS', '')
BANNED = re.compile((pathlib.Path(WORDS).read_text().strip() + '|' if WORDS and pathlib.Path(WORDS).is_file() else '') + r'https?://', re.I)
e = lambda s: html.escape(str(s), quote=True)
TITLES = {}
SLUG = re.compile(r'(?<![\w-])(' + '|'.join(sorted((s for s in WHERE if '-' in s), key=len, reverse=True)) + r')(?![\w-])')

ONE = re.compile(r'(\b[Ss]ee (?:also )?)(' + '|'.join(s for s in WHERE if '-' not in s) + r')(?= (?:for|page)|[.;:)]|$)')

def t(s):
    """Prose: a slug named in it becomes a link with the page's title."""
    def link(m):
        name = TITLES.get(m.group(1))
        return f'<a href="../{WHERE[m.group(1)]}/{m.group(1)}.html">{e(name)}</a>' if name else m.group(1).replace('-', ' ')
    return ONE.sub(lambda m: m.group(1) + link(re.match('(.*)', m.group(2))), SLUG.sub(link, e(s)))

def load():
    pages, bad = {}, []
    for f in sorted(DATA.glob('[!_]*.json')):
        if f.name == 'index.json': continue
        try: p = json.loads(f.read_text())
        except Exception as x: bad.append(f'{f.name}: {x}'); continue
        say = lambda t: bad.append(f'{f.name}: {t}')
        for k in MUST:
            if not p.get(k): say(f'{k} is missing or empty')
        if p.get('slug') != f.stem: say('slug is not the file name')
        if WHERE.get(f.stem) != p.get('section'): say('not in _map.json under its section')
        for s in p.get('settings', []):
            for k in ('name', 'sweet', 'range', 'below', 'above', 'basis'):
                if not s.get(k): say(f'setting {s.get("name")}: {k} is missing')
            if s.get('basis') not in BASIS: say(f'setting {s.get("name")}: basis {s.get("basis")}')
        for l in p.get('chains', []):
            n = len(l.get('stages', []))
            if l.get('basis') not in BASIS or not l.get('name') or not l.get('text') or not all(isinstance(l.get('start', {}).get(k), (int, float)) for k in ('lufs', 'tp')): say(f'chain {l.get("name")}: name, basis, text or start is missing')
            if not 3 <= n <= 10: say(f'chain {l.get("name")}: {n} stages')
            for q in l.get('stages', []):
                if not all(q.get(k) for k in ('name', 'set', 'does')) or not all(isinstance(q.get(k), (int, float)) for k in ('lufs', 'tp')): say(f'chain {l.get("name")}: stage {q.get("name")} is not complete')
                elif not -40 <= q['lufs'] <= -2 or not -30 <= q['tp'] <= 14 or q['tp'] - q['lufs'] < 3: say(f'chain {l.get("name")}: stage {q["name"]}: {q["lufs"]} LUFS with {q["tp"]} dBTP')
        for l in p.get('tests', []):
            if not all(l.get(k) for k in ('title', 'text', 'head', 'rows')) or any(len(r) != len(l['head']) for r in l.get('rows', [])): say(f'test {l.get("title")}: not complete')
        if p.get('section') == 'styles' and not p.get('chains'): say('a style page needs a chain')
        if any(x.get('basis') == 'published' for x in p.get('settings', []) + p.get('chains', [])) and not p.get('sources'): say('published values need sources')
        for q in p.get('sources', []):
            if not q.get('name') or not re.match(r'https://[^\s"<>]+$', q.get('url', '')): say(f'source {q.get("name")}: name or address is missing')
        for r in p.get('related', []):
            if r not in WHERE: say(f'related {r} is no page')
        for m in BANNED.finditer(json.dumps({k: v for k, v in p.items() if k != 'sources'}, ensure_ascii=False)): say(f'word not wanted: {m.group(0)}')
        pages[f.stem] = p
    return pages, bad

def shell(title, body, up, desc='', script=False):
    nav = ''.join(f'<a href="{up}index.html#{s}">{e(n)}</a>' for s, n, _ in MAP['sections'])
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="{up}icon.svg">
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<header><a class="home" href="{up}index.html">mastering</a><nav>{nav}{f'<a href="{up}videos.html">Videos</a>' if FILMS else ''}</nav></header>
<main>
{body}
</main>
<footer>A working guide to mastering. Values are what we expect to hold; each one is marked with what it rests on.</footer>
{f'<script type="module" src="{up}main.js"></script>' if script else ''}
</body>
</html>
'''

def listed(items, tag='ul'): return f'<{tag}>' + ''.join(f'<li>{t(i)}</li>' for i in items) + f'</{tag}>'
def basis(b): return f'<span class="b {b}" title="{BASIS[b]}">{b}</span>'

def signed(v): return f'{v:g}'.replace('-', '\u2212')

def chain(l):
    """The stages in order; the bar runs from the loudness to the true peak, on one scale from -30 to +6 dB."""
    rows = [{'name': 'Mix as it comes', 'set': '', 'does': '', **l['start']}] + l['stages']
    lo = min(-30, min(q['lufs'] for q in rows) - 2); hi = max(3, max(q['tp'] for q in rows) + 1)
    at = lambda v: round((v - lo) / (hi - lo) * 100, 1)
    out = [f'<figure class="chain"><figcaption><b>{e(l["name"])}</b> {basis(l["basis"])}<br>{t(l["text"])}</figcaption><div class="wide"><table class="set"><thead><tr><th>Stage</th><th>Setting</th><th>What for</th><th>Change</th><th class="lv">Loudness to true peak after it</th></tr></thead><tbody>']
    for i, q in enumerate(rows):
        out.append(f'<tr><th scope="row">{str(i) + ". " if i else ""}{e(q["name"])}</th><td>{t(q["set"])}</td><td>{t(q["does"])}</td><td>{t(q.get("change") or "")}</td><td class="lv"><span class="bar"><i style="left:{at(q["lufs"])}%;width:{round(at(q["tp"]) - at(q["lufs"]), 1)}%"></i><u style="left:{at(0)}%"></u></span><span>{signed(q["lufs"])} LUFS, {signed(q["tp"])} dBTP</span></td></tr>')
    return ''.join(out) + '</tbody></table></div><p class="key">The bar runs from loudness to peak, the thin line is full scale. A shorter bar is a denser sound.</p></figure>'

def test(l):
    return f'<figure class="chain"><figcaption><b>{e(l["title"])}</b> {basis("measured")}<br>{t(l["text"])}</figcaption><div class="wide"><table class="set num"><thead><tr>' + ''.join(f'<th>{e(h)}</th>' for h in l['head']) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<{"th scope=row" if j == 0 else "td"}>{t(c)}</{"th" if j == 0 else "td"}>' for j, c in enumerate(r)) + '</tr>' for r in l['rows']) + '</tbody></table></div></figure>'

def page(p, pages):
    b = [f'<p class="crumb"><a href="../index.html#{p["section"]}">{e(SECT[p["section"]])}</a></p>', f'<h1>{e(p["title"])}</h1>', f'<p class="lead">{e(p["summary"])}</p>', f'<h2 id="choose">When to use it</h2><p>{t(p["choose"])}</p>']
    lay = f'<h2 id="chain">{"Worked chains" if len(p.get("chains", [])) > 1 else "Worked chain"}</h2>' + ''.join(chain(l) for l in p['chains']) if p.get('chains') else ''
    if p['section'] == 'styles': b.append(lay)
    b.append(f'<h2 id="steps">Do it</h2>{listed(p["steps"], "ol")}')
    if p['section'] != 'styles': b.append(lay)
    b.append('<h2 id="settings">Sweet spots and ranges</h2><div class="wide"><table class="set"><thead><tr><th>What</th><th>Sweet spot</th><th>Furthest usable</th><th>Below that</th><th>Past that</th><th>Moves with</th><th>Basis</th></tr></thead><tbody>')
    for s in p['settings']:
        b.append(f'<tr><th scope="row">{e(s["name"])}</th><td class="sweet">{t(s["sweet"])}</td><td>{t(s["range"])}</td><td>{t(s["below"])}</td><td>{t(s["above"])}</td><td>{t(s.get("moves") or "")}</td><td>{basis(s["basis"])}</td></tr>')
    b.append('</tbody></table></div>')
    if p.get('tests'): b.append('<h2 id="tests">What we measured</h2>' + ''.join(test(l) for l in p['tests']))
    b.append(f'<h2 id="why">Why it works</h2><p>{t(p["why"])}</p><h2 id="right">How to tell it is right</h2>{listed(p["right"])}')
    b.append('<h2 id="faults">Faults and fixes</h2><div class="wide"><table class="set"><thead><tr><th>You hear</th><th>Cause</th><th>Fix</th></tr></thead><tbody>' + ''.join(f'<tr><td>{t(f["hear"])}</td><td>{t(f["cause"])}</td><td>{t(f["fix"])}</td></tr>' for f in p['faults']) + '</tbody></table></div>')
    if p.get('variants'): b.append('<h2 id="variants">Other ways</h2><dl>' + ''.join(f'<dt>{e(v["name"])}</dt><dd>{t(v["change"])}</dd>' for v in p['variants']) + '</dl>')
    if p.get('notes'): b.append(f'<h2 id="notes">Further notes</h2>{listed(p["notes"])}')
    rel = [r for r in p['related'] if r in pages and r != p['slug']]
    if rel: b.append('<h2 id="related">Related</h2><p class="rel">' + ' '.join(f'<a href="../{WHERE[r]}/{r}.html">{e(pages[r]["title"])}</a>' for r in rel) + '</p>')
    if p.get('sister'): b.append('<h2 id="sister">In the sister guides</h2><p class="rel">' + ' '.join(f'<a href="../../{e(q["guide"])}/{e(q["page"])}.html">{e(q["title"])} ({e({"sounddesign": "sound design"}.get(q["guide"], q["guide"]))})</a>' for q in p['sister']) + '</p>')
    if p.get('sources'): b.append('<h2 id="sources">Sources</h2><ul class="src">' + ''.join(f'<li><a href="{e(q["url"])}" rel="noopener">{e(q["name"])}</a>{", read " + e(q["read"]) if q.get("read") else ""}</li>' for q in p['sources']) + '</ul>')
    b.append(f'<p class="raw"><a href="../data/{p["slug"]}.json">This page as JSON</a></p>')
    return shell(p['title'] + ' | mastering', '\n'.join(b), '../', p['summary'])

def films():
    out = []
    for i, f in enumerate(FILMS, 1):
        for end in ('mp4', 'vtt', 'webp'):
            if not (ROOT / 'films' / f'{f["file"]}.{end}').is_file(): print('FAIL films/' + f'{f["file"]}.{end}', 'is missing'); sys.exit(1)
        out.append(f'<li class="film" id="lesson-{i}"><h2>{i}. {e(f["title"])}</h2><p>{e(f["says"])} {f["seconds"] // 60}:{f["seconds"] % 60:02d}</p><video controls preload="none" width="1920" height="1080" poster="films/{f["file"]}.webp" src="films/{f["file"]}.mp4" aria-label="{e(f["title"])}"><track kind="captions" srclang="en" label="English" src="films/{f["file"]}.vtt"></video></li>')
    return '<h1>Videos</h1><p class="lead">Twelve short lessons, in order. They go from the file as it comes to a finished master.</p><p class="key">Before and after are played at the same loudness unless the picture says otherwise. The words are in the picture too. For small text, use the full-screen button.</p><ol class="films">' + ''.join(out) + '</ol><script src="films.js" defer></script>'

def main():
    pages, bad = load()
    TITLES.update({k: p['title'] for k, p in pages.items()})
    for b in bad: print('FAIL', b)
    if '--check' in sys.argv: sys.exit(bool(bad))
    if bad and '--draft' not in sys.argv: sys.exit(1)
    for sec in MAP['pages']:
        d = ROOT / sec
        for old in d.glob('*.html'): old.unlink()
        if any(x in pages for x in MAP['pages'][sec]): d.mkdir(exist_ok=True)
    for s, p in pages.items(): (ROOT / p['section'] / f'{s}.html').write_text(page(p, pages))
    start = [(q, [s for s in l if s in pages]) for q, l in MAP.get('start', [])]
    body = ['<h1>Mastering</h1><p class="lead">How to turn a finished mix into a file for streaming, clubs, disc or film: what to do in which order, how far each move can go, and what goes wrong past the ends.</p>' + ('<p>New to this? <a href="videos.html">Twelve short videos</a> take one mix all the way, with before and after to hear.</p>' if FILMS else ''),
            '<h2 id="start">Start from what you need</h2><dl class="start">' + ''.join(f'<dt>{e(q)}</dt><dd>' + ', '.join(f'<a href="{WHERE[s]}/{s}.html">{e(pages[s]["title"])}</a>' for s in l) + '</dd>' for q, l in start if l) + '</dl>' if any(l for _, l in start) else '',
            '<p><label for="q">Find a stage, number or fault</label><input id="q" type="search" autocomplete="off" placeholder="limiter, -14 LUFS, harsh, vinyl"></p>',
            '<p class="key">Each value says what it rests on: ' + ' '.join(f'{basis(k)} {v}.' for k, v in BASIS.items()) + ' It counts for the sweet spot. The furthest usable ends are our estimate.</p>']
    index = []
    for sec, title, what in MAP['sections']:
        have = [s for s in MAP['pages'][sec] if s in pages]
        if not have: continue
        body.append(f'<section id="{sec}"><h2>{e(title)}</h2><p>{e(what)}</p><ul class="list">')
        for s in have:
            p = pages[s]
            words = ' '.join([p['title'], p['summary'], ' '.join(p['terms']), ' '.join(x['name'] + ' ' + x['sweet'] for x in p['settings']), ' '.join(f['hear'] for f in p['faults'])]).lower()
            body.append(f'<li data-w="{e(words)}"><a href="{sec}/{s}.html">{e(p["title"])}</a> <span>{e(p["summary"])}</span></li>')
            index.append({'slug': s, 'title': p['title'], 'section': sec, 'page': f'{sec}/{s}.html', 'data': f'data/{s}.json', 'summary': p['summary'], 'chains': len(p.get('chains', [])), 'terms': p['terms']})
        body.append('</ul></section>')
    body.append('<p id="none" hidden>Nothing here holds all of these words. Try one word.</p><h2>For programs</h2><p><a href="data/index.json">data/index.json</a> lists every page with its search words, <a href="llms.txt">llms.txt</a> says how to read them, and each page has a JSON file of the same content.</p>')
    (ROOT / 'index.html').write_text(shell('Mastering', '\n'.join(body), '', 'How to master a finished mix: sweet spots, ranges, faults, loudness by outlet and worked chains by style.', True))
    (ROOT / 'videos.html').write_text(shell('Videos | mastering', films(), '', 'Twelve short lessons, in order. They go from the file as it comes to a finished master.')) if FILMS else None
    (DATA / 'index.json').write_text(json.dumps({'basis': BASIS, 'pages': index}, ensure_ascii=False, indent=1) + '\n')
    (ROOT / 'llms.txt').write_text('# mastering\n\nGuide to mastering finished mixes. Fetch data/index.json, pick pages by title and terms, then read data/<slug>.json.\nIn `settings`, `sweet` is the value to start from, `range` the furthest usable ends (our estimate), `below` and `above` what goes wrong past them, `basis` what the sweet spot rests on (' + ', '.join(f'{k}: {v}' for k, v in BASIS.items()) + ').\nIn `chains`, `stages` run in order; `lufs` and `tp` are integrated loudness and true peak (dBTP) after each stage, `start` before the first. `tests` are our own measurements. `sources` give the published pages.\nStart a job at order-of-the-chain, one-hour-master and fault-finder.\n\n' + '\n'.join(f'- [{i["title"]}]({i["page"]}): {i["summary"]}' for i in index) + '\n')
    todo = [s for s in WHERE if s not in pages]
    n = {k: sum(s['basis'] == k for p in pages.values() for s in p['settings']) for k in BASIS}
    print(len(pages), 'pages,', sum(len(p.get('chains', [])) for p in pages.values()), 'chains, basis', n, '| still to write', len(todo), ' '.join(todo))

main()
