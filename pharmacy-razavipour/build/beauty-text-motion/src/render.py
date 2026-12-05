import subprocess,sys,os
from playwright.sync_api import sync_playwright
ROOT=r"D:/claude/clients/pharmacy-razavipour/build/beauty-text-motion"
OUT=ROOT+"/renders"; FPS=30; DUR=3.0
only=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.goto("file:///"+ROOT+"/src/scenes.html"); pg.wait_for_function("window.names")
    names=pg.evaluate("window.names")
    for n in names:
        if only and not any(o in n for o in only): continue
        pg.evaluate("n=>window.setup(n)",n)
        ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate",str(FPS),"-i","-","-c:v","libx264","-crf","16","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",f"{OUT}/{n}.mp4"],stdin=subprocess.PIPE)
        for i in range(int(FPS*DUR)):
            pg.evaluate("t=>window.seek(t)",i/FPS)
            png=pg.screenshot(type="jpeg",quality=95)
            ff.stdin.write(png)
            if i in (12,30,54,84): open(f"{OUT}/_f_{n}_{i}.jpg","wb").write(png)
        ff.stdin.close(); ff.wait(); print("done",n,flush=True)
    b.close()
