import sys
sys.path.insert(0, "/home/claude/en001/scripts")
from compose import *
src = Image.open(f"{UP}/s1/00040.jpg").convert("RGB")
im = Image.new("RGB", (W, H)); im.paste(src.crop((0, 0, W, 40)).resize((W, 300)), (0, 0)); im.paste(src.crop((0, 0, W, H - 280)), (0, 280))
a = finish(im); img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
img.alpha_composite(make_topg())
d = ImageDraw.Draw(img)
draw_tag(img, "CRAZY TRUE HISTORY", 1, 150, WHITE, NAVY)
d.text((W / 2, 330), "1904", font=F(230), fill=GOLD, anchor="mm", stroke_width=13, stroke_fill=NAVY)
d.text((W / 2, 500), "HE WON THE OLYMPIC MARATHON", font=F(56), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=NAVY)
draw_tag(img, "...IN A CAR", 1, 620, RED, WHITE)
img.convert("RGB").save(f"{OUTF}/cover.jpg", quality=92)
