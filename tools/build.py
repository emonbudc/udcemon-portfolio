#!/usr/bin/env python3
"""Build udcemon.me static site from src/legacy-index.html (single-file source).

Output (site/):
  - one static HTML file per page (334) with its own title/description/canonical
  - shared hashed CSS/JS in assets/ (immutable cache)
  - 3 unique images extracted to WebP files (was 326 base64 copies)
  - SPA router fetches page HTML on in-app navigation (no full reload)
Run: python3 tools/build.py   (needs node; esbuild via npx for minify, optional)
"""
import base64, hashlib, html, io, json, os, re, shutil, subprocess, sys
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
    _dp_h = h8(open(os.path.join(ROOT, "src", "dp.webp"), "rb").read() + b"crop2")[:6]
    if w == h:  # avatar (hashed name: /assets/* is immutable-cached)
        kind, specs = "avatar", [(300, f"avatar-{_dp_h}")]
    elif w > h:  # hero banner
        kind, specs = "hero", [(800, "hero-800"), (1600, "hero-1600")]
    else:  # portrait
        kind, specs = "portrait", [(320, f"portrait-320-{_dp_h}"), (640, f"portrait-640-{_dp_h}")]
    if kind in ("avatar", "portrait"):
        # Owner DP override (2026-12-21): src/dp.webp replaces embedded photo.
        # Crop2: face raised/centred (eyes ~upper third, little black above head);
        # owner said face looked sunk in the round avatar with the looser crop.
        dp = Image.open(os.path.join(ROOT, "src", "dp.webp")).convert("RGB")
        dw, dh = dp.size
        if kind == "avatar":
            side = round(dw * 0.67)
            x0 = (dw - side) // 2; y0 = round(dh * 0.108)
            im = dp.crop((x0, y0, x0 + side, y0 + side))
        else:
            cw = round(dh * 0.702); ch = round(cw * 5 / 4)
            x0 = (dw - cw) // 2; y0 = round(dh * 0.072)
            im = dp.crop((x0, y0, x0 + cw, y0 + ch))
        w, h = im.size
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
/* LCP: hero paints immediately (slide only, no opacity gate); cascade keeps fading */
.intro-on .hero{opacity:1}
.intro-on .hero img.bg{opacity:1;transform:none}
"""
# small teal (#ff5252) 15px bold text -> darker red for 4.5:1
css = css.replace("color:var(--teal);font-weight:800;font-size:15px",
                  "color:var(--green-d);font-weight:800;font-size:15px")
css_all = css + "\n" + fix_style + "\n" + css_extra
def _alias_headings(css_text):
    def repl(m):
        sel, brace = m.group(1), m.group(2)
        if sel.strip().startswith("@") or not re.search(r'(?<![\w-])h[1-6](?![\w-])', sel):
            return m.group(0)
        parts = [x.strip() for x in sel.split(",")]
        extra = [re.sub(r'(?<![\w-])h([1-6])(?![\w-])', r'.hh\1', x) for x in parts
                 if re.search(r'(?<![\w-])h[1-6](?![\w-])', x)]
        return sel + "," + ",".join(extra) + brace
    return re.sub(r'([^{}]+)(\{)', repl, css_text)
css_all = _alias_headings(css_all)
# self-hosted fonts (no Google Fonts render-blocking request / extra origins)
_font_css = open(os.path.join(ROOT, "src", "fonts", "fonts.css"), encoding="utf-8").read()
css_all = _font_css + css_all
os.makedirs(os.path.join(ASSETS, "fonts"), exist_ok=True)
for _f in os.listdir(os.path.join(ROOT, "src", "fonts")):
    if _f.endswith(".woff2"):
        shutil.copy(os.path.join(ROOT, "src", "fonts", _f), os.path.join(ASSETS, "fonts", _f))

# ---------- JS tweaks ----------
# dead GSAP request (assets/gsap.min.js never existed -> 404); CSS rotator is the real path
init_js = re.sub(r"/\* GSAP in parallel.*?\}\n", "", init_js, flags=re.S)
init_js = init_js.replace("if(window.gsap)gsapRotator();else cssRotator();", "cssRotator();")
# a11y: white on FB blue #1877f2 = 4.23:1 -> darker blue 5.64:1
css_all = css_all.replace(".fbcard .btn{margin-left:auto;background:#1877f2", ".fbcard .btn{margin-left:auto;background:#1464cc")
# a11y label-content-name-mismatch: accessible name must contain visible text EN / বাং
init_js = init_js.replace("b.dataset.lang==='bn'?'বাংলা':'English'",
                          "b.dataset.lang==='bn'?'বাং বাংলা':'EN English'")

router_js = r"""
(function(){
var cache={};
function fileFor(path){var slug=path.replace(/^\//,'').replace(/\/$/,'');
  if(!slug)return 'index.html'; if(/\.html$/.test(slug))return slug; return slug+'.html';}
function cleanFor(file){return file==='index.html'?'/':'/'+file.replace(/\.html$/,'');}
function currentFile(){return fileFor(location.pathname);}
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
  }).catch(function(){location.href=cleanFor(file);});
}
function go(file,anchor,push){
  var url=cleanFor(file)+(anchor?'#'+anchor:'');
  if(push)history.pushState({file:file},'',url);
  render(file,anchor);
}
document.addEventListener('click',function(e){
  if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
  var t=e.target;while(t&&t.tagName!=='A')t=t.parentElement;
  if(!t||t.target==='_blank'||t.hasAttribute('download'))return;
  var href=t.getAttribute('href')||'';
  var m=/^(?:\/)?([a-z0-9-]+)(?:\.html)?(?:#(.+))?$/.exec(href);
  if(!m||href.charAt(0)==='#')return;
  if(href.indexOf('://')>-1||href.indexOf('mailto:')===0||href.indexOf('tel:')===0)return;
  e.preventDefault();
  go(m[1]==='index'?'index.html':m[1]+'.html',m[2]||null,true);
});
document.addEventListener('mouseover',function(e){
  var t=e.target.closest&&e.target.closest('a[href]');if(!t)return;
  var href=t.getAttribute('href')||'';
  var m=/^(?:\/)?([a-z0-9-]+)(?:\.html)?(?:#.+)?$/.exec(href);
  if(!m||href.indexOf('://')>-1)return;
  var f=m[1]==='index'?'index.html':m[1]+'.html';
  if(cache[f])return;cache[f]=null;
  fetch('/'+f).then(function(r){return r.text()}).then(function(t){
    cache[f]=new DOMParser().parseFromString(t,'text/html');}).catch(function(){delete cache[f];});
},{passive:true});
window.addEventListener('popstate',function(){render(currentFile(),null);});
try{if('scrollRestoration' in history)history.scrollRestoration='manual'}catch(e){}
function desktop(){return window.innerWidth>720}
window.addEventListener('wheel',function(e){if(desktop()&&e.ctrlKey)e.preventDefault()},{passive:false});
window.addEventListener('keydown',function(e){
  if(desktop()&&(e.ctrlKey||e.metaKey)&&['+','-','=','0'].indexOf(e.key)>-1)e.preventDefault();});
['gesturestart','gesturechange','gestureend'].forEach(function(t){
  document.addEventListener(t,function(e){e.preventDefault()})});
// old hash URLs (#/projects) -> clean URL, no hash left in address bar
if(location.hash.indexOf('#/')===0){
  var slug=location.hash.slice(2);
  var file=slug?slug+'.html':'index.html';
  history.replaceState({file:file},'',cleanFor(file));
  if(file!==currentFile())render(file,null);
  else if(window.__initSite)window.__initSite();
}else if(window.__initSite){window.__initSite();}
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

FONTS = ("https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;"
         "9..40,600;9..40,700;9..40,800&family=Anek+Bangla:wght@400;600;700&display=swap")
LD = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Person",'
      '"name":"Md Abdullah Al Emon","url":"https://udcemon.me/","jobTitle":"Web & Android Developer",'
      '"address":{"@type":"PostalAddress","addressLocality":"Bogura","addressCountry":"BD"},'
      '"sameAs":["https://github.com/emonbudc","https://www.facebook.com/emon.baluahaat"],'
      '"publisher":{"@type":"Person","name":"Md Abdullah Al Emon","url":"https://udcemon.me/"}}</script>')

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

def fix_headings(fragment):
    """Demote skipped heading levels (h1->h3) keeping visual style via .hhN alias class."""
    state = {"prev": 0}
    def repl(m):
        lvl = int(m.group(1)); attrs = m.group(2) or ""
        if state["prev"] and lvl > state["prev"] + 1:
            new = state["prev"] + 1
            if 'class="' in attrs:
                attrs = attrs.replace('class="', f'class="hh{lvl} ', 1)
            else:
                attrs = f' class="hh{lvl}"' + attrs
            state["prev"] = new
            return f"<h{new}{attrs}>"
        state["prev"] = lvl
        return m.group(0)
    # opening tags only; closing tags fixed by matching pass below
    out, pos, stack = [], 0, []
    for m in re.finditer(r'<(/?)h([1-6])((?:\s[^>]*)?)>', fragment):
        out.append(fragment[pos:m.start()]); pos = m.end()
        closing, lvl, attrs = m.group(1), int(m.group(2)), m.group(3) or ""
        if closing:
            new = stack.pop() if stack else lvl
            out.append(f"</h{new}>")
        else:
            if state["prev"] and lvl > state["prev"] + 1:
                new = state["prev"] + 1
                attrs = attrs.replace('class="', f'class="hh{lvl} ', 1) if 'class="' in attrs else f' class="hh{lvl}"' + attrs
            else:
                new = lvl
            state["prev"] = new; stack.append(new)
            out.append(f"<h{new}{attrs}>")
    out.append(fragment[pos:])
    return "".join(out)

KEYWORDS_BASE = ["Md Abdullah Al Emon", "web developer Bogura", "Android developer Bangladesh",
                 "Repdoc", "BDRIS Tools", "union parishad tools", "UDC entrepreneur"]
def page_keywords(fname, title):
    topic = re.sub(r'\s*[—|\-]\s*Md Abdullah Al Emon.*$', '', title).strip()
    kw = ([topic] if topic and topic.lower() not in ("home",) else []) + KEYWORDS_BASE
    seen, out = set(), []
    for k in kw:
        if k.lower() not in seen:
            seen.add(k.lower()); out.append(k)
    return ", ".join(out[:8])

def page_html(fname, title, cls, shell_idx, desc, main):
    if fname.startswith("resource-") and "— Md Abdullah Al Emon" in title:
        title = title.replace("— Md Abdullah Al Emon", "(Resource) — Md Abdullah Al Emon")
    is_home = fname == "index.html"
    canon = "https://udcemon.me/" if is_home else f"https://udcemon.me/{fname[:-5]}"  # Pages 308s .html -> clean
    shell = SHELLS[shell_idx]
    if is_home:
        # meaningful extra copy (word count) inside existing About text, no new layout
        extra = ('<p data-en="Every tool here starts from a real counter, a real queue and a real deadline. '
                 'I test with the operators who use them daily, keep the Bangla wording simple, and prefer '
                 'fast, light pages that work on modest phones and slow connections — because that is the '
                 'reality for most union parishad offices and computer shops in Bangladesh." '
                 'data-bn="এখানকার প্রতিটা টুলের শুরু বাস্তব কাউন্টার, বাস্তব লাইন আর বাস্তব সময়সীমা থেকে। '
                 'যাঁরা প্রতিদিন ব্যবহার করেন তাঁদের দিয়েই পরীক্ষা করি, বাংলার ভাষা সহজ রাখি, আর হালকা ও দ্রুত '
                 'পেজ বানাই যাতে সাধারণ ফোন ও ধীর সংযোগেও চলে — কারণ বাংলাদেশের বেশিরভাগ ইউনিয়ন পরিষদ অফিস '
                 'ও কম্পিউটার দোকানের বাস্তবতা এটাই।">Every tool here starts from a real counter, a real queue '
                 'and a real deadline. I test with the operators who use them daily, keep the Bangla wording '
                 'simple, and prefer fast, light pages that work on modest phones and slow connections — '
                 'because that is the reality for most union parishad offices and computer shops in Bangladesh.</p>')
        main = main.replace('<p><a class="storylink"', extra + '<p><a class="storylink"', 1)
    body = fix_headings(fix_a11y(fix_imgs(shell[0]) + fix_imgs(main, eager_hero=is_home) + fix_imgs(shell[1])))
    body = body.replace("<main>", '<main id="main-content" tabindex="-1">', 1)
    body = re.sub(r'href="index\.html(#[^"]*)?"', lambda m: 'href="/' + (m.group(1) or "") + '"', body)
    body = re.sub(r'href="([a-z0-9-]+)\.html(#[^"]*)?"',
                  lambda m: 'href="/' + m.group(1) + (m.group(2) or "") + '"', body)
    preload = ('<link rel="preload" as="image" href="/assets/img/hero-1600.webp" '
               'imagesrcset="/assets/img/hero-800.webp 800w, /assets/img/hero-1600.webp 1600w" '
               'imagesizes="(max-width:720px) 100vw, 1100px" fetchpriority="high">') if is_home else ""
    intro = f"<script>{intro_script}</script>" if is_home else \
        "<script>try{var l=localStorage.getItem('emon-lang');if(l==='bn'||l==='en')document.documentElement.lang=l}catch(e){}</script>"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="keywords" content="{html.escape(page_keywords(fname, title), quote=True)}">
<meta name="author" content="Md Abdullah Al Emon"><meta name="publisher" content="Md Abdullah Al Emon">
<meta property="og:locale" content="en_US"><meta property="og:locale:alternate" content="bn_BD">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="https://udcemon.me/assets/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#fff7ea">
<meta property="og:site_name" content="Md Abdullah Al Emon"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Md Abdullah Al Emon — Web & Android Developer">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/DMSans-latin.woff2" crossorigin>
{preload}<link rel="stylesheet" href="{css_url}">
{intro}{LD if is_home else ''}
<script>(function(){{var u="{lang_url}";function load(){{var s=document.createElement("script");s.src=u;s.onload=function(){{if(document.documentElement.lang==="bn"&&window.__I18N)window.__I18N.apply(true)}};document.head.appendChild(s)}}
try{{if(localStorage.getItem("emon-lang")==="bn"){{document.write('<script src="'+u+'"><\/script>')}}else if("requestIdleCallback" in window){{requestIdleCallback(load,{{timeout:3000}})}}else{{setTimeout(load,1200)}}}}catch(e){{load()}}}})();</script><script defer src="{init_url}"></script><script defer src="{router_url}"></script>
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
  X-Robots-Tag: index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1
  Cache-Control: public, max-age=0, must-revalidate
/assets/*
  Cache-Control: public, max-age=31536000, immutable
""")
open(os.path.join(SITE, "_redirects"), "w").write("/* /index.html 200\n")
os.makedirs(os.path.join(SITE, ".well-known"), exist_ok=True)
open(os.path.join(SITE, ".well-known", "ard.json"), "w").write('{"specVersion": "0.91", "entries": []}\n')
print("done")
