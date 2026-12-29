# Changelog — udcemon.me SEO/GEO & UI/UX Transformation (2026-12-29)

## P0 — Search Visibility, Indexing & Bilingual Bangladesh SEO/GEO
- **Dedicated Crawlable Bangla Pages (`site/bn/*.html`)**: Added build-time static Bangla HTML generation (`tools/bn_translate.js` + `tools/mission_upgrade.py`) producing 24 crawlable `/bn/` pages (`<html lang="bn">`, `og:locale="bn_BD"`, Bangla `<title>`, `<meta name="description">`, Bangla/English/Banglish keywords, and pre-translated Bangla DOM content).
- **Bidirectional `hreflang` & Canonicals**: Added `<link rel="alternate" hreflang="en">`, `hreflang="bn-BD"`, and `hreflang="x-default"` across all 24 EN ↔ BN page pairs in both HTML `<head>` and `site/sitemap.xml`.
- **Clean Sitemap & Crawl Budget Optimization**: Rebuilt `site/sitemap.xml` with 218 high-value URLs, `<lastmod>2026-12-29</lastmod>`, and `xhtml:link` alternates. Excluded 134 thin `resource-*` stub pages from the sitemap and marked them `noindex, follow` (while keeping `/resources` indexable) and removed 6 private/preview pages.
- **Crawler & AI Search Discovery**: Updated `site/robots.txt` to explicitly welcome `Googlebot`, `Bingbot`, `OAI-SearchBot`, `GPTBot`, `ClaudeBot`, and `PerplexityBot` with standard syntax; expanded `site/llms.txt` with `/bn/` Bangla routes.
- **Rich Structured Data (JSON-LD)**: Added `Person` (with `https://about.me/alemonbalua` added to `sameAs`), `WebSite` (`SearchAction`), `ProfessionalService` (Bogura / Bangladesh), `SoftwareApplication` (flagship products), `Service` (service pages), and `BreadcrumbList` (all subpages).
- **Problem-Intent Metadata**: Updated English and Bangla `<title>` and `<meta name="description">` on core pages to target Bangladesh search intent (`UDC`, `BDRIS Tools`, `জন্ম নিবন্ধন`, `প্রত্যয়ন পত্র`, `Repdoc`, `Bogura`).

## P1 — Business, Conversion & Portfolio Curation
- **WhatsApp CTAs & Contact Links**: Fixed capitalization in the closing CTA (`"Message on WhatsApp."`), added a primary WhatsApp CTA button (`https://wa.me/8801336710020`) on the homepage and flagship project pages, and converted footer `"WhatsApp support via Repdoc"` plain text into a clickable `https://wa.me/8801336710020` link.
- **Curated `/projects` Portfolio**: Partitioned `/projects` into three clear sections (`Flagship Products`, `BDRIS & Union Parishad Desk Tools`, `Platform Systems & Engineering Utilities`) with consistent product logos (`logo-repdoc.webp`, `logo-vidgrab.webp`, `logo-bdris-pdf.webp`).
- **Removed/Redirected Sensitive & Preview Projects**: Removed `project-private-br-dataset`, `project-arif-vai-account-report`, `project-unpaid-amount-script`, `project-homepage-redesign-preview`, `project-this-portfolio-preview`, and `experience-dataset-maintainer-private-br-dataset` from public HTML, search index (`init.js`), and sitemap, and added `301` redirects in `site/_redirects`.
- **Enriched Flagship Case Studies**: Upgraded `/project-repdoc`, `/project-bdris-tools`, `/project-vidgrab`, and `/project-bdris-pdf-download` with real product logos, balanced 2×2 metadata grids, verified `Problem Solved` / `How Operators Use It` / `Verified Scope` sections (strictly grounded in repository facts, zero fabricated metrics/testimonials), and direct WhatsApp CTAs.
- **Copy Polish**: Tightened duplicate Facebook CTA phrasing (`"Product updates, operator tips, and new tool releases — shared regularly in Bangla."`).

## P2 — Technical SEO & HyperOS 4 + iOS-Inspired UI/UX Redesign
- **Heading Hierarchy**: Replaced sidebar `<h2>Md Abdullah Al Emon</h2>`, tools sidebar `<h3>Categories</h3>` / `<h3>Need a desk tool?</h3>`, popover `<h5>`, and footer `<h4>` headings with semantic `<p class="hh*">` styling so `<h1>` is the first heading on all 353 HTML files.
- **Zero `.html` Redirect Chains**: Cleaned all `.html` internal links inside `init.js` (`SITE_INDEX`, dynamic homepage cards) and HTML pages so all links point directly to clean canonical URLs.
- **Complete Social Metadata**: Added explicit `twitter:title`, `twitter:description`, `twitter:image`, and `twitter:image:alt` tags across all 353 HTML files.
- **Layout & Overlap Fixes**: Added `padding-bottom: 128px` + `scroll-padding-bottom: 112px` for floating bottom-nav clearance; switched `.grid3` to 2 columns at `1025px–1379px` inside the sidebar layout to eliminate service/experience card right-edge clipping; stacked `.exp` badges above titles; tightened hero bottom spacing; labeled all `/about` social icons, removed the duplicate self-link, and adjusted portrait framing (`object-position: center 14%`).
- **HyperOS 4 + iOS Visual Language**: Layered frosted glassmorphism (`backdrop-filter: blur(16px–22px) saturate(155%–180%)`), specular inner top highlights, warm maroon-tinted ambient depth shadows (light + dark modes), frosted floating glass dock, spring-curve transitions, and pointer-responsive 3D card micro-tilt (respecting `prefers-reduced-motion`).

## Approved HyperOS 4 Soft Light Glass Theme Update
- Applied full HyperOS 4 Soft Light Glass blue visual skin across all 17 homepage sections (light `#F2F6FC` / `#0A66FF` and dark `#080D1A` / `#3B8BFF`).
- Applied SF Pro (iOS 15.5) + Kohinoor Bangla / Bangla Sangam MN / Hind Siliguri font stack for English and Bengali text.
- Styled all UI, stat, service, experience, focus, interest, social, and dock icons as consistent original iOS-style squircle badges while preserving the original site logo and product logos untouched.
- Migrated remaining `#noteGrid` maroon gradients in `init.js` to HyperOS 4 blue gradients.
