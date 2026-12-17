import os
from PIL import Image

SRC = r"C:\Users\wangz\.workbuddy-ai\clipboard-images\clipboard-2026-12-17T09-59-43-744Z-c8d5c46e.webp"
OUT = r"C:\android-build\CleanerApp\res"

im = Image.open(SRC).convert("RGBA")
# 找非白区域
bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
diff = Image.eval(im.convert("RGB"), lambda v: v)
px = im.load()
w, h = im.size
minx, miny, maxx, maxy = w, h, 0, 0
for y in range(h):
    for x in range(w):
        r, g, b, a = px[x, y]
        if a > 10 and (255 - r) > 25:
            if x < minx: minx = x
            if x > maxx: maxx = x
            if y < miny: miny = y
            if y > maxy: maxy = y
box = (minx, miny, maxx + 1, maxy + 1)
print("art bbox", box, "size", box[2] - box[0], box[3] - box[1])
art = im.crop(box)

DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}

for d, k in DENS.items():
    folder = os.path.join(OUT, "mipmap-" + d)
    os.makedirs(folder, exist_ok=True)

    # legacy: 48dp, 白底 + 原图
    s = int(48 * k)
    canvas = Image.new("RGBA", (s, s), (255, 255, 255, 255))
    inner = int(s * 0.92)
    a2 = art.resize((inner, int(inner * art.size[1] / art.size[0])), Image.LANCZOS)
    canvas.paste(a2, ((s - a2.size[0]) // 2, (s - a2.size[1]) // 2), a2)
    canvas.save(os.path.join(folder, "ic_launcher.png"))

    # adaptive foreground: 108dp, 白底 + 内容占 66%
    fs = int(108 * k)
    fg = Image.new("RGBA", (fs, fs), (255, 255, 255, 255))
    inner = int(fs * 0.64)
    a3 = art.resize((inner, int(inner * art.size[1] / art.size[0])), Image.LANCZOS)
    fg.paste(a3, ((fs - a3.size[0]) // 2, (fs - a3.size[1]) // 2), a3)
    fg.save(os.path.join(folder, "ic_launcher_fore.png"))

    # monochrome: 透明底 + 青色剪影
    mono = Image.new("RGBA", (fs, fs), (0, 0, 0, 0))
    mpx = mono.load()
    apx = a3.load()
    ox, oy = (fs - a3.size[0]) // 2, (fs - a3.size[1]) // 2
    for y in range(a3.size[1]):
        for x in range(a3.size[0]):
            r, g, b, a = apx[x, y]
            mn = min(r, g, b)
            al = int(max(0, min(255, (255 - mn) * 255 / 150)))
            if al > 0:
                mpx[ox + x, oy + y] = (93, 224, 190, al)
    mono.save(os.path.join(folder, "ic_launcher_mono.png"))

anydpi = os.path.join(OUT, "mipmap-anydpi-v26")
os.makedirs(anydpi, exist_ok=True)
with open(os.path.join(anydpi, "ic_launcher.xml"), "w", encoding="utf-8") as f:
    f.write('''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_fore"/>
    <monochrome android:drawable="@mipmap/ic_launcher_mono"/>
</adaptive-icon>
''')

vals = os.path.join(OUT, "values")
os.makedirs(vals, exist_ok=True)
with open(os.path.join(vals, "colors.xml"), "w", encoding="utf-8") as f:
    f.write('''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">#FFFFFFFF</color>
</resources>
''')
print("icons done")
