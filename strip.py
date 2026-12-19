
import glob, os
from PIL import Image
os.makedirs("out", exist_ok=True)
def res(folder, n):
    o = glob.glob(f"{folder}/final_output/{n}.*")
    return Image.open(o[0]).convert("RGB") if o else None
for src in sorted(glob.glob("in/*.jpg")):
    n = os.path.basename(src)[:-4]
    a = Image.open(src).convert("RGB"); b = res("res", n); c = res("res_cf", n)
    if b is None: print("no result", n); continue
    # AI output size can differ slightly; bring originals to AI size so crops line up (no shrinking of AI output)
    a = a.resize(b.size, Image.LANCZOS)
    if c is not None: c = c.resize(b.size, Image.LANCZOS)
    W, H = b.size; g = 12
    s2 = Image.new("RGB", (W * 2 + g, H), "white"); s2.paste(a, (0, 0)); s2.paste(b, (W + g, 0))
    s2.save(f"out/ai-{n}.jpg", quality=90)
    if c is not None:
        c.save(f"out/cfai-{n}.jpg", quality=90)
        s3 = Image.new("RGB", (W * 3 + g * 2, H), "white"); s3.paste(a, (0, 0)); s3.paste(b, (W + g, 0)); s3.paste(c, (2 * (W + g), 0))
        s3.save(f"out/tri-{n}.jpg", quality=90)
    # detail crop 400x400 around face (OpenCV haar) or image centre, upscaled 2x
    box = None
    try:
        import cv2, numpy as np
        det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        f = det.detectMultiScale(cv2.cvtColor(np.asarray(a), cv2.COLOR_RGB2GRAY), 1.1, 5, minSize=(60, 60))
        if len(f):
            x, y, w, h = max(f, key=lambda r: r[2] * r[3]); cx, cy = x + w // 2, y + h // 2; box = "face"
    except Exception as e:
        print("facedet", e)
    if box is None: cx, cy, box = W // 2, H // 2, "centre"
    x0 = min(max(0, cx - 200), max(0, W - 400)); y0 = min(max(0, cy - 200), max(0, H - 400))
    tiles = [im.crop((x0, y0, x0 + 400, y0 + 400)).resize((800, 800), Image.LANCZOS) for im in (a, b, c) if im is not None]
    cr = Image.new("RGB", (800 * len(tiles) + g * (len(tiles) - 1), 800), "white")
    for k, t in enumerate(tiles): cr.paste(t, (k * (800 + g), 0))
    cr.save(f"out/crop-{n}.jpg", quality=92)
    print("strip", n, (W, H), box)
