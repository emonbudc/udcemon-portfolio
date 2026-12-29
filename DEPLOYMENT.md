# Deployment & Post-Launch Indexing Guide (`udcemon.me`)

## 1. Deploy to Cloudflare Pages
1. Extract this ZIP and replace the files in your `emonbudc/udcemon-portfolio` repository (or commit directly to `main`).
2. Confirm Cloudflare Pages build settings:
   - **Build output directory**: `site`
   - **Build command**: *(none required — `site/` is pre-built and ready to deploy; to rebuild anytime, run `python3 tools/build.py`)*
3. Verify live URLs after deploy:
   - `https://udcemon.me/` and `https://udcemon.me/bn/`
   - `https://udcemon.me/projects` and `https://udcemon.me/bn/projects`
   - `https://udcemon.me/project-repdoc` and `https://udcemon.me/bn/project-repdoc`
   - `https://udcemon.me/robots.txt`, `https://udcemon.me/sitemap.xml`, `https://udcemon.me/llms.txt`
   - Confirm `https://udcemon.me/project-private-br-dataset` returns `301` -> `/projects`.

## 2. Immediate Indexing Actions (P0 — Do Within 24 Hours)
1. **Google Search Console**:
   - Verify `udcemon.me` (and `repdoc.xyz` / `tools.repdoc.xyz`) via DNS TXT record in Cloudflare.
   - Submit `https://udcemon.me/sitemap.xml`.
   - Use **URL Inspection → Request Indexing** on: `/`, `/bn/`, `/projects`, `/bn/projects`, `/services`, `/bn/services`, `/project-repdoc`, `/bn/project-repdoc`, `/project-bdris-tools`, `/bn/project-bdris-tools`.
2. **Bing Webmaster Tools & IndexNow**:
   - Import your verified GSC property into Bing Webmaster Tools (feeds Bing and several AI search engines) and submit `sitemap.xml`.
3. **Entity Cross-Linking**:
   - Add a direct link to `https://udcemon.me/` on your already-indexed [about.me/alemonbalua](https://about.me/alemonbalua), [devbari.rf.gd](https://devbari.rf.gd/about.php), GitHub profile (`github.com/emonbudc`), LinkedIn (`linkedin.com/in/emon-repdoc`), and Repdoc Facebook Page.

## 3. Optional Rebuild with Minification
If you have Node.js + `esbuild` locally:
```bash
python3 tools/build.py
```
This regenerates all 353 HTML files, hashed minified assets, `sitemap.xml`, `robots.txt`, `_redirects`, and `llms.txt`.
