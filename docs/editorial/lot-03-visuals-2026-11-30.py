from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
p=Path("work/vhn-1130")
p.mkdir(parents=True,exist_ok=True)
items=[("a037","Match the formula","Old label","Current label"),("a038","Read the shell","Capsule material","Finished product"),("a039","Read the percentage","Extract weight","Named marker"),("a040","Read the letter","Company","Document scope"),("a041","Read the stamp","LOT","EXP"),("a042","Look up the NPN","Canada","United States"),("a043","Follow the asterisk","Claim*","Disclosure"),("a044","Identify the evidence","Patent record","Study record"),("a045","Save the details","Package details","Official report")]
def ft(s,t="arialbd.ttf"):return ImageFont.truetype("C:/Windows/Fonts/"+t,s)
for idx,(ident,title,one,two) in enumerate(items):
    palette=[("#e4ebdc","#23392d","#fff9e9","#9b6251"),("#e9e1d6","#343f37","#f7f0e2","#597660"),("#dfe8e5","#294438","#fffaec","#9f6550")]
    bg,ink,paper,accent=palette[idx%3]
    im=Image.new("RGB",(1200,750),bg)
    d=ImageDraw.Draw(im)
    if idx%3==0:
        d.rounded_rectangle((130,144,1070,606),43,fill=paper,outline=ink,width=3)
        d.text((600,237),title,anchor="mm",font=ft(60,"georgiab.ttf"),fill=ink)
        d.line((237,320,963,320),fill=accent,width=5)
        for x,label in [(341,one),(859,two)]:
            d.rectangle((x-123,363,x+123,516),outline=ink,width=4)
            d.text((x,438),label,anchor="mm",font=ft(31),fill=ink)
        d.line((490,438,710,438),fill=accent,width=6)
    elif idx%3==1:
        d.text((600,206),title,anchor="mm",font=ft(64,"georgiab.ttf"),fill=ink)
        for i,label in enumerate([one,two]):
            x=255+i*280
            y=327+i*55
            d.rounded_rectangle((x,y,x+395,y+146),32,fill=paper,outline=ink,width=4)
            d.text((x+197,y+73),label,anchor="mm",font=ft(34),fill=ink)
        d.line((320,573,882,573),fill=accent,width=5)
    else:
        d.text((600,207),title,anchor="mm",font=ft(62,"georgiab.ttf"),fill=ink)
        d.line((241,296,959,296),fill=accent,width=4)
        for i,label in enumerate([one,two]):
            y=393+i*127
            d.ellipse((278,y-28,334,y+28),fill=paper,outline=ink,width=4)
            d.text((377,y),label,anchor="lm",font=ft(47),fill=ink)
    dest=p/(ident+".webp")
    im.save(dest,"WEBP",quality=81,method=6)
    with Image.open(dest) as check:
        check.load()
        assert check.size==(1200,750) and check.format=="WEBP"

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
p=Path("work/vhn-1130")
def ft(n,serif=False): return ImageFont.truetype("C:/Windows/Fonts/"+("georgiab.ttf" if serif else "arialbd.ttf"),n)
im=Image.new("RGB",(1200,750),"#eae3d2")
d=ImageDraw.Draw(im)
d.text((600,200),"Two parts of one capsule",anchor="mm",font=ft(58,True),fill="#293c33")
d.ellipse((294,483,913,590),fill="#c5c8b4")
d.rounded_rectangle((280,343,545,478),70,fill="#7f9a82",outline="#405b4a",width=5)
d.rectangle((462,344,534,477),fill="#7f9a82")
d.ellipse((497,343,565,478),fill="#ddd7b3",outline="#405b4a",width=5)
d.ellipse((510,353,552,467),fill="#aeb596")
d.rounded_rectangle((687,343,934,478),70,fill="#e7d7ad",outline="#766149",width=5)
d.ellipse((671,343,745,478),fill="#a49369",outline="#766149",width=5)
d.ellipse((685,360,729,461),fill="#625944")
d.line((586,410,650,410),fill="#a06e51",width=5)
d.text((600,595),"Illustration of the shell, with contents omitted",anchor="mm",font=ft(30),fill="#293c33")
im.save(p/"a038.webp","WEBP",quality=82,method=6)

im=Image.new("RGB",(1200,750),"#dbe5dc")
d=ImageDraw.Draw(im)
d.rounded_rectangle((243,133,958,618),72,fill="#f8f0dd",outline="#365040",width=5)
d.text((600,242),"Read the whole stamp",anchor="mm",font=ft(55,True),fill="#293c33")
d.rounded_rectangle((353,318,846,510),22,fill="#e6e3cb",outline="#667665",width=4)
d.text((400,359),"LOT 241106",font=ft(46),fill="#293c33")
d.text((400,438),"EXP 11/2027",font=ft(46),fill="#293c33")
d.text((600,563),"Fictional marks, not a product label",anchor="mm",font=ft(29),fill="#293c33")
im.save(p/"a041.webp","WEBP",quality=82,method=6)

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
im=Image.new("RGB",(1200,750),"#e9e1d6")
d=ImageDraw.Draw(im)
font=lambda n,serif=False:ImageFont.truetype("C:/Windows/Fonts/"+("georgiab.ttf" if serif else "arialbd.ttf"),n)
ink="#343f37"
d.text((600,206),"Identify the evidence",anchor="mm",font=font(64,True),fill=ink)
for i,label in enumerate(["Patent record","Study record"]):
    x=235+i*390
    y=327+i*55
    d.rounded_rectangle((x,y,x+330,y+146),32,fill="#f7f0e2",outline=ink,width=4)
    d.text((x+165,y+73),label,anchor="mm",font=font(34),fill=ink)
d.line((320,573,882,573),fill="#597660",width=5)
im.save(Path("work/vhn-1130/a044.webp"),"WEBP",quality=81,method=6)
