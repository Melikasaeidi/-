import subprocess,sys,json
from playwright.sync_api import sync_playwright
ROOT=r"D:/claude/clients/pharmacy-razavipour/build/led-text-kit"; OUT=ROOT+"/renders"; FPS=30; DUR=4.0
FR=[(0,295),(355,690),(750,1086),(1146,1497),(1557,1900)]; COLS=[325,720,1116,1527]
only=[a for a in sys.argv[1:] if not a.startswith('--')]; guides='--guides' in sys.argv
rep={}
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); pg=b.new_page(viewport={'width':1920,'height':548})
    pg.goto("file:///"+ROOT+"/src/kit.html"); pg.wait_for_function("window.names")
    for n in pg.evaluate("window.names"):
        if only and not any(o in n for o in only): continue
        pg.evaluate("([n,g])=>window.setup(n,g)",[n,guides])
        pg.evaluate("t=>window.seek(t)",3.9)
        boxes=pg.evaluate("window.checkBoxes()")
        bad=[bx for bx in boxes if any(bx[0]<c<bx[1] for c in COLS)]
        small=[bx for bx in boxes if bx[2]<80]
        rep[n]={"words":len(boxes),"cross_column":bad,"tiny":small}
        suffix="-guides" if guides else ""
        ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate",str(FPS),"-i","-","-c:v","libx264","-crf","16","-pix_fmt","yuv420p","-colorspace","bt709",f"{OUT}/{n}{suffix}.mp4"],stdin=subprocess.PIPE)
        for i in range(int(FPS*DUR)):
            pg.evaluate("t=>window.seek(t)",i/FPS); ff.stdin.write(pg.screenshot(type="jpeg",quality=95))
            if i in (12,24,119): open(f"{OUT}/_f_{n}_{i}.jpg","wb").write(pg.screenshot(type="jpeg",quality=92))
        ff.stdin.close(); ff.wait(); print("done",n,flush=True)
    b.close()
json.dump(rep,open(OUT+"/check-report.json","w"),ensure_ascii=False,indent=1)
bad=[n for n,v in rep.items() if v["cross_column"]]
print("CROSSING:",bad if bad else "none")
