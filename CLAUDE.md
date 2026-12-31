# CLAUDE.md

Guide for Claude Code sessions working on this repository, and a template for similar portfolio sites.
Read this first. History and past decisions are in `docs/PROJECT_LOG.md`.

## What this is

Personal portfolio website of **Md Sabbir Islam** (Remote Sensing and Geospatial Deep Learning, Pabna University of Science and Technology, Bangladesh).
Live at https://sabbir0sojib.github.io, served by GitHub Pages from the `main` branch.
Plain HTML, CSS and vanilla JavaScript. No framework, no npm build for the live site.

## Owner preferences (always follow)

- **Never use em dash or en dash characters** anywhere: site text, content, commit messages, chat replies. Use commas, periods or hyphens.
- **American spelling** in all visible text (color, center, modeling, organizer, kilometer), chosen 2026-12-10 because he is applying to American universities. Keep official names as they are (B.Sc. (Honours), paper titles, file names).
- Current look (his choice, 2026-09-25, after the Overlake School site he pointed to): deep forest-green utility bar, header, page bands and footer; light paper content (warm cream until 2026-11-25, then a faintly green off-white at his request); serif headings; yellow only for actions. Earlier he rejected a GIS-workspace layout, a dark hero slideshow, a green "Monsoon" panel theme and a full-page scroll story. Do not reintroduce those, and do not drop the green bands without asking. (2026-10-11: at the owner's request, after a Taste audit, the Home contact section moved from a green band onto the paper page; the green blocks are the header and hero at the top and the footer.)
- Every piece of content must stay **editable in Pages CMS** (see below). Never hardcode new content in HTML or JS.
- Projects, maps and research are shown **newest first by date**.
- **Projects = work with a GitHub repo; Maps = single map images; Gallery = photos.** Keep them separate.
- Research is an **academic publication list**: grouped by type, numbered, citation style, all items equal (no highlighted thesis, no big numbers, no cards).
- Keep replies short and simple; he is not a developer.
- He asked that the four design skills be used on design work (see "Design skills").

## Site structure

| Page | File | Rendered from |
|---|---|---|
| Profile (home) | `index.html` | `content/profile.json`, plus the newest 3 maps, 3 research items and 4 projects |
| Research | `research.html` | `content/research.json` |
| Projects (GitHub repos) | `projects.html` | `content/projects.json` |
| Maps (single maps) | `maps.html` | `content/maps.json` |
| Gallery (photos) | `gallery.html` | `content/gallery.json` |
| Fun: two geography games | `fun.html` | Pin the Place: `assets/data/bd-*.geojson`, `assets/data/world-countries.geojson`, `content/places.json`, `content/world-places.json`; Satellite Detective: the two places files |
| All pages: titles, intros, footer, contact note | | `content/site.json` |

- HTML pages are thin shells with `data-render="..."` containers and `data-site="key"` text hooks.
- `assets/js/site.js` fetches `content/*.json`, renders every page, then wires filters, lightbox (click to zoom), copy buttons and reveals. `newestFirst()` sorts by `date` (YYYY-MM-DD); items with only a `year` come after the dated items of that year (same rule as `newest_first()` in `build-pages.py`). An optional, unseen `updated` date (research: Last update in Pages CMS, for example the day a paper was accepted) moves an item up when it is newer.
- Fun page (`fun.html`) has a game switcher (tabs, `#detective` in the address opens the second game; handled by `initGameTabs` in `site.js`).
- `assets/js/game.js` is **Pin the Place** with a Bangladesh / World switch. Bangladesh: Easy (8 divisions), Medium (64 districts), Hard (544 upazilas and city thanas; do not call them all upazilas) from geoBoundaries gbOpen BGD ADM1 to ADM3 (BBS and OCHA, CC BY 3.0 IGO; old spellings fixed), and Landmarks (`content/places.json`). World: Countries (167, `assets/data/world-countries.geojson` from Natural Earth 1:110m, public domain; names cleaned, capitals attached; Antarctica, small territories, W. Sahara, N. Cyprus, Somaliland and Taiwan left out) and Wonders (`content/world-places.json`). A guess inside the right polygon scores 1000; otherwise `round(1000 * exp(-km / scale))` with km to the nearest border vertex (or to the landmark); scale 80 / 45 / 25 / 60 for Bangladesh, 700 / 400 for World. Best score per level in localStorage. Keyboard: arrow keys move the map, Enter drops a pin in the center, Enter again (without moving) locks it in; a tip saying so shows while the map has keyboard focus. Unlabeled satellite imagery: Esri World Imagery (no key), automatic fallback to EOX Sentinel-2 cloudless; outlines drawn on top (Bangladesh and neighbours from `assets/data/region.geojson`, or all country borders for World).
- `assets/js/detective.js` is **Satellite Detective**: five rounds; the map shows a place from `places.json` or `world-places.json` at its `zoom` (10 wide area to 17 one building, default 15), the player picks from 4 names; Zoom out (twice) widens the view by 2 levels each time and lowers the points 1000, 600, 300. Map interaction is off during the question. Best score per region in localStorage.
- `assets/css/site.css`: tokens at the top of `:root` (`--forest` bands, `--sun` yellow actions, `--accent` green links on paper, `--control-line` for outlined button edges at 3:1, warm neutrals). Serif Newsreader for headings, statements and citations; Archivo for the rest. Radii 6 / 10 / 16 / pill. Maps always sit whole on a mat (`.mat`), never cropped. Type ramp and colours are listed in `DESIGN.md`.
- Every page: utility bar (ORCID, LinkedIn, GitHub, Email), sticky green header (yellow Email me pill; yellow Menu pill on phones), a green `.band` with the page title, content on paper, dark green footer.
- Home: green hero band (name as the headline, role, bio of at most 20 words, See all maps and Read all research, photo without caption), a white facts card overlapping the hero edge, Latest maps (1 large + 2), Recent research (side heading), Projects (2 by 2 cards), Education and experience (side heading), Skills (one panel), Research interests / Awards / Languages (three columns); then Contact on the paper page (a plain two-column list: label, link, copy button; no boxes, no icons). He disliked a long statement headline ("Mapping trees, floods and cyclones across Bangladesh"); keep the name as the headline.
- Test with all four skills before shipping design work: Taste pre-flight (hero max 2-line headline and 4 text elements, no eyebrows, no em dashes, no wrapped buttons, one label per intent, max one middle dot per line, plus the "Anti-slop rules" at the end of `DESIGN.md`: no label pills, no code font for years or tools, space instead of divider lines), Impeccable detector, a Playwright sweep of all 6 pages at 1440 and 390 px, and a check against the Awesome Design reference used.
- Link previews: every page has Open Graph and Twitter tags pointing to `assets/img/share-card.jpg` (1200x630), plus a canonical URL. The card is drawn by `.impeccable/share-card.html`; to rebuild after a name, role or photo change: serve the repo, open `http://127.0.0.1:4000/.impeccable/share-card.html` at 1200x630 with Playwright, screenshot the `.card` element, save as JPG (quality 88) to `assets/img/share-card.jpg`. The image shrinker leaves this file alone (KEEP list). LinkedIn caches previews; use https://www.linkedin.com/post-inspector/ to refresh.
- **Addresses that change:** a map or research page is named after its title, so a new title (or year) means a new address. `tidy_folder()` in `build-pages.py` then turns the old file into a `moved_page()` (instant refresh plus canonical; Google treats it as a permanent redirect, GitHub Pages has no server redirects) and keeps such files as long as their target exists. It finds the new page by the map's image, or for research by the same title with another year, the same link or poster, or half of the title words. Deleted items leave no redirect. `maps/index.html` and `research/index.html` send the bare folder address to the section page, because Google had indexed `/maps` and `/research`; a new folder that shares a page's name needs the same. Redirect files are not in the sitemap; skip them when sweeping pages (they contain `http-equiv="refresh"`).
- For Google and chatbots: `author_line` in `site.json` (one sentence with full name, field and university) stands on every research and map page, in the Person data and at the top of `llms.txt`, because the citations only say "Islam, M.S.". Research pages end with More research (three items, same subject first) and show View the code when a project's `paper` equals the item's `link`. `llms.txt` holds education, awards, skills, projects and full abstracts.
- Text in search results: `search_text()` and `shorten()` write it (what the page shows first, then who made it, at most 158 characters, ending at a full sentence or clause, never in the middle of a thought). Research items can override it with `google_description`. The Person object on every page carries the same `@id` and the ORCID; field work uses `contributor`, not `author`.
- `404.html` (GitHub Pages serves it for any missing address): generated by `build-pages.py` with root-relative links (`absolutize()`), noindex and without canonical or og:url, text editable in `site.json` (`notfound_title`, `notfound_text`). `site.js` loads content and icons from the site root (`ROOT`, a path such as `/`, never a full address, so pre-rendered HTML is identical locally and live), so pages work at any depth.
- `assets/data/image-sizes.json` (every image's width and height) is written by `build-pages.py`; `site.js` adds width and height to rendered images so the browser reserves space (no layout shift).
- `sitemap.xml` and `robots.txt` are written by `build-pages.py` (lastmod = build date). Google Search Console (URL-prefix property `https://sabbir0sojib.github.io/`) is verified with the file `googled3049a719b2eb582.html` in the repo root. **Never delete or edit that file**, or the site loses verification.
- Band background: `assets/img/terrain.svg`, real contours of the Chittagong Hill Tracts from SRTM (Mapzen Terrain Tiles, AWS Open Data). Rebuild with `pip install numpy matplotlib scipy pillow && python3 .impeccable/terrain.py assets/img/terrain.svg`.
- `assets/icons.svg`: Phosphor icons (MIT) plus the ORCID logo (Simple Icons, CC0).
- `assets/vendor/leaflet/`: Leaflet 1.9.4, self-hosted. Fonts self-hosted in `assets/fonts/` (Archivo, Newsreader regular and italic, JetBrains Mono; all SIL OFL). Archivo and Newsreader hold only weights 400 to 600 and normal width (trimmed 2026-12-26, 358 to 212 KB): a heavier weight needs the full files again (`fontTools.varLib.instancer`).
- Images: maps in `assets/img/work/`, photos in `assets/img/photos/`, portrait `assets/img/sabbir-portrait.*`. WebP, max 2400 px. Images wider than 960 px also have a 640 px copy (`name.w640.webp`), and those wider than 1400 px a 1080 px copy for phones (`name.w1080.webp`), both made by `.github/scripts/make-thumbs.py`. `small()` in `site.js` and `small_srcset()` in `build-pages.py` offer them through `srcset`; keep each `sizes` close to the real box (`fitSizes()` / `fit_sizes()` shrink it for a tall map shown whole in a wide card), or phones fetch originals. The viewer and Open the full image always use the original. The first picture on Maps and Gallery loads right away (`when()` in `site.js`), the rest are lazy. The big map on a map page reserves its space with an inline `aspect-ratio` and `width: min(...)`, so it does not shift the page while loading.
- The utility bar, footer and llms.txt read the email, ORCID, LinkedIn and GitHub from `content/profile.json` and the footer texts from `content/site.json`; never type them into `build-pages.py`.

## Content model (`content/*.json`)

- `projects.json` (code projects): `title, year, date, description, tools (comma separated), repo, paper, image, image_alt`. `paper` (optional web address) adds Read the paper on the Projects page. Cards link to GitHub; no image gives a green GitHub tile.
- `maps.json` (single maps): `title, year, date, order_date (optional, not shown: the list position, used instead of date), tags (list of free-text labels), description, about, image, image_alt, link, link_label`. `link` (optional, web address only) is a story map or interactive version; it becomes an outlined button next to Open the full image on the map's own page (text from `link_label`, default "Open the interactive map") and `subjectOf` in the Map structured data. Filter buttons are built from the tags in use (most used first; matching ignores case), so the owner adds, renames or deletes tags in Pages CMS. Old `theme` keys still work as a fallback. Maps without `image` appear under "More maps".
- `research.json`: `year, date, updated, type (journal|conference|field|thesis|other), status, title, short_title, google_description, authors, venue, note, link, poster, pdf, abstract_pdf, abstract, keywords`. `google_description` (Pages CMS: Description for Google) is the text under the title in search results. Google Scholar reads a PDF only from the folder of its page and only up to 5 MB, so the generator copies each `pdf` to `research/<name>.pdf` (used by the page's buttons and `citation_pdf_url`) and warns above 5 MB; shrink big ones by re-saving their pictures as JPEG quality 90 at the same pixel size (pymupdf `update_stream`, not `replace_image`, which keeps both copies). A citation ends with the DOI when `link` is a doi.org address. `abstract_pdf` (optional, for example the abstract book page) adds an "Abstract book page (PDF)" link on the item's page and "Abstract PDF" in the Research list. Abstracts are justified (with hyphenation). Optional `short_title` (Pages CMS: Short title for Google) is the page title in search results; without it, the part before a colon when the title is over 70 characters, else the title; " | Md Sabbir Islam" is always added, and the event name when two items share a title. Every item gets its own page, `research/<name>.html` (first 8 words of the title plus the year, same rule as `researchSlug()` in `site.js`): the abstract (or the one-line summary, or Role for field work), keywords, citation with a copy button (not for field work), poster preview and PDF buttons when there are files, Google Scholar `citation_*` meta tags only when there is an abstract (journals: write the venue as "Journal, volume, article number" and the link as a doi.org address to get journal, volume, page and DOI tags) (Scholar lists only items with an abstract or full text), ScholarlyArticle and breadcrumb data; the same title at two events adds the event to the page title; and an entry in both sitemaps and llms.txt; every title in the Research list and on Home links there. Pages for removed items are deleted; do not edit `research/` by hand. The owner's name `Islam, M.S.` is bolded automatically. Status containing presented/published/accepted gets the green badge. A `journal` item is listed under Journal articles once its status says accepted or published, under Manuscripts until then (`kindOf()` in `site.js`).
- `profile.json`: `name, role, bio, photo, photo_alt, photo_caption, facts[{label,value,note,icon (study|lab|focus|place)}], emails[{label,address}], orcid, linkedin, github, interests[], experience[{when,title,detail}], skills[{group,items}], awards[{year,text}], languages[]`.
- Image file names matter for Google Images: name uploads after what they show (for example `sundarbans-sentinel-2-true-colour.webp`), not camera or phone numbers, and always fill the image description.
- `gallery.json`: `image, event, title, caption, alt, focus`. Photos with the same `event` (compared without case, spaces or hyphens, so "ICPS 2026" and "ICPS-2026" match) are shown together as one group (groups in list order, so put the newest event first). Groups of 1 to 7 photos have their own tile layout (7: a lead photo, four beside it, two wide below). Title and caption show only in the full-size viewer. `focus` (center, top, bottom) sets which part stays in view when the photo is cropped to its tile.
- `places.json` and `world-places.json`: `name, lat, lng, zoom, fact` (zoom only matters for Satellite Detective).
- `site.json`: page titles and intros, home section titles (`home_maps_title`, `home_research_title`, `home_projects_title`), `contact_title`, `contact_note`, `footer_tagline`, `footer` (`{year}` becomes the current year).

**Site upkeep workflow** (`.github/workflows/site-upkeep.yml`) runs on every push to `main` that touches `content/`, `assets/`, the generator or the scripts (Pages CMS saves included): it checks every image in `assets/img` and shrinks JPG/PNG uploads to WebP (max 2400 px, paths rewritten; spaces in file names become hyphens; `sabbir-portrait.jpg` and `share-card.jpg` are kept), makes the 640 px and 1080 px copies (`.github/scripts/make-thumbs.py`), rebuilds the pages, the per-map pages in `maps/`, sitemap and robots.txt, pre-renders the content (Google Chrome on the runner), commits the result and requests a Pages build. So uploads can be any size, and pre-rendered content never goes stale. The commit step adds `maps/` and `research/`; IndexNow pings changed pages in both.

Image paths in JSON start with `/assets/img/...` (Pages CMS writes them this way).

## Pages CMS (owner's editor)

- Owner edits at https://app.pagescms.org (sign in with GitHub). Config: `.pages.yml`.
- **When you add a content field, add it to `.pages.yml` too.** Quote any label containing a comma or parentheses.
- Validate `.pages.yml` against the Pages CMS schema before pushing. Upstream moved its schema into the app (`src/shared/configuration-schema.ts`, no longer runnable on its own), so the last standalone copy is kept in `.impeccable/pagescms/` (MIT, from github.com/pagescms/pagescms):
  ```bash
  mkdir -p /tmp/pcv && cd /tmp/pcv
  npm init -y >/dev/null && npm i -s zod@3 yaml tsx
  cp /path/to/repo/.impeccable/pagescms/*.ts .
  npx tsx check.ts /path/to/repo/.pages.yml
  ```

## Building and publishing

1. Page shells are generated by `python3 .impeccable/build-pages.py` (edit the generator, not the HTML). It also writes `404.html`, `sitemap.xml` (with every map and photo as an image entry) and `robots.txt`, the Person structured data from `content/profile.json`, and structured data for Maps (map collection), Gallery (image gallery) and Projects (code list). It also writes one page per map, `maps/<name>.html` (Map and breadcrumb structured data, the map as the link preview image); the name comes from the map title, by the same rule as `mapSlug()` in `site.js`, and pages for removed maps are deleted. Do not edit files in `maps/` by hand. Each map page also has an About this map section: the map description is split into its story and labelled facts (`Data:`, `Method:`, `Tools:`, also `Data Source:`), shown as a list, plus the optional longer `about` field from Pages CMS. Sitemap `lastmod` dates come from git (when the content or the generator last changed), not the build day.
- IndexNow: the key file `e1899ae7c5b7f0f933c13b717fde4099.txt` in the repo root proves ownership to Bing and other IndexNow engines. **Never delete or rename it.** The upkeep workflow runs `.github/scripts/indexnow.py` after each change to send the changed pages.
2. **Pre-render after every build:** serve the repo and run `node .github/scripts/prerender.mjs` (locally: `CHROME_PATH=/opt/pw-browsers/chromium-1194/chrome-linux/chrome`, with `playwright-core` linked into `.github/scripts/node_modules`). It writes the content that `site.js` renders into the HTML files, so search engines see research, maps, projects and landmarks without running JavaScript. It is deterministic (a second run changes nothing). `site.js` renders into a scratch element and only swaps content in when the JSON changed, so pre-rendered pages do not flicker.
- Security: every page has a Content Security Policy meta tag (in the `page()` head of `build-pages.py`). Only same-site scripts run, plus the one inline line `document.documentElement.classList.add("js");`, allowed by its sha256 hash: if you change that line, update the hash (`printf '%s' '<line>' | openssl dgst -sha256 -binary | base64`). Images may also load from `server.arcgisonline.com` and `tiles.maps.eox.at` (game maps). Adding any outside script, font, tile host or embed means adding its host to the policy, or it will be blocked.
3. After changing CSS or JS, **bump `VER`** in `.impeccable/build-pages.py` and rerun it. This adds `?v=` to asset URLs so browsers load new files.
4. Preview locally: `python3 -m http.server 4000` in the repo, open http://127.0.0.1:4000 (content loads via fetch, so `file://` will not work).
5. Commit on the working branch, then push to `main`.
6. **The owner edits `main` through Pages CMS.** Before pushing, always `git fetch origin main` and merge it (never force-push or rebase over his commits). If a push is rejected, fetch and merge first.
7. GitHub Pages deploys in 1 to 2 minutes; tell the owner to reload with Ctrl + Shift + R.

`_config.yml` excludes tooling and docs from the published site (Jekyll skips dotfolders anyway).

## Design skills (installed in `.claude/skills/`)

Use all of them on design work (the owner calls them "the 4 skills", now 5 with Unslop):
1. **Taste** (`design-taste-frontend`, `minimalist-ui`, `redesign-existing-projects`): design read, redesign audit, pre-flight checklist (zero em dashes, one accent, no wrapped buttons, no scroll listeners, contrast).
2. **Impeccable** (`impeccable`): reference guides in `.claude/skills/impeccable/reference/`, and the detector:
   `sh .claude/skills/impeccable/scripts/impeccable detect --json index.html research.html projects.html maps.html gallery.html fun.html assets/css/site.css`
   Keep it at zero findings except the known false positives: `cramped-padding` on `.block`, `.split`, `.utility` and `.band` (the inner `.wrap` and page head carry the padding), `tight-leading` on pre-rendered titles (a file-scan artifact). `first-viewport-column-overflow` on research pages with a long abstract at 1024 px is also expected: the poster panel is sticky and stays in view. In cloud sessions running as root, point `IMPECCABLE_BROWSER` at a small script that runs `/opt/pw-browsers/chromium-1194/chrome-linux/chrome --no-sandbox "$@"`. The browser scan is the real check and should report zero (also at `820x1180` and `1024x768`): `impeccable detect --json --viewport 1280x800 http://127.0.0.1:4000/index.html ...` and again at `390x844`. Keep `DESIGN.md` in sync, since the detector checks colours, sizes and radii against it.
   Image provenance: `sh .claude/skills/impeccable/scripts/impeccable embed-prompt <img> --prompt "Origin: ..."`, check with `--scan assets/img`.
3. **Playwright CLI** (`playwright-cli`, skill in `.claude/skills/playwright-cli`): screenshots and click tests at 1440 and 390 px widths. In cloud sessions the config `.playwright/cli.config.json` points at `/opt/pw-browsers/chromium`; on a local machine delete or edit that file.
5. **Vercel Web Interface Guidelines** (`web-design-guidelines`, from vercel-labs/agent-skills): fetches the latest rules from `https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md` and reviews UI files against them (accessibility, focus, typography such as `…` and curly quotes, image sizes, touch, URL state). Skip its Title Case and "avoid first person" copy rules: the site uses sentence case and the owner writes in first person.
6. **Unslop** (`unslop`, by Damir Sokolovsky, CC BY 4.0, from github.com/heydamir/unslop, copied into `.claude/skills/unslop` on 2026-11-22): audit against `references/signs.md`, then nine passes (spacing, color, icons, copy, type, layout, details, visuals, motion). This site counts as light slop, so use its polish mode: fix only what the audit finds and keep the palette, type and layout. Rules it added here: font weights at most 600, spacing on a 4px grid, no period on one-sentence intros, labels or buttons. Its "no italic" rule does not cover citation venues (academic style).
4. **Awesome Design** (`.claude/design-references/<brand>/DESIGN.md`, 74 brands): consult for patterns. Used so far: Overlake School (owner's reference, not in the folder: green bands, yellow action pill, utility bar), Apple (work on a quiet pedestal, full footer), Pinterest (filter chips; Gallery: the photo is the card, 8px gutters, chrome out of the photo's way), Airbnb (Gallery: one lead photo with smaller ones, as on a listing page), Wired (equal research rows).

Reinstall skills in a new project:
```bash
npx skills add https://github.com/Leonxlnx/taste-skill --skill design-taste-frontend minimalist-ui redesign-existing-projects --agent claude-code -y
npx skills add pbakaus/impeccable --agent claude-code -y
npm install -g @playwright/cli@latest && playwright-cli install --skills
git clone --depth 1 https://github.com/VoltAgent/awesome-design-md && cp -r awesome-design-md/design-md .claude/design-references
git clone --depth 1 https://github.com/heydamir/unslop && cp -r unslop/skills/unslop .claude/skills/unslop && cp unslop/LICENSE .claude/skills/unslop/
```

## Reusing this for a new portfolio

Copy the repo, then replace `content/*.json`, images in `assets/img/`, `name`/`VER` and meta text in `.impeccable/build-pages.py`, and colours in `:root` of `assets/css/site.css`. Update `PRODUCT.md`, `DESIGN.md` and `.pages.yml`. Everything else is generic.

## Other records

- `PRODUCT.md`: audience, purpose, content rules.
- `DESIGN.md`: design tokens and rules (machine-readable front matter).
- `README.md`: owner-facing editing guide.
- `docs/PROJECT_LOG.md`: history of decisions.
