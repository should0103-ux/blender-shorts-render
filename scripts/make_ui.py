from PIL import Image, ImageDraw, ImageFont
import sys
def font(sz, bold=True):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        try: return ImageFont.truetype(p, sz)
        except: pass
    return ImageFont.load_default()
W,H=540,1120
def base(top=(12,16,30)):
    im=Image.new("RGB",(W,H),top); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,60],fill=(8,10,20)); d.text((24,16),"3:00",font=font(26),fill=(220,230,255)); d.text((W-130,16),"5G  42%",font=font(24),fill=(220,230,255))
    return im,d
# 1 incoming call
im,d=base((10,14,28)); d.ellipse([W/2-90,230,W/2+90,410],fill=(40,60,110)); d.text((W/2-30,285),"?",font=font(90),fill=(200,220,255))
d.text((W/2-170,450),"UNKNOWN CALLER",font=font(44),fill=(240,245,255)); d.text((W/2-120,510),"3:00 AM  -  37th call",font=font(28),fill=(255,120,120))
d.ellipse([90,880,210,1000],fill=(220,50,50)); d.ellipse([W-210,880,W-90,1000],fill=(50,200,90)); im.save("tex/ui_call.png")
# 2 call log
im,d=base(); d.text((30,90),"Recent",font=font(48),fill=(255,255,255))
rows=[("Marcus (brother)","3:00 AM","missed"),("Marcus (brother)","3:00 AM","missed"),("Marcus (brother)","3:00 AM","missed"),("Marcus (brother)","3:00 AM","missed"),("Marcus (brother)","3:00 AM","missed"),("Pizza Hut","Mon","outgoing")]
for i,(n,t,s) in enumerate(rows):
    y=190+i*135; d.rectangle([20,y,W-20,y+115],fill=(24,30,52)); d.text((50,y+18),n,font=font(34),fill=(255,90,90) if "Marcus" in n else (230,235,250)); d.text((50,y+66),f"{t}  {s}",font=font(26),fill=(150,165,200))
im.save("tex/ui_log.png")
# 3 messages
im,d=base(); d.text((30,90),"Marcus",font=font(48),fill=(255,255,255))
def bub(y,txt,me=False,col=None):
    w=len(txt)*17+50; x0=W-30-w if me else 30
    d.rounded_rectangle([x0,y,x0+w,y+80],radius=28,fill=col or ((40,120,240) if me else (50,56,80))); d.text((x0+24,y+22),txt,font=font(30),fill=(255,255,255))
bub(210,"Dont tell anyone",False); bub(310,"Ok. Why?",True); bub(410,"Just trust me",False); bub(510,"Im scared",True)
bub(700,"Im outside.",False,(150,30,30)); bub(800,"Open the door.",False,(150,30,30)); d.text((30,930),"Delivered 2:58 AM  -  READ",font=font(24),fill=(255,100,100))
im.save("tex/ui_msg.png")
# 4 reveal: the dog photo / contact
im,d=base((14,10,10)); d.text((30,90),"Contacts",font=font(48),fill=(255,255,255))
d.ellipse([W/2-110,250,W/2+110,470],fill=(110,80,50)); d.text((W/2-100,500),"MARCUS",font=font(56),fill=(255,230,200))
d.text((W/2-170,580),"Brother  -  Dog's favourite",font=font(28),fill=(200,170,140)); d.text((W/2-165,700),"Visited 14 times",font=font(40),fill=(255,200,100))
im.save("tex/ui_contact.png")
print("ui done")
