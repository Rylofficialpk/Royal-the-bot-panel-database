from hh_style import *
from PIL import Image, ImageDraw
# ---------- banner 2560x1440 ----------
W,H=2560,1440
bg=maroon_bg(W,H).convert("RGBA")
cast=Image.open(B+"cast_clean.png").convert("RGBA")
s=1110/768
left=cast.crop((100,0,712,768)).resize((int(612*s),1110),Image.LANCZOS)
right=cast.crop((722,0,1270,768)).resize((int(548*s),1110),Image.LANCZOS)
bg.alpha_composite(left,(-20,H-1110+20))
bg.alpha_composite(right,(W-right.width+10,H-1110+20))
t1=gold_text("THE BOT",150); t2=gold_text("PANEL",200)
bg.alpha_composite(t1,((W-t1.width)//2,470))
bg.alpha_composite(t2,((W-t2.width)//2,610))
p=pill("Where AI Meets Ego",58)
bg.alpha_composite(p,((W-p.width)//2,880))
bg.convert("RGB").save(B+"banner.png")
# ---------- avatar 800 ----------
A=800
av=maroon_bg(A,A,seed=3).convert("RGBA")
host=Image.open(B+"avatar_3d_raw.png").convert("RGBA").resize((520,520),Image.LANCZOS)
m=Image.new("L",(520,520),0); ImageDraw.Draw(m).ellipse([0,0,519,519],fill=255)
host.putalpha(m)
ring=Image.new("RGBA",(560,560),(0,0,0,0)); ImageDraw.Draw(ring).ellipse([0,0,559,559],fill=CREAM)
av.alpha_composite(ring,(120,245)); av.alpha_composite(host,(140,265))
tt=gold_text("THE BOT PANEL",92)
if tt.width>700: tt=tt.resize((700,int(tt.height*700/tt.width)),Image.LANCZOS)
av.alpha_composite(tt,((A-tt.width)//2,95))
cm=Image.new("L",(A,A),0); ImageDraw.Draw(cm).ellipse([0,0,A-1,A-1],fill=255)
out=Image.new("RGBA",(A,A),(0,0,0,0)); out.paste(av,(0,0),cm)
d=ImageDraw.Draw(out); d.ellipse([8,8,A-9,A-9],outline=CREAM,width=16)
out.save(B+"avatar.png")
