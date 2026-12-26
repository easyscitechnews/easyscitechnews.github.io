#!/usr/bin/env python3
"""Easy SciTech: collects news and builds the website. No extra packages needed.

python3 build.py           collect news, then build the site into ./site
python3 build.py --offline build only, using the news already saved
"""
import html, json, os, re, shutil, sys, urllib.request, zlib
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime, format_datetime
from pathlib import Path
from art import Pictures

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "site"
UTC = timezone.utc
esc = lambda s: html.escape(str(s), quote=True)
load = lambda p, d=None: json.loads((ROOT / p).read_text("utf-8")) if (ROOT / p).exists() else d
CFG = load("config.json")

TOPICS = {
 "AI": r"\bAI\b|artificial intelligence|machine learning|chatbot|ChatGPT|OpenAI|Anthropic|Claude|Gemini|neural network|language model",
 "Space": r"\bNASA\b|\bESA\b|\bspace(craft|x|walk)?\b|moon|mars\b|planet|galax|astronom|telescope|asteroid|comet|rocket|satellite|\bstars?\b|hubble|webb|orbit|rover|cosmic|universe|APOD",
 "Health": r"health|cancer|disease|brain|alzheimer|vaccine|medic|drug|patient|virus|aging|protein|synaps|hospital|therapy|heart\b|diabetes",
 "Climate and energy": r"climate|\bCOP\d+|energy|solar (panel|power|cell)|battery|batteries|carbon|emission|warming|plastic|ozone|rising seas|greenland|geothermal|pollut|forever chemicals|data center.*power|wind (power|farm)|nuclear|fusion|environment",
 "Internet and security": r"security|hack|privacy|encrypt|malware|ransomware|breach|social media|internet|\bMeta\b|TikTok|safety lawsuit|online",
}
ORDER = ["AI", "Space", "Health", "Climate and energy", "Internet and security", "Technology", "Science"]
SKIP = re.compile(r"\bdeals?\b.*(\$|%|off|best|save)|coupon|promo code|gift guide|best .* deals|sponsored|\bwebinar\b", re.I)
AD = re.compile(r"sponsored (by|content|article)|this is a sponsored|partner content|(article|post|story|content) is brought to you by", re.I)
STOP = set("the a an of to in on for and or is are was with from by at as its it this that how why what new will can could may says after over into you your their has have be not about more than first scientists researchers study".split())

# ---------- collect ----------
def clean(s):
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s or "")
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def note_from(s, title):
    if "Today’s APOD" in clean(s) or "Discuss APOD" in clean(s):   # NASA's daily picture: skip the page menu
        s = clean(s).split("Explanation:", 1)[1] if "Explanation:" in clean(s) else ""
    s = re.sub(r"(The post .* appeared first on .*|Read more.*|Continue reading.*|\[…\]|\[\.\.\.\])$", "", clean(s)).strip()
    if s.lower().startswith(title.lower()): s = s[len(title):].strip(" .:-")
    w = s.split()
    n = CFG["note_words"]
    return " ".join(w[:n]).rstrip(",;:. ") + "…" if len(w) > n else s

def when(s):
    s = (s or "").strip()
    s = re.sub(r"\bEST$", "-0500", s); s = re.sub(r"\bEDT$", "-0400", s)
    try: d = parsedate_to_datetime(s)
    except Exception:
        try: d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception: return None
    return (d if d.tzinfo else d.replace(tzinfo=UTC)).astimezone(UTC)

def parse_feed(raw, src, now):
    if b"<!ENTITY" in raw: raise ValueError("unsafe feed")
    root, out = ET.fromstring(raw), []
    tag = lambda e: e.tag.split("}")[-1].lower()
    for it in (e for e in root.iter() if tag(e) in ("item", "entry")):
        f, link = {}, ""
        for c in it:
            t = tag(c)
            if t == "link":
                if c.get("href"):
                    if c.get("rel", "alternate") == "alternate": link = link or c.get("href")
                else: link = link or (c.text or "")
            elif t not in f: f[t] = "".join(c.itertext())
        title, link = re.sub(r"^APOD: .*? [–-] ", "Space picture of the day: ", clean(f.get("title"))), link.strip()
        d = when(f.get("pubdate") or f.get("published") or f.get("date") or f.get("updated"))
        if not title or not d or not re.match(r"https?://", link) or SKIP.search(title): continue
        if d > now + timedelta(hours=1) or d < now - timedelta(days=45): continue
        note = note_from(f.get("description") or f.get("summary") or f.get("content") or "", title)
        if AD.search(note + " " + " ".join(f.values())[:20000]): continue
        out.append(dict(title=title[:220], link=link, source=src["name"], date=d.isoformat(timespec="seconds"),
                        note=note, topic=src["topic"] if src.get("fixed") else topic_of(title + " " + note, title, src["topic"])))
    return out

def topic_of(text, title, default):
    text = re.sub(r"Department of Energy", "", text)
    best, score = default, 0
    for t, rx in TOPICS.items():
        flags = 0 if t in ("AI",) else re.I
        s = 3 * len(re.findall(rx, title, flags)) + len(re.findall(rx, text, flags))
        if s > score: best, score = t, s
    return best

def fetch(url):
    if not url.startswith("https://"): raise ValueError("feeds must use https")
    r = urllib.request.Request(url, headers={"User-Agent": f"{CFG['name'].replace(' ','')}Bot/1.0 (+{CFG['url']})",
                                             "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml"})
    with urllib.request.urlopen(r, timeout=25) as f:
        raw = f.read(6_000_001)
    if len(raw) > 6_000_000: raise ValueError("feed too large")
    return raw

words = lambda t: {w for w in re.findall(r"[a-z0-9]{3,}", t.lower()) if w not in STOP}
def similar(a, b):
    a, b = words(a), words(b)
    return len(a & b) >= 3 and len(a & b) / max(1, min(len(a), len(b))) >= .5

def collect(now):
    old = {s["link"]: s for s in load("data/stories.json", []) if not AD.search(s.get("note", ""))}
    ok = 0
    for src in load("content/sources.json"):
        try:
            items = parse_feed(fetch(src["feed"]), src, now)
            for s in items: old[s["link"]] = {**s, "date": old.get(s["link"], s)["date"]}
            ok += bool(items); print(f"OK    {src['name']}: {len(items)} stories")
        except Exception as e:
            print(f"SKIP  {src['name']}: {type(e).__name__} {e}")
    save(rank(list(old.values())), now)
    return ok

def rank(stories):
    """heat = how many different news sources reported the same thing within 3 days."""
    info = [(s, datetime.fromisoformat(s["date"]).timestamp(), words(s["title"])) for s in stories]
    for s, d, w in info:
        near = [o for o, od, ow in info if abs(od - d) < 259200 and o["source"] != s["source"]
                and len(w & ow) >= 3 and len(w & ow) / min(len(w), len(ow)) >= .5]
        s["heat"] = max(1 + len({o["source"] for o in near}), s.get("heat", 1))
    return stories

def pick(stories, n):
    """The most reported stories, never the same event twice, sources mixed."""
    out, used = [], {}
    pool = sorted(stories, key=lambda s: (s["heat"], s["date"]), reverse=True)
    while pool and len(out) < n:
        s = min(pool[:40], key=lambda s: (-s["heat"], used.get(s["source"], 0)))
        pool.remove(s)
        if any(similar(s["title"], o["title"]) for o in out): continue
        out.append(s); used[s["source"]] = used.get(s["source"], 0) + 1
    return out

def save(stories, now):
    (ROOT / "data").mkdir(exist_ok=True)
    dump = lambda p, d: (ROOT / p).write_text(json.dumps(d, indent=1, ensure_ascii=False), "utf-8")
    stories = sorted(stories, key=lambda s: s["date"], reverse=True)
    best = load("data/months.json", {})
    for m in {s["date"][:7] for s in stories}:
        links, merged = set(), []
        for s in [s for s in stories if s["date"][:7] == m] + best.get(m, []):
            if s["link"] not in links: links.add(s["link"]); merged.append(s)
        best[m] = pick(merged, 8)
    dump("data/months.json", dict(sorted(best.items())))
    cut = (now - timedelta(days=45)).isoformat()
    old = (now - timedelta(days=180)).isoformat()   # keep a few older stories, so no topic is ever empty
    keep, n = [], {}
    for s in stories:
        n[s["topic"]] = n.get(s["topic"], 0) + 1
        if s["date"] > cut or (s["date"] > old and n[s["topic"]] <= 20): keep.append(s)
    dump("data/stories.json", keep)

# ---------- pages ----------
PAGES = [("index", "Today"), ("week", "This week"), ("year", "This year"), ("decade", "This decade"), ("century", "This century"),
         ("articles", "Our articles"), ("words", "Easy words"), ("about", "About")]
HEAD = {
 "index": ("Tech and science news, from today to the next century", "Short, clear and easy to read. Tap a ring to travel in time."),
 "week": ("This week in tech and science", "Choose a day to see its stories."),
 "year": ("One year back, one year ahead", "The big moments of the last 12 months, and what comes next."),
 "decade": ("Ten years back, ten years ahead", "The discoveries that changed our lives, and the plans to watch."),
 "century": ("A hundred years back, a hundred years ahead", "How we got here, and where experts think we are going."),
 "articles": ("Our articles", "Useful topics, explained in easy English."),
 "words": ("Hard words made easy", "Short meanings for words you will see in the news."),
 "about": ("How this website works", "Where the news comes from, and what we do with it."),
}
RINGS = [("century", "Century", 236, "#1b5e80", "#fff"), ("decade", "Decade", 190, "#46b3ae", "#0b2c43"), ("year", "Year", 144, "#c43d1c", "#fff"),
         ("week", "Week", 98, "#f7a12b", "#0b2c43"), ("index", "Today", 54, "#ffe27a", "#0b2c43")]

def seo(now):
    """The title and description that Google and shared links show. Written with words that people search for."""
    y = now.year if now.month > 2 else now.year - 1
    a, b = now - timedelta(days=6), now
    span = f"{a.day} to {b.day} {b:%B %Y}" if a.month == b.month else f"{a.day} {a:%B} to {b.day} {b:%B %Y}"
    n = CFG["name"]
    return {
     "index": (f"{n}: tech and science news in easy English", "Free daily news about AI, space, health, climate, internet safety and new technology. Short, clear and easy to read."),
     "week": (f"Science and tech news this week, {span}", "The main science and technology stories of this week, day by day, with short previews and links to the full stories."),
     "year": (f"Biggest science and tech news of {y}, and what comes in {y + 1}", f"The big science, space, AI and health moments of {y}, and the events to watch in {y + 1}. In easy English."),
     "decade": ("Top discoveries of the last 10 years, and the next 10", "From ChatGPT and mRNA vaccines to the James Webb telescope: what changed our lives, and the plans to watch."),
     "century": ("100 years of inventions, and predictions to the year 2100", "A simple timeline of great inventions and discoveries since the 1920s, and what experts expect in the next hundred years."),
     "articles": (f"Easy science and technology articles | {n}", "Short and useful articles about science, space and staying safe online, written in easy English."),
     "words": ("Easy meanings of science and tech words", "What is AI? What is a black hole? What is DNA? Short, simple meanings for hard words in the news."),
     "about": (f"About {n}: how it works", f"Where {n} gets its news, how stories are chosen, and how your privacy is protected."),
    }

def labels(k, title, desc, url):
    """Hidden labels (structured data) that help Google understand the site."""
    home = url + "/"
    site = {"@type": "WebSite", "@id": home + "#site", "name": CFG["name"], "url": home, "inLanguage": "en", "description": CFG["tagline"], "publisher": {"@id": home + "#org"}}
    org = {"@type": "Organization", "@id": home + "#org", "name": CFG["name"], "url": home, "logo": home + "assets/icon-512.png"}
    here = home if k == "index" else f"{home}{k}.html"
    page = {"@type": {"about": "AboutPage", "words": "WebPage"}.get(k, "CollectionPage"), "@id": here + "#page", "url": here, "name": title, "description": desc, "isPartOf": {"@id": home + "#site"}}
    g = [site, org, page]
    if k != "index":
        g.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Today", "item": home}, {"@type": "ListItem", "position": 2, "name": dict(PAGES).get(k, title), "item": here}]})
    for a in articles():
        if a["slug"] == k: g.append({"@type": "Article", "headline": a["title"], "description": desc, "image": home + "assets/share.png", "datePublished": a["date"], "dateModified": a.get("updated", a["date"]), "author": {"@id": home + "#org"}, "publisher": {"@id": home + "#org"}, "mainEntityOfPage": here})
    if k == "words":
        g.append({"@type": "DefinedTermSet", "name": title, "url": here, "hasDefinedTerm": [{"@type": "DefinedTerm", "name": w["word"], "description": w["text"]} for w in GLOSS]})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False).replace("<", "\\u003c") + "</script>"

def rings(cur):
    o = '<svg class="rings" viewBox="0 0 480 240" role="group" aria-label="Choose a time">'
    for k, label, r, fill, ink in RINGS:
        here = ' aria-current="page"' if k == cur else ""
        y = 240 - r + (30 if k != "index" else 36)
        o += (f'<a href="{k}.html"{here} aria-label="{label}"><path d="M{240-r} 240a{r} {r} 0 0 1 {2*r} 0z" fill="{fill}"/>'
              f'<text x="240" y="{y}" fill="{ink}">{label}</text></a>')
    return o + "</svg>"

GLOSS = load("content/glossary.json")
def easy_words(text):
    hit = [g for g in GLOSS if any(re.search(r"(?<!\w)" + re.escape(m) + r"(?!\w)", text, 0 if m.isupper() or m[:2] == "AI" else re.I) for m in g["match"])]
    if any(g["word"] == "AI agent" for g in hit): hit = [g for g in hit if not g["word"].startswith("Artificial")]
    if not hit: return ""
    return ('<details><summary>Easy words</summary><dl>' + "".join(f'<dt>{esc(g["word"])}</dt><dd>{esc(g["text"])}</dd>' for g in hit[:3]) + "</dl></details>")

PIC = Pictures()   # the pictures of the page being built
nice = lambda d: f"{d.day} {d:%b %Y}"
def story(s, lead=False):
    d = datetime.fromisoformat(s["date"])
    many = f'<span class="many">In {s["heat"]} news sources</span>' if s.get("heat", 1) > 1 else ""
    note = f'<p class="note">{esc(s["note"])}</p>' if s.get("note") else ""
    return (f'<article class="story{" lead" if lead else ""}" data-topic="{esc(s["topic"])}" data-source="{esc(s["source"])}">{PIC.svg(s["title"], s["topic"], "#ffe27a" if lead else "")}<div class="txt"><span class="topic">{esc(s["topic"])}</span>'
            f'<h3><a href="{esc(s["link"])}" target="_blank" rel="noopener">{esc(s["title"])}</a></h3>{note}'
            f'<div class="meta"><span>{esc(s["source"])}</span><time datetime="{esc(s["date"])}">{nice(d)}</time>{many}</div>'
            f'{easy_words(s["title"] + " " + s.get("note", ""))}</div></article>')

def filters(stories, key):
    have = [t for t in ORDER if any(s["topic"] == t for s in stories)]
    return ('<div class="tools chips" role="group" aria-label="Topics"><button type="button" data-t="" aria-pressed="true">All topics</button>'
            + "".join(f'<button type="button" data-t="{t}" aria-pressed="false">{t}</button>' for t in have) + '</div>')

def search_index(st):
    """Everything the search box can find: stories, big events and easy words."""
    out, seen = [], set()
    for s in st[:2000] + [s for v in load("data/months.json", {}).values() for s in v]:
        if s["link"] in seen: continue
        seen.add(s["link"])
        out.append(dict(k="Story", t=s["title"], x=s.get("note", ""), u=s["link"], m=f'{s["source"]}, {nice(datetime.fromisoformat(s["date"]))}', g=s["topic"]))
    today = datetime.now(UTC).date().isoformat()
    for e in load("content/timeline.json"):
        if e.get("future") and e["date"] < today: continue
        out.append(dict(k="Looking ahead" if e.get("future") else "Big event", t=e["title"], x=e["text"], u=e["url"], m=e["label"], g=e["topic"]))
    for a in articles(): out.insert(0, dict(k="Our article", t=a["title"], x=a["description"], u=CFG["url"].rstrip("/") + f'/{a["slug"]}.html', m=nice(a["day"]), g=a["topic"]))
    for g in GLOSS: out.append(dict(k="Easy word", t=g["word"], x=g["text"], u="", m="", g=" ".join(g["match"])))
    return out

MIN = 5   # every heading shows at least this many stories
def grid(items, lead=False): return '<div class="grid">' + "".join(story(s, lead and i == 0) for i, s in enumerate(items)) + "</div>"
EMPTY = "<p>No stories yet. The first ones will appear after the next update.</p>"

def newest(pool, n, used):
    """The newest stories, with sources mixed and no event shown twice."""
    out, count, limit = [], {}, max(2, n // 2)
    for strict in (True, False):
        for s in pool:
            if len(out) >= n: break
            if s in out or any(similar(s["title"], o["title"]) for o in used + out): continue
            if strict and count.get(s["source"], 0) >= limit: continue
            count[s["source"]] = count.get(s["source"], 0) + 1; out.append(s)
    return sorted(out, key=lambda s: s["date"], reverse=True)

def page_today(st, now):
    if not st: return EMPTY
    arts = articles()
    n = max(MIN, CFG["stories_per_topic"])
    fresh = [s for s in st if datetime.fromisoformat(s["date"]) > now - timedelta(hours=48)]
    top = sorted(fresh if len(fresh) > n else st[:40], key=lambda s: (s["heat"], s["date"]), reverse=True)
    first = newest(top, n + 1, []); first.sort(key=lambda s: (s["heat"], s["date"]), reverse=True)
    head = grid(first, True)
    used, parts = list(first), ""
    for t in ORDER:
        own = [s for s in st if s["topic"] == t]
        got = newest(own, n, used)
        if len(got) < MIN and t in TOPICS:   # borrow stories that also talk about this topic
            got += newest([s for s in st if s["topic"] != t and re.search(TOPICS[t], s["title"], 0 if t == "AI" else re.I)], n - len(got), used + got)
        if len(got) < MIN: continue
        used += got
        parts += f'<section class="day"><h2>{t}</h2>{grid([{**s, "topic": t} for s in got])}</section>'
    return (f'<h2>Newest stories <small>Updated <time datetime="{now.isoformat(timespec="seconds")}">{nice(now)}</time></small></h2>'
            + filters(used, "today") + f'<section class="day">{head}</section>' + (f'<section class="next"><h2>Our articles</h2>{article_cards(arts[:3])}</section>' if arts else "") + parts)

def page_week(st, now):
    groups, days, pool = [], [], []
    for i in range(7):
        d = (now - timedelta(days=i)).date()
        got = [s for s in st if s["date"][:10] == d.isoformat()]
        if not got: continue
        days.append(d); pool += got
        best = pick(pool, CFG["stories_per_day_on_week"])
        if len(best) >= MIN: groups.append([days, pool, best]); days, pool = [], []
    if days and groups:   # a quiet last day joins the day before it in the list
        g = groups[-1]; g[0] += days; g[1] += pool; g[2] = pick(g[1], CFG["stories_per_day_on_week"])
    elif days: groups.append([days, pool, pick(pool, 12)])
    if not groups: return EMPTY
    name = lambda ds, f: " and ".join(f(d) for d in ds) if len(ds) < 3 else f(ds[0]) + " to " + f(ds[-1])
    tabs = "".join(f'<a href="#day-{ds[0]}">{name(ds, lambda d: f"{d:%A}")}<small>{name(ds, lambda d: f"{d.day} {d:%b}")}</small></a>' for ds, _, _ in groups)
    return (f'<nav class="days" aria-label="Days">{tabs}</nav>' + filters([s for g in groups for s in g[2]], "week")
            + "".join(f'<section class="day" id="day-{ds[0]}"><h2>{name(ds, lambda d: f"{d:%A}")} <small>{name(ds, lambda d: f"{d.day} {d:%B}")}</small></h2>{grid(g)}</section>' for ds, _, g in groups))

def years(d, n):
    try: return d.replace(year=d.year + n)
    except ValueError: return d.replace(year=d.year + n, day=28)

def line(items):
    return '<ol class="line">' + "".join(
        f'<li><div class="when">{PIC.svg(e["title"], e["topic"])}<div class="date">{esc(e["label"])}</div></div><div><h3><a href="{esc(e["url"])}" target="_blank" rel="noopener">{esc(e["title"])}</a></h3>'
        f'<p>{esc(e["text"])}</p><div class="meta"><span>{esc(e["topic"])}</span>'
        + (f'<span class="sure" data-s="{esc(e["sure"])}">{esc(e["sure"])}</span>' if e.get("future") else "") + "</div></div></li>" for e in items) + "</ol>"

def page_span(n, level, now):
    today = now.date(); lo, hi = years(today, -n), years(today, n)
    ev = [e for e in load("content/timeline.json") if e["level"] >= level]
    at = lambda e: datetime.fromisoformat(e["date"]).date()
    back = sorted([e for e in ev if not e.get("future") and lo <= at(e) <= today], key=at, reverse=True)
    ahead = sorted([e for e in ev if e.get("future") and today <= at(e) <= hi], key=at)
    if len(back) < MIN: back = sorted([e for e in load("content/timeline.json") if not e.get("future") and at(e) <= today], key=at, reverse=True)[:MIN]
    if len(ahead) < MIN: ahead = sorted([e for e in load("content/timeline.json") if e.get("future") and at(e) >= today], key=at)[:MIN]
    months, saved = load("data/months.json", {}), ""
    if level == 1:
        for m in sorted(months, reverse=True):
            md = datetime.fromisoformat(m + "-01").date()
            if md >= lo.replace(day=1) and len(months[m]) >= MIN: saved += f'<h3 class="month">{md:%B %Y}</h3><div class="grid">' + "".join(story(s) for s in months[m][:6]) + "</div>"
        title = "Stories we saved each month"
    elif level == 2:
        title = "Stories we saved each year"
        for y in sorted({m[:4] for m in months if int(m[:4]) < today.year and int(m[:4]) >= today.year - 10}, reverse=True):
            best = pick([s for m, v in months.items() if m[:4] == y for s in v], 6)
            saved += f'<h3 class="month">{y}</h3><div class="grid">' + "".join(story(s) for s in best) + "</div>"
    out = '<div class="two">'
    out += "<section><h2>Looking back</h2>" + (line(back) if back else "<p>The stories below are our record of this time.</p>") + "</section>"
    out += "<section><h2>Looking ahead</h2>" + ('<p class="hint">Each item shows how sure it is. Plans can change.</p>' + line(ahead) if ahead else "<p>No dated plans right now.</p>") + "</section></div>"
    return out + (f'<section><h2>{title}</h2>{saved}</section>' if saved else "")

def page_words():
    return '<dl class="words">' + "".join(f'<div>{PIC.svg(g["word"], "Technology")}<dt>{esc(g["word"])}</dt><dd>{esc(g["text"])}</dd></div>' for g in sorted(GLOSS, key=lambda g: g["word"].lower())) + "</dl>"

def page_about():
    src = "".join(f'<li>{esc(s["name"])}</li>' for s in {x["name"]: x for x in load("content/sources.json")}.values())
    mail = f'<h2>Contact</h2><p>Write to <a href="mailto:{esc(CFG["contact_email"])}">{esc(CFG["contact_email"])}</a>.</p>' if CFG["contact_email"] else ""
    counter = "We count visits and taps on links with GoatCounter, so we know what people like to read. It does not use cookies, and we cannot see who you are. " if CODE else "It has no tracking code. "
    return f'''<div class="prose"><h2>The news</h2><p>A computer program collects headlines several times a day from the public news feeds of the sources below. We show the headline, a link and, if the source gives one, a short preview in its own words. The short previews on the very first stories were written by AI. The full story stays on the website that wrote it.</p>
<ul class="srcs">{src}</ul><h2>How stories are chosen</h2><p>Stories that more news sources report are shown first. After that, the newest come first. Each topic shows at least 5 stories, so a quiet topic may include some older ones. The date is on every story. The topic label is chosen by the program, so it can sometimes be wrong.</p>
<h2>Our articles</h2><p>Our own articles are written with the help of AI. We link to the sources, so you can check the facts.</p><h2>The time pages</h2><p>The big events on the year, decade and century pages were chosen and written with the help of AI. Each one links to a page where you can check it. Items move off the page when their time passes.</p>
<h2>Looking ahead</h2><p>"Certain" means nature or a clock sets the date, such as an eclipse. "Planned" means a team has a date, but it can move. "Estimate" comes from experts' calculations.</p>
<h2>The pictures</h2><p>The pictures are drawings made for this website. They are not photos of the real event. The program picks one that fits the words in the headline.</p><h2>Search</h2><p>The search box looks in this website first: our saved stories, big events and easy words. If nothing matches, it opens a Google search in a new tab.</p><h2>Your privacy</h2><p>This website has no ads and no sign-up. {counter}The company that hosts it may see your internet address when a page loads. The words you search for go to another website only when nothing is found here, or when you tap a web search button.</p>{mail}</div>'''

def more(k, now):
    """The buttons at the end of each page. They lead to websites with more stories."""
    data = load("content/more.json"); m = data.get(k, data["index"])
    y = str(now.year if now.month > 1 else now.year - 1)   # in January the new year's page is still almost empty
    links = "".join(f'<a href="{esc(u.replace("{year}", y))}" target="_blank" rel="noopener"><b>{esc(n.replace("{year}", y))}</b><span>{esc(t)}</span></a>' for n, t, u in m["links"])
    return (f'<section class="more" aria-labelledby="more-{k}"><div class="wrap"><h2 id="more-{k}">{esc(m["title"])}</h2><p>{esc(m["text"])} Each button opens in a new tab.</p>'
            f'<div class="btns">{links}</div></div></section>')

# ---------- our own articles: one file each in content/articles ----------
def inline(t):
    t = esc(t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)

def markdown(text):
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        rows = block.strip().split("\n")
        if rows[0].startswith("## "):
            out.append(f"<h2>{inline(rows[0][3:])}</h2>"); rows = rows[1:]
            if not rows: continue
        if rows[0].startswith("- "): out.append("<ul>" + "".join(f"<li>{inline(x[2:])}</li>" for x in rows) + "</ul>")
        elif re.match(r"\d+\. ", rows[0]): out.append("<ol>" + "".join(f"<li>{inline(re.sub(r'^[0-9]+[.] ', '', x))}</li>" for x in rows) + "</ol>")
        elif rows[0].startswith("|"):
            cells = [[inline(c.strip()) for c in x.strip().strip("|").split("|")] for x in rows]
            out.append('<div class="scroll" tabindex="0" role="region" aria-label="Table"><table><thead><tr>' + "".join(f'<th scope="col">{c}</th>' for c in cells[0]) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f'<th scope="row">{c}</th>' if i == 0 else f"<td>{c}</td>" for i, c in enumerate(x)) + "</tr>" for x in cells[1:]) + "</tbody></table></div>")
        else: out.append(f"<p>{inline(' '.join(rows))}</p>")
    return "".join(out)

def articles():
    out = []
    for f in (ROOT / "content/articles").glob("*.md"):
        head, text = f.read_text("utf-8").split("\n\n", 1)
        a = dict(x.split(": ", 1) for x in head.split("\n")); a["slug"] = f.stem; a["body"] = text
        a["day"] = datetime.fromisoformat(a["date"]); a["minutes"] = max(1, round(len(text.split()) / 180))
        out.append(a)
    return sorted(out, key=lambda a: (a["date"], a["slug"]), reverse=True)

def article_cards(arts):
    return '<div class="grid">' + "".join(f'<article class="ours"><a href="{a["slug"]}.html">{PIC.named(a["picture"])}<h3>{esc(a["title"])}</h3></a><p>{esc(a["description"])}</p>'
        f'<div class="meta"><span>{nice(a["day"])}</span><span>{a["minutes"]} minute read</span></div></article>' for a in arts) + "</div>"

def page_article(a, arts):
    more_ = [x for x in arts if x is not a][:3]
    return (f'<article class="prose post">{markdown(a["body"])}<p class="hint">Written with the help of AI and checked against the sources linked above.{" Found a mistake? Write to " + esc(CFG["contact_email"]) + "." if CFG["contact_email"] else ""}</p></article>'
            + (f'<section class="next"><h2>More of our articles</h2>{article_cards(more_)}</section>' if more_ else ""))

def nav(cur):
    return "".join(f'<a href="{k}.html"{" aria-current=page" if k == cur else ""}>{l}</a>' for k, l in PAGES if k != "articles" or articles())

def PIC_BIG(k):
    a = next((a for a in articles() if a["slug"] == k), None)
    return f'<div class="big">{Pictures().whole(a["picture"])}</div>' if a else ""

def main_html(k, body, now):
    h, sub = HEAD[k]
    return f'<section class="hero" data-page="{k}"><div class="wrap"><div class="say"><h1>{h}</h1><p>{sub}</p></div>{PIC_BIG(k) or rings(k)}</div></section><main id="main" class="wrap">{body}</main>{more(k, now)}'

GOOGLE = f'<meta name="google-site-verification" content="{esc(CFG["google_verification"])}">' if CFG.get("google_verification") else ""
FONTS = ''.join(f'<link rel="preload" href="assets/fonts/{f}-normal.woff2" as="font" type="font/woff2" crossorigin>' for f in ('gabarito-latin-700', 'atkinson-hyperlegible-latin-400'))
CODE = re.sub(r'[^a-z0-9-]', '', CFG.get('goatcounter', '').lower())   # visitor counter, off while empty
FOOT = f'<footer><div class="wrap"><p><b>{esc(CFG["name"])}</b></p><p>Headlines belong to the news sources that wrote them.</p><p><a href="about.html">How this website works</a></p>{'<p id="visits" hidden></p>' if CODE else ''}</div></footer>'
def header(cur): return f'<a class="skip" href="#main">Go to the stories</a><header><div class="wrap"><a class="logo" href="index.html">{esc(CFG["name"])}</a><nav aria-label="Main">{nav(cur)}</nav><form class="search" role="search" action="https://www.google.com/search"><label for="q">Search</label><input id="q" name="q" type="search" autocomplete="off" maxlength="100" placeholder="Search"><button>Search</button></form></div></header><section id="results" class="wrap" aria-live="polite" hidden></section>'

def build(now):
    st = load("data/stories.json", [])
    global PIC
    make = {"index": lambda: page_today(st, now), "week": lambda: page_week(st, now), "year": lambda: page_span(1, 1, now), "decade": lambda: page_span(10, 2, now),
            "century": lambda: page_span(100, 3, now), "articles": lambda: article_cards(articles()), "words": page_words, "about": page_about}
    body = {}
    for k in make:
        PIC = Pictures(); body[k] = make[k](); body[k] = PIC.sheet() + body[k]
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / "search.json").write_text(json.dumps(search_index(st), ensure_ascii=False, separators=(",", ":")), "utf-8")
    url = CFG["url"].rstrip("/")
    SEO = seo(now)
    ver = lambda f: f"assets/{f}?v={zlib.crc32((ROOT / 'assets' / f).read_bytes()):x}"   # new address when the file changes
    count = f'<script data-goatcounter="https://{CODE}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>' if CODE else ""
    arts = articles()
    for a in arts:
        PIC = Pictures(); k = a["slug"]; html_ = page_article(a, arts); body[k] = PIC.sheet() + html_
        HEAD[k] = (esc(a["title"]), f'{nice(a["day"])}, {a["minutes"]} minute read'); SEO[k] = (a["title"], a["description"])
    pages = [p for p in PAGES if p[0] != "articles" or arts] + [(a["slug"], a["title"]) for a in arts]
    for k, label in pages:
        path = "" if k == "index" else f"{k}.html"
        title, desc = SEO[k]
        (OUT / f"{k}.html").write_text(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>{GOOGLE}<meta name="description" content="{esc(desc)}"><link rel="canonical" href="{esc(url)}/{path}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{esc(url)}/{path}">
<meta name="theme-color" content="#0b2c43"><meta property="og:site_name" content="{esc(CFG["name"])}"><meta property="og:image" content="{esc(url)}/assets/share.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(CFG["name"])}: tech and science news in easy English"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="assets/icon-192.png"><link rel="alternate" type="application/rss+xml" title="{esc(CFG["name"])}" href="feed.xml">
{FONTS}<link rel="stylesheet" href="{ver("style.css")}">{labels(k, title, desc, url)}</head><body>{header(k)}{main_html(k, body[k], now)}{FOOT}<dialog id="look" aria-labelledby="look-title"></dialog><script src="{ver("app.js")}"></script>{count}</body></html>''', "utf-8")
    (OUT / "404.html").write_text(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Page not found</title><body style="font:18px/1.5 sans-serif;margin:15vh auto;max-width:30em;padding:0 20px"><h1>We cannot find this page</h1><p>The address may have a mistake. <a href="{esc(url)}/">Go to today\'s news</a>.</p></body></html>', "utf-8")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
        f'<url><loc>{esc(url)}/{"" if k == "index" else k + ".html"}</loc><lastmod>{now:%Y-%m-%d}</lastmod></url>' for k, _ in pages) + "</urlset>", "utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {url}/sitemap.xml\n")
    items = "".join(f'<item><title>{esc(s["title"])}</title><link>{esc(s["link"])}</link><guid>{esc(s["link"])}</guid><pubDate>{format_datetime(datetime.fromisoformat(s["date"]))}</pubDate></item>' for s in st[:30])
    (OUT / "feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{esc(CFG["name"])}</title><link>{esc(url)}/</link><description>{esc(CFG["tagline"])}</description>{items}</channel></rss>', "utf-8")
    return body

if __name__ == "__main__":
    now = datetime.now(UTC)
    ok = 1 if "--offline" in sys.argv else collect(now)
    build(now)
    print("Website built.")
    if not ok:
        print("ERROR: no news source answered. The old stories are still shown."); sys.exit(3)
