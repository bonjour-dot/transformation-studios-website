#!/usr/bin/env python3
"""Renders tools/og/og-card.html to the social preview image (1200x630 JPEG).

Serve site/ first so the card can load the fonts and captures:  (cd site && python3 -m http.server 8765)
Then:  python3 tools/og/render_og.py [http://localhost:8765]
Images are cached for a year, so a new card always gets a new file name (OUT below), and the
<meta property="og:image"> lines in build_growth_pages.py and build_pages.py must point to it.
"""
import asyncio, shutil, sys
from pathlib import Path
from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "site/assets/img/og-transformation-studio-2026-12.jpg"

async def main(base):
    card = ROOT / "tools/og/og-card.html"
    tmp = ROOT / "site/_og-card.html"
    shutil.copy(card, tmp)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
            pg = await b.new_page(viewport={"width": 1200, "height": 630})
            await pg.goto(base + "/_og-card.html", wait_until="networkidle")
            await pg.evaluate("document.fonts.ready")
            await pg.screenshot(path=str(OUT), type="jpeg", quality=88)
            await b.close()
    finally:
        tmp.unlink()
    print("wrote", OUT.relative_to(ROOT))

asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765"))
