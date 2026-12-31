/* Md Sabbir Islam, portfolio.
   Content lives in content/*.json (edit it with Pages CMS or on GitHub).
   This script renders it, then wires up filters, the lightbox and copy buttons. */
(function () {
  "use strict";

  var VER = document.documentElement.getAttribute("data-v") || "1";
  // Site root, taken from this script's own address, so the 404 page works at any depth.
  // A path, not a full address, so pre-rendered pages hold the same links locally and on the live site.
  var ROOT = document.currentScript && document.currentScript.src ? new URL("../../", document.currentScript.src).pathname : "";

  // Phone menu button
  var head = document.querySelector(".site-head");
  var toggle = document.querySelector(".nav-toggle");
  if (head && toggle) {
    var setOpen = function (on) {
      head.classList.toggle("is-open", on);
      toggle.setAttribute("aria-expanded", on ? "true" : "false");
      toggle.setAttribute("aria-label", on ? "Close menu" : "Open menu");
    };
    toggle.addEventListener("click", function () {
      var on = !head.classList.contains("is-open");
      setOpen(on);
      if (on) { var first = head.querySelector(".nav a"); if (first) first.focus(); } // keyboard users land in the menu
    });
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || !head.classList.contains("is-open")) return;
      setOpen(false);
      toggle.focus(); // back to the Menu button, not lost on a hidden link
    });
    document.addEventListener("click", function (e) { if (!head.contains(e.target)) setOpen(false); });
    head.addEventListener("focusout", function (e) {   // Tab past the last link closes the menu
      if (e.relatedTarget && !head.contains(e.relatedTarget) && head.classList.contains("is-open")) setOpen(false);
    });
  }
  var OWNER = "Islam, M.S.";

  function esc(v) {
    return String(v == null ? "" : v)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }
  function icon(name, cls) {
    return '<svg class="' + (cls || "i") + '" aria-hidden="true"><use href="' + ROOT + 'assets/icons.svg?v=' + VER + "#" + name + '"/></svg>';
  }
  // Images saved by Pages CMS start with "/", which works on the live site; keep relative paths working too.
  function src(path) { return path ? String(path) : ""; }
  // Map descriptions typed as "Data Source: ... Method: ... Tools: ..." read as one run-on line;
  // tidy them into sentences: "Story. Data: X. Method: Y. Tools: Z." (same labels as the map pages)
  var LABELS = { "data sources": "Data", "data source": "Data", "data": "Data", "source": "Data", "methods": "Method", "method": "Method", "tools": "Tools", "tool": "Tools", "software": "Tools" };
  function tidyDesc(t) {
    var parts = String(t || "").replace(/\s+/g, " ").trim().split(/\b(data sources?|data|source|methods?|tools?|software)\s*:\s*/i);
    var dot = function (s) { s = s.trim().replace(/[\s.;,]+$/, ""); return s ? s + "." : ""; };
    var out = [dot(parts[0])];
    for (var i = 1; i < parts.length - 1; i += 2) {
      var v = parts[i + 1].trim().replace(/[\s.;,]+$/, "");
      if (v) out.push(LABELS[parts[i].toLowerCase()] + ": " + v.charAt(0).toUpperCase() + v.slice(1) + ".");
    }
    return out.filter(Boolean).join(" ");
  }
  // Links typed into Pages CMS: only web, email and site links are allowed (never javascript: or data:).
  function safeUrl(u) { u = String(u || "").trim(); return /^(https?:\/\/|mailto:|\/|#|[a-z0-9_.\/-]+$)/i.test(u) && !/^(javascript|data|vbscript):/i.test(u) ? u : "#"; }
  // Each map has its own page, maps/<name>.html, made by the page generator with the same naming rule.
  function mapSlug(t) { return String(t || "").toLowerCase().replace(/&/g, " and ").replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 80).replace(/-+$/, ""); }
  // Every research item has its own page, research/<name>.html, made by the page generator:
  // the first 8 words of the title and the year (the same rule as research_slug() in build-pages.py).
  function researchSlug(r) {
    var words = mapSlug(r.title).split("-").filter(Boolean).slice(0, 8), year = String(r.year || "").replace(/[^0-9]/g, "");
    return words.concat(year ? [year] : []).join("-");
  }
  function researchTitle(r) {
    return String(r.title || "").trim() ? '<a href="' + esc(ROOT + "research/" + researchSlug(r) + ".html") + '">' + esc(r.title) + "</a>" : "";
  }
  function mapLink(m) { return '<a class="shot__link" href="' + ROOT + "maps/" + mapSlug(m.title) + '.html">' + esc(m.title) + "</a>"; }
  var cache = {};
  function load(name) {
    if (!cache[name]) {
      cache[name] = fetch(ROOT + "content/" + name + ".json?v=" + VER, { cache: "no-cache" }).then(function (r) {
        if (!r.ok) throw new Error(name + ".json " + r.status);
        return r.json();
      });
    }
    return cache[name];
  }
  function fail(el, what) {
    el.removeAttribute("aria-busy");
    el.innerHTML = '<p class="list-empty">Could not load ' + what + ". Please refresh the page.</p>";
  }
  function copyBtn(text, label) {
    return '<button class="copy" type="button" data-copy="' + esc(text) + '" aria-label="Copy ' + esc(label) + '">' +
      icon("copy", "i i--copy") + icon("check", "i i--check") + '<span class="copy__label">Copy</span></button>';
  }

  /* ================= Renderers ================= */

  function cleanUrl(u) { return String(u || "").replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, ""); }
  function list(items, fn) { return (items || []).map(fn).join(""); }
  function split(id, title, body, extra) {
    return '<section class="split" aria-labelledby="' + id + '"' + (extra || "") + '><div class="split__head"><h2 class="sec-title" id="' + id + '">' + title + "</h2></div>" +
      '<div class="split__body">' + body + "</div></section>";
  }

  // Home: name, role, bio and photo on the green band
  function renderHero(el, p) {
    el.innerHTML =
      '<div class="hero"><div class="hero__text">' +
        '<h1 id="name" class="hero__name">' + esc(p.name) + "</h1>" +
        '<p class="hero__role">' + esc(p.role) + "</p>" +
        '<p class="hero__bio">' + esc(p.bio) + "</p>" +
        '<div class="hero__actions"><a class="pill" href="maps.html">See all maps</a>' +
          '<a class="btn btn--ghost" href="research.html">Read all research</a></div>' +
      "</div>" +
      (p.photo ? '<figure class="hero__photo"><img src="' + esc(src(p.photo)) + '"' + dims(p.photo) + ' fetchpriority="high" alt="' + esc(p.photo_alt) + '">' +
        (p.photo_caption ? '<figcaption class="hero__caption">' + esc(p.photo_caption) + "</figcaption>" : "") + "</figure>" : "") +
      "</div>";
  }

  // Home: the four facts, in a card over the hero's lower edge
  var FACT_ICON = { study: "graduation-cap", lab: "flask", focus: "target", place: "map-pin" };
  function factIcon(f) {
    if (FACT_ICON[f.icon]) return FACT_ICON[f.icon];
    var l = String(f.label || "").toLowerCase();
    return /stud|degree|educat/.test(l) ? FACT_ICON.study : /lab|group|institut/.test(l) ? FACT_ICON.lab :
      /based|locat|city|live/.test(l) ? FACT_ICON.place : FACT_ICON.focus;
  }
  function renderGlance(el, p) {
    var facts = list(p.facts, function (f) {
      return '<div class="fact"><dt><span class="fact__icon">' + icon(factIcon(f)) + '</span><span class="fact__label">' + esc(f.label) + "</span></dt>" +
        '<dd class="fact__value">' + esc(f.value) + "</dd>" + (f.note ? '<dd class="fact__note num">' + esc(f.note) + "</dd>" : "") + "</div>";
    });
    if (facts) el.innerHTML = facts; else el.hidden = true;
  }

  // Home: contact band
  function renderContact(el, p) {
    var orcidUrl = p.orcid ? "https://orcid.org/" + p.orcid : "";
    var emails = (p.emails || []).map(function (e) { return typeof e === "string" ? { label: "Email", address: e } : e; });
    var card = function (ic, label, text, href, copyText, copyLabel, ext) {
      return '<li class="ccard">' +
        '<span class="ccard__body"><span class="ccard__label">' + esc(label) + '</span>' +
        '<a class="ccard__value" href="' + esc(safeUrl(href)) + '"' + (ext ? ' target="_blank" rel="me noopener"' : "") + '>' + esc(text) + "</a></span>" +
        (copyText ? copyBtn(copyText, copyLabel) : "") + "</li>";
    };
    var cards = emails.map(function (e) { return card("envelope", e.label, e.address, "mailto:" + e.address, e.address, e.label); }).join("") +
      (orcidUrl ? card("orcid", "ORCID", p.orcid, orcidUrl, p.orcid, "ORCID iD", true) : "") +
      (p.linkedin ? card("linkedin", "LinkedIn", cleanUrl(p.linkedin), p.linkedin, "", "", true) : "") +
      (p.github ? card("github", "GitHub", cleanUrl(p.github), p.github, "", "", true) : "") +
      (p.scholar ? card("graduation-cap", "Google Scholar", "Google Scholar profile", p.scholar, "", "", true) : "") +
      (p.researchgate ? card("flask", "ResearchGate", cleanUrl(p.researchgate), p.researchgate, "", "", true) : "") +
      (p.academia ? card("target", "Academia.edu", cleanUrl(p.academia), p.academia, "", "", true) : "");
    el.innerHTML = '<div class="contact"><div><h2 id="contact-title" class="contact__title" data-site="contact_title">Contact</h2>' +
      '<p class="contact__note" data-site="contact_note">Open to research collaboration, mapping work and questions about any project.</p></div>' +
      '<ul class="ccards">' + cards + "</ul></div>";
  }

  // Home: experience, skills, interests, awards, languages and contact
  function renderAbout(el, p) {
    var exp = list(p.experience, function (x) {
      return '<li class="timeline__item"><p class="timeline__when">' + esc(x.when) + '</p><div><h3 class="timeline__role">' +
        esc(x.title) + '</h3><p class="timeline__org">' + esc(x.detail) + "</p></div></li>";
    });
    var skills = list(p.skills, function (x) { return "<div><dt>" + esc(x.group) + "</dt><dd>" + esc(x.items) + "</dd></div>"; });
    var interests = list(p.interests, function (t) { return "<li>" + esc(t) + "</li>"; });
    var awards = list(p.awards, function (x) { return '<li><span class="num">' + esc(x.year) + "</span>" + esc(x.text) + "</li>"; });
    var langs = list(p.languages, function (x) { return "<li>" + esc(x) + "</li>"; });
    var col = function (id, title, body) { return '<section aria-labelledby="' + id + '"><h2 class="trio__title" id="' + id + '">' + title + "</h2>" + body + "</section>"; };
    el.innerHTML =
      (exp ? split("experience", "Education and experience", '<ol class="timeline">' + exp + "</ol>") : "") +
      (skills ? '<section class="home-sec" aria-labelledby="skills"><div class="sec-head"><h2 class="sec-title" id="skills">Skills</h2></div>' +
        '<dl class="skill-panel">' + skills + "</dl></section>" : "") +
      (interests || awards || langs ? '<div class="trio">' +
        (interests ? col("interests", "Research interests", '<ul class="plain-list plain-list--cols">' + interests + "</ul>") : "") +
        (awards ? col("awards", "Awards", '<ul class="plain-list">' + awards + "</ul>") : "") +
        (langs ? col("languages", "Languages", '<ul class="plain-list">' + langs + "</ul>") : "") +
      "</div>" : "");
  }

  // Home: the three newest maps
  function renderHomeMaps(el, all) {
    var maps = newestFirst(all).filter(function (m) { return m.image; }).slice(0, 3);
    el.innerHTML = maps.map(function (m, i) {
      return '<figure class="shot">' +
        '<button class="mat shot__btn" type="button" data-lightbox="h' + i + '" aria-label="View full size: ' + esc(m.title) + '">' +
        '<img src="' + esc(src(m.image)) + '"' + dims(m.image) + small(m.image, i === 0 ? "(max-width: 820px) 92vw, 640px" : "(max-width: 820px) 92vw, 420px") + ' alt="' + esc(m.image_alt || m.title + ", map by Md Sabbir Islam") + '" loading="lazy">' +
        '<span class="shot__zoom" aria-hidden="true">' + icon("expand") + "View full size</span></button>" +
        '<figcaption><p class="shot__top"><span class="shot__title">' + mapLink(m) + '</span><span class="shot__year">' + esc(m.year) + "</span></p>" +
        '<p class="shot__meta visually-hidden">' + esc(tidyDesc(m.description)) + "</p></figcaption></figure>";
    }).join("");
  }

  // Home: the three newest research items, all equal
  function renderHomeResearch(el, all) {
    el.innerHTML = newestFirst(all).slice(0, 3).map(function (r) {
      var done = /presented|published|accepted/i.test(r.status || "");
      var title = researchTitle(r);
      return '<li class="cite"><p class="cite__meta"><span class="num">' + esc(r.year) + "</span><span>" + esc(TYPE_LABEL[kindOf(r)] || TYPE_LABEL.other) + "</span>" +
        (r.status ? '<span class="status' + (done ? " status--done" : "") + '">' + esc(r.status) + "</span>" : "") + "</p>" +
        '<p class="cite__title">' + title + "</p>" +
        (r.venue ? '<p class="cite__venue">' + esc(r.venue) + "</p>" : "") + "</li>";
    }).join("");
  }

  // Home: the four newest code projects as cards with a preview
  function renderHomeProjects(el, all) {
    el.innerHTML = newestFirst(all).slice(0, 4).map(function (p) {
      var tools = String(p.tools || "").split(",").map(function (t) { return t.trim(); }).filter(Boolean).join(", ");
      var media = p.image
        ? '<img src="' + esc(src(p.image)) + '"' + dims(p.image) + small(p.image, fitSizes(p.image, 92, 480, 16 / 9)) + ' alt="" loading="lazy">'
        : '<span class="proj__tile">' + icon("github") + '<span class="proj__tile-name">' + esc(p.title) + "</span></span>";
      return '<article class="pcard"><div class="mat pcard__media' + (p.image ? "" : " mat--tile") + '" aria-hidden="true">' + media + "</div>" +
        '<div class="pcard__top"><h3 class="pcard__title"><a href="' + esc(safeUrl(p.repo)) + '" target="_blank" rel="noopener">' + esc(p.title) + "</a></h3>" +
        '<span class="shot__year">' + esc(p.year) + "</span></div>" +
        '<p class="pcard__text">' + esc(p.description) + "</p>" +
        (tools ? '<p class="pcard__tools">' + esc(tools) + "</p>" : "") + "</article>";
    }).join("");
  }

  // A journal item is an article once it is accepted or published, a manuscript until then (its Status in Pages CMS decides)
  function kindOf(r) { return r.type === "journal" && /publish|accept/i.test(r.status || "") ? "article" : r.type || "other"; }
  var TYPE_LABEL = { article: "Journal article", journal: "Journal manuscript", conference: "Conference paper", field: "Field work", thesis: "Thesis", other: "Research" };
  function boldOwner(authors) { return esc(authors).split(esc(OWNER)).join("<b>" + esc(OWNER) + "</b>"); }
  var GROUPS = [
    ["article", "Journal articles"], ["journal", "Manuscripts"], ["conference", "Conference papers"],
    ["thesis", "Thesis"], ["field", "Field work"], ["other", "Other"]
  ];
  function renderResearch(el, list) {
    list = newestFirst(list);
    el.innerHTML = GROUPS.map(function (g) {
      var items = list.filter(function (r) { return kindOf(r) === g[0]; });
      if (!items.length) return "";
      return '<section class="pubgroup" aria-labelledby="pg-' + g[0] + '">' +
        '<h2 class="pubgroup__title" id="pg-' + g[0] + '">' + g[1] + "</h2>" +
        '<ol class="publist">' + items.map(function (r, i) {
          var done = /presented|published|accepted/i.test(r.status || "");
          var status = r.status ? ' <span class="status' + (done ? " status--done" : "") + '">' + esc(r.status) + "</span>" : "";
          var title = researchTitle(r);
          var pdf = r.pdf ? esc(safeUrl(r.pdf)) : "";
          var apdf = r.abstract_pdf ? esc(safeUrl(r.abstract_pdf)) : "";
          var paper = /^https?:\/\//i.test(r.link || "") ? esc(safeUrl(r.link)) : "";
          var actions = paper || pdf || apdf ? '<p class="pub__actions">' +
            (paper ? '<a class="link" href="' + paper + '" target="_blank" rel="noopener">Read the paper' + icon("arrow") + "</a>" : "") + (pdf ? '<a class="link" href="' + pdf + '" target="_blank" rel="noopener">Open PDF' + icon("arrow") + "</a>" +
            '<a class="link" href="' + pdf + '" download>Download PDF</a>' : "") +
            (apdf ? '<a class="link" href="' + apdf + '" target="_blank" rel="noopener">Abstract PDF' + icon("arrow") + "</a>" : "") + "</p>" : "";
          var poster = r.poster ? '<figure class="shot pub__poster"><button class="mat shot__btn" type="button" data-lightbox="r' + g[0] + i + '" aria-label="View the poster: ' + esc(r.title) + '">' +
            '<img src="' + esc(src(r.poster)) + '"' + dims(r.poster) + small(r.poster, "(max-width: 640px) 180px, 160px") + ' alt="Poster: ' + esc(r.title) + '" loading="lazy">' +
            '<span class="shot__zoom" aria-hidden="true">' + icon("expand") + "View</span></button>" +
            '<figcaption hidden><span class="shot__title">' + esc(r.title) + '</span><span class="shot__meta">' + esc(r.venue || "") + "</span></figcaption></figure>" : "";
          return '<li class="pub' + (poster ? " pub--poster" : "") + '">' +
            '<span class="pub__n">' + (i + 1) + ".</span>" +
            '<div class="pub__body">' +
              '<p class="pub__cite">' +
                (r.authors ? '<span class="pub__authors">' + boldOwner(r.authors) + "</span> " : "") +
                '<span class="pub__year">(' + esc(r.year) + ").</span> " +
                '<span class="pub__title">' + title + ".</span> " +
                (r.venue ? '<span class="pub__venue">' + esc(r.venue) + ".</span>" : "") + status +
              "</p>" +
              (r.note ? '<p class="pub__note">' + esc(r.note) + "</p>" : "") + actions +
            "</div>" + poster + "</li>";
        }).join("") + "</ol></section>";
    }).join("");
  }

  function renderRepos(el, all) {
    var items = newestFirst(all);
    el.innerHTML = items.map(function (p) {
      var tools = String(p.tools || "").split(",").map(function (t) { return t.trim(); }).filter(Boolean).join(", ");
      var media = p.image
        ? '<img src="' + esc(src(p.image)) + '"' + dims(p.image) + small(p.image, fitSizes(p.image, 92, 460, 16 / 10)) + ' alt="' + esc(p.image_alt || p.title) + '" loading="lazy">'
        : '<span class="proj__tile">' + icon("github") + '<span class="proj__tile-name">' + esc(p.title) + "</span></span>";
      return '<article class="proj">' +
        '<a class="mat proj__media' + (p.image ? "" : " mat--tile") + '" href="' + esc(safeUrl(p.repo)) + '" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">' + media + "</a>" +
        '<div class="proj__body">' +
          '<div class="proj__top"><h2 class="proj__title"><a href="' + esc(safeUrl(p.repo)) + '" target="_blank" rel="noopener">' + esc(p.title) + '</a></h2><span class="shot__year">' + esc(p.year) + "</span></div>" +
          '<p class="proj__text">' + esc(p.description) + "</p>" +
          (tools ? '<p class="pcard__tools">' + esc(tools) + "</p>" : "") +
          '<p class="pub__actions"><a class="link" href="' + esc(safeUrl(p.repo)) + '" target="_blank" rel="noopener">' + icon("github") + "View the code on GitHub" + icon("arrow") + "</a>" +
          (/^https?:\/\//i.test(p.paper || "") ? '<a class="link" href="' + esc(safeUrl(p.paper)) + '" target="_blank" rel="noopener">Read the paper' + icon("arrow") + "</a>" : "") + "</p>" +
        "</div></article>";
    }).join("");
    var empty = document.querySelector(".list-empty");
    if (empty) empty.hidden = items.length > 0;
  }

  // Map tags are typed freely in Pages CMS; filter buttons are built from the tags in use.
  function tagsOf(p) {
    var t = Array.isArray(p.tags) ? p.tags : (p.tags ? String(p.tags).split(",") : []);
    if (!t.length && p.theme) t = [THEME_LABEL[p.theme] || p.theme];
    return t.map(function (x) { return String(x).trim(); }).filter(Boolean);
  }
  function tagKey(t) { return t.toLowerCase().replace(/\s+/g, " "); }
  function renderChips(list) {
    var box = document.querySelector("[data-chips]");
    if (!box) return;
    var seen = {};
    list.forEach(function (p) {
      tagsOf(p).forEach(function (t) {
        var k = tagKey(t);
        if (!seen[k]) seen[k] = { key: k, label: t, n: 0 };
        seen[k].n++;
      });
    });
    var tags = Object.keys(seen).map(function (k) { return seen[k]; })
      .sort(function (a, b) { return b.n - a.n || a.label.localeCompare(b.label); });
    if (tags.length < 2) return;
    box.innerHTML = '<button class="chip" type="button" data-filter="all" aria-pressed="true">All</button>' +
      tags.map(function (t) { return '<button class="chip" type="button" data-filter="' + esc(t.key) + '" aria-pressed="false">' + esc(t.label) + "</button>"; }).join("");
    box.hidden = false;
  }

  function renderProjects(el, list) {
    list = newestFirst(list);
    var withImg = list.filter(function (p) { return p.image; });
    var noImg = list.filter(function (p) { return !p.image; });
    el.innerHTML = withImg.map(function (p, i) {
      var code = p.code ? '<a class="link" href="' + esc(safeUrl(p.code)) + '" target="_blank" rel="noopener">View code' + icon("arrow") + "</a>" : "";
      return '<figure class="shot" data-cat="' + esc(tagsOf(p).map(tagKey).join("|")) + '">' +
        '<button class="mat shot__btn" type="button" data-lightbox="p' + i + '" aria-label="View full size: ' + esc(p.title) + '">' +
        '<img src="' + esc(src(p.image)) + '"' + dims(p.image) + small(p.image, "(max-width: 760px) 84vw, (max-width: 1280px) 44vw, 580px") + ' alt="' + esc(p.image_alt || p.title + ", map by Md Sabbir Islam") + '"' + when(i) + ">" +
        '<span class="shot__zoom" aria-hidden="true">' + icon("expand") + "View full size</span></button>" +
        '<figcaption><p class="shot__top"><span class="shot__title">' + mapLink(p) + '</span><span class="shot__year">' + esc(p.year) + "</span></p>" +
        '<p class="shot__meta">' + esc(tidyDesc(p.description)) + "</p>" + code + "</figcaption></figure>";
    }).join("");
    renderChips(withImg);
    var more = document.querySelector('[data-render="projects-more"]');
    var wrap = document.querySelector('[data-render-wrap="projects-more"]');
    if (more && noImg.length) {
      more.innerHTML = noImg.map(function (p) {
        var code = p.code ? ' <a class="link" href="' + esc(safeUrl(p.code)) + '" target="_blank" rel="noopener">Code' + icon("arrow") + "</a>" : "";
        return '<li><p class="more__title">' + esc(p.title) + '</p><p class="more__meta">' + esc(tidyDesc(p.description)) + code + "</p></li>";
      }).join("");
      if (wrap) wrap.hidden = false;
    }
  }

  // Fun page: names of the places in the Landmarks level
  function renderPlaces(el, all) {
    el.innerHTML = all.map(function (p) { return "<li>" + esc(p.name) + "</li>"; }).join("");
  }

  // Gallery: photos grouped by their Event (in the order they are listed), each group a tidy grid.
  // Titles and captions stay out of sight; they show in the full-size viewer.
  function renderGallery(el, list) {
    var groups = [], byName = {};
    list.filter(function (g) { return g && g.image; }).forEach(function (g) {
      var name = String(g.event || "").trim() || "More photos";
      // "ICPS 2026, Sylhet" and "ICPS-2026, sylhet" are the same event: match without case, spaces or hyphens
      var key = name.toLowerCase().replace(/[^a-z0-9]+/g, "");
      if (!byName[key]) { byName[key] = { name: name, items: [] }; groups.push(byName[key]); }
      byName[key].items.push(g);
    });
    var n = 0;
    el.innerHTML = groups.map(function (grp) {
      var count = Math.min(grp.items.length, 7);
      return '<section class="album"><h2 class="album__title">' + esc(grp.name) + "</h2>" +
        '<div class="album__grid" data-n="' + count + '">' + grp.items.map(function (g) {
          var i = n++, j = grp.items.indexOf(g);
          var pos = { top: "50% 15%", bottom: "50% 85%" }[g.focus] || "";
          // the lead photo (and pairs, which fill two rows) is wide on phones; the others take half the width
          var wide = count === 2 || (j === 0 && [1, 3, 4, 5, 7].indexOf(count) >= 0);
          return '<figure class="shot album__item"><button class="shot__btn" type="button" data-lightbox="g' + i + '" aria-label="View photo: ' + esc(g.title || grp.name) + '">' +
            '<img src="' + esc(src(g.image)) + '"' + dims(g.image) + small(g.image, wide ? "(max-width: 899px) 92vw, 560px" : "(max-width: 899px) 50vw, 460px") + ' alt="' + esc(g.alt || g.title) + '"' + when(i) + (pos ? ' style="object-position:' + pos + '"' : "") + ">" +
            '<span class="shot__zoom" aria-hidden="true">' + icon("expand") + "View</span></button>" +
            '<figcaption hidden><span class="shot__title">' + esc(g.title || grp.name) + '</span> <span class="shot__meta">' + esc(g.caption) + "</span></figcaption></figure>";
        }).join("") + "</div></section>";
    }).join("");
    var empty = document.querySelector(".list-empty");
    if (empty) empty.hidden = list.length > 0;
  }


  var THEME_LABEL = { hazard: "Hazards and climate", water: "Water", land: "Land and terrain", city: "Cities" };

  // Newest first by date (YYYY-MM-DD); items with only a year come after the dated items of that year.
  // An optional "updated" date (research: accepted, published...) moves an item up without showing a date.
  function sortKey(x) {
    if (x.order_date) return String(x.order_date);   // maps: a place in the list chosen by hand, not shown
    var k = x.date ? String(x.date) : (String(x.year || "0000").slice(0, 4) + "-00"), u = String(x.updated || "");
    return u > k ? u : k;
  }
  function newestFirst(list) {
    return list.map(function (x, i) { return { x: x, i: i }; }).sort(function (a, b) {
      var ka = sortKey(a.x), kb = sortKey(b.x);
      return ka < kb ? 1 : ka > kb ? -1 : a.i - b.i;
    }).map(function (o) { return o.x; });
  }

  var RENDER = {
    hero: ["profile", renderHero, "the profile"],
    glance: ["profile", renderGlance, "the profile"],
    contact: ["profile", renderContact, "contact details"],
    about: ["profile", renderAbout, "the profile"],
    "home-maps": ["maps", renderHomeMaps, "maps"],
    "home-research": ["research", renderHomeResearch, "research"],
    "home-projects": ["projects", renderHomeProjects, "projects"],
    research: ["research", renderResearch, "research"],
    repos: ["projects", renderRepos, "projects"],
    maps: ["maps", renderProjects, "maps"],
    gallery: ["gallery", renderGallery, "photos"],
    places: ["places", renderPlaces, "the landmarks"],
    "world-places": ["world-places", renderPlaces, "the landmarks"]
  };

  // Image sizes (written by the build) let the browser reserve space, so the page does not jump.
  var SIZES = {};
  function dims(path) {
    var d = SIZES[String(path || "").replace(/^\//, "")];
    return d ? ' width="' + d[0] + '" height="' + d[1] + '"' : "";
  }
  // Large images have a 640 px copy (name.w640.webp, made by the upkeep workflow); offer both and let the
  // browser pick by the shown size. The viewer and "Open the full image" always use the original.
  // Smaller copies made by .github/scripts/make-thumbs.py (name.w640.webp, name.w1080.webp; same list as COPY_WIDTHS in build-pages.py)
  var COPIES = [640, 1080];
  function small(path, sizes) {
    var key = String(path || "").replace(/^\//, ""), full = SIZES[key];
    if (!full || !/\.(webp|jpe?g|png)$/i.test(key)) return "";
    var lead = String(path).charAt(0) === "/" ? "/" : "", parts = [];
    COPIES.forEach(function (w) {
      var copy = key.replace(/\.(webp|jpe?g|png)$/i, ".w" + w + ".webp");
      if (w < full[0] && SIZES[copy]) parts.push(esc(lead + copy) + " " + w + "w");
    });
    if (!parts.length) return "";
    return ' srcset="' + parts.join(", ") + ", " + esc(src(path)) + " " + full[0] + 'w" sizes="' + sizes + '"';
  }
  // The first picture on a page of pictures loads right away (it is what a visitor waits for); the others wait until they are near
  function when(i) { return i === 0 ? ' fetchpriority="high"' : ' loading="lazy"'; }
  // sizes for an image shown whole inside a box of the given shape (vw on phones, px on computers):
  // a tall map in a wide box shows narrower than the box, so it needs a smaller file
  function fitSizes(path, vw, px, box) {
    var d = SIZES[String(path || "").replace(/^\//, "")], k = d && d[1] ? Math.min(1, (d[0] / d[1]) / box) : 1;
    return "(max-width: 820px) " + Math.max(24, Math.round(vw * k)) + "vw, " + Math.max(160, Math.round(px * k)) + "px";
  }
  var sizesReady = fetch(ROOT + "assets/data/image-sizes.json?v=" + VER).then(function (r) { return r.ok ? r.json() : {}; })
    .catch(function () { return {}; }).then(function (s) { SIZES = s || {}; });

  // Sections may already hold a pre-rendered copy (.github/scripts/prerender.mjs). Render into a
  // scratch element and only swap it in when the content differs, so nothing flickers or replays.
  // Editable page titles, intros and footer (content/site.json)
  var siteText = load("site").catch(function () { return {}; });
  function applySite(scope, t) {
    scope.querySelectorAll("[data-site]").forEach(function (n) {
      var v = t && t[n.getAttribute("data-site")];
      if (v) n.textContent = String(v).replace("{year}", new Date().getFullYear());   // the footer year is always the current one
    });
  }

  var jobs = Array.prototype.slice.call(document.querySelectorAll("[data-render]")).map(function (el) {
    var spec = RENDER[el.getAttribute("data-render")];
    if (!spec) return Promise.resolve();
    var pre = !el.hasAttribute("aria-busy") && el.children.length > 0;
    return sizesReady.then(function () { return Promise.all([load(spec[0]), siteText]); }).then(function (res) {
      var tmp = document.createElement(el.tagName);
      spec[1](tmp, res[0]);
      // Rendered sections can hold editable text too (the contact band); the pre-rendered copy already has it.
      applySite(tmp, res[1]);
      if (!pre || tmp.innerHTML !== el.innerHTML) el.innerHTML = tmp.innerHTML;
      el.hidden = tmp.hidden;
      el.removeAttribute("aria-busy");
    }).catch(function () { if (!pre) fail(el, spec[2]); });
  });

  Promise.all(jobs).then(function () { return siteText; }, function () { return siteText; }).then(function (t) {
    applySite(document, t);
    init();
    document.documentElement.setAttribute("data-rendered", "");
  });

  /* ================= Behaviour (after render) ================= */
  // One polite live region for short status messages (screen readers hear "Copied" once)
  function announce(msg) {
    var live = document.getElementById("sr-status");
    if (!live) {
      live = document.createElement("p");
      live.id = "sr-status"; live.className = "visually-hidden"; live.setAttribute("aria-live", "polite");
      document.body.appendChild(live);
    }
    live.textContent = "";
    setTimeout(function () { live.textContent = msg; }, 50);
  }

  function init() {
    // Copy buttons
    document.querySelectorAll("[data-copy]").forEach(function (btn) {
      var label = btn.querySelector(".copy__label");
      btn.addEventListener("click", function () {
        var text = btn.getAttribute("data-copy");
        var done = function () {
          btn.classList.add("is-copied");
          if (label) label.textContent = "Copied";
          announce("Copied to the clipboard");
          setTimeout(function () { btn.classList.remove("is-copied"); if (label) label.textContent = "Copy"; }, 1800);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text); done(); });
        } else { fallbackCopy(text); done(); }
      });
    });

    // Filter chips (Maps page, built by renderChips)
    var chips = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
    var items = Array.prototype.slice.call(document.querySelectorAll("[data-cat]"));
    var empty = document.querySelector(".list-empty");
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var f = chip.getAttribute("data-filter");
        chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
        var shown = 0;
        items.forEach(function (it) {
          var on = f === "all" || it.getAttribute("data-cat").split("|").indexOf(f) > -1;
          it.hidden = !on;
          if (on) shown++;
        });
        if (empty) empty.hidden = shown > 0;
        try {
          var url = new URL(location.href);
          if (f === "all") url.searchParams.delete("topic"); else url.searchParams.set("topic", f);
          history.replaceState(null, "", url);
        } catch (e) {}
      });
    });
    var startTopic = new URLSearchParams(location.search).get("topic");
    chips.forEach(function (c) { if (startTopic && c.getAttribute("data-filter") === startTopic.toLowerCase()) c.click(); });

    initLightbox();
    initWall();
    initGameTabs();
  }

  // Fun page: switch between the games (keeps the choice in the address, for example fun.html#detective)
  function initGameTabs() {
    var tabs = Array.prototype.slice.call(document.querySelectorAll("[data-gametab]"));
    if (!tabs.length) return;
    var select = function (id, focus) {
      tabs.forEach(function (t) {
        var on = t.getAttribute("data-gametab") === id;
        t.classList.toggle("is-on", on);
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        if (on && focus) t.focus();
      });
      document.querySelectorAll("[data-gamebox]").forEach(function (b) { b.hidden = b.getAttribute("data-gamebox") !== id; });
      var det = document.querySelector("[data-detective]"), pin = document.querySelector("[data-game]");
      if (id === "detective" && det && det.__start) det.__start();
      if (id === "pin" && pin && pin.__refit) pin.__refit();
    };
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () {
        var id = t.getAttribute("data-gametab");
        select(id);
        try { history.replaceState(null, "", "#" + id); } catch (e) {}
      });
      t.addEventListener("keydown", function (e) {
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        var n = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
        select(n.getAttribute("data-gametab"), true);
      });
    });
    if (location.hash === "#detective") select("detective");
  }

  // Maps page: two columns that keep newest-first order (each map goes to the shorter column).
  var wallItems = null;
  function layoutWall() {
    var wall = document.querySelector(".map-wall");
    if (!wall) return;
    if (!wallItems) wallItems = Array.prototype.slice.call(wall.querySelectorAll(".shot"));
    var n = window.matchMedia("(max-width: 760px)").matches ? 1 : 2;
    var cols = [], heights = [];
    wall.innerHTML = "";
    for (var i = 0; i < n; i++) {
      var c = document.createElement("div"); c.className = "map-wall__col";
      wall.appendChild(c); cols.push(c); heights.push(0);
    }
    wallItems.forEach(function (it) {
      if (it.hidden) { cols[0].appendChild(it); return; }
      var img = it.querySelector("img");
      var ratio = img && img.naturalWidth ? img.naturalHeight / img.naturalWidth : 1;
      var k = heights.indexOf(Math.min.apply(null, heights));
      cols[k].appendChild(it);
      heights[k] += Math.min(ratio, 1.8) + 0.35; // map height plus caption
    });
  }
  function initWall() {
    var wall = document.querySelector(".map-wall");
    if (!wall) return;
    layoutWall();
    var t = null, again = function () { clearTimeout(t); t = setTimeout(layoutWall, 120); };
    wall.querySelectorAll("img").forEach(function (im) { if (!im.complete) im.addEventListener("load", again); });
    window.matchMedia("(max-width: 760px)").addEventListener("change", layoutWall);
    document.querySelectorAll("[data-filter]").forEach(function (ch) { ch.addEventListener("click", function () { setTimeout(layoutWall, 0); }); });
  }

  function fallbackCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text; ta.setAttribute("readonly", "");
    ta.style.position = "fixed"; ta.style.opacity = "0";
    document.body.appendChild(ta); ta.select();
    try { document.execCommand("copy"); } catch (e) {}
    document.body.removeChild(ta);
  }

  function initLightbox() {
    var lb = document.querySelector(".lightbox");
    var triggers = Array.prototype.slice.call(document.querySelectorAll("[data-lightbox]"));
    if (!lb || !triggers.length || typeof lb.showModal !== "function") return;
    var img = lb.querySelector(".lightbox__img");
    var title = lb.querySelector(".lightbox__title");
    var meta = lb.querySelector(".lightbox__meta");
    var view = lb.querySelector(".lightbox__view");
    // The link to the original image waits in a <template> until it has an address, so search engines never meet an empty link
    var slot = lb.querySelector("template[data-lb-original]"), orig = null;
    var current = 0, lastFocus = null;

    var visible = function () { return triggers.filter(function (t) { return !t.closest("figure").hidden; }); };
    var unzoom = function () { view.classList.remove("is-zoomed"); img.style.width = ""; };
    var show = function (i) {
      var list = visible();
      current = (i + list.length) % list.length;
      var t = list[current];
      var s = t.querySelector("img");
      var fig = t.closest("figure");
      img.src = s.src; // the full image, not a smaller copy the page may have shown
      img.alt = s.alt;
      title.textContent = fig.querySelector(".shot__title").textContent;
      meta.textContent = fig.querySelector(".shot__meta").textContent;
      if (slot && !orig) { orig = document.importNode(slot.content, true).firstElementChild; slot.parentNode.replaceChild(orig, slot); }
      if (orig) orig.href = img.src;
      unzoom();
    };
    triggers.forEach(function (t) {
      t.addEventListener("click", function () { lastFocus = t; show(visible().indexOf(t)); lb.showModal(); });
    });
    lb.querySelector("[data-lb-close]").addEventListener("click", function () { lb.close(); });
    lb.querySelector("[data-lb-prev]").addEventListener("click", function () { show(current - 1); });
    lb.querySelector("[data-lb-next]").addEventListener("click", function () { show(current + 1); });
    lb.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") show(current - 1);
      if (e.key === "ArrowRight") show(current + 1);
    });
    lb.addEventListener("click", function (e) { if (e.target === lb) lb.close(); });
    lb.addEventListener("close", function () { unzoom(); if (lastFocus) lastFocus.focus(); });
    view.addEventListener("click", function (e) {
      if (view.classList.contains("is-zoomed")) { unzoom(); return; }
      var r = img.getBoundingClientRect();
      var fx = (e.clientX - r.left) / r.width, fy = (e.clientY - r.top) / r.height;
      var w = Math.max(img.naturalWidth, r.width * 2);
      view.classList.add("is-zoomed");
      img.style.width = w + "px";
      var h = w * r.height / r.width;
      view.scrollLeft = fx * w - view.clientWidth / 2;
      view.scrollTop = fy * h - view.clientHeight / 2;
    });
  }
})();
