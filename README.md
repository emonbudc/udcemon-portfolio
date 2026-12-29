# udcemon.me — Portfolio of Md Abdullah Al Emon

Personal portfolio of **Md Abdullah Al Emon** — Founder of [Repdoc](https://repdoc.xyz) and Entrepreneur at Balua Union Parishad, Bogura, Bangladesh.

🌐 Live: **https://udcemon.me**

## About

I build practical Bengali digital tools for Union Parishad operators and everyday citizens — birth registration helpers, document generators, PDF tools, and Android apps.

- **Repdoc** (repdoc.xyz) — Bengali document-template and operator tools platform, founded 23 January 2024
- **UDC Keyboard** — Bangla Android keyboard with offline translation
- **VidGrab** — Android video and audio downloader

## Tech Stack

- HTML / CSS / Vanilla JavaScript
- Three.js (particle wave hero)
- GSAP ScrollTrigger
- Anek Bangla typography
- Static site, no build step required for deployment

## Structure

```
site/          Deployable static site (Cloudflare Pages root)
src/           Source files
tools/         Build scripts
```

Pages: `index.html`, `projects.html`, `contact.html` — plus generated static pages with individual title, meta, and canonical URLs.

## Build

```bash
python3 tools/build.py
```

Regenerates `site/` from `src/legacy-index.html`: one static HTML file per page, shared hashed CSS/JS in `site/assets/`, WebP images, and an SPA router for in-app navigation. Requires Node.js (esbuild via npx for minification).

## Deploy

Push to `main` deploys automatically via Cloudflare Pages Git integration (build output: `site/`), custom domain `udcemon.me`.

Fallback: `.github/workflows/deploy.yml` (wrangler-action) with repo secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.

## Design

Editorial maroon/cream palette, 90% neutral with ~10% maroon accent:

| Role | Colour |
|---|---|
| Background | `#fff7ea` |
| Surface | `#ffffff` |
| Ink | `#111111` |
| Maroon primary | `#7f1d1d` |
| Maroon deep | `#5f1212` |

Contrast AA: maroon on cream 9.42:1, white on maroon 10.02:1.

## Contact

- Email: emonbaluahat@gmail.com
- LinkedIn: https://www.linkedin.com/in/emon-repdoc
- GitHub: https://github.com/emonbudc
- Facebook: https://facebook.com/emon.baluahaat

---

Bogura, Bangladesh
