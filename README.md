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
