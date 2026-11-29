#!/usr/bin/env python3
"""Builds the project pages, the all-projects page and the films page from projects.json."""
import json, html, os, re, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(ROOT, 'projects.json')))
CATS = [('cars', 'Cars'), ('watches', 'Watches'), ('3d', '3D'), ('fragrance', 'Fragrance'), ('laptops', 'Laptops')]
CATN = dict(CATS)
e = lambda s: html.escape(str(s), quote=True)

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500&family=Mr+Dafoe&display=swap" rel="stylesheet">')
ICON = ("<link rel=\"icon\" href=\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%23010205'/%3E"
        "%3Ctext x='32' y='44' font-family='Arial' font-weight='700' font-size='34' fill='white' text-anchor='middle'%3ED%3C/text%3E%3C/svg%3E\">")


def head(title, desc, r, extra_css=''):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
{ICON}
{FONTS}
<link rel="stylesheet" href="{r}css/base.css">
<style>{extra_css}</style>
</head>
<body>
'''


def chrome(r, dark=False):
    return f'''<header class="bar{' dark' if dark else ''}"><div class="wrap">
  <button class="menu-btn" data-menu aria-label="Open menu"><i></i><span>Menu</span></button>
  <a class="wordmark" href="{r}index.html">DAVIX DIGITAL</a>
  <nav class="right"><a href="{r}work.html">Projects</a><a href="{r}films.html">Films</a><a href="{r}index.html#contact">Contact</a></nav>
</div></header>
<div class="drawer" id="drawer" aria-hidden="true"><div class="veil" data-close></div>
  <aside class="panel" role="dialog" aria-label="Menu"><button class="x" data-close aria-label="Close menu">×</button>
    <a href="{r}index.html">Home <span>Davix Digital</span></a>
    <a href="{r}work.html">All projects <span>{len(P)} projects</span></a>
    <a href="{r}films.html">Films <span>Every video</span></a>
    <a href="{r}index.html#about">About <span>David</span></a>
    <a href="{r}index.html#contact">Contact <span>info@davixdigital.com</span></a>
  </aside></div>
<div class="lb" id="lb" role="dialog" aria-label="Film"><button class="x" id="lbx" aria-label="Close">×</button><video id="lbv" controls playsinline></video></div>
'''


def footer(r):
    cats = ''.join(f'<li><a href="{r}work.html#{k}">{v}</a></li>' for k, v in CATS)
    return f'''<footer><div class="wrap">
  <a class="totop" href="#"><svg viewBox="0 0 24 24"><path d="M5 15l7-7 7 7"/></svg>Back to top</a>
  <div class="region">Based in <b>Frankfurt, Germany</b> · working worldwide</div>
  <div class="fcols">
    <div><h5>Work</h5><ul>{cats}</ul></div>
    <div><h5>Studio</h5><ul><li><a href="{r}work.html">All projects</a></li><li><a href="{r}films.html">Films</a></li><li><a href="{r}index.html#about">About David</a></li></ul></div>
    <div><h5>Contact</h5><ul><li><a href="mailto:info@davixdigital.com">info@davixdigital.com</a></li></ul></div>
    <div><h5>Social</h5><ul><li><a href="https://www.instagram.com/_davixdigital/" target="_blank" rel="noopener">Instagram</a></li><li><a href="https://www.behance.net/davixdigital" target="_blank" rel="noopener">Behance</a></li><li><a href="https://www.tiktok.com/@davixdigital" target="_blank" rel="noopener">TikTok</a></li><li><a href="https://www.youtube.com/@davixdigital" target="_blank" rel="noopener">YouTube</a></li></ul></div>
  </div>
  <div class="legal"><span>© 2026 Davix Digital. All renders and films by David.</span><span>Home 3D car: Ferrari 458 Italia model via three.js examples (CC BY 4.0)</span></div>
</div></footer>
<script src="{r}js/base.js"></script>
'''


def preview(p):
    for it in p['items']:
        if it['t'] == 'loop' and it['w'] >= 1000: return it
    for it in p['items']:
        if it['t'] in ('loop', 'video'): return it
    return None


def counts(p):
    imgs = sum(1 for i in p['items'] if i['t'] == 'img')
    anims = sum(1 for i in p['items'] if i['t'] in ('loop', 'video'))
    films = sum(1 for i in p['items'] if i['t'] in ('yt', 'vimeo'))
    return imgs, anims, films


def media_html(it, r, cls='', ratio=True):
    ar = f' style="aspect-ratio:{it["w"]}/{it["h"]}"' if ratio and it.get('w') else ''
    if it['t'] == 'img':
        return f'<figure class="media r32 rv {cls}"{ar}><img src="{r}{it["src"]}" alt="" loading="lazy" decoding="async"></figure>'
    if it['t'] == 'loop':
        return f'<figure class="media r32 rv {cls}"{ar}><video src="{r}{it["src"]}" poster="{r}{it["poster"]}" muted loop playsinline preload="none" data-auto></video></figure>'
    if it['t'] == 'video':
        btn = f'<button class="btn b-glass play" data-film="{r}{it["src"]}">Play with sound</button>' if it.get('audio') else ''
        return f'<figure class="media r32 rv {cls}"{ar}><video src="{r}{it["src"]}" poster="{r}{it["poster"]}" muted loop playsinline preload="none" data-auto></video>{btn}</figure>'
    return ''


def embed_html(it):
    if it['t'] == 'yt':
        src = f'https://www.youtube-nocookie.com/embed/{e(it["id"])}?rel=0&modestbranding=1'
    else:
        src = f'https://player.vimeo.com/video/{e(it["id"])}?dnt=1&title=0&byline=0&portrait=0'
    return (f'<section class="film-band"><div class="wrap"><h2 class="h2 center rv">The film.</h2>'
            f'<div class="embed r32 rv"><iframe src="{src}" loading="lazy" title="Film" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen></iframe></div></div></section>')


PROJECT_CSS = '''
.phead{text-align:center;padding:clamp(48px,6vw,88px) var(--gut) 0}
.phead .script{font-size:clamp(4rem,8vw,7rem);transform:rotate(-3deg);margin-bottom:6px}
.phead .tags{margin:14px 0 0;font-size:14px;color:var(--mute)}
.hero-media{aspect-ratio:16/8;margin-top:clamp(32px,4vw,56px)}
.kf{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px;padding:clamp(48px,6vw,90px) 0 0}
.kf .n{font-size:clamp(2.6rem,4vw,3.5rem);line-height:1}
.kf .n small{font-size:1.27rem;margin-left:6px}
.kf .l{font-size:14px;margin-top:8px}
@media(max-width:800px){.kf{grid-template-columns:repeat(2,minmax(0,1fr))}}
.gal{display:grid;gap:24px;margin-top:clamp(56px,7vw,110px)}
.row{display:grid;gap:24px;grid-template-columns:repeat(var(--n),minmax(0,1fr));align-items:start}
.row .media{width:100%}
.row.n2 .media,.row.n3 .media{aspect-ratio:auto}
@media(max-width:700px){.row{grid-template-columns:1fr}}
.txt{max-width:760px;margin:clamp(32px,4vw,64px) auto;text-align:center}
.txt .label{font-size:14px;color:var(--mute);letter-spacing:.06em;text-transform:uppercase}
.txt p{margin:0 0 14px;font-size:1.27rem;line-height:1.5}.txt .label+p{margin-top:12px}.txt p+.label{margin-top:28px}
.solo{max-width:min(620px,100%);margin:0 auto;width:100%}
.film-band{background:#000;color:var(--light);padding:clamp(56px,7vw,110px) 0;margin:clamp(32px,4vw,64px) 0}
.embed{position:relative;aspect-ratio:16/9;overflow:hidden;background:#111;margin-top:32px}
.embed iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.nextprev{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px;margin-top:clamp(80px,9vw,140px)}
.np{aspect-ratio:16/10;color:var(--light)}
.np .cap{position:absolute;inset:auto 0 0 0;padding:28px;z-index:2;background:linear-gradient(0deg,rgba(0,0,0,.65),rgba(0,0,0,0))}
.np .cap span{font-size:14px;opacity:.8}
.np img{transition:transform .6s cubic-bezier(.2,.7,.2,1)}.np:hover img{transform:scale(1.04)}
@media(max-width:700px){.nextprev{grid-template-columns:1fr}}
'''


def gallery(p, r, skip):
    out, run = [], []
    lpattern = [0]

    def flush():
        i = 0
        while i < len(run):
            it = run[i]
            land = it['w'] / it['h'] >= 1.25
            if land:
                nxt = run[i + 1] if i + 1 < len(run) else None
                pair = nxt and nxt['w'] / nxt['h'] >= 1.25 and lpattern[0] % 2 == 1
                lpattern[0] += 1
                if pair:
                    out.append(f'<div class="row n2" style="--n:2">{media_html(it, r)}{media_html(nxt, r)}</div>'); i += 2
                else:
                    out.append(media_html(it, r)); i += 1
            else:
                grp = [it]; j = i + 1
                while j < len(run) and run[j]['w'] / run[j]['h'] < 1.25 and len(grp) < 3: grp.append(run[j]); j += 1
                if len(grp) == 1:
                    out.append(f'<div class="solo">{media_html(it, r)}</div>')
                else:
                    out.append(f'<div class="row n{len(grp)}" style="--n:{len(grp)}">' + ''.join(media_html(g, r) for g in grp) + '</div>')
                i = j
        run.clear()

    for it in p['items']:
        if it is skip: continue
        if it['t'] in ('img', 'loop', 'video'):
            run.append(it)
        else:
            flush()
            if it['t'] == 'text':
                v = it['v']
                piece = f'<div class="label">{e(v)}</div>' if len(v.split()) <= 5 else f'<p>{e(v)}</p>'
                if out and out[-1].startswith('<div class="txt rv">'):
                    out[-1] = out[-1][:-6] + piece + '</div>'
                else:
                    out.append(f'<div class="txt rv">{piece}</div>')
            else:
                out.append('</div></div>' + embed_html(it) + '<div class="wrap"><div class="gal">')
    flush()
    return '\n'.join(out)


def project_page(i, p):
    r = '../'
    prv, nxt = P[i - 1], P[(i + 1) % len(P)]
    pv = preview(p)
    hero = pv or next((x for x in p['items'] if x['t'] == 'img'), None)
    imgs, anims, films = counts(p)
    first_text = next((x['v'] for x in p['items'] if x['t'] == 'text' and len(x['v'].split()) > 5), '')
    desc = first_text or f'{p["title"]} by Davix Digital: {p["tags"]}.'
    hero_html = ''
    if hero:
        if hero['t'] == 'img':
            hero_html = f'<div class="media r32 hero-media"><img src="{r}{hero["src"]}" alt="{e(p["title"])}"></div>'
        else:
            hero_html = f'<div class="media r32 hero-media"><video src="{r}{hero["src"]}" poster="{r}{hero["poster"]}" muted loop playsinline autoplay data-auto></video></div>'
    pl = lambda n, w: w if n == 1 else w + 's'
    kf = [(imgs, pl(imgs, 'render'), 'CGI stills'), (anims, pl(anims, 'animation'), 'Loops and clips'), (films, pl(films, 'film'), 'Full film'), (CATN[p['cat']], '', 'Category')]
    kf_html = ''.join(f'<div class="rv"><div class="n">{e(n)}<small>{e(u)}</small></div><div class="l">{e(l)}</div></div>' for n, u, l in kf if n != 0)
    body = head(f'{p["title"]} · Davix Digital', desc, r, PROJECT_CSS) + chrome(r) + f'''
<main>
<section class="phead">
  <div class="script">Davix</div>
  <h1 class="h1">{e(p["title"])}</h1>
  <div style="margin-top:10px"><span class="chip">{e(CATN[p["cat"]])}</span></div>
  <p class="tags">{e(p["tags"])}</p>
</section>
<div class="wrap">{hero_html}
  <div class="kf">{kf_html}</div>
  <div class="gal">
{gallery(p, r, hero)}
  </div>
</div>
<div class="wrap">
  <div class="nextprev">
    <a class="media r32 np rv" href="{prv["slug"]}.html"><img src="{r}{prv.get("cover", "covers/" + prv["slug"] + ".webp")}" alt="" loading="lazy"><div class="cap"><span>Previous project</span><div class="h4">{e(prv["title"])}</div></div></a>
    <a class="media r32 np rv" href="{nxt["slug"]}.html"><img src="{r}{nxt.get("cover", "covers/" + nxt["slug"] + ".webp")}" alt="" loading="lazy"><div class="cap"><span>Next project</span><div class="h4">{e(nxt["title"])}</div></div></a>
  </div>
  <div class="btns" style="justify-content:center;margin-top:32px"><a class="btn b-dark" href="{r}work.html">All projects</a><a class="btn b-grey" href="{r}films.html">All films</a></div>
</div>
</main>
''' + footer(r) + '</body></html>\n'
    open(os.path.join(ROOT, 'projects', p['slug'] + '.html'), 'w').write(body)


WORK_CSS = '''
.whead{padding:clamp(48px,6vw,88px) 0 0;text-align:center}
.whead p{margin:14px 0 0;color:var(--mute)}
.seg{display:inline-flex;flex-wrap:wrap;justify-content:center;gap:6px;margin:28px 0 0}
.seg button{height:40px;padding:0 16px;border-radius:10px;background:var(--grey);font-size:15px}
.seg button[aria-pressed=true]{background:var(--ink);color:#fff}
.view{display:inline-flex;gap:4px;padding:4px;border-radius:10px;background:var(--grey);margin:16px 0 0}
.view button{height:34px;padding:0 14px;border-radius:7px;font-size:14px}
.view button[aria-pressed=true]{background:#fff;box-shadow:0 1px 2px rgba(0,0,0,.08)}
.list{margin-top:clamp(40px,5vw,72px);border-top:1px solid var(--grey2)}
.it{display:grid;grid-template-columns:56px minmax(0,1fr) 180px 28px;gap:20px;align-items:center;padding:22px 0;border-bottom:1px solid var(--grey2);transition:padding .35s cubic-bezier(.2,.7,.2,1),color .3s}
.it .no{font-size:14px;color:var(--mute);font-variant-numeric:tabular-nums}
.it .t{font-size:clamp(1.6rem,3.4vw,3rem);line-height:1.1;letter-spacing:-.015em}
.it .c{font-size:14px;color:var(--mute)}
.it .c b{display:block;font-weight:400;color:var(--ink);font-size:15px}
.it svg{width:22px;height:22px;stroke:currentColor;fill:none;stroke-width:1.5;transition:transform .3s}
.list:hover .it{color:#A5A7AC}.list .it:hover{color:var(--ink);padding-left:16px}.it:hover svg{transform:translateX(4px)}
.it .th{display:none}
@media(max-width:760px){.it{grid-template-columns:88px minmax(0,1fr);gap:14px}.it .no,.it svg,.it .c{display:none}.it .th{display:block;aspect-ratio:4/3;border-radius:10px;overflow:hidden}.it .th img{width:100%;height:100%;object-fit:cover}.it .t{font-size:1.3rem}.list:hover .it{color:inherit}}
.float{position:fixed;left:0;top:0;width:min(30vw,440px);aspect-ratio:4/3;border-radius:20px;overflow:hidden;pointer-events:none;z-index:30;opacity:0;transform:translate(-50%,-50%) scale(.85);transition:opacity .25s,transform .35s cubic-bezier(.2,.7,.2,1);background:#111;box-shadow:0 30px 60px -20px rgba(0,0,0,.4)}
.float.on{opacity:1;transform:translate(-50%,-50%) scale(1)}
.float img,.float video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
@media(hover:none),(max-width:760px){.float{display:none}}
.grid{display:none;grid-template-columns:repeat(3,minmax(0,1fr));gap:32px 24px;margin-top:clamp(40px,5vw,72px)}
.grid.on{display:grid}.list.off{display:none}
.card .media{aspect-ratio:4/3;border-radius:24px}
.card img{transition:transform .6s cubic-bezier(.2,.7,.2,1)}.card:hover img{transform:scale(1.04)}
.card h3{font-size:1.27rem;margin:16px 0 4px}.card p{margin:0;font-size:14px;color:var(--mute)}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:560px){.grid{grid-template-columns:1fr}}
.hide{display:none!important}
'''


def work_page():
    r = ''
    rows, cards, data = [], [], []
    for n, p in enumerate(P, 1):
        pv = preview(p)
        prev_src = pv['src'] if pv else ''
        imgs, anims, films = counts(p)
        rows.append(f'<a class="it" href="projects/{p["slug"]}.html" data-cat="{p["cat"]}" data-cover="{p.get("cover", "covers/" + p["slug"] + ".webp")}" data-prev="{e(prev_src)}">'
                    f'<span class="no">{n:02d}</span><span class="th"><img src="{p.get("cover", "covers/" + p["slug"] + ".webp")}" alt="" loading="lazy"></span><span class="t">{e(p["title"])}</span>'
                    f'<span class="c"><b>{e(CATN[p["cat"]])}</b>{imgs + anims} pieces{" · film" if films else ""}</span><svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a>')
        cards.append(f'<a class="card rv" href="projects/{p["slug"]}.html" data-cat="{p["cat"]}"><div class="media"><img src="{p.get("cover", "covers/" + p["slug"] + ".webp")}" alt="" loading="lazy"></div><h3>{e(p["title"])}</h3><p>{e(p["tags"])}</p></a>')
    segs = '<button aria-pressed="true" data-c="all">All</button>' + ''.join(f'<button aria-pressed="false" data-c="{k}">{v}</button>' for k, v in CATS)
    body = head('All projects · Davix Digital', 'Every Davix Digital project: cars, watches, 3D, fragrance and laptops.', r, WORK_CSS) + chrome(r) + f'''
<main class="wrap">
  <section class="whead">
    <h1 class="h1">All projects.</h1>
    <p id="cnt">{len(P)} projects</p>
    <div class="seg" id="seg">{segs}</div><br>
    <div class="view" id="view"><button aria-pressed="true" data-v="list">List</button><button aria-pressed="false" data-v="grid">Grid</button></div>
  </section>
  <div class="list" id="list">{''.join(rows)}</div>
  <div class="grid" id="grid">{''.join(cards)}</div>
</main>
<div class="float" id="float"><img id="fImg" alt=""><video id="fVid" muted loop playsinline></video></div>
''' + footer(r) + '''<script>
{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const setCat = c => {
  $$('#seg button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.c === c)));
  let n = 0; $$('#list .it').forEach(a => { const on = c === 'all' || a.dataset.cat === c; a.classList.toggle('hide', !on); if (on) n++; });
  $$('#grid .card').forEach(a => a.classList.toggle('hide', !(c === 'all' || a.dataset.cat === c)));
  $('#cnt').textContent = n + (n === 1 ? ' project' : ' projects');
  if (location.hash.slice(1) !== c) history.replaceState(null, '', c === 'all' ? location.pathname : '#' + c);
  watchReveal();
};
$('#seg').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setCat(b.dataset.c); });
$('#view').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; $$('#view button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); const g = b.dataset.v === 'grid'; $('#grid').classList.toggle('on', g); $('#list').classList.toggle('off', g); watchReveal(); });
const fromHash = () => { const h = location.hash.slice(1); setCat(['cars','watches','3d','fragrance','laptops'].includes(h) ? h : 'all'); };
addEventListener('hashchange', fromHash); fromHash();
// floating preview that follows the cursor
const fl = $('#float'), fi = $('#fImg'), fv = $('#fVid'); let tx = 0, ty = 0, x = 0, y = 0, raf;
const loop = () => { x += (tx - x) * .18; y += (ty - y) * .18; fl.style.left = x + 'px'; fl.style.top = y + 'px'; raf = requestAnimationFrame(loop); };
$$('#list .it').forEach(a => {
  a.addEventListener('mouseenter', () => { fi.src = a.dataset.cover; if (a.dataset.prev) { fv.src = a.dataset.prev; fv.style.display = 'block'; fv.play().catch(() => {}); } else { fv.removeAttribute('src'); fv.style.display = 'none'; } fl.classList.add('on'); });
  a.addEventListener('mouseleave', () => { fl.classList.remove('on'); fv.pause(); });
});
addEventListener('mousemove', e => { tx = e.clientX + 180; ty = e.clientY; if (!raf) { x = tx; y = ty; loop(); } });
}
</script>
</body></html>
'''
    open(os.path.join(ROOT, 'work.html'), 'w').write(body)


FILMS_CSS = '''
body{background:#000;color:var(--light)}
footer{margin-top:0}
.fhead{text-align:center;padding:clamp(40px,5vw,72px) var(--gut) 0}
.fhead p{color:#9A9BA0;margin:12px 0 0}
.hl{display:flex;justify-content:center;gap:clamp(14px,2.4vw,34px);margin:36px auto 0;overflow-x:auto;scrollbar-width:none;padding:6px var(--gut)}
.hl::-webkit-scrollbar{display:none}
.hl button{flex:none;display:flex;flex-direction:column;align-items:center;gap:10px;font-size:13px;letter-spacing:.08em;color:#C9CACF}
.ring{width:clamp(64px,7vw,92px);aspect-ratio:1;border-radius:50%;padding:3px;background:#3A3B3F;transition:background .3s}
.ring img{width:100%;height:100%;border-radius:50%;object-fit:cover;border:3px solid #000}
.hl button[aria-pressed=true] .ring{background:conic-gradient(from 210deg,#f9ce34,#ee2a7b,#6228d7,#f9ce34)}
.hl button[aria-pressed=true]{color:#fff}
.wall{position:relative;height:min(118vh,1200px);margin-top:clamp(36px,5vw,64px);overflow:hidden;-webkit-mask-image:linear-gradient(180deg,transparent,#000 12%,#000 88%,transparent);mask-image:linear-gradient(180deg,transparent,#000 12%,#000 88%,transparent)}
.cols{display:grid;grid-template-columns:repeat(var(--c),minmax(0,1fr));gap:14px;padding:0 var(--gut);height:100%;transform:rotate(-4deg) scale(1.12);transform-origin:center}
.col{overflow:hidden;height:100%}
.track{display:flex;flex-direction:column;gap:14px;animation:up var(--d) linear infinite}
.col:nth-child(even) .track{animation-name:down}
.col:hover .track{animation-play-state:paused}
@keyframes up{from{transform:translateY(0)}to{transform:translateY(-50%)}}
@keyframes down{from{transform:translateY(-50%)}to{transform:translateY(0)}}
.tile{position:relative;border-radius:18px;overflow:hidden;background:#111;cursor:pointer;flex:none}
.tile video{width:100%;height:100%;object-fit:cover;display:block;transition:transform .5s,filter .4s;filter:saturate(.95) brightness(.88)}
.tile:hover video{transform:scale(1.05);filter:none}
.tile .tt{position:absolute;inset:auto 0 0 0;padding:12px 14px;font-size:13px;background:linear-gradient(0deg,rgba(0,0,0,.7),transparent);opacity:0;transition:opacity .3s}
.tile:hover .tt{opacity:1}
.tile .snd{position:absolute;top:10px;right:10px;width:28px;height:28px;border-radius:50%;background:rgba(0,0,0,.5);display:grid;place-items:center}
.tile .snd svg{width:14px;height:14px;fill:#fff}
.fcount{text-align:center;color:#9A9BA0;font-size:14px;margin:28px 0 0}
.ctas{display:flex;justify-content:center;gap:12px;flex-wrap:wrap;padding:40px var(--gut) clamp(60px,7vw,100px)}
/* stories viewer */
.st{position:fixed;inset:0;z-index:90;background:#000;display:none;align-items:center;justify-content:center}
.st.on{display:flex}
.st .frame{position:relative;height:min(92vh,100%);aspect-ratio:9/16;max-width:100vw;border-radius:14px;overflow:hidden;background:#0b0b0d}
.st.wide .frame{aspect-ratio:16/9;height:auto;width:min(92vw,1500px)}
.st video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#000}
.bars{position:absolute;left:10px;right:10px;top:10px;display:flex;gap:4px;z-index:3}
.bars i{flex:1;height:3px;border-radius:2px;background:rgba(255,255,255,.3);overflow:hidden}
.bars i b{display:block;height:100%;width:0;background:#fff}
.bars i.done b{width:100%}
.st .top{position:absolute;left:14px;right:14px;top:22px;z-index:3;display:flex;align-items:center;gap:10px;font-size:14px}
.st .top img{width:32px;height:32px;border-radius:50%;object-fit:cover}
.st .top a{font-weight:500}
.st .top span{color:#C9CACF}
.st .tools{margin-left:auto;display:flex;gap:6px}
.st .tools button{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;color:#fff;font-size:22px}
.st .tools svg{width:18px;height:18px;fill:#fff}
.st .tap{position:absolute;top:70px;bottom:90px;width:40%;z-index:2}
.st .tap.l{left:0}.st .tap.r{right:0}
.st .bottom{position:absolute;left:0;right:0;bottom:0;z-index:3;padding:18px;background:linear-gradient(0deg,rgba(0,0,0,.7),transparent);display:flex;justify-content:center}
.st .side{position:absolute;top:50%;transform:translateY(-50%);width:48px;height:48px;border-radius:50%;background:rgba(255,255,255,.14);display:grid;place-items:center;z-index:4}
.st .side svg{width:20px;height:20px;stroke:#fff;fill:none;stroke-width:1.8}
.st .side.p{left:20px}.st .side.n{right:20px}
@media(max-width:700px){.st .frame{height:100%;width:100%;border-radius:0}.st.wide .frame{width:100%;height:auto}.st .side{display:none}}
'''


def films_page():
    r = ''
    items = []
    for p in P:
        for it in p['items']:
            if it['t'] in ('loop', 'video') and it.get('films', True):  # making-of clips are marked films:false
                items.append(dict(src=it['src'], poster=it['poster'], w=it['w'], h=it['h'], audio=bool(it.get('audio')),
                                  slug=p['slug'], title=p['title'], cat=p['cat'], cover=p.get('cover', 'covers/' + p['slug'] + '.webp')))
    covers = {k: next((f'covers/{p["slug"]}.webp' for p in P if p['cat'] == k), '') for k, _ in CATS}
    covers['all'] = 'covers/mercedes-benz-amg-gt-cgi-animation.webp'
    covers['cars'] = 'covers/bmw-m5.webp'; covers['watches'] = 'covers/watch-cgi-renders.webp'; covers['3d'] = 'covers/particles-messi.webp'
    covers['fragrance'] = 'covers/nebula-mist-cgi.webp'; covers['laptops'] = 'covers/asus-proart-commercial-blender-animation.webp'
    hl = ''.join(f'<button data-c="{k}" aria-pressed="{str(k == "all").lower()}"><span class="ring"><img src="{covers[k]}" alt=""></span>{v.upper()}</button>'
                 for k, v in [('all', 'All')] + CATS)
    body = head('Films · Davix Digital', 'Every film, loop and animation by Davix Digital, sorted like the Instagram highlights.', r, FILMS_CSS) + chrome(r, dark=True) + f'''
<main>
  <section class="fhead"><h1 class="h1">Films.</h1><p>Final renders only. Tap one to watch them like stories; the making-of lives on each project page.</p></section>
  <div class="hl" id="hl">{hl}</div>
  <p class="fcount" id="fcount"></p>
  <div class="wall" id="wall"><div class="cols" id="cols"></div></div>
  <div class="ctas"><a class="btn b-light" href="work.html">All projects</a><a class="btn b-glass" href="https://www.instagram.com/_davixdigital/" target="_blank" rel="noopener">Instagram</a></div>
</main>
<div class="st" id="st" role="dialog" aria-label="Film viewer">
  <button class="side p" id="sp" aria-label="Previous"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button>
  <div class="frame">
    <div class="bars" id="bars"></div>
    <div class="top"><img id="sImg" alt=""><div><a id="sLink" href="#"></a><br><span id="sCat"></span></div>
      <div class="tools"><button id="sMute" aria-label="Sound on"></button><button id="sx" aria-label="Close">×</button></div></div>
    <video id="sv" playsinline></video>
    <button class="tap l" id="tl" aria-label="Previous"></button><button class="tap r" id="tr" aria-label="Next"></button>
    <div class="bottom"><a class="btn b-glass" id="sGo" href="#">View project</a></div>
  </div>
  <button class="side n" id="sn" aria-label="Next"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button>
</div>
''' + footer(r) + '''<script>
{
const ITEMS = ''' + json.dumps(items) + ''';
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const NAMES = {cars:'Cars',watches:'Watches','3d':'3D',fragrance:'Fragrance',laptops:'Laptops'};
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
let cat = 'all', list = ITEMS;
const SND = '<svg viewBox="0 0 24 24"><path d="M3 9v6h4l5 4V5L7 9H3zm13.5 3a4.5 4.5 0 0 0-2.5-4v8a4.5 4.5 0 0 0 2.5-4z"/></svg>';
const MUTE = '<svg viewBox="0 0 24 24"><path d="M3 9v6h4l5 4V5L7 9H3zm13.6 3 2.7-2.7-1.4-1.4L15.2 10.6 12.5 7.9l-1.4 1.4 2.7 2.7-2.7 2.7 1.4 1.4 2.7-2.7 2.7 2.7 1.4-1.4z"/></svg>';
const tileObs = new IntersectionObserver(es => es.forEach(e => { const v = e.target; if (e.isIntersecting && !reduce) v.play().catch(()=>{}); else v.pause(); }), {threshold: 0});
function build() {
  list = cat === 'all' ? ITEMS : ITEMS.filter(i => i.cat === cat);
  $('#fcount').textContent = list.length + ' films and loops' + (cat === 'all' ? '' : ' in ' + NAMES[cat]);
  const nc = innerWidth < 600 ? 2 : innerWidth < 1000 ? 3 : 5;
  const cols = Array.from({length: nc}, () => []);
  const hs = new Array(nc).fill(0);
  list.forEach((it, i) => { const k = hs.indexOf(Math.min(...hs)); cols[k].push(i); hs[k] += it.h / it.w; });
  $('#cols').style.setProperty('--c', nc);
  $('#cols').innerHTML = cols.map((c, ci) => {
    const tiles = c.map(i => { const it = list[i]; return `<div class="tile" data-i="${i}" style="aspect-ratio:${it.w}/${it.h}"><video src="${it.src}" poster="${it.poster}" muted loop playsinline preload="none"></video>${it.audio ? `<span class="snd">${SND}</span>` : ''}<div class="tt">${it.title.replace(/[&<>"]/g, '')}</div></div>`; }).join('');
    return `<div class="col"><div class="track" style="--d:${60 + ci * 9 + c.length * 2}s">${tiles}${tiles}</div></div>`;
  }).join('');
  if (reduce) $$('.track').forEach(t => t.style.animation = 'none');
  $$('#cols video').forEach(v => tileObs.observe(v));
}
$('#hl').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cat = b.dataset.c; $$('#hl button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); build(); });
let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(build, 200); });
build();

// stories viewer
const st = $('#st'), sv = $('#sv'), bars = $('#bars'); let idx = 0, muted = true, timer, t0, dur;
const setMute = () => { sv.muted = muted; $('#sMute').innerHTML = muted ? MUTE : SND; $('#sMute').setAttribute('aria-label', muted ? 'Sound on' : 'Sound off'); };
function show(i) {
  idx = (i + list.length) % list.length; const it = list[idx];
  st.classList.toggle('wide', it.w / it.h > 1.1);
  const win = 30, s = Math.max(0, Math.min(idx - 15, list.length - win));
  bars.innerHTML = list.slice(s, s + win).map((_, j) => `<i class="${s + j < idx ? 'done' : ''}"><b></b></i>`).join('');
  sv.src = it.src; sv.poster = it.poster; sv.loop = false; setMute(); sv.currentTime = 0; sv.play().catch(()=>{});
  $('#sImg').src = it.cover; $('#sLink').textContent = it.title; $('#sLink').href = 'projects/' + it.slug + '.html';
  $('#sCat').textContent = NAMES[it.cat]; $('#sGo').href = 'projects/' + it.slug + '.html';
  cancelAnimationFrame(timer); t0 = performance.now(); progress(s);
}
function progress(s) {
  const b = bars.children[idx - s] && bars.children[idx - s].firstChild;
  const tick = () => {
    const d = sv.duration && isFinite(sv.duration) ? Math.max(sv.duration, 5) : 6;
    const el = sv.duration && sv.duration >= 5 ? sv.currentTime : (performance.now() - t0) / 1000;
    if (b) b.style.width = Math.min(100, el / d * 100) + '%';
    if (el >= d - .05) { show(idx + 1); return; }
    timer = requestAnimationFrame(tick);
  };
  timer = requestAnimationFrame(tick);
}
sv.addEventListener('ended', () => { if (sv.duration < 5) { sv.currentTime = 0; sv.play().catch(()=>{}); } });
const open = i => { st.classList.add('on'); document.body.style.overflow = 'hidden'; show(i); };
const close = () => { st.classList.remove('on'); document.body.style.overflow = ''; sv.pause(); cancelAnimationFrame(timer); };
$('#cols').addEventListener('click', e => { const t = e.target.closest('.tile'); if (t) open(+t.dataset.i); });
$('#tl').addEventListener('click', () => show(idx - 1)); $('#tr').addEventListener('click', () => show(idx + 1));
$('#sp').addEventListener('click', () => show(idx - 1)); $('#sn').addEventListener('click', () => show(idx + 1));
$('#sx').addEventListener('click', close);
$('#sMute').addEventListener('click', () => { muted = !muted; setMute(); });
addEventListener('keydown', e => { if (!st.classList.contains('on')) return; if (e.key === 'Escape') close(); if (e.key === 'ArrowRight') show(idx + 1); if (e.key === 'ArrowLeft') show(idx - 1); });
const hc = location.hash.slice(1); if (NAMES[hc]) { const b = $(`#hl button[data-c="${hc}"]`); if (b) b.click(); }
}
</script>
</body></html>
'''
    open(os.path.join(ROOT, 'films.html'), 'w').write(body)


def media_tag(m, extra='', video_attrs='muted loop playsinline data-auto', alt=''):
    if not m: return ''
    if re.search(r'\.(mp4|webm|mov)$', m['src'], re.I):
        return f'<video{extra} src="{e(m["src"])}" poster="{e(m.get("poster", ""))}" {video_attrs}></video>'
    return f'<img{extra} src="{e(m["src"])}" alt="{e(alt)}" loading="lazy">'


def home_page():
    S = json.load(open(os.path.join(ROOT, 'site.json')))
    t = open(os.path.join(ROOT, 'index.tpl.html')).read()
    t = t.replace('{{HERO:hero}}', media_tag(S['hero'], ' id="heroVid"', 'autoplay muted loop playsinline'))
    t = t.replace('{{FILM:film}}', media_tag(S['film'], ' id="filmVid"'))
    t = t.replace('{{HOLD:hold}}', media_tag(S['hold'], ' id="holdVid"', 'muted loop playsinline preload="auto"'))
    for k in ['story_big', 'story_tall', 'story_low', 'package', 'lead', 'split', 'wide', 'duo1', 'duo2']:
        t = t.replace('{{M:' + k + '}}', media_tag(S[k]))
    js = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')
    projs = [dict(slug=p['slug'], title=p['title'], tags=p['tags'], cat=p['cat'], cover=p.get('cover', 'covers/' + p['slug'] + '.webp')) for p in P]
    t = t.replace('{{PROJECTS}}', js(projs)).replace('{{HL}}', js(S['highlights'])).replace('{{PIPE}}', js(S['pipeline'])).replace('{{QUAD}}', js(S['quad']))
    bys = {p['slug']: p for p in P}
    def cmp_row(c, kind):
        p = bys.get(c['slug'])
        if not p: return None
        imgs, anims, films = counts(p)
        pl = lambda n, w: f'{n} {w}' + ('' if n == 1 else 's')
        return [c['media'], c['title'], c['sub'], c['slug'], ['Film' if films else 'Stills'] + p['tags'].split(' · '),
                [[CATN[p['cat']], 'Category'], [pl(imgs, 'render') + ' · ' + pl(anims, 'animation'), 'On the project page'], ['Yes' if films else 'No', 'Full film included']]]
    cmp = {k: [r for r in (cmp_row(c, k) for c in S['compare'][k]) if r] for k in ('films', 'stills')}
    t = t.replace('{{CMP}}', js(cmp))
    open(os.path.join(ROOT, 'index.html'), 'w').write(t)


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'projects'), exist_ok=True)
    keep = {p['slug'] + '.html' for p in P}
    for f in glob.glob(os.path.join(ROOT, 'projects', '*.html')):
        if os.path.basename(f) not in keep: os.remove(f)  # project deleted in the dashboard
    for i, p in enumerate(P): project_page(i, p)
    work_page(); films_page(); home_page()
    print('built', len(P), 'project pages + work.html + films.html')
