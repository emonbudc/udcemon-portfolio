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
import mission_upgrade as MU

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src", "legacy-index.html")
SITE = os.path.join(ROOT, "site")
ASSETS = os.path.join(SITE, "assets")
IMGDIR = os.path.join(ASSETS, "img")
os.makedirs(IMGDIR, exist_ok=True)

# ---------- owner identity links (2026-12-21) ----------
# Portfolio contact email (owner confirmed 2026-12-21). Replaces the old
# support@repdoc.xyz everywhere on THIS site only; Repdoc support mail
# on repdoc.xyz itself is untouched.
CONTACT_EMAIL = "emonbaluahat@gmail.com"
# Final LinkedIn profile URL (owner confirmed 2026-12-21). Every
# LinkedIn placement (sidebar/footer socials, About socials, Contact
# card, Links card, homepage connect row, footer GET IN TOUCH) plus
# schema sameAs and llms.txt follows from this single constant.
LINKEDIN_URL = "https://www.linkedin.com/in/emon-repdoc"
LINKEDIN_READY = True
LINKEDIN_DISPLAY = LINKEDIN_URL.replace("https://www.", "").replace("https://", "")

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
# embedded wide hero (red circle) — moves to the About/description card (2026-12-21)
_hero_embedded = None
for uri in uniq:
    _im = Image.open(io.BytesIO(base64.b64decode(uri.split(",", 1)[1])))
    if _im.size[0] > _im.size[1]:
        _hero_embedded = _im.convert("RGB")
for uri in uniq:
    raw = base64.b64decode(uri.split(",", 1)[1])
    im = Image.open(io.BytesIO(raw)); w, h = im.size
    _dp_h = h8(open(os.path.join(ROOT, "src", "dp.webp"), "rb").read() + b"jersey-dp-chestup2-240")[:6]
    if w == h:  # avatar (hashed name: /assets/* is immutable-cached)
        kind, specs = "avatar", [(240, f"avatar-{_dp_h}")]
    elif w > h:  # hero banner (about/tools banner keeps red-circle image)
        kind, specs = "hero", [(800, "hero-800"), (1600, "hero-1600")]
    else:  # portrait card: owner jersey portrait from 2026-12-21
        _card_h = h8(open(os.path.join(ROOT, "src", "about-card.webp"), "rb").read() + b"card-jersey4-tight-bright-q76")[:6]
        kind, specs = "portrait", [(320, f"portrait-320-{_card_h}"), (400, f"portrait-400-{_card_h}"), (510, f"portrait-510-{_card_h}")]
    if kind == "avatar":
        # Owner DP override (2026-12-21): about-card jersey portrait as DP,
        # chest-up square (no tight face crop), brightness matching the
        # about card. src/dp.webp is already square, use as-is.
        dp = Image.open(os.path.join(ROOT, "src", "dp.webp")).convert("RGB")
        dw, dh = dp.size
        side = min(dw, dh)
        x0 = (dw - side) // 2; y0 = (dh - side) // 2
        im = dp.crop((x0, y0, x0 + side, y0 + side))
        w, h = im.size
    elif kind == "portrait":
        # Owner-supplied jersey portrait (2026-12-21) replaces red-circle card.
        # Crop to card aspect 510/686 keeping face upper area; badge/name
        # overlay stay in markup. Slight warm tone to sit with maroon palette.
        from PIL import ImageEnhance
        card = Image.open(os.path.join(ROOT, "src", "about-card.webp")).convert("RGB")
        cw, ch = card.size
        # Tighter crop (owner 2026-12-21): head+shoulders larger, less
        # empty black above head. 720px wide window of 905px source.
        tw = 720
        th = round(tw * 686 / 510)
        x0 = (cw - tw) // 2
        y0 = 95
        im = card.crop((x0, y0, x0 + tw, y0 + th))
        im = ImageEnhance.Color(im).enhance(1.05)
        # Brightness +3% more on owner order 2026-12-21 (1.03 -> 1.06).
        im = ImageEnhance.Brightness(im).enhance(1.06)
        w, h = im.size
    srcs = []
    for tw, name in specs:
        th = round(h * tw / w)
        out = os.path.join(IMGDIR, name + ".webp")
        im.convert("RGB").resize((tw, th), Image.LANCZOS).save(out, "WEBP", quality=76, method=6)
        srcs.append((f"/assets/img/{name}.webp", tw, th))
        print(name, tw, th, os.path.getsize(out))
    main = srcs[-1]
    variants[uri] = dict(kind=kind, src=main[0], w=main[1], h=main[2],
                         srcset=", ".join(f"{u} {tw}w" for u, tw, _ in srcs) if len(srcs) > 1 else "")

# ---------- hero lab layers (2026-12-21): static icon bg + owner cutout ----------
# Final graded assets are the source of truth (tone grade + white icon tiles,
# owner-approved 2026-12-21). They are copied verbatim so a rebuild can never
# revert the hero to the pre-grade src/hero-lab-bg.webp / hero-cutout.webp.
# To change the hero, replace these src files; names are content hashes.
def _copy_final(src_name, out_stem):
    raw = open(os.path.join(ROOT, "src", src_name), "rb").read()
    name = f"{out_stem}-{h8(raw)[:6]}"
    open(os.path.join(IMGDIR, name + ".webp"), "wb").write(raw)
    print(name, len(raw))
    return f"/assets/img/{name}.webp"
LAB_BG = [(_copy_final("hero-lab-800.webp", "hero-lab-800"), 800),
          (_copy_final("hero-lab-1280.webp", "hero-lab-1280"), 1280)]
LAB_CUT = [(_copy_final("hero-cutout-400.webp", "hero-cutout-400"), 400),
           (_copy_final("hero-cutout-800.webp", "hero-cutout-800"), 800)]
LAB_FG = [(_copy_final("hero-icons-fg-800.webp", "hero-icons-fg-800"), 800),
          (_copy_final("hero-icons-fg-1280.webp", "hero-icons-fg-1280"), 1280)]
LAB_CUT_W, LAB_CUT_H = 800, 1019
# drop stale hero variants from earlier grades (unreferenced, immutable-cached)
_keep = {os.path.basename(u) for u, _ in LAB_BG + LAB_CUT + LAB_FG}
for _f in os.listdir(IMGDIR):
    if (_f.startswith("hero-lab-") or _f.startswith("hero-cutout-") or _f.startswith("hero-icons-fg-")) and _f not in _keep:
        os.remove(os.path.join(IMGDIR, _f))
# og-image + favicon also live in src/ so a clean rebuild keeps the maroon versions
for _f in ("og-image.jpg", "favicon.svg"):
    shutil.copy(os.path.join(ROOT, "src", _f), os.path.join(ASSETS, _f))
# real project logos (owner 2026-12-21): Repdoc/VidGrab/BDRIS-PDF-extension
for _f in ("logo-repdoc.webp", "logo-vidgrab.webp", "logo-bdris-pdf.webp"):
    shutil.copy(os.path.join(ROOT, "src", _f), os.path.join(IMGDIR, _f))
# official tech logos (owner 2026-12-22): simple-icons brand SVGs in
# src/logos/, nominative use in the Built With stack; FlyNode's own
# icon.png from flynode.io (owner asked 2026-12-22). Ajax/Motion/
# Remotion have no official logo there -> keep text/icon.
os.makedirs(os.path.join(IMGDIR, "logos"), exist_ok=True)
for _f in os.listdir(os.path.join(ROOT, "src", "logos")):
    if _f.endswith((".svg", ".png")):
        shutil.copy(os.path.join(ROOT, "src", "logos", _f),
                    os.path.join(IMGDIR, "logos", _f))
TECH_LOGO = {"PHP": "php", "JavaScript": "javascript", "CSS": "css",
             "Kotlin": "kotlin", "MySQL": "mysql", "SQLite": "sqlite",
             "Three.js": "threedotjs", "GSAP": "gsap",
             "GitHub Actions": "githubactions", "Docker": "docker",
             "HTML": "html5", "SVG": "svg", "Cloudflare": "cloudflare",
             "Chrome APIs": "googlechrome", "Python": "python",
             "Bash": "gnubash", "FlyNode": "flynode.png"}
def _tech_img(label, size):
    slug = TECH_LOGO.get(label)
    if not slug:
        return ""
    fn = slug if "." in slug else slug + ".svg"
    return (f'<img src="/assets/img/logos/{fn}" alt="" '
            f'width="{size}" height="{size}" loading="lazy" '
            f'decoding="async">')

def fix_imgs(fragment, eager_hero=False):
    """Replace data-uri imgs with files; add dimensions/lazy/alt."""
    _eager_used = [False]
    def repl(m):
        tag = m.group(0)
        uri_m = IMG_RE.search(tag)
        if not uri_m: return tag
        v = variants[uri_m.group(0)]
        tag = tag.replace(uri_m.group(0), v["src"])
        if v["srcset"] and "srcset=" not in tag:
            sizes = "(max-width:720px) 100vw, 1100px" if v["kind"] == "hero" else "(max-width:720px) 55vw, 320px"
            tag = tag.replace("<img", f'<img srcset="{v["srcset"]}" sizes="{sizes}"', 1)
        if "width=" not in tag:
            tag = tag.replace("<img", f'<img width="{v["w"]}" height="{v["h"]}"', 1)
        if v["kind"] == "avatar":
            # name sits right beside the DP everywhere -> alt would repeat it
            # (Lighthouse image-redundant-alt / agentic a11y tree)
            tag = re.sub(r'alt="[^"]*"', 'alt=""', tag)
            if "alt=" not in tag:
                tag = tag.replace("<img", '<img alt=""', 1)
        elif "alt=" not in tag:
            tag = tag.replace("<img", '<img alt="Md Abdullah Al Emon"', 1)
        if "loading=" not in tag:
            if v["kind"] == "hero" and eager_hero and not _eager_used[0]:
                _eager_used[0] = True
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
/* EN mode must not download the 135KB Anek Bangla bengali subset just for
   the toggle label; system font renders it. BN mode still uses Anek. */
.lang button{font-family:'DM Sans',system-ui,sans-serif}
footer .hh5{font-size:13px;font-weight:700;margin:18px 0}
.bn-tx{font-family:system-ui,'Noto Sans Bengali',sans-serif}
html[lang=bn] .bn-tx{font-family:'Anek Bangla',sans-serif}
/* CLS: stats/connect are filled by JS after load; reserve final height */
.stats{min-height:77px}
.connect{min-height:111px;box-sizing:border-box}
@media(max-width:900px){.stats{min-height:84px}}
@media(max-width:720px){.stats{min-height:165px}.connect{min-height:115px}}
/* a11y contrast: decorative number was opacity .35 (fails large-text 3:1) */
.why-num .n{opacity:.62}
a[href]{-webkit-tap-highlight-color:transparent}
img{height:auto}
.hero img.bg{aspect-ratio:1600/686}
.portrait img,.portrait-img{aspect-ratio:510/686;object-fit:cover}
#rotator{min-height:1.35em}
.grad-text,.hero h1 .grad{background-image:linear-gradient(92deg,#991b1b,#7f1d1d)}
.sqbtn,.soc,.lang button{min-width:24px;min-height:24px}
/* LinkedIn added to socials 2026-12-21: 5 icons must wrap, never overflow */
.socials{flex-wrap:wrap}
body.dark{--green:#d98c7a;--green-d:#c98a7d}
.chip{min-height:24px}
.field input:focus,.field select:focus,.field textarea:focus,.chat-input input:focus{outline:2px solid var(--green);outline-offset:1px}
/* LCP: hero paints immediately (slide only, no opacity gate); cascade keeps fading */
.intro-on .hero{opacity:1}
.intro-on .hero img.bg{opacity:1;transform:none}
/* Hero lab layers 2026-12-21: icons static (bg), owner cutout floats/tilts in front */
.hero img.bg{animation:none!important;transform:none!important}
.hero .shade{z-index:1;background:linear-gradient(90deg,rgba(255,247,234,.94),rgba(255,247,234,.80) 30%,rgba(255,247,234,.30) 48%,transparent 60%)}
.hero .lab-fg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:72% center;z-index:2;pointer-events:none}
@media(max-width:720px){.hero .lab-fg{object-position:100% center}.hero .shade{background:linear-gradient(90deg,rgba(255,247,234,.92),rgba(255,247,234,.68) 45%,transparent 72%)}}
.hero .in{z-index:3}
.hero .lab-person-wrap{position:absolute;right:3.5%;bottom:0;height:97%;z-index:2;pointer-events:none;will-change:transform}
.hero .lab-person{height:100%;width:auto;display:block;filter:drop-shadow(0 10px 24px rgba(95,18,18,.28));
 /* white fade lowered + narrowed (owner 2026-12-21): solid to 84%,
    fade only in the bottom ~16% so arms/hands stay visible */
 -webkit-mask-image:linear-gradient(to bottom,#000 84%,rgba(0,0,0,.88) 90%,rgba(0,0,0,.5) 96%,transparent 100%);
 mask-image:linear-gradient(to bottom,#000 84%,rgba(0,0,0,.88) 90%,rgba(0,0,0,.5) 96%,transparent 100%);
 animation:labFloat 5.5s ease-in-out infinite}
/* Clean lower-body fade only — no particle/noise layer (owner 2026-12-21).
   Height 30% -> 13% and weaker stops: white shadow sits at the very
   bottom, spread reduced, person no longer hidden behind it. */
.hero .lab-dust{position:absolute;left:-18%;right:-18%;bottom:-2%;height:13%;pointer-events:none;
 background:linear-gradient(to top,rgba(255,247,234,.8) 0%,rgba(255,247,234,.32) 45%,transparent 100%)}
@keyframes labFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}
@media(max-width:720px){.hero .lab-person-wrap{right:-13%;height:74%;opacity:.94}}
@media(prefers-reduced-motion:reduce){.hero .lab-person{animation:none}}
/* ===== Hero professional fix 2026-12-21 (layout/CSS only) =====
   Text column capped at 60% + smaller clamp + cream shade + fg icon mask
   (icons fully masked under the text zone) so no icon/laptop can sit under
   the heading at 980/1024/1366. Heading/subline heights are reserved for
   the final wrapped line count per breakpoint, so typing/rotator cause
   zero layout shift. Compact header/hero so the CTA is on the first
   screen even at 543px viewport height, clear of the bottom nav. */
.hero{height:auto;min-height:402px}
.hero .in{padding:42px 30px 32px}
.hero .badge{padding:5px 12px;font-size:12px}
.hero h1{line-height:1.08;margin:12px 0 10px}
.hero .build{font-size:17px;line-height:1.45;min-height:1.45em;margin:0}
.hero .cta{margin-top:18px}
.hero .cta .btn{height:44px;padding:0 20px}
.hero .cta .btn-green{background:#7f1d1d;color:#fff7ea;box-shadow:0 8px 16px -6px rgba(127,29,29,.45)}
.hero .cta .btn-green:hover{background:#5f1212}
.hero .cta .btn-ghost{background:rgba(255,247,234,.94);color:#7f1d1d;border-color:rgba(127,29,29,.45)}
.hero .cta .btn-ghost:hover{background:#7f1d1d;color:#fff7ea;border-color:#7f1d1d}
.topbar{padding:10px 16px}
@media(min-width:721px){
 .hero .in{max-width:min(560px,57%)}
 /* name line back to original big size; ONLY the role line smaller
    (owner 2026-12-21). Reserved height covers name 2 lines + role. */
 .hero h1{font-size:clamp(26px,2.55vw,38px);min-height:3.85em}
 .hero h1 span[data-en^="Web"]{font-size:.72em}
 html[lang="bn"] .hero h1{min-height:4.3em}
 .hero img.bg{object-position:82% center}
 .hero .lab-fg{object-position:85% center;opacity:.92;
  -webkit-mask-image:linear-gradient(90deg,transparent 56%,rgba(0,0,0,.55) 64%,#000 72%);
  mask-image:linear-gradient(90deg,transparent 56%,rgba(0,0,0,.55) 64%,#000 72%)}
 .hero .shade{background:linear-gradient(90deg,rgba(255,247,234,.97),rgba(255,247,234,.92) 38%,rgba(255,247,234,.62) 54%,rgba(255,247,234,.18) 66%,transparent 76%)}
 /* head clearance: cutout hair touches image top edge, so shift the
    full-height person down 26px (bottom fade absorbs it); float -7px
    + mouse parallax -8px still leave ~11px cream above the hair */
 .hero .lab-person-wrap{right:3.5%;height:100%;bottom:-26px}
 /* desktop bottom nav: lighter/smaller, less app-like (mobile unchanged) */
 .bottomnav{width:min(400px,calc(100vw - 24px));padding:5px;border-radius:16px;
  bottom:calc(10px + max(env(safe-area-inset-bottom,0px),var(--bottom-padding,0px)));
  background:rgba(255,255,255,.9);backdrop-filter:blur(8px);
  box-shadow:0 10px 24px -10px rgba(95,18,18,.22)}
 .bottomnav a,.bottomnav button{padding:5px 4px 4px;font-size:10.5px;min-height:44px;border-radius:11px}
 .bottomnav svg{width:19px;height:19px}
}
/* narrow single-column + sidebar-cramped widths wrap to 4 heading lines */
@media(min-width:721px) and (max-width:900px){
 .hero h1{min-height:4.9em}html[lang="bn"] .hero h1{min-height:5.5em}
 .hero .build{min-height:2.9em}
}
@media(min-width:1025px) and (max-width:1239px){
 .hero h1{min-height:4.9em}html[lang="bn"] .hero h1{min-height:5.5em}
}
@media(max-width:1024px){
 .mhead{padding:7px 14px}
 .mhead .prof{padding:3px 14px 3px 3px}
 .mhead .prof .ava,.mhead .prof img{width:36px;height:36px}
 .topbar{padding:10px 2px 0}
 .topbar p{font-size:11.5px}
 .hero .in{padding:24px 30px 30px}
}
@media(max-width:720px){
 .hero{min-height:368px}
 .hero .in{padding:26px 20px 28px}
 .hero h1{font-size:27px;min-height:5.9em}
 .hero h1 span[data-en^="Web"]{font-size:.74em}
 .hero .lab-person-wrap{right:-10%;height:88%}
 html[lang="bn"] .hero h1{min-height:6.7em}
 .hero .build{font-size:15.5px;line-height:1.5;min-height:3em}
 .hero .cta{margin-top:16px}
 .hero .lab-fg{opacity:.5;
  -webkit-mask-image:linear-gradient(90deg,transparent 42%,#000 86%);
  mask-image:linear-gradient(90deg,transparent 42%,#000 86%)}
 .hero .shade{background:linear-gradient(90deg,rgba(255,247,234,.96),rgba(255,247,234,.82) 52%,rgba(255,247,234,.35) 82%,transparent)}
}
/* short screens (e.g. 543px tall): CTA stays on first screen, above nav */
@media(max-height:620px) and (min-width:721px){
 .topbar{padding:8px 2px 0}
 .topbar p{display:none}
 .hero .in{padding-top:20px;padding-bottom:26px}
 .hero h1{margin:10px 0 8px}
 .hero .cta{margin-top:14px}
}
@media(max-height:620px) and (min-width:1025px){
 .wrap{padding-top:12px}
 .topbar{padding:8px 16px}
}
/* ===== Hero left rhythm + person brightness 2026-12-21 (owner) =====
   One left edge for pill/heading/subline/CTA (flex column, align-start).
   Heading reserve = actual final line count (name 1 + role 1 wide,
   2+2 in sidebar-cramped widths), so no dead gap and no typing shift.
   Content vertically centred in the 402px hero: top/bottom gaps equal.
   Person brightness -5% only; face/skin tone otherwise untouched. */
.hero .lab-person{filter:brightness(.95) drop-shadow(0 10px 24px rgba(95,18,18,.28))}
.hero .in{display:flex;flex-direction:column;align-items:flex-start;
 justify-content:center;min-height:402px;box-sizing:border-box;
 padding:36px 30px}
.hero .badge{margin:0}
.hero h1{margin:18px 0 0}
.hero .build{margin-top:16px}
.hero .cta{margin-top:24px}
@media(min-width:721px){
 .hero h1{min-height:1.88em}
 .hero h1 span[data-en^="Web"]{font-size:.68em}
 html[lang="bn"] .hero h1{min-height:2.7em}
}
@media(min-width:721px) and (max-width:820px){
 .hero h1{min-height:3.75em}
 html[lang="bn"] .hero h1{min-height:4.6em}
}
@media(min-width:1025px) and (max-width:1239px){
 .hero h1{min-height:3.75em}
 html[lang="bn"] .hero h1{min-height:4.6em}
}
@media(max-width:720px){
 .hero .in{min-height:368px;padding:28px 20px}
 .hero h1{min-height:4.35em;margin-top:16px}
 html[lang="bn"] .hero h1{min-height:5.2em}
 .hero .build{margin-top:14px}
 .hero .cta{margin-top:20px}
}
@media(max-height:620px) and (min-width:721px){
 .hero .in{padding-top:24px;padding-bottom:24px}
 .hero h1{margin-top:14px}
 .hero .cta{margin-top:18px}
}
/* ===== Mobile hero fix 2026-12-21 (owner-approved preview) =====
   Portrait stays LARGE on the right (taller hero, person not shrunk);
   text moves into a narrow left column so nothing sits under the face,
   soft cream fade behind the text, floating icon tiles only in empty
   corners (never on face/body), CTA full width at the bottom.
   Mobile breakpoint only — desktop layout untouched. */
.hero .m-hero-ic{display:none}
@media(max-width:720px){
 .hero{min-height:clamp(512px,134vw,564px)}
 .hero .in{min-height:clamp(512px,134vw,564px);padding:24px 18px 20px;
  justify-content:flex-start}
 .hero img.bg{object-position:86% center}
 .hero .shade{background:linear-gradient(90deg,rgba(255,247,234,.97),rgba(255,247,234,.94) 46%,rgba(255,247,234,.55) 62%,rgba(255,247,234,.12) 76%,transparent 86%)}
 .hero .lab-fg{display:none}
 .hero .lab-person-wrap{right:-27%;bottom:44px;height:82%;opacity:1}
 .hero .badge{font-size:10.5px;padding:5px 10px;max-width:64%;white-space:nowrap}
 .hero h1{width:57%;font-size:clamp(25px,6.9vw,29px);line-height:1.12;
  min-height:0;margin-top:20px}
 .hero h1>span:first-child{display:block;font-size:.62em;font-weight:700;
  margin-bottom:6px}
 .hero h1 .g{display:block}
 .hero h1 span[data-en^="Web"]{display:block;font-size:.66em;line-height:1.28;
  margin-top:10px;width:92%}
 html[lang="bn"] .hero h1{min-height:0}
 .hero .build{width:38%;font-size:14.5px;line-height:1.5;min-height:3.2em;
  margin-top:16px}
 .hero .cta{margin-top:auto;width:100%;flex-wrap:nowrap;gap:10px}
 .hero .cta .btn{flex:1 1 0;height:48px;padding:0 8px;font-size:13.5px;gap:7px}
 .hero .m-hero-ic{display:flex;align-items:center;justify-content:center;
  position:absolute;z-index:2;width:44px;height:44px;border-radius:13px;
  background:rgba(255,255,255,.96);color:#7f1d1d;pointer-events:none;
  box-shadow:0 10px 22px -8px rgba(95,18,18,.35)}
 .hero .m-hero-ic svg{width:23px;height:23px}
 .hero .m-ic-code{top:10px;right:10px;transform:rotate(6deg)}
 .hero .m-ic-braces{top:58px;left:50%;transform:rotate(-5deg);color:#111}
 .hero .m-ic-github{left:24%;bottom:96px;transform:rotate(-6deg);color:#111}
}
@media(max-width:720px) and (min-width:561px){
 .hero .lab-person-wrap{right:-8%}
 .hero h1{width:52%}
 .hero .build{width:44%}
 .hero .m-ic-github{left:38%}
}
/* ===== Connect row one line + About stack icons 2026-12-22 (owner) =====
   8 connect icons at 40px + wrap = two lines on mobile. Mobile only:
   no wrap, icon/gap scale with viewport so all 8 fit 360-412px.
   Desktop unchanged. */
@media(max-width:720px){
 .connect{padding:18px 10px 16px;min-height:0}
 .connect .row{flex-wrap:nowrap;gap:clamp(4px,1.4vw,8px);margin-top:14px}
 .connect .soc{width:clamp(32px,9.4vw,40px);height:clamp(32px,9.4vw,40px);
  flex:0 1 auto}
 .connect .soc svg{width:15px;height:15px}
}
/* About Tech Stack chips carried text only — icon per chip (existing
   sprite icons, maroon), same chip style as before. */
.stack-group .skill-chip{align-items:center;gap:7px}
.stack-group .skill-chip svg{width:15px;height:15px;flex:none;color:#7f1d1d}
body.dark .stack-group .skill-chip svg{color:#d98c7a}
/* Official tech logos (owner 2026-12-22): Built With tiles + chips */
.logos div{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;font-size:13px}
.logos div img{width:34px;height:34px;object-fit:contain}
.stack-group .skill-chip img{width:15px;height:15px;flex:none;object-fit:contain}
/* ===== Group A mobile UX fixes 2026-12-22 (owner approved, one go) =====
   UX-001 contact card clipping: long unbreakable email expanded the
   grid column past the viewport (measured 394px on a 390px phone). */
.grid2>*,.contact-list,.contact-list a,.linkrow{min-width:0}
.contact-list,.contact-list a{width:100%;max-width:100%;box-sizing:border-box}
.contact-list a>div,.linkrow>div{min-width:0}
.contact-list span,.linkrow span{overflow-wrap:anywhere}
.sec-card{max-width:100%;box-sizing:border-box}
/* UX-008 back button: one pill component on every page (was plain
   text on about/hire-me and detail pages, pill elsewhere) */
.backlink{display:inline-flex;align-items:center;gap:5px;min-height:44px;
 border:1px solid var(--line);background:var(--card);border-radius:99px;
 padding:7px 16px 7px 11px;font-size:13px;font-weight:700;color:var(--body)}
.backlink:hover{border-color:var(--green);color:var(--green-d)}
.back-pill{min-height:44px}
/* UX-007 bottom-nav active state also for Search/More buttons */
.bottomnav button.on{background:var(--tint2);color:var(--green-d);font-weight:700}
/* UX-011 small text: nothing below 12px */
.chip,.tag2,.portrait .tag,.searchme,.exp .links a,.pop h5,.pop .hh5,
.searchbox .res small,.stat span,.eyebrow,.meta-box small,.topbar p,
.bottomnav a,.bottomnav button{font-size:12px}
.tag2{letter-spacing:.06em}
.mhead .prof>span>span{font-size:12px}
/* UX-003 tools header = same mhead component; search lives in the page */
.tools-head{display:flex;align-items:center;gap:10px;position:sticky;top:0;
 z-index:45;background:var(--card);border-bottom:1px solid var(--line2);
 margin:0 -24px 16px;padding:10px 24px}
.tools-head .tools{margin-left:auto;display:flex;gap:8px;align-items:center}
.tools-head .prof{display:flex;align-items:center;gap:11px;
 border:1px solid var(--line);border-radius:99px;padding:4px 18px 4px 4px}
.tools-head .prof .ava{position:relative;width:42px;height:42px;flex:none}
.tools-head .prof img{width:42px;height:42px;border-radius:50%;
 object-fit:cover;object-position:center 18%;border:2px solid var(--green)}
.tools-head .prof .ava i{position:absolute;right:0;bottom:1px;width:11px;
 height:11px;border-radius:50%;background:var(--green);border:2px solid var(--card)}
.tools-head .prof>span:last-child{min-width:0;flex:1;display:block}
.tools-head .prof b{color:var(--green-d);font-size:15px;display:block;line-height:1.25;white-space:normal}
@media(max-width:720px){.tools-head .prof b{font-size:12.5px}
 .tools-head .prof .ava,.tools-head .prof img{width:36px;height:36px}
 .tools-head .prof{gap:8px;padding:3px 10px 3px 3px}
 .tools-head .prof>span>span{display:none}}
.tools-head .prof>span>span{color:var(--muted);font-size:12px;display:flex;
 gap:4px;align-items:center}
.tools-head .sqbtn{width:44px;height:44px;border-radius:12px;
 border:1px solid var(--line);background:var(--card);display:grid;
 place-items:center;color:var(--body)}
.tools-head .sqbtn svg{width:20px;height:20px}
.tools-searchbar{margin:0 0 14px}
.tools-searchbar .searchfield{height:52px;border-radius:99px;max-width:640px}
@media(max-width:1024px){.tools-head{margin:0 -14px 14px}}
/* UX-012 carousel dots + peek of the next card on mobile */
.car-dots{display:flex;justify-content:center;gap:2px;margin-top:6px}
.car-dots button{width:34px;height:36px;display:grid;place-items:center;
 background:none;border:0;cursor:pointer}
.car-dots button i{width:8px;height:8px;border-radius:99px;background:var(--line);
 transition:.2s;display:block}
.car-dots button.on i{width:22px;background:var(--green)}
.car-btns button{width:44px;height:44px}
@media(max-width:720px){.carousel .note{flex-basis:calc(100% - 40px)}}
/* UX-002 tap targets + UX-005 input 16px (mobile) */
@media(max-width:1024px){.lang button{min-height:44px;min-width:42px}}
@media(max-width:720px){
 .mhead{padding:8px 10px;gap:6px}
 .mhead .prof{min-height:44px}
 .mhead .prof b{white-space:normal;line-height:1.15}
 .mhead .sqbtn{width:44px;height:44px;border-radius:12px}
 .mhead .tools{gap:5px}
 .tools-head{padding:8px 10px}
 input,textarea,select,.field input,.field select,.field textarea,
 .chat-input input,.searchfield input{font-size:16px}
 .fchip,.pick-chip,.searchchips a,.cat-btn{min-height:44px}
 .det2,.tool-card .open{display:inline-flex;align-items:center;
  min-height:44px;padding:6px 4px}
 .viewmore{min-height:44px}
 .exp .links a{min-height:44px;padding:8px 14px}
 .breadcrumb a{display:inline-flex;align-items:center;min-height:40px}
 footer li a{display:inline-flex;align-items:center;min-height:40px;padding:4px 0}
 footer .soc{width:44px;height:44px}
 .hero .badge{font-size:12px}
 /* LET'S CONNECT stays one line: icon ~35px at 360px + hit-area
    padding via ::after (layout unchanged, tap area ~46px tall) */
 .connect{padding:18px 8px 16px}
 .connect .row{gap:4px}
 .connect .soc{width:clamp(34px,9.6vw,40px);height:clamp(34px,9.6vw,40px);
  position:relative}
 .connect .soc::after{content:"";position:absolute;inset:-6px -3px}
}
/* Group A round 2 (screenshot-verified 360px): header must fit —
   profile pill shrinks/wraps, lang buttons really 44px (specificity),
   contact card inner div is not a nested card, back pill not full width */
.mhead .lang button,.tools-head .lang button{min-height:44px;min-width:42px}
@media(max-width:1024px){.mhead .prof,.tools-head .prof{flex:1 1 auto;min-width:0}}
.backlink{align-self:flex-start;width:fit-content;max-width:100%}
.car-dots button{height:44px}
.contact-list a>div{border:0;background:none;padding:0;border-radius:0}
/* Group B top-3 (owner 2026-12-22): UX-101 load-more, UX-107 chip row,
   UX-103 smaller Tools/Resources hero on mobile. Desktop unchanged. */
.lm-hide{display:none!important}
.loadmore-wrap{display:flex;justify-content:center;padding:18px 0 6px}
.loadmore-btn{min-height:48px;padding:12px 26px;border-radius:99px;
 border:1px solid var(--line);background:var(--card);color:var(--green-d);
 font-weight:800;font-size:15px;cursor:pointer;font-family:inherit}
@media(max-width:720px){
 .chiprow:has(>.fchip),.chiprow:has(>.cat-btn){flex-wrap:nowrap;
  overflow-x:auto;scrollbar-width:none;padding-bottom:4px;
  -webkit-mask-image:linear-gradient(90deg,#000 92%,transparent);
  mask-image:linear-gradient(90deg,#000 92%,transparent)}
 .chiprow:has(>.fchip)::-webkit-scrollbar,
 .chiprow:has(>.cat-btn)::-webkit-scrollbar{display:none}
 .chiprow>.fchip,.chiprow>.cat-btn{flex:none}
 .tools-hero{padding:18px}
 .tools-hero>img,.tools-hero .note,.tools-hero .chiprow{display:none}
 .tools-hero h1,.tools-hero .hh1{font-size:25px;margin-top:10px}
 .tools-hero p{display:-webkit-box;-webkit-line-clamp:2;
  -webkit-box-orient:vertical;overflow:hidden;margin:8px 0 0;line-height:1.55}
 .res-hero{padding:18px}
 .res-hero h1,.res-hero .hh1{font-size:24px;margin:10px 0 8px}
 .res-hero p{display:-webkit-box;-webkit-line-clamp:2;
  -webkit-box-orient:vertical;overflow:hidden;line-height:1.55}
 .res-hero .searchfield{margin:12px 0 0}
 .res-hero .res-trust{display:none}
}
@media(max-width:720px){
 .det,.pill{display:inline-flex;align-items:center;min-height:44px}
 .pill{height:auto;padding-top:6px;padding-bottom:6px}
 a.skill-chip{min-height:44px;align-items:center}
 .res-card .row a,.meta-line a{display:inline-flex;align-items:center;
  min-height:44px;padding:6px 2px}
 .pill-links a{min-height:44px}
}
"""
# small teal (#ff5252) 15px bold text -> darker red for 4.5:1
css = css.replace("color:var(--teal);font-weight:800;font-size:15px",
                  "color:var(--green-d);font-weight:800;font-size:15px")
css_all = MU.upgrade_css(css + "\n" + fix_style + "\n" + css_extra)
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
# portfolio contact email + LinkedIn in homepage connect row (2026-12-21)
init_js = init_js.replace("support@repdoc.xyz", CONTACT_EMAIL)
lang_js = lang_js.replace("support@repdoc.xyz", CONTACT_EMAIL)
init_js = init_js.replace(
    '["mail","#ea4335","mailto:' + CONTACT_EMAIL + '","Email"]',
    '["in","#0a66c2","' + LINKEDIN_URL + '","LinkedIn"],'
    '["mail","#ea4335","mailto:' + CONTACT_EMAIL + '","Email"]', 1)
# ---- Group A mobile UX fixes 2026-12-22 (JS side) ----
# UX-007: bottom-nav active logic still used old hash URLs (#/projects)
# and .html hrefs, so it stripped the .on class on every clean URL.
init_js = init_js.replace(
    "const slug=(location.hash.replace('#/','')||'index');\n"
    " const section=slug.startsWith('project')?'projects.html':slug.startsWith('service')?'services.html':\n"
    "  slug+'.html';",
    "const slug=(location.pathname.replace(/^\\//,'').replace(/\\.html$/,'')||'index');\n"
    " const section=slug.startsWith('project')?'/projects':slug.startsWith('service')?'/services':\n"
    "  slug==='index'?'/':'/'+slug;")
init_js = init_js.replace(
    "if(a.getAttribute('href')==='index.html')",
    "if(a.getAttribute('href')==='/')")
init_js = init_js.replace(
    "const nav=document.querySelector('.bottomnav');",
    "const _sb=document.getElementById('navSearch'),_mb=document.getElementById('navMore');\n"
    " if(_sb)_sb.classList.toggle('on',slug==='search');\n"
    " if(_mb)_mb.classList.toggle('on',!['index','projects','services','search'].includes(slug)"
    "&&!slug.startsWith('project')&&!slug.startsWith('service'));\n"
    " const nav=document.querySelector('.bottomnav');")
# UX-003: tools search/category on detail pages used dead hash routing
init_js = init_js.replace("location.hash='#/tools'", "location.href='/tools'")
init_js = init_js.replace("location.hash='#/search'", "location.href='/search'")
# UX-010: name stays complete from the first moment; typing only on the
# role line (last h1 span). BN already never types; reduced-motion full.
init_js = init_js.replace(
    "segs.forEach(s=>s.textContent='');",
    "segs.forEach((s,i)=>{if(i===segs.length-1)s.textContent=''});")
init_js = init_js.replace(
    "segs.forEach((seg,si)=>{const text=full[si];",
    "segs.forEach((seg,si)=>{if(si!==segs.length-1)return;const text=full[si];")
# UX-012: carousel dot indicator synced with scroll
init_js = init_js.replace(
    """(function(){const car=$('noteGrid');if(!car)return;
 const p=$('carPrev'),n=$('carNext');
 if(p)p.onclick=()=>car.scrollBy({left:-346,behavior:'smooth'});
 if(n)n.onclick=()=>car.scrollBy({left:346,behavior:'smooth'});})();""",
    """(function(){const car=$('noteGrid');if(!car)return;
 const p=$('carPrev'),n=$('carNext');
 if(p)p.onclick=()=>car.scrollBy({left:-346,behavior:'smooth'});
 if(n)n.onclick=()=>car.scrollBy({left:346,behavior:'smooth'});
 const cards=[...car.children];if(cards.length<2)return;
 const dots=document.createElement('div');dots.className='car-dots';
 dots.setAttribute('role','tablist');dots.setAttribute('aria-label','Testimonials');
 cards.forEach((c,i)=>{const b=document.createElement('button');
  b.type='button';b.setAttribute('aria-label','Show note '+(i+1));
  b.innerHTML='<i></i>';
  b.onclick=()=>car.scrollTo({left:c.offsetLeft-4,behavior:'smooth'});
  dots.appendChild(b);});
 car.after(dots);
 const sync=()=>{const w=cards[0].offsetWidth+16;
  const idx=Math.max(0,Math.min(cards.length-1,Math.round(car.scrollLeft/w)));
  [...dots.children].forEach((b,i)=>b.classList.toggle('on',i===idx));};
 let tick=false;
 car.addEventListener('scroll',()=>{if(tick)return;tick=true;
  requestAnimationFrame(()=>{tick=false;sync();});},{passive:true});
 sync();})();""")
# UX-101 (Group B): load-more on long lists, mobile only. All links stay
# in the DOM (SEO-safe); filter/search bypasses the limit.
init_js += r"""
(function(){if(window.__lmInit)return;window.__lmInit=true;
 var SEL={'/resources':'.res-card','/blog':'.blogrow',
  '/projects':'main .grid3 > .card','/services':'main .grid3 > .card',
  '/tools':'.tool-card'};
 function setup(){
  if(!window.matchMedia('(max-width:1024px)').matches)return;
  var path=location.pathname.replace(/\.html$/,'').replace(/\/$/,'')||'/';
  var sel=SEL[path];if(!sel)return;
  if(document.querySelector('.loadmore-wrap'))return;
  var items=[...document.querySelectorAll(sel)];
  if(items.length<=24)return;
  var shown=24,bypass=false;
  var wrap=document.createElement('div');wrap.className='loadmore-wrap';
  var btn=document.createElement('button');btn.type='button';
  btn.className='loadmore-btn';wrap.appendChild(btn);
  var anchor=items[items.length-1];
  while(anchor.parentElement&&anchor.parentElement.classList.contains('grid3'))
   anchor=anchor.parentElement;
  anchor.after(wrap);
  function label(){var left=items.length-shown;
   var bn=document.documentElement.lang==='bn'||
    localStorage.getItem('lang')==='bn';
   btn.textContent=(bn?'আরও দেখুন':'Load more')+' ('+left+')';}
  function apply(){
   items.forEach(function(el,i){
    el.classList.toggle('lm-hide',!bypass&&i>=shown);});
   document.querySelectorAll('main .grid3').forEach(function(g){
    var cards=g.querySelectorAll('.res-card');
    if(!cards.length)return;
    var any=[...cards].some(function(c){
     return !c.classList.contains('lm-hide')&&c.style.display!=='none';});
    g.classList.toggle('lm-hide',!any);
    var head=g.previousElementSibling;
    if(head&&head.classList.contains('cat-head'))
     head.classList.toggle('lm-hide',!any);});
   wrap.style.display=(!bypass&&shown<items.length)?'':'none';
   label();}
  btn.onclick=function(){shown+=24;apply();};
  document.querySelectorAll('.chiprow .fchip,.chiprow .cat-btn')
   .forEach(function(ch){ch.addEventListener('click',function(){
    setTimeout(function(){
     var v=ch.getAttribute('data-filter')||ch.getAttribute('data-tool-cat')||'';
     bypass=!(v==='সব'||v==='All'||v==='');
     if(!bypass)shown=24;
     apply();},0);});});
  ['resSearch','toolSearch'].forEach(function(id){
   var inp=document.getElementById(id);if(!inp)return;
   inp.addEventListener('input',function(){
    bypass=inp.value.trim()!=='';if(!bypass)shown=24;
    setTimeout(apply,0);});});
  apply();}
 var t=null;
 new MutationObserver(function(){clearTimeout(t);t=setTimeout(setup,60);})
  .observe(document.body,{childList:true});
 setup();})();
"""
# UX-006/009: short search placeholder, translated both ways
lang_js = lang_js.replace('var BN={', 'var BN={"Search…":"খুঁজুন…",', 1)
lang_js = lang_js.replace('var EN={', 'var EN={"খুঁজুন…":"Search…",', 1)

router_js = r"""
(function(){
var cache={};
function fileFor(path){var slug=path.replace(/^\//,'').replace(/\/$/,'');
  if(!slug)return 'index.html'; if(/\.html$/.test(slug))return slug; return slug+'.html';}
function cleanFor(file){return file==='index.html'?'/':'/'+file.replace(/\.html$/,'');}
function currentFile(){return fileFor(location.pathname);}
function apply(doc,file,anchor,restoreY){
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
  var ann=document.getElementById('routeAnnouncer');
  if(ann)ann.textContent=document.title;
  var mainEl=document.getElementById('main')||document.querySelector('main');
  if(mainEl&&typeof mainEl.focus==='function'){try{mainEl.focus({preventScroll:true})}catch(e){}}
  if(anchor){var el=document.getElementById(anchor);
    if(el){el.scrollIntoView();return;}}
  if(typeof restoreY==='number'){window.scrollTo({top:restoreY,left:0,behavior:'instant'});return;}
  window.scrollTo({top:0,left:0,behavior:'instant'});
}
function render(file,anchor,restoreY){
  if(cache[file]){apply(cache[file],file,anchor,restoreY);return;}
  document.body.setAttribute('aria-busy','true');
  fetch('/'+file,{headers:{'X-Requested-With':'spa'}}).then(function(r){
    if(!r.ok)throw new Error(r.status);return r.text();
  }).then(function(t){
    var doc=new DOMParser().parseFromString(t,'text/html');
    cache[file]=doc;document.body.removeAttribute('aria-busy');
    apply(doc,file,anchor,restoreY);
  }).catch(function(){location.href=cleanFor(file);});
}
function go(file,anchor,push){
  var url=cleanFor(file)+(anchor?'#'+anchor:'');
  if(push){
    try{history.replaceState({file:currentFile(),scrollY:window.scrollY},'',location.href);}catch(e){}
    history.pushState({file:file,scrollY:0},'',url);
  }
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
  var m=/^(?:\/)?([a-z0-9-]+)(?:\.html)?(?:#(.+))?$/.exec(href);
  if(!m||href.indexOf('://')>-1)return;
  var f=m[1]==='index'?'index.html':m[1]+'.html';
  if(cache[f])return;cache[f]=null;
  fetch('/'+f).then(function(r){return r.text()}).then(function(t){
    cache[f]=new DOMParser().parseFromString(t,'text/html');}).catch(function(){delete cache[f];});
},{passive:true});
window.addEventListener('popstate',function(e){
  var y=e.state&&typeof e.state.scrollY==='number'?e.state.scrollY:0;
  render(currentFile(),null,y);
});
try{if('scrollRestoration' in history)history.scrollRestoration='manual'}catch(e){}
// old hash URLs (#/projects) -> clean URL, no hash left in address bar
if(location.hash.indexOf('#/')===0){
  var slug=location.hash.slice(2);
  var file=slug?slug+'.html':'index.html';
  history.replaceState({file:file},'',cleanFor(file));
  if(file!==currentFile())render(file,null);
  else if(window.__initSite)window.__initSite();
}else if(window.__initSite){window.__initSite();}
// Hero lab: icons static, owner cutout only floats up/down (no tilt/rotation)
(function(){
  if(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  var tx=0,ty=0,cx=0,cy=0,raf=null;
  function frame(){
    raf=null;
    var el=document.querySelector('.hero .lab-person-wrap');
    if(!el)return;
    cx+=(tx-cx)*.08;cy+=(ty-cy)*.08;
    el.style.transform='translate3d(0,'+(cy*8).toFixed(1)+'px,0)';
    if(Math.abs(tx-cx)>.001||Math.abs(ty-cy)>.001)raf=requestAnimationFrame(frame);
  }
  function kick(){if(!raf)raf=requestAnimationFrame(frame);}
  document.addEventListener('mousemove',function(e){
    var hero=document.querySelector('.hero');if(!hero)return;
    var r=hero.getBoundingClientRect();
    if(e.clientY<r.top-80||e.clientY>r.bottom+80)return;
    ty=Math.max(-1,Math.min(1,((e.clientY-r.top)/r.height-.5)*2));
    kick();
  },{passive:true});
  window.addEventListener('deviceorientation',function(e){
    if(e.gamma==null||e.beta==null)return;
    ty=Math.max(-1,Math.min(1,(e.beta-45)/28));
    kick();
  },{passive:true});
})();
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

# Maroon (khayeri) palette 2026-12-21: map legacy bright reds in CSS + JS.
MAROON = {"#d92323": "#7f1d1d", "#c62828": "#7f1d1d", "#b91c1c": "#5f1212",
          "#e53935": "#991b1b", "#ef4444": "#991b1b", "#ff5252": "#991b1b",
          "#ff6b5e": "#d98c7a", "#ff8a80": "#c98a7d", "#fdecec": "#f7ecec"}
def _maroon(text):
    text = re.sub(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?\b",
                  lambda m: MAROON.get("#" + m.group(1).lower(), "#" + m.group(1))
                            + (m.group(2) or ""), text)
    return (text.replace("rgba(217,35,35,", "rgba(127,29,29,")
                .replace("rgba(255,138,128,", "rgba(168,87,81,"))
css_all = _maroon(css_all)
# Featured Projects: real logos where they exist (BDRIS Tools/PocketServer/
# Design Skill have no own logo -> keep icon, never invent one)
init_js = init_js.replace(
    "const HOME_PROJ=",
    "const PROJ_LOGO={Repdoc:'/assets/img/logo-repdoc.webp',"
    "VidGrab:'/assets/img/logo-vidgrab.webp',"
    "'BDRIS PDF Download':'/assets/img/logo-bdris-pdf.webp'};"
    "const HOME_PROJ=", 1)
init_js = init_js.replace(
    '<div class="pic">${I(p[0])}</div><h3>',
    '<div class="pic">${PROJ_LOGO[p[1]]?'
    + "'<img src=\"'" + '+PROJ_LOGO[p[1]]+'
    + "'\" alt=\"'" + '+p[1]+' + "' logo\" height=\"44\" loading=\"lazy\" decoding=\"async\">'"
    + ':I(p[0])}</div><h3>', 1)
# Built With home grid: official logo + name (same TECH_LOGO map)
init_js = init_js.replace(
    "].map(l=>`<div>${l}</div>`).join('');})();",
    "].map(l=>{const s=" + json.dumps(TECH_LOGO) + "[l];"
    "return `<div>${s?`<img src=\"/assets/img/logos/${s.includes('.')?s:s+'.svg'}\" alt=\"\" "
    "width=\"34\" height=\"34\" loading=\"lazy\" decoding=\"async\">`:''}"
    "<span>${l}</span></div>`}).join('');})();", 1)
init_js = MU.patch_init_js(init_js)
router_js = MU.patch_router_js(router_js)
init_js = _maroon(init_js)
lang_js = _maroon(lang_js)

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
LD = ('<script type="application/ld+json">{"@context":"https://schema.org","@graph":['
      '{"@type":"Person","@id":"https://udcemon.me/#person","name":"Md Abdullah Al Emon",'
      '"alternateName":["Emon","Imon","Md Abdullah Al Imon","UDC Emon","\u0987\u09ae\u09a8","\u09ae\u09cb\u0983 \u0986\u09ac\u09cd\u09a6\u09c1\u09b2\u09cd\u09b2\u09be\u09b9 \u0986\u09b2 \u0987\u09ae\u09a8"],'
      '"url":"https://udcemon.me/","image":"https://udcemon.me/assets/og-image.jpg",'
      '"jobTitle":"Web & Android Developer",'
      '"description":"Md Abdullah Al Emon (Emon) is a web and Android developer from Baluahat, Sonatola, Bogura, Bangladesh, and the founder of Repdoc (repdoc.xyz) and BDRIS Tools. He works at Balua Union Parishad and builds operator tools for union parishad and UDC operators.",'
      '"disambiguatingDescription":"The Md Abdullah Al Emon of Baluahat, Sonatola, Bogura — founder of Repdoc and BDRIS Tools, Balua Union Parishad office staff, GitHub emonbudc, Facebook emon.baluahaat. Not other people with the same name.",'
      '"identifier":"emonbudc",'
      '"address":{"@type":"PostalAddress","addressLocality":"Baluahat, Sonatola, Bogura","addressRegion":"Bogura","addressCountry":"BD"},'
      '"homeLocation":{"@type":"Place","name":"Baluahat, Sonatola, Bogura, Bangladesh"},'
      '"worksFor":{"@type":"Organization","name":"Balua Union Parishad","address":{"@type":"PostalAddress","addressLocality":"Baluahat, Sonatola, Bogura","addressCountry":"BD"}},'
      '"founderOf":[{"@type":"Organization","name":"Repdoc","url":"https://repdoc.xyz"},'
      '{"@type":"Organization","name":"BDRIS Tools","url":"https://tools.repdoc.xyz"}],'
      '"knowsAbout":["Web development","Android development","PHP","JavaScript","Kotlin","Chrome extensions","Union parishad operator tools","Birth registration tools","UDC services"],'
      '"knowsLanguage":["bn","en"],'
      '"sameAs":["https://github.com/emonbudc","https://www.facebook.com/emon.baluahaat","https://repdoc.xyz","https://www.facebook.com/Repdocbdofficial","https://www.instagram.com/repdocbdofficial"]},'
      '{"@type":"WebSite","@id":"https://udcemon.me/#website","url":"https://udcemon.me/",'
      '"name":"Md Abdullah Al Emon","alternateName":["Emon","\u0987\u09ae\u09a8","UDC Emon"],'
      '"inLanguage":["en","bn"],"author":{"@id":"https://udcemon.me/#person"},'
      '"publisher":{"@id":"https://udcemon.me/#person"}},'
      '{"@type":"ProfilePage","@id":"https://udcemon.me/#profilepage","url":"https://udcemon.me/",'
      '"name":"Md Abdullah Al Emon \u2014 Web & Android Developer, Bogura",'
      '"mainEntity":{"@id":"https://udcemon.me/#person"},"isPartOf":{"@id":"https://udcemon.me/#website"}}'
      ']}</script>')
# LinkedIn joins schema sameAs only once LINKEDIN_URL is the real profile
# (never publish the placeholder URL in structured data).
if LINKEDIN_READY:
    LD = LD.replace('"https://www.instagram.com/repdocbdofficial"]}',
                    '"https://www.instagram.com/repdocbdofficial","'
                    + LINKEDIN_URL + '"]}', 1)

def apply_social(body, fname):
    """Portfolio email + LinkedIn placements (owner 2026-12-21).

    Every placement derives from CONTACT_EMAIL / LINKEDIN_URL at the top
    of this file, so the final LinkedIn URL is a one-line swap + rebuild.
    """
    body = body.replace("support@repdoc.xyz", CONTACT_EMAIL)
    soc = (f'<a class="soc" href="{LINKEDIN_URL}" aria-label="LinkedIn" rel="me">'
           '<svg class="icn" aria-hidden="true" focusable="false">'
           '<use href="#i-in"/></svg></a>')
    # sidebar + footer socials: GitHub, Facebook, [LinkedIn], Repdoc, Email
    body = re.sub(
        r'(<a class="soc" href="https://www\.facebook\.com/emon\.baluahaat"'
        r' aria-label="Facebook">.*?</a>)'
        r'(\s*<a class="soc" href="https://repdoc\.xyz")',
        lambda m: m.group(1) + soc + m.group(2), body)
    # About page socials row (aria-label="link"): after personal Facebook
    body = re.sub(
        r'(<a class="soc" href="https://www\.facebook\.com/emon\.baluahaat"'
        r' aria-label="link">.*?</a>)'
        r'(<a class="soc" href="https://www\.facebook\.com/Repdocbdofficial")',
        lambda m: m.group(1) + soc + m.group(2), body)
    # footer GET IN TOUCH: text link after the Facebook line
    li = ('<li><svg class="icn" aria-hidden="true" focusable="false">'
          f'<use href="#i-in"/></svg><a href="{LINKEDIN_URL}" rel="me">'
          f'{LINKEDIN_DISPLAY}</a></li>')
    body = re.sub(
        r'(<li><svg class="icn"[^>]*><use href="#i-msg"/></svg>'
        r'<a href="https://www\.facebook\.com/emon\.baluahaat">'
        r'facebook\.com/emon\.baluahaat</a></li>)',
        lambda m: m.group(1) + li, body)
    if fname == "contact.html":
        card = (f'<a href="{LINKEDIN_URL}" rel="me"><div class="ic-tile">'
                '<svg class="icn" aria-hidden="true" focusable="false">'
                '<use href="#i-in"/></svg></div><div><b>LinkedIn</b>'
                f'<span>{LINKEDIN_DISPLAY}</span></div></a>')
        body = re.sub(
            r'(<a href="https://github\.com/emonbudc"><div class="ic-tile">'
            r'.*?<b>GitHub</b><span>github\.com/emonbudc</span></div></a>)'
            r'(<a href="https://repdoc\.xyz">)',
            lambda m: m.group(1) + card + m.group(2), body, count=1)
    if fname == "links.html":
        row = (f'<a class="card linkrow" href="{LINKEDIN_URL}" rel="me">'
               '<div class="ic-tile"><svg class="icn" aria-hidden="true" '
               'focusable="false"><use href="#i-in"/></svg></div>'
               f'<div><b>LinkedIn</b><span>{LINKEDIN_DISPLAY}</span></div>'
               '<span class="go"><svg class="icn" aria-hidden="true" '
               'focusable="false"><use href="#i-ext"/></svg></span></a>')
        body = re.sub(
            r'(<a class="card linkrow" href="https://github\.com/emonbudc">'
            r'.*?</span></a>)'
            r'(<a class="card linkrow" href="https://github\.com/emonbudc/VidGrab">)',
            lambda m: m.group(1) + row + m.group(2), body, count=1)
    return body

def fix_a11y(fragment):
    """Bind visible <label>s with for/id, add autocomplete, and give placeholder-only fields an accessible name."""
    _auto = {"name": "name", "email": "email", "phone": "tel", "tel": "tel"}
    _used_ids = set()

    def _pair_label(m):
        lbl_txt = m.group(1)
        tag_name = m.group(2)
        attrs = m.group(3)
        nm_m = re.search(r'name="([^"]+)"', attrs)
        id_m = re.search(r'id="([^"]+)"', attrs)
        if id_m:
            fid = id_m.group(1)
        else:
            base = "f-" + re.sub(r"[^a-z0-9]+", "-", (nm_m.group(1) if nm_m else lbl_txt).lower()).strip("-")
            fid = base
            n = 2
            while fid in _used_ids:
                fid = f"{base}-{n}"
                n += 1
            _used_ids.add(fid)
            attrs = f' id="{html.escape(fid, quote=True)}"' + attrs
        if nm_m and "autocomplete=" not in attrs and nm_m.group(1).lower() in _auto:
            attrs += f' autocomplete="{_auto[nm_m.group(1).lower()]}"'
        # Remove redundant aria-label when a real visible <label for> is now bound
        attrs = re.sub(r'\s*aria-label="[^"]*"', '', attrs)
        return f'<label for="{html.escape(fid, quote=True)}">{lbl_txt}</label><{tag_name}{attrs}>'

    fragment = re.sub(
        r'<label>([^<]+)</label>\s*<(input|textarea|select)([^>]*)>',
        _pair_label,
        fragment,
    )
    bound_ids = set(re.findall(r'<label[^>]*\bfor="([^"]+)"', fragment))

    def repl(m):
        tag = m.group(0)
        if "aria-label" in tag:
            return tag
        id_m = re.search(r'id="([^"]+)"', tag)
        if id_m and id_m.group(1) in bound_ids:
            return tag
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


def seo_desc(fname, title, desc):
    """Make meta description unique and substantive (SEO/GEO entity clarity)."""
    topic = re.sub(r'\s*[—|\-]\s*Md Abdullah Al Emon.*$', '', title).strip()
    if len(desc) >= 70:
        # keep unique: prefix topic when description is generic/shared
        if topic and topic.lower() not in desc.lower() and len(topic) + len(desc) < 165:
            return f"{topic} — {desc}"
        return desc
    if fname.startswith("blog-"):
        return f"{topic} — বাংলা গাইড, Md Abdullah Al Emon (ইমন), Repdoc প্রতিষ্ঠাতা, বগুড়া।"
    if desc:
        base = desc.rstrip('.')
        if topic and topic.lower() not in base.lower():
            base = f"{topic} — {base[0].lower() + base[1:]}"
        return f"{base} — by Md Abdullah Al Emon (Emon), Repdoc founder, Bogura."
    return f"{topic} — Md Abdullah Al Emon (Emon), web & Android developer and Repdoc founder from Bogura, Bangladesh."

def apply_group_a(body, fname):
    """Group A mobile UX fixes 2026-12-22 (markup side)."""
    # UX-009: short placeholders that fit a 360px box
    body = body.replace('placeholder="Search services, projects, blog, tools…"',
                        'placeholder="Search…"')
    body = body.replace('aria-label="Search services, projects, blog, tools"',
                        'aria-label="Search"')
    body = body.replace('placeholder="Search projects, services, tools…"',
                        'placeholder="Search…"')
    # UX-006: UI strings carry data-en/data-bn so both modes are complete
    # from first paint (lang dictionary alone loads lazily in EN mode).
    body = body.replace(
        '<h2 class="hh3">LET\'S CONNECT</h2>',
        '<h2 class="hh3" data-en="LET\'S CONNECT" '
        'data-bn="যোগাযোগ করুন">LET\'S CONNECT</h2>')
    body = body.replace('<span class="bn-tx">সব</span>',
                        '<span data-en="All" data-bn="সব">All</span>')
    # source markup has bare সব (bn-tx span is added later in build)
    body = body.replace('data-filter="সব">সব</button>',
                        'data-filter="সব"><span data-en="All" '
                        'data-bn="সব">All</span></button>')
    body = body.replace('data-search-cat="সব">সব</button>',
                        'data-search-cat="সব"><span data-en="All" '
                        'data-bn="সব">All</span></button>')
    body = re.sub(r'(data-tool-cat="সব">.*?</svg>)সব(<span class="count-badge">)',
                  r'\1<span data-en="All" data-bn="সব">All</span>\2',
                  body, count=1, flags=re.S)
    _nav_labels = [("Home", "হোম"), ("Projects", "প্রজেক্ট"),
                   ("Services", "সার্ভিস"), ("Search", "খুঁজুন"),
                   ("More", "আরও")]
    # UX-007: active bottom-nav item (section for detail pages) +
    # aria-current; Search/More are buttons -> visual .on only.
    if fname == "index.html":
        _target = ("a", "/")
    elif fname.startswith("project"):
        _target = ("a", "/projects")
    elif fname.startswith("service"):
        _target = ("a", "/services")
    elif fname == "search.html":
        _target = ("button", "navSearch")
    else:
        _target = ("button", "navMore")
    def _nav(m):
        nav = m.group(0)
        for en, bn in _nav_labels:
            nav = nav.replace(f"<span>{en}</span>",
                              f'<span data-en="{en}" data-bn="{bn}">{en}</span>')
        nav = re.sub(r' class="on"(?=[\s>])', "", nav)
        nav = nav.replace(' aria-current="page"', "")
        if _target[0] == "a":
            nav = nav.replace(f'<a href="{_target[1]}"',
                              f'<a href="{_target[1]}" class="on" '
                              'aria-current="page"', 1)
        else:
            nav = nav.replace(f'<button id="{_target[1]}">',
                              f'<button id="{_target[1]}" class="on">', 1)
        return nav
    body = re.sub(r'<nav class="bottomnav">.*?</nav>', _nav, body, flags=re.S)
    # UX-003: tools shell gets the same header as every other page
    # (profile pill left, lang/dark/grid right); the tool search moves
    # into the page, above the cards. Search JS ids unchanged.
    if 'class="tools-top"' in body:
        _avatar = next(v["src"] for v in variants.values()
                       if v["kind"] == "avatar")
        _search = re.search(r'<div class="searchfield">.*?</div>', body, re.S)
        _lang = re.search(r'<div class="lang">.*?</div>', body, re.S)
        if _search and _lang:
            _head = (
                '<header class="mhead tools-head">\n'
                f' <a class="prof" href="/about"><span class="ava">'
                f'<img decoding="async" width="240" height="240" '
                f'src="{_avatar}" alt=""><i></i></span>\n'
                ' <span><b>Md Abdullah Al Emon</b><span>'
                '<svg class="icn" aria-hidden="true" focusable="false">'
                '<use href="#i-user"/></svg>View profile</span></span></a>\n'
                f' <div class="tools">{_lang.group(0)}\n'
                '  <button class="sqbtn darkBtn" aria-label="Dark mode">'
                '<svg class="icn" aria-hidden="true" focusable="false">'
                '<use href="#i-moon"/></svg></button>\n'
                '  <button class="sqbtn appsBtn" '
                'aria-label="My apps and tools">'
                '<svg class="icn" aria-hidden="true" focusable="false">'
                '<use href="#i-grid"/></svg></button>\n'
                ' </div>\n</header>')
            body = re.sub(r'<div class="tools-top">.*?\n </div>\n',
                          _head + "\n", body, count=1, flags=re.S)
            _bar = ('<div class="tools-searchbar">'
                    + _search.group(0) + "</div>\n")
            if fname == "tools.html":
                body = body.replace('<div class="cat-head">',
                                    _bar + '<div class="cat-head">', 1)
            else:
                body = body.replace('<section class="card sec-card">',
                                    _bar + '<section class="card sec-card">',
                                    1)
    # UX-006: AI page starts in English in EN mode (was Bangla body
    # until the lazy language dictionary loaded); BN via data-bn.
    if fname == "ai.html":
        _ai = [
            ('<p style="color:var(--muted)">Repdoc, BDRIS Tools, VidGrab ও '
             'সেবা সম্পর্কে জিজ্ঞেস করুন — উত্তর আসবে আমার নিজের তথ্য থেকে।</p>',
             '<p style="color:var(--muted)" data-en="Ask about Repdoc, '
             'BDRIS Tools, VidGrab and my services — answers come from my '
             'own information." data-bn="Repdoc, BDRIS Tools, VidGrab ও '
             'সেবা সম্পর্কে জিজ্ঞেস করুন — উত্তর আসবে আমার নিজের তথ্য '
             'থেকে।">Ask about Repdoc, BDRIS Tools, VidGrab and my '
             'services — answers come from my own information.</p>'),
            ('<div class="msg bot">আসসালামু আলাইকুম! আমি ইমনের তথ্য থেকে '
             'উত্তর দিই। Repdoc, BDRIS Tools, VidGrab, সেবা বা যোগাযোগ — '
             'যেকোনো প্রশ্ন করুন।</div>',
             '<div class="msg bot" data-en="Assalamu Alaikum! I answer '
             'from Emon\'s own information. Ask anything about Repdoc, '
             'BDRIS Tools, VidGrab, services or contact." data-bn="'
             'আসসালামু আলাইকুম! আমি ইমনের তথ্য থেকে উত্তর দিই। Repdoc, '
             'BDRIS Tools, VidGrab, সেবা বা যোগাযোগ — যেকোনো প্রশ্ন '
             'করুন।">Assalamu Alaikum! I answer from Emon\'s own '
             'information. Ask anything about Repdoc, BDRIS Tools, '
             'VidGrab, services or contact.</div>'),
            ('placeholder="আপনার প্রশ্ন লিখুন…"',
             'placeholder="Write your question…"'),
            ('aria-label="আপনার প্রশ্ন লিখুন"',
             'aria-label="Write your question"'),
        ]
        for _old, _new in _ai:
            body = body.replace(_old, _new, 1)
        _chips = [("Repdoc কী?", "What is Repdoc?"),
                  ("BDRIS Tools-এর দাম কত?", "How much does BDRIS Tools cost?"),
                  ("VidGrab কীভাবে পাবো?", "How do I get VidGrab?"),
                  ("যোগাযোগের উপায় কী?", "How can I contact you?"),
                  ("কী কী সেবা দেন?", "What services do you offer?"),
                  ("আপনি কোথায় কাজ করেন?", "Where do you work?")]
        for _bn, _en in _chips:
            body = body.replace(
                f'data-ask="{_bn}">{_bn}</button>',
                f'data-ask="{_bn}" data-en="{_en}" '
                f'data-bn="{_bn}">{_en}</button>', 1)
    return body

def page_html(fname, title, cls, shell_idx, desc, main, is_bn=False, pretranslated_body=None):
    if not is_bn and fname in MU.EN_SEO_OVERRIDES:
        title, desc = MU.EN_SEO_OVERRIDES[fname]
    if is_bn and fname in MU.BN_PAGES:
        title, desc, _bn_kw = MU.BN_PAGES[fname]
    else:
        _bn_kw = None
        desc = seo_desc(fname, title, desc).replace("support@repdoc.xyz", CONTACT_EMAIL)
    if fname.startswith("resource-") and "— Md Abdullah Al Emon" in title:
        title = title.replace("— Md Abdullah Al Emon", "(Resource) — Md Abdullah Al Emon")
    is_home = fname == "index.html"
    en_url = "https://udcemon.me/" if is_home else f"https://udcemon.me/{fname[:-5]}"
    bn_url = "https://udcemon.me/bn/" if is_home else f"https://udcemon.me/bn/{fname[:-5]}"
    canon = bn_url if is_bn else en_url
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
    body = fix_headings(fix_a11y(fix_imgs(shell[0]) + fix_imgs(main, eager_hero=True) + fix_imgs(shell[1])))
    body = apply_social(body, fname)
    body = apply_group_a(body, fname)
    # Built With tiles: official logo + name (text-only where no logo)
    def _logo_tile(m):
        label = m.group(1)
        return f'<div>{_tech_img(label, 34)}<span>{label}</span></div>'
    body = re.sub(r'(<section class="logos">)(.*?)(</section>)',
                  lambda m: m.group(1) + re.sub(r'<div>([^<]+)</div>',
                                                _logo_tile, m.group(2))
                  + m.group(3), body, flags=re.S)
    if fname == "about.html":
        # Tech Stack chips were text-only (owner 2026-12-22): prepend an
        # existing sprite icon per chip, chosen by chip/group meaning.
        _grp_icon = {"Languages": "code", "Frontend": "layout",
                     "Backend": "server", "Databases": "db",
                     "Android": "phone2", "Browser Extensions": "puzzle",
                     "Design": "layers", "Animation": "zap",
                     "AI Workflows": "bot", "SEO &amp; Content": "search"}
        _chip_icon = {"PHP": "code", "JavaScript": "braces", "Kotlin": "phone2",
                      "HTML": "layout", "CSS": "layout", "Python": "cpu",
                      "SQL": "db", "Shell": "wrench", "Bash": "wrench",
                      "MySQL": "db", "SQLite": "db", "Chrome APIs": "puzzle",
                      "GSAP": "zap", "Motion": "zap", "Three.js": "cpu",
                      "Remotion": "yt", "AI Agents": "bot",
                      "Bangla SEO": "search", "Schema": "braces",
                      "Sitemaps": "map", "Search Console": "chart"}
        def _stack_icons(m):
            grp, inner = m.group(1), m.group(2)
            def _chip(cm):
                label = cm.group(1)
                img = _tech_img(label, 15)
                if img:
                    return f'<span class="skill-chip">{img}{label}</span>'
                icon = _chip_icon.get(label, _grp_icon.get(grp, "code"))
                return (f'<span class="skill-chip"><svg class="icn" '
                        f'aria-hidden="true" focusable="false">'
                        f'<use href="#i-{icon}"/></svg>{label}</span>')
            inner = re.sub(r'<span class="skill-chip">([^<]+)</span>',
                           _chip, inner)
            return f'<div class="stack-group"><h3>{grp}</h3>{inner}</div>'
        body = re.sub(r'<div class="stack-group"><h3>([^<]+)</h3>'
                      r'(<div class="chiprow">.*?</div>)</div>',
                      _stack_icons, body, flags=re.S)
    # EN pages with only a Bengali name or two (e.g. মনের গল্পঘর on projects)
    # must not download the 135KB Anek Bangla subset; system font for those
    # runs. Genuinely Bengali pages (resources/blog) keep Anek.
    _bn_runs = re.findall(r'[\u0980-\u09FF]+', re.sub(r'data-bn="[^"]*"', '', body))
    if 0 < len(_bn_runs) <= 8:
        _parts = re.split(r'(<[^>]*>)', body)
        for _i, _p in enumerate(_parts):
            if not _p.startswith('<'):
                _parts[_i] = re.sub(r'([\u0980-\u09FF][\u0980-\u09FF ]*[\u0980-\u09FF]|[\u0980-\u09FF])',
                                    r'<span class="bn-tx">\1</span>', _p)
        body = ''.join(_parts)
    # tools shell: brand text hidden on mobile -> link-name; footer h4 skips
    # a level after h2 on this page -> heading-order
    body = body.replace('<a class="brand" href="index.html">',
                        '<a class="brand" href="index.html" aria-label="Emon Tools — home">')
    if fname == "tools.html":
        _fi = body.find('<footer')
        if _fi >= 0:
            _foot = body[_fi:]
            _foot = _foot.replace('<h4>', '<h3 class="hh4">').replace('</h4>', '</h3>')
            _foot = _foot.replace('<h5>', '<h4 class="hh5">').replace('</h5>', '</h4>')
            body = body[:_fi] + _foot
    if is_home:
        # lab hero: swap bg to static icon layer, add owner cutout in front
        body = body.replace(
            'srcset="/assets/img/hero-800.webp 800w, /assets/img/hero-1600.webp 1600w"',
            f'srcset="{LAB_BG[0][0]} 800w, {LAB_BG[1][0]} 1280w"', 1)
        body = body.replace('class="bg" src="/assets/img/hero-1600.webp"',
                            f'class="bg" src="{LAB_BG[1][0]}"', 1)
        _layer = (f'<div class="lab-person-wrap" aria-hidden="true">'
                  f'<img class="lab-person" src="{LAB_CUT[1][0]}" '
                  f'srcset="{LAB_CUT[0][0]} 400w, {LAB_CUT[1][0]} 800w" '
                  f'sizes="(max-width:720px) 45vw, 340px" width="{LAB_CUT_W}" height="{LAB_CUT_H}" '
                  f'alt="" fetchpriority="high" decoding="async">'
                  f'<div class="lab-dust"></div></div>'
                  f'<img class="lab-fg" src="{LAB_FG[1][0]}" '
                  f'srcset="{LAB_FG[0][0]} 800w, {LAB_FG[1][0]} 1280w" '
                  f'sizes="(max-width:720px) 100vw, 1100px" width="1280" height="549" '
                  f'alt="" aria-hidden="true" fetchpriority="low" decoding="async">'
                  # mobile-only floating icon tiles (CSS hides them on desktop);
                  # placed in empty corners, never on the face/body
                  '<span class="m-hero-ic m-ic-code" aria-hidden="true">'
                  '<svg class="icn"><use href="#i-code"/></svg></span>'
                  '<span class="m-hero-ic m-ic-braces" aria-hidden="true">'
                  '<svg class="icn"><use href="#i-braces"/></svg></span>'
                  '<span class="m-hero-ic m-ic-github" aria-hidden="true">'
                  '<svg class="icn"><use href="#i-github"/></svg></span>')
        body = body.replace('<div class="shade"></div>', '<div class="shade"></div>' + _layer, 1)
        # CTA icons (2026-12-21): Contact = mail, View My Work = briefcase
        body = body.replace('<a class="btn btn-green" href="contact.html"><svg class="icn" aria-hidden="true" focusable="false"><use href="#i-phone"/></svg>',
                            '<a class="btn btn-green" href="/contact"><svg class="icn" aria-hidden="true" focusable="false"><use href="#i-mail"/></svg>', 1)
        body = body.replace('<a class="btn btn-ghost" href="projects.html"><svg class="icn" aria-hidden="true" focusable="false"><use href="#i-msg"/></svg>',
                            '<a class="btn btn-ghost" href="/projects"><svg class="icn" aria-hidden="true" focusable="false"><use href="#i-brief"/></svg>', 1)
    # micro-decoration trim (2026-12-21): no waving emoji in the greeting
    # project cards (static /projects): same real logos as Featured
    for _t, _l in (("Repdoc", "logo-repdoc.webp"), ("VidGrab", "logo-vidgrab.webp"),
                   ("BDRIS PDF Download", "logo-bdris-pdf.webp")):
        body = re.sub(
            r'<div class="pic"><svg[^>]*>.*?</svg></div>(<h2 class="hh3"><a href="/project-[a-z-]+">'
            + re.escape(_t) + r'</a>)',
            r'<div class="pic"><img src="/assets/img/' + _l + r'" alt="' + _t
            + r' logo" height="44" loading="lazy" decoding="async"></div>\1',
            body, count=1)
    body = body.replace("Assalamu Alaikum 👋", "Assalamu Alaikum")
    body = body.replace("<main>", '<main id="main-content" tabindex="-1">', 1)
    body = re.sub(r'href="index\.html(#[^"]*)?"', lambda m: 'href="/' + (m.group(1) or "") + '"', body)
    body = re.sub(r'href="([a-z0-9-]+)\.html(#[^"]*)?"',
                  lambda m: 'href="/' + m.group(1) + (m.group(2) or "") + '"', body)
    body = MU.transform_body(body, fname)
    if pretranslated_body is not None:
        body = pretranslated_body
    if is_bn:
        # Mark Bangla toggle active in static /bn/ HTML & route sibling bilingual links to /bn/
        body = body.replace('<button class="on" data-lang="en">EN</button><button data-lang="bn">',
                            '<button data-lang="en">EN</button><button class="on" data-lang="bn">')
        for _bf in MU.BN_PAGES:
            _bslug = _bf[:-5]
            if _bf == "index.html":
                body = body.replace('href="/"', 'href="/bn/"')
            else:
                body = body.replace(f'href="/{_bslug}"', f'href="/bn/{_bslug}"')
    preload = (f'<link rel="preload" as="image" href="{LAB_BG[1][0]}" '
               f'imagesrcset="{LAB_BG[0][0]} 800w, {LAB_BG[1][0]} 1280w" '
               'imagesizes="(max-width:720px) 100vw, 1100px" fetchpriority="high">'
               f'<link rel="preload" as="image" href="{LAB_CUT[1][0]}" '
               f'imagesrcset="{LAB_CUT[0][0]} 400w, {LAB_CUT[1][0]} 800w" '
               'imagesizes="(max-width:720px) 45vw, 340px" fetchpriority="high">') if is_home else ""
    intro = f"<script>{intro_script}</script>" if is_home else \
        "<script>try{var l=localStorage.getItem('emon-lang');if(l==='bn'||l==='en')document.documentElement.lang=l}catch(e){}</script>"
    html_lang = "bn" if is_bn else "en"
    og_loc = "bn_BD" if is_bn else "en_US"
    og_alt = "en_US" if is_bn else "bn_BD"
    kw_str = _bn_kw if _bn_kw else page_keywords(fname, title)
    robots_val = "noindex, follow" if (fname.startswith("resource-") or fname == "404.html") else "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1"
    hreflang_tags = ""
    if fname in MU.BN_PAGES:
        hreflang_tags = (
            f'\n<link rel="alternate" hreflang="en" href="{en_url}">'
            f'\n<link rel="alternate" hreflang="bn-BD" href="{bn_url}">'
            f'\n<link rel="alternate" hreflang="x-default" href="{en_url}">'
        )
    font_preload = '<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/AnekBangla-bengali.woff2" crossorigin>' if is_bn else '<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/DMSans-latin.woff2" crossorigin>'
    ld_block = MU.build_json_ld(fname, title, desc, canon, is_bn=is_bn) if fname != "404.html" else ""
    bn_intro = "<script>document.documentElement.lang='bn';try{localStorage.setItem('emon-lang','bn')}catch(e){}</script>" if is_bn else intro
    body = body.replace('<svg class="icn">', '<svg class="icn" aria-hidden="true" focusable="false">')
    if '<main>' in body:
        body = body.replace('<main>', '<main id="main" tabindex="-1">', 1)
    elif '<main ' in body and 'id="main"' not in body:
        body = body.replace('<main ', '<main id="main" tabindex="-1" ', 1)
    skip_label = "মূল কনটেন্টে যান" if is_bn else "Skip to main content"
    skip_html = (
        f'<a class="skip-link" href="#main">{skip_label}</a>'
        '<div id="routeAnnouncer" class="sr-only" aria-live="polite" aria-atomic="true"></div>'
    )
    if 'class="skip-link"' not in body:
        body = skip_html + body
    return f"""<!DOCTYPE html>
<html lang="{html_lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
<meta name="robots" content="{robots_val}">
<meta name="keywords" content="{html.escape(kw_str, quote=True)}">
<meta name="author" content="Md Abdullah Al Emon"><meta name="publisher" content="Md Abdullah Al Emon">
<meta property="og:locale" content="{og_loc}"><meta property="og:locale:alternate" content="{og_alt}">
<link rel="canonical" href="{canon}">{hreflang_tags}
<meta property="og:type" content="website"><meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="https://udcemon.me/assets/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title, quote=True)}">
<meta name="twitter:description" content="{html.escape(desc, quote=True)}">
<meta name="twitter:image" content="https://udcemon.me/assets/og-image.jpg">
<meta name="twitter:image:alt" content="Md Abdullah Al Emon — Web & Android Developer">
<meta name="theme-color" content="#0058e6">
<meta property="og:site_name" content="Md Abdullah Al Emon"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Md Abdullah Al Emon — Web & Android Developer">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="ard" type="application/json" href="/.well-known/ard.json">
{font_preload}
{preload}<link rel="stylesheet" href="{css_url}">
{bn_intro}{ld_block}
<script>(function(){{var u="{lang_url}";function load(){{var s=document.createElement("script");s.src=u;s.onload=function(){{if(document.documentElement.lang==="bn"&&window.__I18N)window.__I18N.apply(true)}};document.head.appendChild(s)}}
try{{if(localStorage.getItem("emon-lang")==="bn"){{document.write('<script src="'+u+'"><\/script>')}}else{{var done=false;function once(){{if(done)return;done=true;load()}}document.addEventListener("pointerdown",once,{{once:true,passive:true}});document.addEventListener("keydown",once,{{once:true}})}}}}catch(e){{load()}}}})();</script><script defer src="{init_url}"></script><script defer src="{router_url}"></script>
</head><body class="{html.escape(cls, quote=True)}">{body}</body></html>
"""

# remove stale generated pages (keep assets, robots, llms, og, favicon)
for f in os.listdir(SITE):
    if f.endswith(".html"):
        os.remove(os.path.join(SITE, f))
total = 0
written_en = []
bn_body_sources = {}
for fname, p in PAGES.items():
    slug = fname[:-5]
    if slug in MU.REMOVED_SLUGS:
        continue
    title, cls, shell_idx, desc, main = p[0], p[1], p[2], p[3], p[4]
    out = page_html(fname, title, cls, shell_idx, desc, main)
    open(os.path.join(SITE, fname), "w", encoding="utf-8").write(out)
    written_en.append(fname)
    total += len(out.encode())
    if fname in MU.BN_PAGES:
        bm = re.search(r'<body[^>]*>(.*)</body>', out, re.S)
        if bm:
            bn_body_sources[fname] = bm.group(1)

# Generate static crawlable Bangla /bn/ pages using repo's own lang_js dictionary
BN_DIR = os.path.join(SITE, "bn")
if os.path.exists(BN_DIR):
    shutil.rmtree(BN_DIR)
os.makedirs(BN_DIR, exist_ok=True)
open("/tmp/udc-lang.js", "w", encoding="utf-8").write(lang_js)
open("/tmp/udc-bn-in.json", "w", encoding="utf-8").write(json.dumps(bn_body_sources, ensure_ascii=False))
subprocess.run(["node", os.path.join(ROOT, "tools", "bn_translate.js"), "/tmp/udc-lang.js", "/tmp/udc-bn-in.json", "/tmp/udc-bn-out.json"], check=True)
bn_translated = json.load(open("/tmp/udc-bn-out.json", encoding="utf-8"))
for fname, bn_body in bn_translated.items():
    p = PAGES[fname]
    title, cls, shell_idx, desc, main = p[0], p[1], p[2], p[3], p[4]
    out_bn = page_html(fname, title, cls, shell_idx, desc, main, is_bn=True, pretranslated_body=bn_body)
    open(os.path.join(BN_DIR, fname), "w", encoding="utf-8").write(out_bn)
    total += len(out_bn.encode())
print(f"wrote {len(written_en)} EN pages + {len(bn_translated)} BN pages, total {total} bytes, index {os.path.getsize(os.path.join(SITE,'index.html'))}")

# UX-004: real 404 page (was soft-404: every unknown URL served the
# homepage with status 200). Same shell/header/footer, bilingual,
# noindex, not in the sitemap. Cloudflare Pages serves /404.html
# with a 404 status for unmatched paths.
_404_main = (
    '<section class="page-head"><div class="ph-row">'
    '<div class="ic-tile"><svg class="icn" aria-hidden="true" '
    'focusable="false"><use href="#i-search"/></svg></div>'
    '<h1 data-en="Page not found" data-bn="পেজটি পাওয়া যায়নি">'
    'Page not found</h1></div>'
    '<p class="ph-intro" data-en="The page you are looking for does '
    'not exist or has moved. Try search, or go back home." '
    'data-bn="আপনি যে পেজটি খুঁজছেন সেটি নেই বা সরে গেছে। সার্চ করে '
    'দেখুন, অথবা হোমে ফিরে যান।">The page you are looking for does '
    'not exist or has moved. Try search, or go back home.</p></section>'
    '<section class="card sec-card"><div class="btn-row">'
    '<a class="btn btn-green" href="/"><span data-en="Go home" '
    'data-bn="হোমে যান">Go home</span></a>'
    '<a class="btn btn-ghost" href="/search"><span data-en="Search" '
    'data-bn="খুঁজুন">Search</span></a>'
    '<a class="btn btn-ghost" href="/contact"><span data-en="Contact" '
    'data-bn="যোগাযোগ">Contact</span></a>'
    '</div></section>')
_404 = page_html("404.html", "Page not found — Md Abdullah Al Emon",
                 PAGES["about.html"][1], PAGES["about.html"][2],
                 "This page does not exist on udcemon.me.", _404_main)
_404 = _404.replace(
    '<meta name="robots" content="index, follow, max-image-preview:large, '
    'max-snippet:-1, max-video-preview:-1">',
    '<meta name="robots" content="noindex, follow">')
open(os.path.join(SITE, "404.html"), "w", encoding="utf-8").write(_404)
print("wrote 404.html", len(_404.encode()))

# Clean sitemap.xml with lastmod, hreflang alternates, excluding thin resource-* stubs & removed private pages
sm_entries = []
for f in sorted(written_en):
    if f.startswith("resource-"):
        continue
    en_u = "https://udcemon.me/" if f == "index.html" else f"https://udcemon.me/{f[:-5]}"
    if f in MU.BN_PAGES:
        bn_u = "https://udcemon.me/bn/" if f == "index.html" else f"https://udcemon.me/bn/{f[:-5]}"
        links = (
            f'\n  <xhtml:link rel="alternate" hreflang="en" href="{en_u}"/>'
            f'\n  <xhtml:link rel="alternate" hreflang="bn-BD" href="{bn_u}"/>'
            f'\n  <xhtml:link rel="alternate" hreflang="x-default" href="{en_u}"/>'
        )
        sm_entries.append(f"<url><loc>{en_u}</loc><lastmod>{MU.LASTMOD}</lastmod>{links}\n</url>")
        sm_entries.append(f"<url><loc>{bn_u}</loc><lastmod>{MU.LASTMOD}</lastmod>{links}\n</url>")
    else:
        sm_entries.append(f"<url><loc>{en_u}</loc><lastmod>{MU.LASTMOD}</lastmod></url>")

sm = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
    'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    + "\n".join(sm_entries)
    + "\n</urlset>\n"
)
open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write(sm)
print(f"wrote sitemap.xml with {len(sm_entries)} high-value URLs")

open(os.path.join(SITE, "_headers"), "w").write("""/*
  X-Robots-Tag: index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1
  Cache-Control: public, max-age=0, must-revalidate
  Link: </.well-known/ard.json>; rel="ard"
/assets/*
  Cache-Control: public, max-age=31536000, immutable
""")
# UX-004: unknown URLs get the real 404 page + status, not soft-404.
# All 334 sitemap pages are real HTML files, so no SPA fallback needed.
_redir_lines = [
    "/project-private-br-dataset /projects 301",
    "/project-arif-vai-account-report /projects 301",
    "/project-unpaid-amount-script /projects 301",
    "/project-homepage-redesign-preview /projects 301",
    "/project-this-portfolio-preview /projects 301",
    "/experience-dataset-maintainer-private-br-dataset /experience 301",
    "/bn /bn/ 301",
    "/* /404.html 404",
]
open(os.path.join(SITE, "_redirects"), "w", encoding="utf-8").write("\n".join(_redir_lines) + "\n")
# ARD manifest (Agentic Browsing check): empty entries[] fails validation;
# each entry needs domain-anchored urn:air id, one delivery mode (url),
# and 2-5 representativeQueries.
os.makedirs(os.path.join(SITE, ".well-known"), exist_ok=True)
_ard = {
    "specVersion": "0.91",
    "entries": [
        {
            "identifier": "urn:air:udcemon.me:docs:llms-txt",
            "displayName": "Md Abdullah Al Emon — Site Overview (llms.txt)",
            "type": "text/markdown",
            "url": "https://udcemon.me/llms.txt",
            "representativeQueries": [
                "Who is Md Abdullah Al Emon and what does he build?",
                "What tools has he made for union parishad and UDC operators?",
                "How can I contact Md Abdullah Al Emon for a project?",
            ],
        },
        {
            "identifier": "urn:air:udcemon.me:docs:sitemap",
            "displayName": "Md Abdullah Al Emon — Sitemap",
            "type": "application/xml",
            "url": "https://udcemon.me/sitemap.xml",
            "representativeQueries": [
                "What pages does udcemon.me have?",
                "Where are his projects and resources listed?",
            ],
        },
    ],
}
open(os.path.join(SITE, ".well-known", "ard.json"), "w").write(json.dumps(_ard, indent=2) + "\n")
open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8").write(
    "User-agent: *\nAllow: /\n\n"
    "User-agent: Googlebot\nAllow: /\n\n"
    "User-agent: Bingbot\nAllow: /\n\n"
    "User-agent: OAI-SearchBot\nAllow: /\n\n"
    "User-agent: GPTBot\nAllow: /\n\n"
    "User-agent: ClaudeBot\nAllow: /\n\n"
    "User-agent: PerplexityBot\nAllow: /\n\n"
    "Sitemap: https://udcemon.me/sitemap.xml\n"
)
# NOTE: no Agentmap line in robots.txt — Lighthouse SEO robots-txt audit
# flags it as an unknown directive; ARD discovery is via <link rel="ard">
# in every head + Link header in _headers instead.
# llms.txt identity lines follow the same constants (2026-12-21): email
# always; LinkedIn line only once LINKEDIN_URL is the real profile.
_llms_path = os.path.join(SITE, "llms.txt")
if os.path.exists(_llms_path):
    _llms = open(_llms_path, encoding="utf-8").read()
    _llms = _llms.replace("support@repdoc.xyz", CONTACT_EMAIL)
    _llms = re.sub(r"(?m)^- LinkedIn:.*\n", "", _llms)
    if LINKEDIN_READY:
        _llms = _llms.replace(
            "- Facebook: https://www.facebook.com/emon.baluahaat\n",
            "- Facebook: https://www.facebook.com/emon.baluahaat\n"
            f"- LinkedIn: {LINKEDIN_URL}\n", 1)
    if "https://udcemon.me/bn/" not in _llms:
        _llms += (
            "\n## Bangla Pages (বাংলা সংস্করণ)\n\n"
            "- [হোম (Bangla Home)](https://udcemon.me/bn/)\n"
            "- [প্রজেক্টসমূহ (Bangla Projects)](https://udcemon.me/bn/projects)\n"
            "- [সার্ভিসসমূহ (Bangla Services)](https://udcemon.me/bn/services)\n"
            "- [Repdoc (বাংলা প্রত্যয়ন ও ডকুমেন্ট প্ল্যাটফর্ম)](https://udcemon.me/bn/project-repdoc)\n"
            "- [BDRIS Tools (জন্ম নিবন্ধন সহায়ক টুলস)](https://udcemon.me/bn/project-bdris-tools)\n"
            "- [১-অন-১ পরামর্শ (Bangla Consultation)](https://udcemon.me/bn/consultation)\n"
            "- [যোগাযোগ (WhatsApp 01336710020)](https://udcemon.me/bn/contact)\n"
        )
    open(_llms_path, "w", encoding="utf-8").write(_llms)
print("done")
