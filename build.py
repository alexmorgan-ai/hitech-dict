#!/usr/bin/env python3
"""Build the static site into dist/ (stdlib only).

  python3 build.py            # dist/index.html, dist/w/<id>.html, sitemap, favicon
  python3 scripts/render_og.py  # dist/og/<id>.png share cards (needs playwright/patchright)
"""
import html, json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).parent
DIST = ROOT / "dist"
SITE = "https://hitech-dict.alexmorgan.workers.dev"
REPO = "https://github.com/alexmorgan-ai/hitech-dict"

CATS = {
    "office":  {"label": "משרד",        "color": "var(--c-office)",  "og": "#2357ff"},
    "money":   {"label": "כסף",         "color": "var(--c-money)",   "og": "#16915f"},
    "ai":      {"label": "AI",          "color": "var(--c-ai)",      "og": "#7c5cff"},
    "army":    {"label": "צבא → הייטק", "color": "var(--c-army)",    "og": "#c7691c"},
    "culture": {"label": "תרבות",       "color": "var(--c-culture)", "og": "#e0444b"},
}
FIELDS = ("id", "term", "tr", "cat", "def", "ex")


def load():
    entries = json.loads((ROOT / "data" / "entries.json").read_text("utf-8"))
    seen = set()
    for e in entries:
        missing = [f for f in FIELDS if not e.get(f)]
        if missing:
            sys.exit(f"entry {e.get('id')!r} missing {missing}")
        if e["cat"] not in CATS:
            sys.exit(f"entry {e['id']!r}: unknown category {e['cat']!r}")
        if e["id"] in seen or not all(c.isalnum() or c == "-" for c in e["id"]):
            sys.exit(f"bad or duplicate id {e['id']!r}")
        seen.add(e["id"])
    return entries


def share_page(e):
    t, d = html.escape(e["term"]), html.escape(e["def"])
    title = f"{t} · מילון ההייטק"
    url = f"{SITE}/w/{e['id']}"
    return f"""<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="מילון ההייטק">
<meta property="og:locale" content="he_IL">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og/{e['id']}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{t}: {d}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{SITE}/og/{e['id']}.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<script>location.replace("/#{e['id']}")</script>
<style>body{{font:18px/1.6 system-ui,sans-serif;background:#f7f5f0;color:#16171a;max-width:640px;margin:60px auto;padding:0 20px}}a{{color:#2357ff}}</style>
</head><body>
<h1>{t}</h1><p>{d}</p><p>{html.escape(e['ex'])}</p>
<p><a href="/#{e['id']}">לכל המילון ←</a></p>
</body></html>
"""


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#16171a"/><text x="32" y="45" text-anchor="middle" font-family="Heebo,Arial,sans-serif" font-weight="900" font-size="38" fill="#f7f5f0">מ</text></svg>"""


def main():
    entries = load()
    og_dir = DIST / "og"
    keep = None
    if og_dir.exists():  # keep rendered cards between builds
        keep = ROOT / ".og-keep"
        shutil.rmtree(keep, ignore_errors=True)
        shutil.move(str(og_dir), keep)
    shutil.rmtree(DIST, ignore_errors=True)
    (DIST / "w").mkdir(parents=True)
    if keep:
        shutil.move(str(keep), og_dir)
    apple = ROOT / "assets" / "apple-touch-icon.png"
    if apple.exists():
        shutil.copy(apple, DIST / "apple-touch-icon.png")

    tpl = (ROOT / "src" / "index.html").read_text("utf-8")
    data = json.dumps(entries, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    cats = json.dumps({k: {"label": v["label"], "color": v["color"]} for k, v in CATS.items()}, ensure_ascii=False)
    out = (tpl.replace("{{DATA}}", data).replace("{{CATS}}", cats)
              .replace("{{COUNT}}", str(len(entries))).replace("{{SITE}}", SITE).replace("{{REPO}}", REPO))
    assert "{{" not in out, "unreplaced placeholder"
    (DIST / "index.html").write_text(out, "utf-8")

    for e in entries:
        (DIST / "w" / f"{e['id']}.html").write_text(share_page(e), "utf-8")

    (DIST / "favicon.svg").write_text(FAVICON, "utf-8")
    (DIST / "404.html").write_text(
        '<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>404 · מילון ההייטק</title><link rel="icon" href="/favicon.svg"><style>body{margin:0;min-height:100vh;display:grid;place-items:center;'
        'background:#f7f5f0;color:#16171a;font:18px/1.6 Heebo,system-ui,sans-serif;text-align:center;padding:20px}h1{font-size:72px;margin:0;letter-spacing:-.04em}'
        'a{display:inline-block;margin-top:18px;background:#16171a;color:#f7f5f0;padding:12px 22px;border-radius:999px;text-decoration:none;font-weight:700}</style></head>'
        '<body><div><h1>404</h1><p><b>פוקאפ</b> (שם עצם): כשמישהו שולח לינק לדף שלא קיים.<br>זה בטיפול. (זה לא בטיפול.)</p><a href="/">חזרה למילון</a></div></body></html>', "utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", "utf-8")
    urls = [f"{SITE}/"] + [f"{SITE}/w/{e['id']}" for e in entries]
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", "utf-8")
    (DIST / "entries.json").write_text(json.dumps(entries, ensure_ascii=False, indent=1), "utf-8")
    print(f"built {len(entries)} entries -> {DIST}")


if __name__ == "__main__":
    main()
