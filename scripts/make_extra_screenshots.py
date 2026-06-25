import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "App", "Stickers.xcstickers", "Sticker Pack.stickerpack")
OUT = os.path.join(ROOT, "screenshots")

FONT_B = "C:/Windows/Fonts/YuGothB.ttc"
FONT_M = "C:/Windows/Fonts/YuGothM.ttc"

# display_type -> (W, H)
SIZES = {
    "IMESSAGE_APP_IPHONE_65": (1242, 2688),
    "APP_IPAD_PRO_3GEN_129": (2048, 2732),
    "IMESSAGE_APP_IPAD_PRO_3GEN_129": (2048, 2732),
}

def font(path, size):
    return ImageFont.truetype(path, size, index=0)

def load_stickers():
    imgs = []
    for i in range(1, 33):
        p = os.path.join(PACK, f"{i:02d}.sticker", f"{i:02d}.png")
        if os.path.exists(p):
            imgs.append(Image.open(p).convert("RGBA"))
    return imgs

def vgradient(W, H, top, bottom):
    base = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(base)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(
            int(top[0]*(1-t)+bottom[0]*t),
            int(top[1]*(1-t)+bottom[1]*t),
            int(top[2]*(1-t)+bottom[2]*t)))
    return base

def center_text(d, cx, y, text, fnt, fill):
    bb = d.textbbox((0, 0), text, font=fnt)
    d.text((cx-(bb[2]-bb[0])/2, y), text, font=fnt, fill=fill)

def paste(canvas, st, cx, cy, target):
    s = st.copy()
    s.thumbnail((target, target), Image.LANCZOS)
    canvas.alpha_composite(s, (int(cx-s.width/2), int(cy-s.height/2)))

def grid(canvas, stickers, box, cols):
    x0, y0, x1, y1 = box
    cw = (x1-x0)/cols
    for idx, st in enumerate(stickers):
        c, r = idx % cols, idx // cols
        cx = x0 + cw*(c+0.5)
        cy = y0 + cw*(r+0.5)
        if cy + cw/2 > y1:
            break
        paste(canvas, st, cx, cy, int(cw*0.86))

def render(W, H, stickers, title, subtitle):
    portrait_ratio = W / H
    cols = 3 if portrait_ratio < 0.6 else 4
    bg = vgradient(W, H, (236, 244, 252), (196, 214, 236)).convert("RGBA")
    d = ImageDraw.Draw(bg, "RGBA")
    center_text(d, W/2, int(H*0.045), title, font(FONT_B, int(W*0.072)), (40, 55, 80))
    center_text(d, W/2, int(H*0.115), subtitle, font(FONT_M, int(W*0.036)), (70, 90, 120))
    card = (int(W*0.06), int(H*0.185), int(W*0.94), int(H*0.955))
    d.rounded_rectangle(card, radius=int(W*0.045), fill=(255, 255, 255, 235))
    pad = int(W*0.04)
    grid(bg, stickers, (card[0]+pad, card[1]+pad, card[2]-pad, card[3]-pad), cols)
    return bg.convert("RGB")

def main():
    stickers = load_stickers()
    for dtype, (W, H) in SIZES.items():
        folder = os.path.join(OUT, dtype)
        os.makedirs(folder, exist_ok=True)
        render(W, H, stickers, "クールiMacスタンプ", "iMacキャラのクールなスタンプ20種").save(
            os.path.join(folder, "01.png"))
        render(W, H, stickers, "全20種類", "毎日のトークにクールをひとつまみ").save(
            os.path.join(folder, "02.png"))
        print(f"{dtype} {W}x{H}: 2 screenshots")
    print("done")

main()
