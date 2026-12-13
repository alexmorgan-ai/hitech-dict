#!/usr/bin/env python3
"""Screenshot the site: shots.py BASE_URL OUTPREFIX  -> OUTPREFIX-{desktop,mobile,...}.png"""
import sys
from patchright.sync_api import sync_playwright

base, pre = sys.argv[1].rstrip("/"), sys.argv[2]
CH = "/opt/hermes/tools/chromium-1254/chrome-linux64/chrome"
errs = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CH, args=["--no-sandbox"])
    for name, vp, dsf, mobile in [("desktop", (1440, 900), 1, False), ("mobile", (390, 844), 3, True)]:
        ctx = b.new_context(viewport={"width": vp[0], "height": vp[1]}, device_scale_factor=dsf, is_mobile=mobile, has_touch=mobile, locale="he-IL", color_scheme="light")
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(f"{name}: {e}"))
        pg.goto(base + "/", wait_until="networkidle")
        pg.wait_for_timeout(900)
        sw = pg.evaluate("document.documentElement.scrollWidth", isolated_context=False)
        print(name, "scrollWidth", sw, "viewport", vp[0])
        pg.screenshot(path=f"{pre}-{name}.png")
        pg.screenshot(path=f"{pre}-{name}-full.png", full_page=True)
        # search + filter
        pg.fill("#q", "סינק")
        pg.wait_for_timeout(400)
        print(name, "search hits:", pg.evaluate("document.querySelectorAll('.card').length", isolated_context=False))
        pg.fill("#q", "")
        pg.dispatch_event("#q", "input")
        pg.click(".chip[data-cat=ai]")
        pg.wait_for_timeout(500)
        print(name, "ai cards:", pg.evaluate("document.querySelectorAll('.card').length", isolated_context=False))
        pg.click(".chip[data-cat=all]", force=True)
        # open an entry sheet
        pg.goto(base + "/#vesting", wait_until="networkidle")
        pg.wait_for_timeout(900)
        pg.screenshot(path=f"{pre}-{name}-entry.png")
        ctx.close()
        # dark mode
        ctx = b.new_context(viewport={"width": vp[0], "height": vp[1]}, device_scale_factor=dsf, is_mobile=mobile, has_touch=mobile, locale="he-IL", color_scheme="dark")
        pg = ctx.new_page()
        pg.goto(base + "/", wait_until="networkidle")
        pg.wait_for_timeout(900)
        pg.evaluate("scrollTo(0, 520)", isolated_context=False)
        pg.wait_for_timeout(600)
        pg.screenshot(path=f"{pre}-{name}-dark.png")
        ctx.close()
    b.close()
print("errors:", errs or "none")
