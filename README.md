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
