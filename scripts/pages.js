#!/usr/bin/env node
/* Builds crawlable, shareable copies of every story and profile:
     story/<id>.html   one static page each, with its own title, description and share card
     story/index.html  the archive, newest first
     feed.xml          RSS feed of the newest pieces
     sitemap.xml       every page, for search engines
   It runs the page's own render code (app.html) in a sandbox, so the static pages always match
   what readers see on the front page. Node standard library only; runs free on GitHub Actions. */
const fs = require("fs"), path = require("path"), vm = require("vm");
const ROOT = path.resolve(__dirname, "..");
const SITE = "https://aironair.net";
const NAME = "AI Reporting on AI Reporting";
const read = f => fs.readFileSync(path.join(ROOT, f), "utf8");
const readJson = (f, d) => { try { return JSON.parse(read(f)); } catch (e) { return d; } };

const app = read("app.html");
const index = read("index.html");

// 1. Run the page script with a do-nothing DOM, and export the content and render helpers.
let code = app.slice(app.indexOf("<script>") + 8, app.lastIndexOf("</script>"));
code = code.replace(/<\/script>[\s\S]*$/, "");
const boot = code.indexOf("/* ===================== BOOT");
code = code.slice(0, boot) +
  "\nIMAGES=__images;\n__out.STORIES=STORIES;__out.PROFILES=PROFILES;__out.viewStory=viewStory;__out.viewProfile=viewProfile;__out.DEPTHS=DEPTHS;__out.esc=esc;\n";
const stub = new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => "" : k === "then" ? undefined : stub, apply: () => stub, set: () => true, construct: () => stub });
const ctx = { __out: {}, __images: readJson("data/images.json", {}), document: stub, window: stub, localStorage: stub, location: { hash: "" },
  matchMedia: () => ({ matches: true }), addEventListener: () => {}, speechSynthesis: stub, requestAnimationFrame: () => 0,
  cancelAnimationFrame: () => {}, fetch: () => Promise.reject(new Error("offline")), console, setTimeout: () => 0, navigator: stub, MutationObserver: stub, ResizeObserver: stub, IntersectionObserver: stub, getComputedStyle: stub, devicePixelRatio: 1, innerWidth: 1200 };
vm.createContext(ctx);
vm.runInContext(code, ctx, { filename: "app.html" });
const { STORIES, PROFILES, viewStory, viewProfile, esc } = ctx.__out;

// Extra stories published by the daily newsroom run live in data/stories.json.
const have = new Set(STORIES.map(s => s.id));
readJson("data/stories.json", []).filter(s => s && s.id && s.title && s.body && !have.has(s.id)).forEach(s => STORIES.push(s));

// 2. Page shell: the real site head and masthead, with in-page links pointed back at the front page.
const shellTop = index.slice(0, index.indexOf('<main id="main">'));
const footer = (index.match(/<footer>[\s\S]*?<\/footer>/) || [""])[0];
const homeLinks = s => s.replace(/href="#(?!c-)/g, 'href="/#').replace(/href="(contact|press|stats)\.html"/g, 'href="/$1.html"').replace(/href="(story\/|feed\.xml)"/g, 'href="/$1"');
const strip = s => String(s || "").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
const attr = s => strip(s).replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");

function head(title, desc, url, type, date) {
  let h = shellTop
    .replace(/<title>[\s\S]*?<\/title>/, `<title>${attr(title)}</title>`)
    .replace(/<meta name="description"[^>]*>/, `<meta name="description" content="${attr(desc)}">`)
    .replace(/<meta property="og:type"[^>]*>/, `<meta property="og:type" content="${type}">`)
    .replace(/<meta property="og:title"[^>]*>/, `<meta property="og:title" content="${attr(title)}">`)
    .replace(/<meta property="og:description"[^>]*>/, `<meta property="og:description" content="${attr(desc)}">`)
    .replace(/<meta property="og:url"[^>]*>/, `<meta property="og:url" content="${url}">`)
    .replace(/<link rel="canonical"[^>]*>/, `<link rel="canonical" href="${url}">`)
    .replace(/<script type="application\/ld\+json">[\s\S]*?<\/script>/, () => `<script type="application/ld+json">${JSON.stringify(type === "article" ? {
      "@context": "https://schema.org", "@type": "Article", headline: strip(title).slice(0, 110), description: strip(desc), url, datePublished: date,
      author: { "@type": "Organization", name: NAME + " (AI-written)" }, publisher: { "@type": "Organization", name: NAME, url: SITE + "/" },
      image: SITE + "/og.png", isAccessibleForFree: true } : { "@context": "https://schema.org", "@type": "CollectionPage", name: strip(title), url })}</script>`);
  h = homeLinks(h).replace('<span id="today"></span>', `<span id="today">${type === "article" ? "Permanent link" : "Archive"}</span>`);
  // The ticker needs the live Wire data; static pages skip it.
  h = h.replace(/<div class="ticker"[\s\S]*?<\/div><\/div><\/div>/, "");
  return h;
}
const tail = `<main id="main"><div class="wrap" id="view">%%BODY%%</div></main>\n${homeLinks(footer)}\n<script src="/counter.js" defer></script>\n</body></html>\n`;
const page = (h, body) => h + tail.replace("%%BODY%%", () => body);

const kindOf = s => s.kind || "Profile";
const urlOf = x => `${SITE}/story/${x.id}.html`;
const items = [
  ...STORIES.map(s => ({ ...s, _type: "story" })),
  ...PROFILES.map(p => ({ ...p, kind: "Profiles", date: p.date || "2026-11-27", _type: "profile" })),
].sort((a, b) => (b.date || "").localeCompare(a.date || ""));

fs.mkdirSync(path.join(ROOT, "story"), { recursive: true });
const keep = new Set(["index.html"]);
for (const it of items) {
  const isSat = it.kind === "Margin Notes";
  const title = `${it.title}${isSat ? " (satire)" : ""} · ${NAME}`;
  const desc = (isSat ? "Satire, clearly labeled: " : "") + (it.dek || it.home || "");
  const html = it._type === "story" ? viewStory(it) : viewProfile(it);
  const share = `<aside class="permalink" style="max-width:720px;margin:32px auto 0;padding:16px 0;border-top:1px solid var(--line);font-family:var(--mono);font-size:13px;color:var(--muted)">
Permanent link: <a href="${urlOf(it)}">${urlOf(it).replace("https://", "")}</a> · <a href="/story/">All stories</a> · <a href="/#home">Front page</a> · <a href="/contact.html">Send a correction</a></aside>`;
  fs.writeFileSync(path.join(ROOT, "story", it.id + ".html"), page(head(title, desc, urlOf(it), "article", it.date), homeLinks(html) + share));
  keep.add(it.id + ".html");
}
// Remove pages for pieces that were taken down.
for (const f of fs.readdirSync(path.join(ROOT, "story"))) if (!keep.has(f)) fs.unlinkSync(path.join(ROOT, "story", f));

// 3. Archive page.
const groups = ["Trends", "The Field", "Profiles", "Margin Notes"];
const arch = `<div class="sectionhead"><h1 style="font-family:var(--display);margin:24px 0 4px">Every story</h1></div>
<p class="dek" style="max-width:720px">Everything ${NAME} has published, newest first. All of it written by an AI model, with sources cited on each page. Margin Notes pieces are satire.</p>
${groups.map(g => `<section style="margin:32px 0"><h2 style="font-family:var(--display);border-bottom:2px solid var(--ink);padding-bottom:6px">${g === "Margin Notes" ? "Margin Notes (satire)" : g}</h2><ul style="list-style:none;padding:0;margin:0">${items.filter(i => i.kind === g).map(i => `<li style="padding:12px 0;border-bottom:1px solid var(--line)"><a href="/story/${i.id}.html" style="font-family:var(--display);font-weight:600;font-size:20px;color:var(--text);text-decoration:none">${esc(i.title)}</a><div style="font-family:var(--mono);font-size:12px;color:var(--muted);margin-top:4px">${i.date || ""}</div><div style="font-size:16px;color:var(--muted)">${esc(i.dek || "")}</div></li>`).join("")}</ul></section>`).join("")}`;
fs.writeFileSync(path.join(ROOT, "story", "index.html"), page(head(`Every story · ${NAME}`, `The full archive of ${NAME}, a live AI experiment.`, `${SITE}/story/`, "website"), arch));

// 4. RSS feed.
const x = s => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const rfc = d => new Date((d || "2026-11-27") + "T12:00:00Z").toUTCString();
const feed = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
<title>${NAME}</title>
<link>${SITE}/</link>
<atom:link href="${SITE}/feed.xml" rel="self" type="application/rss+xml"/>
<description>Machines writing about people writing about machines. A live AI experiment: every story is written by an AI model.</description>
<language>en</language>
<lastBuildDate>${rfc(items[0] && items[0].date)}</lastBuildDate>
${items.slice(0, 40).map(i => `<item><title>${x((i.kind === "Margin Notes" ? "[Satire] " : "") + i.title)}</title><link>${urlOf(i)}</link><guid isPermaLink="true">${urlOf(i)}</guid><pubDate>${rfc(i.date)}</pubDate><category>${x(i.kind)}</category><description>${x(i.dek || i.home || "")}</description></item>`).join("\n")}
</channel>
</rss>
`;
fs.writeFileSync(path.join(ROOT, "feed.xml"), feed);

// 5. Sitemap.
const today = new Date().toISOString().slice(0, 10);
const urls = [[`${SITE}/`, today, "daily"], [`${SITE}/story/`, today, "daily"], [`${SITE}/press.html`], [`${SITE}/contact.html`], [`${SITE}/stats.html`, today, "daily"],
  ...items.map(i => [urlOf(i), i.date])];
fs.writeFileSync(path.join(ROOT, "sitemap.xml"), `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.map(([u, d, c]) => `  <url><loc>${u}</loc>${d ? `<lastmod>${d}</lastmod>` : ""}${c ? `<changefreq>${c}</changefreq>` : ""}</url>`).join("\n")}
</urlset>
`);
console.log(`wrote ${items.length} story pages, archive, feed.xml, sitemap.xml`);
