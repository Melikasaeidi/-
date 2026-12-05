import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
H=Path(__file__).parent;O=H.parent/'renders'/'_checks'/'fonts7';O.mkdir(parents=True,exist_ok=True)
F=[('AbarMid-Black.ttf','Abar Mid Black'),('Mikhak-Black.ttf','Mikhak Black'),('Ravi-Black.ttf','Ravi Black'),('900-AzarMehr-Black.ttf','AzarMehr Black'),
   ('Shilia-Heavy.ttf','Shilia Heavy'),('Pinar-Black.ttf','Pinar Black'),('Kalameh-Black.ttf','Kalameh Black')]
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='msedge',args=['--allow-file-access-from-files']);p=b.new_page(viewport={'width':1920,'height':548})
    for i,(f,n) in enumerate(F):
        p.goto((H/'font-preview-v7.html').as_uri()+f'?f={f}&n={n}');p.evaluate('window.ready');p.wait_for_timeout(200)
        p.screenshot(path=str(O/f'{i+1}.png'))
    b.close()
