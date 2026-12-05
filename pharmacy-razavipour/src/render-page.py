"""render-page.py PAGE OUTNAME stills|video [times]  (generic: window.render(t) async, TOTAL, ready)
  render-page.py solamor-logo-sting.html sting stills 0.5,1,2
  render-page.py solamor-logo-sting.html solamor-logo-sting-v1 video   -> renders/<OUTNAME>.mp4
"""
import sys, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).parent; R = HERE.parent / "renders"
W, H, FPS = 1920, 548, 30
PAGE, NAME, mode = sys.argv[1], sys.argv[2], sys.argv[3]
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge", args=["--allow-file-access-from-files"])
    p = b.new_page(viewport={"width": W, "height": H})
    pg, _, qs = PAGE.partition("?"); p.goto((HERE / pg).as_uri() + ("?" + qs if qs else "")); p.evaluate("window.ready"); p.wait_for_timeout(300)
    if mode == "stills":
        (R / "_checks").mkdir(exist_ok=True)
        for t in sys.argv[4].split(","):
            p.evaluate("t=>render(t)", float(t)); p.screenshot(path=str(R / "_checks" / f"{NAME}_{t}.png"))
    else:
        out = R / f"{NAME}.mp4"; N = round(p.evaluate("TOTAL") * FPS)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
        for i in range(N):
            p.evaluate("t=>render(t)", i / FPS); ff.stdin.write(p.screenshot(type="jpeg", quality=94))
        ff.stdin.close(); ff.wait(); print(out)
    b.close()
