import sys,json
from PIL import Image,ImageDraw,ImageFont
def plates(inp,out,items):
    im=Image.open(inp).convert("RGBA"); d=ImageDraw.Draw(im)
    for n,cx,cy,w,s in items:
        f=ImageFont.truetype("Anton.ttf",s)
        while d.textlength(n,font=f)>w-14: s-=1; f=ImageFont.truetype("Anton.ttf",s)
        h=int(s*1.45); x0,y0=cx-w//2,cy-h//2
        d.rounded_rectangle([x0,y0,x0+w,y0+h],radius=7,fill=(17,18,20,235),outline=(255,210,30),width=2)
        d.text((cx,cy),n,font=f,fill="white",anchor="mm")
    im.convert("RGB").save(out)
if __name__=="__main__":
    plates(sys.argv[1],sys.argv[2],json.loads(sys.argv[3]))
