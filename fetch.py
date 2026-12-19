
import json, os, time, urllib.request, io
from PIL import Image
from colorfix import colorfix
os.makedirs("in", exist_ok=True); os.makedirs("in_cf", exist_ok=True)
for i, p in enumerate(json.load(open("photos.json", encoding="utf-8"))):
    for k in range(3):
        try:
            d = urllib.request.urlopen(urllib.request.Request(p["url"], headers={"User-Agent": "AppProbe/1.0 (github hgsldswk-alt)"}), timeout=90).read()
            im = Image.open(io.BytesIO(d)).convert("RGB")
            im.thumbnail((1600, 1600), Image.LANCZOS)
            im.save(f"in/{i:02d}.jpg", quality=95)
            cf, info = colorfix(im); cf.save(f"in_cf/{i:02d}.jpg", quality=95)
            print("ok", i, im.size, info); break
        except Exception as e:
            print("retry", i, e); time.sleep(5)
