#!/usr/bin/env python3
"""Render 1200x630 share cards into dist/og/ (one per entry + default.png) and the apple touch icon.

Needs playwright or patchright: python3 scripts/render_og.py [--only id1,id2]
Env CHROME=/path/to/chrome to use a specific binary.
"""
import json, os, pathlib, sys

try:
    from patchright.sync_api import sync_playwright
except ImportError:
    from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from build import CATS, SITE, load  # noqa: E402

HOST = SITE.replace("https://", "")
LOAD_FONTS = """async()=>{const f=['900 40px Heebo','800 40px Heebo','700 40px Heebo','400 40px Heebo','500 20px "JetBrains Mono"','600 20px "JetBrains Mono"'];
const r=await Promise.all(f.map(x=>document.fonts.load(x, x.includes('Mono')?'abc':'מילון')));return r.map(x=>x.length)}"""
FEATURED = ["סינק", "אקזיט", "וסטינג", "וייב קודינג", "יום כיף", "ההוא מהצבא שכולם מכירים"]


def main():
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    entries = load()
    out = ROOT / "dist" / "og"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        kw = {"executable_path": os.environ["CHROME"]} if os.environ.get("CHROME") else {}
        b = p.chromium.launch(args=["--no-sandbox"], **kw)
        pg = b.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        pg.goto((ROOT / "src" / "og.html").as_uri())
        loaded = pg.evaluate(LOAD_FONTS, isolated_context=False)
        print("fonts loaded:", loaded)
        if 0 in loaded:
            sys.exit("fonts failed to load")
        if not only:
            pg.evaluate("([n,h,t])=>renderDefault(n,h,t)", [len(entries), HOST, FEATURED], isolated_context=False)
            pg.evaluate("document.fonts.ready", isolated_context=False)
            pg.screenshot(path=str(out / "default.png"))
        for e in entries:
            if only and e["id"] not in only:
                continue
            fs = pg.evaluate("([e,c,h])=>renderEntry(e,c,h)", [e, CATS[e["cat"]], HOST], isolated_context=False)
            pg.evaluate("document.fonts.ready", isolated_context=False)
            pg.screenshot(path=str(out / f"{e['id']}.png"))
            if fs < 80:
                print(f"  {e['id']}: term shrunk to {fs}px")
        # apple touch icon
        pg.set_viewport_size({"width": 180, "height": 180})
        pg.set_content('<html><body style="margin:0"><div style="width:180px;height:180px;background:#16171a;display:grid;place-items:center;color:#f7f5f0;font:900 112px/1 Heebo">מ</div></body></html>'
                       '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Heebo:wght@900&display=block">')
        pg.evaluate("async()=>{await document.fonts.load('900 40px Heebo','מ')}", isolated_context=False)
        pg.wait_for_timeout(300)
        (ROOT / "assets").mkdir(exist_ok=True)
        pg.screenshot(path=str(ROOT / "assets" / "apple-touch-icon.png"))
        b.close()
    print(f"rendered cards -> {out}")


if __name__ == "__main__":
    main()
