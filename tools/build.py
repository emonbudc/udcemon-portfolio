#!/usr/bin/env python3
"""Build udcemon.me static site from src/legacy-index.html (single-file source).

Output (site/):
  - one static HTML file per page (334) with its own title/description/canonical
  - shared hashed CSS/JS in assets/ (immutable cache)
  - 3 unique images extracted to WebP files (was 326 base64 copies)
  - SPA router fetches page HTML on in-app navigation (no full reload)
Run: python3 tools/build.py   (needs node; esbuild via npx for minify, optional)
"""
import base64, hashlib, html, io, json, os, re, subprocess, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src", "legacy-index.html")
SITE = os.path.join(ROOT, "site")
ASSETS = os.path.join(SITE, "assets")
IMGDIR = os.path.join(ASSETS, "img")
os.makedirs(IMGDIR, exist_ok=True)

s = open(SRC, encoding="utf-8").read()

def h8(b): return hashlib.sha256(b if isinstance(b, bytes) else b.encode()).hexdigest()[:8]

# ---------- extract parts ----------
css_b64 = re.search(r'data:text/css;base64,([A-Za-z0-9+/=]+)', s).group(1)
css = base64.b64decode(css_b64).decode("utf-8")
fix_style = re.search(r'<style data-fix20261221>(.*?)</style>', s, re.S).group(1)
intro_script = re.search(r'<script>(\(function\(\)\{try\{var l=localStorage.*?)</script>', s, re.S).group(1)
scripts = [(m.start(), m.end()) for m in re.finditer(r'<script[^>]*>', s)]
ends = [m.start() for m in re.finditer(r'</script>', s)]
main_js = s[scripts[3][1]:ends[3]]
def decode_data_script(i):
    tag = s[scripts[i][0]:scripts[i][1]]
    return base64.b64decode(re.search(r'base64,([A-Za-z0-9+/=]+)', tag).group(1)).decode("utf-8")
lang_js = decode_data_script(4)
init_js = decode_data_script(5)

# SHELLS + PAGES via node
node_code = """
const fs=require('fs');eval(fs.readFileSync(process.argv[1],'utf8'));
fs.writeFileSync(process.argv[2], JSON.stringify({SHELLS,PAGES}));
"""
open("/tmp/udc-main.js", "w", encoding="utf-8").write(main_js)
subprocess.run(["node", "-e", node_code, "/tmp/udc-main.js", "/tmp/udc-data.json"], check=True)
data = json.load(open("/tmp/udc-data.json", encoding="utf-8"))
SHELLS, PAGES = data["SHELLS"], data["PAGES"]
print(f"pages={len(PAGES)} shells={len(SHELLS)}")

# ---------- images: extract 3 unique, WebP variants ----------
IMG_RE = re.compile(r'data:image/(?:jpeg|webp|png);base64,[A-Za-z0-9+/=]+')
uniq = {}
for sh in SHELLS:
    for part in sh:
        for m in IMG_RE.findall(part): uniq[m] = uniq.get(m, 0) + 1
for p in PAGES.values():
    for m in IMG_RE.findall(p[4]): uniq[m] = uniq.get(m, 0) + 1
print("unique images:", {k[:22]: v for k, v in uniq.items()})

# identify by dimensions
variants = {}  # data-uri -> dict(src, srcset, w, h, kind)
for uri in uniq:
    raw = base64.b64decode(uri.split(",", 1)[1])
    im = Image.open(io.BytesIO(raw)); w, h = im.size
    if w == h:  # avatar 150x150
        kind, specs = "avatar", [(150, "avatar")]
    elif w > h:  # hero banner
        kind, specs = "hero", [(800, "hero-800"), (1600, "hero-1600")]
    else:  # portrait
        kind, specs = "portrait", [(320, "portrait-320"), (640, "portrait-640")]
    srcs = []
    for tw, name in specs:
        th = round(h * tw / w)
        out = os.path.join(IMGDIR, name + ".webp")
        im.convert("RGB").resize((tw, th), Image.LANCZOS).save(out, "WEBP", quality=82, method=6)
        srcs.append((f"/assets/img/{name}.webp", tw, th))
        print(name, tw, th, os.path.getsize(out))
    main = srcs[-1]
    variants[uri] = dict(kind=kind, src=main[0], w=main[1], h=main[2],
                         srcset=", ".join(f"{u} {tw}w" for u, tw, _ in srcs) if len(srcs) > 1 else "")

def fix_imgs(fragment, eager_hero=False):
    """Replace data-uri imgs with files; add dimensions/lazy/alt."""
    def repl(m):
        tag = m.group(0)
        uri_m = IMG_RE.search(tag)
        if not uri_m: return tag
        v = variants[uri_m.group(0)]
        tag = tag.replace(uri_m.group(0), v["src"])
        if v["srcset"] and "srcset=" not in tag:
            sizes = "(max-width:720px) 100vw, 1100px" if v["kind"] == "hero" else "(max-width:720px) 60vw, 320px"
            tag = tag.replace("<img", f'<img srcset="{v["srcset"]}" sizes="{sizes}"', 1)
        if "width=" not in tag:
            tag = tag.replace("<img", f'<img width="{v["w"]}" height="{v["h"]}"', 1)
        if "alt=" not in tag:
            tag = tag.replace("<img", '<img alt="Md Abdullah Al Emon"', 1)
        if "loading=" not in tag:
            if v["kind"] == "hero" and eager_hero:
                tag = tag.replace("<img", '<img fetchpriority="high"', 1)
            elif v["kind"] != "avatar":
                tag = tag.replace("<img", '<img loading="lazy"', 1)
        if "decoding=" not in tag:
            tag = tag.replace("<img", '<img decoding="async"', 1)
        return tag
    return re.sub(r'<img[^>]*>', repl, fragment)

# ---------- CSS: append a11y/CLS polish, then minify ----------
css_extra = """
/* PageSpeed pass 2026-12-21: contrast + CLS + targets (visual change ~none) */
a[href]{-webkit-tap-highlight-color:transparent}
img{height:auto}
.hero img.bg{aspect-ratio:1600/686}
.portrait img,.portrait-img{aspect-ratio:640/800;object-fit:cover}
#rotator{min-height:1.35em}
.grad-text,.hero h1 .grad{background-image:linear-gradient(92deg,#e53935,#c62828)}
.sqbtn,.soc,.lang button{min-width:24px;min-height:24px}
body.dark{--green:#ff6b5e;--green-d:#ff8a80}
.chip{min-height:24px}
.field input:focus,.field select:focus,.field textarea:focus,.chat-input input:focus{outline:2px solid var(--green);outline-offset:1px}
"""
# small teal (#ff5252) 15px bold text -> darker red for 4.5:1
css = css.replace("color:var(--teal);font-weight:800;font-size:15px",
                  "color:var(--green-d);font-weight:800;font-size:15px")
css_all = css + "\n" + fix_style + "\n" + css_extra

# ---------- JS tweaks ----------
# dead GSAP request (assets/gsap.min.js never existed -> 404); CSS rotator is the real path
init_js = re.sub(r"/\* GSAP in parallel.*?\}\n", "", init_js, flags=re.S)
init_js = init_js.replace("if(window.gsap)gsapRotator();else cssRotator();", "cssRotator();")

router_js = r"""
(function(){
var pendingAnchor=null,cache={};
function slugFromHash(){var h=location.hash;
  if(h.indexOf('#/')===0){var s=h.slice(2);return s?s+'.html':'index.html';}return null;}
function currentFile(){var p=location.pathname.split('/').pop();return p&&/\.html$/.test(p)?p:'index.html';}
function apply(doc,file,anchor){
  document.title=doc.title;
  var d=doc.querySelector('meta[name="description"]'),m=document.querySelector('meta[name="description"]');
  if(d&&m)m.setAttribute('content',d.getAttribute('content'));
  var c=doc.querySelector('link[rel="canonical"]'),cm=document.querySelector('link[rel="canonical"]');
  if(c&&cm)cm.setAttribute('href',c.getAttribute('href'));
  document.body.className=doc.body.className;
  document.body.innerHTML=doc.body.innerHTML;
  if(file==='index.html'){window.__introReplay=true;window.__introStarted=false;
    document.documentElement.classList.add('intro-on');}
  if(window.__initSite)window.__initSite();
  if(anchor){var el=document.getElementById(anchor);
    if(el){el.scrollIntoView();return;}}
  window.scrollTo({top:0,left:0,behavior:'instant'});
}
function render(file,anchor){
  if(cache[file]){apply(cache[file],file,anchor);return;}
  document.body.setAttribute('aria-busy','true');
  fetch('/'+file,{headers:{'X-Requested-With':'spa'}}).then(function(r){
    if(!r.ok)throw new Error(r.status);return r.text();
  }).then(function(t){
    var doc=new DOMParser().parseFromString(t,'text/html');
    cache[file]=doc;document.body.removeAttribute('aria-busy');
    apply(doc,file,anchor);
  }).catch(function(){location.href='/'+file;});
}
document.addEventListener('click',function(e){
  var t=e.target;while(t&&t.tagName!=='A')t=t.parentElement;
  if(!t)return;var href=t.getAttribute('href')||'';
  var m=/^([a-z0-9-]+)\.html(?:#(.+))?$/.exec(href);if(!m)return;
  e.preventDefault();var file=m[1]+'.html';
  var target='#/'+(m[1]==='index'?'':m[1]);
  if(location.hash===target){render(file,m[2]||null);}
  else{pendingAnchor=m[2]||null;location.hash=target;}
});
document.addEventListener('mouseover',function(e){
  var t=e.target.closest&&e.target.closest('a[href$=".html"]');if(!t)return;
  var f=t.getAttribute('href');if(cache[f])return;
  cache[f]=null;fetch('/'+f).then(function(r){return r.text()}).then(function(t){
    cache[f]=new DOMParser().parseFromString(t,'text/html');}).catch(function(){delete cache[f];});
},{passive:true});
window.addEventListener('hashchange',function(){
  var f=slugFromHash();if(f){render(f,pendingAnchor);pendingAnchor=null;}});
try{if('scrollRestoration' in history)history.scrollRestoration='manual'}catch(e){}
function desktop(){return window.innerWidth>720}
window.addEventListener('wheel',function(e){if(desktop()&&e.ctrlKey)e.preventDefault()},{passive:false});
window.addEventListener('keydown',function(e){
  if(desktop()&&(e.ctrlKey||e.metaKey)&&['+','-','=','0'].indexOf(e.key)>-1)e.preventDefault();});
['gesturestart','gesturechange','gestureend'].forEach(function(t){
  document.addEventListener(t,function(e){e.preventDefault()})});
var f=slugFromHash();
if(f&&f!==currentFile()){render(f,null);}
else if(window.__initSite){window.__initSite();}
})();
"""

def minify(code, loader):
    try:
        p = subprocess.run(["npx", "-y", "esbuild", f"--loader={loader}", "--minify", "--charset=utf8"],
                           input=code.encode(), capture_output=True, timeout=120)
        if p.returncode == 0 and p.stdout:
            return p.stdout.decode()
        print("esbuild failed, keeping unminified", loader, p.stderr[:200])
    except Exception as e:
        print("minify skipped", loader, e)
    return code

css_min = minify(css_all, "css")
lang_min = minify(lang_js, "js")
init_min = minify(init_js, "js")
router_min = minify(router_js, "js")

def write_asset(name, content):
    fn = f"{name}.{h8(content)}." + ("css" if name == "app" else "js")
    open(os.path.join(ASSETS, fn), "w", encoding="utf-8").write(content)
    print(fn, len(content.encode()))
    return "/assets/" + fn

# clean old hashed assets
for f in os.listdir(ASSETS):
    if re.match(r'(app|lang|init|router)\.[0-9a-f]{8}\.(css|js)$', f):
        os.remove(os.path.join(ASSETS, f))
css_url = write_asset("app", css_min)
lang_url = write_asset("lang", lang_min)
init_url = write_asset("init", init_min)
router_url = write_asset("router", router_min)

FONTS = ("https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;"
         "9..40,600;9..40,700;9..40,800&family=Anek+Bangla:wght@400;500;600;700&display=swap")
LD = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Person",'
      '"name":"Md Abdullah Al Emon","url":"https://udcemon.me/","jobTitle":"Web & Android Developer",'
      '"address":{"@type":"PostalAddress","addressLocality":"Bogura","addressCountry":"BD"},'
      '"sameAs":["https://github.com/emonbudc","https://www.facebook.com/emon.baluahaat"]}</script>')

def fix_a11y(fragment):
    """Give placeholder-only fields an accessible name."""
    def repl(m):
        tag = m.group(0)
        if "aria-label" in tag: return tag
        ph = re.search(r'placeholder="([^"]+)"', tag)
        label = ph.group(1).replace("…", "").strip() if ph else ""
        if not label:
            ty = re.search(r'type="([^"]+)"', tag)
            label = {"date": "Date", "time": "Time", "number": "Number"}.get(ty.group(1) if ty else "", "Input")
        return tag.replace("<" + m.group(1), f'<{m.group(1)} aria-label="{html.escape(label, quote=True)}"', 1)
    fragment = re.sub(r'<(input|textarea|select)[^>]*>', repl, fragment)
    return fragment.replace('<svg class="icn">', '<svg class="icn" aria-hidden="true" focusable="false">')

def page_html(fname, title, cls, shell_idx, desc, main):
    if fname.startswith("resource-") and "— Md Abdullah Al Emon" in title:
        title = title.replace("— Md Abdullah Al Emon", "(Resource) — Md Abdullah Al Emon")
    is_home = fname == "index.html"
    canon = "https://udcemon.me/" if is_home else f"https://udcemon.me/{fname[:-5]}"  # Pages 308s .html -> clean
    shell = SHELLS[shell_idx]
    body = fix_a11y(fix_imgs(shell[0]) + fix_imgs(main, eager_hero=is_home) + fix_imgs(shell[1]))
    preload = ('<link rel="preload" as="image" href="/assets/img/hero-1600.webp" '
               'imagesrcset="/assets/img/hero-800.webp 800w, /assets/img/hero-1600.webp 1600w" '
               'imagesizes="(max-width:720px) 100vw, 1100px" fetchpriority="high">') if is_home else ""
    intro = f"<script>{intro_script}</script>" if is_home else \
        "<script>try{var l=localStorage.getItem('emon-lang');if(l==='bn'||l==='en')document.documentElement.lang=l}catch(e){}</script>"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="https://udcemon.me/assets/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#fff7ea">
<meta property="og:site_name" content="Md Abdullah Al Emon"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Md Abdullah Al Emon — Web & Android Developer">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{FONTS}" rel="stylesheet">
{preload}<link rel="stylesheet" href="{css_url}">
{intro}{LD if is_home else ''}
<script defer src="{lang_url}"></script><script defer src="{init_url}"></script><script defer src="{router_url}"></script>
</head><body class="{html.escape(cls, quote=True)}">{body}</body></html>
"""

# remove stale generated pages (keep assets, robots, llms, og, favicon)
for f in os.listdir(SITE):
    if f.endswith(".html"):
        os.remove(os.path.join(SITE, f))
total = 0
for fname, p in PAGES.items():
    title, cls, shell_idx, desc, main = p[0], p[1], p[2], p[3], p[4]
    out = page_html(fname, title, cls, shell_idx, desc, main)
    open(os.path.join(SITE, fname), "w", encoding="utf-8").write(out)
    total += len(out.encode())
print(f"wrote {len(PAGES)} pages, total {total} bytes, index {os.path.getsize(os.path.join(SITE,'index.html'))}")

# sitemap with real URLs
urls = ["https://udcemon.me/"] + [f"https://udcemon.me/{f[:-5]}" for f in sorted(PAGES) if f != "index.html"]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
     "\n".join(f"<url><loc>{u}</loc></url>" for u in urls) + "\n</urlset>\n"
open(os.path.join(SITE, "sitemap.xml"), "w").write(sm)

open(os.path.join(SITE, "_headers"), "w").write("""/*
  Cache-Control: public, max-age=0, must-revalidate
/assets/*
  Cache-Control: public, max-age=31536000, immutable
""")
open(os.path.join(SITE, "_redirects"), "w").write("/* /index.html 200\n")
print("done")
