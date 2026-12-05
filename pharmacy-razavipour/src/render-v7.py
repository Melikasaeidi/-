"""render.py — frame-exact render of compose.html (window.render(t) async, TOTAL, ready).
  python render.py stills 1.5,3.3,5,8,12          -> renders/_checks/still_<t>.png
  python render.py video  v1                     -> renders/razavi-laboren-sample-v1.mp4 (1920x548, 30fps, silent)
"""
import sys, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent; R = HERE.parent / "renders"
W, H, FPS = 1920, 548, 30
mode = sys.argv[1]; PAGE = "compose-v7.html"
import os; FONT = os.environ.get("FONT", ""); TAG = f"-{FONT}" if FONT else ""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="msedge", args=["--allow-file-access-from-files"])
    p = b.new_page(viewport={"width": W, "height": H})
    p.goto((HERE / PAGE).as_uri() + (f"#{FONT}" if FONT else "")); p.evaluate("window.ready"); p.wait_for_timeout(300)
    if mode == "stills":
        (R / "_checks").mkdir(exist_ok=True)
        for t in sys.argv[2].split(","):
            p.evaluate("t=>render(t)", float(t)); p.screenshot(path=str(R / "_checks" / f"v7{TAG}_still_{t}.png"))
    else:
        out = R / f"razavi-laboren-final-{sys.argv[2]}{TAG}.mp4"
        N = round(p.evaluate("TOTAL") * FPS)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)],
                              stdin=subprocess.PIPE)
        for i in range(N):
            p.evaluate("t=>render(t)", i / FPS)
            ff.stdin.write(p.screenshot(type="jpeg", quality=94))
        ff.stdin.close(); ff.wait(); print(out)
    b.close()
