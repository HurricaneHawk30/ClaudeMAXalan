"""Local contact sheet of downloaded stills: python sheet_local.py out.jpg dir [cols]"""
import sys, os, glob
from PIL import Image, ImageDraw, ImageFont
out, d = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 5
fs = sorted(f for f in glob.glob(os.path.join(d, "*")) if f.lower().endswith((".jpg", ".png")))
TW, TH, CAP, PAD = 384, 216, 26, 6
rows = (len(fs) + cols - 1) // cols
im = Image.new("RGB", (cols * (TW + PAD) + PAD, rows * (TH + CAP + PAD) + PAD), (20, 20, 22))
dr = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 16)
for i, p in enumerate(fs):
    t = Image.open(p).convert("RGB"); w, h = t.size; t.thumbnail((TW, TH))
    x = PAD + (i % cols) * (TW + PAD); y = PAD + (i // cols) * (TH + CAP + PAD)
    im.paste(t, (x + (TW - t.width) // 2, y + (TH - t.height) // 2))
    dr.text((x + 2, y + TH + 4), f"{os.path.basename(p)} {w}x{h}", font=f, fill=(220, 220, 215))
im.save(out, quality=82); print(out, len(fs))
