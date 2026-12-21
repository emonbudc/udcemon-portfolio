# udcemon.me — মোঃ আব্দুল্লাহ আল ইমনের পোর্টফলিও

Static site for Cloudflare Pages. No build step: deploy the `site/` folder.

- Stack: HTML/CSS/vanilla JS + Three.js (particle wave) + GSAP ScrollTrigger
- Pages: `index.html`, `projects.html`, `contact.html`
- Approved design: editorial red/cream, Anek Bangla, logo B (three bars + red dot), VidGrab featured
- Deploy: Cloudflare Pages → connect repo or direct upload of `site/`, custom domain `udcemon.me`

## Deploy (2026-12-21)
Push to `main` = deploy. Site root for Pages is `site/` (preview-identical build).
Preferred: Cloudflare Pages Git integration connected to this repo (build output `site`).
Fallback: `.github/workflows/deploy.yml` (wrangler-action) needs repo secrets
`CLOUDFLARE_API_TOKEN` (Pages Edit) + `CLOUDFLARE_ACCOUNT_ID`, set once by owner.

## Build (2026-12-21 PageSpeed pass)
Source of truth: `src/legacy-index.html` (single-file build, 334 pages).
Regenerate `site/` with `python3 tools/build.py` (needs node; esbuild via npx
for minify). Output: one static HTML per page with own title/meta/canonical,
shared hashed CSS/JS in `site/assets/` (immutable cache), images as WebP
files, SPA router fetching page HTML on in-app navigation.
Edit content in the legacy source, rebuild, commit both.

## LinkedIn + contact email (2026-12-21)
Portfolio contact email is `emonbaluahat@gmail.com` (constant
`CONTACT_EMAIL` in `tools/build.py`; Repdoc support mail unchanged).
LinkedIn profile: https://www.linkedin.com/in/emon-repdoc (constant
`LINKEDIN_URL` in `tools/build.py`). Placements: sidebar/footer
socials, About socials, Contact card, Links card, homepage connect
row, footer GET IN TOUCH, plus schema `sameAs` and `llms.txt`.

## Colour palette — Maroon (খয়েরী, owner approved 2026-12-21)
Reference only, not shown on the live site. 90% neutral, maroon accent ~10%.
- Background cream `#fff7ea`, surface `#ffffff`, ink `#111111`/text `#1a1a1a`, muted `#5b5550`
- Maroon primary `#7f1d1d`, deep `#5f1212`, light accent `#991b1b`, tint `#f7ecec` (desaturated, never pink)
- Dark-mode maroon `#d98c7a`/`#c98a7d`; icons full black, static; hero clean fade, no noise
- Do not use bright reds (`#d92323`/`#ff5252`/`#ff8a80`) or pink/salmon wash. External brand colours stay.
- Contrast AA: maroon on cream 9.42:1, white on maroon 10.02:1.
- Full reference: `~/workspace/design-system/udcemon-palette.md`
