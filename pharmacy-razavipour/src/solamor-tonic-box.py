"""Render the two tonic box fronts from solamor-tonic-box.html -> build/solamor/tonic/<k>-front.png (1000x1780)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).parent; OUT = HERE.parent / "build" / "solamor" / "tonic"; OUT.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge", args=["--allow-file-access-from-files"])
    p = b.new_page(viewport={"width": 1000, "height": 1780})
    for k in ["str", "soft"]:
        p.goto((HERE / "solamor-tonic-box.html").as_uri() + "?k=" + k); p.evaluate("window.ready"); p.wait_for_timeout(200)
        p.locator("#box").screenshot(path=str(OUT / f"{k}-front.png"))
        print(OUT / f"{k}-front.png")
    b.close()
