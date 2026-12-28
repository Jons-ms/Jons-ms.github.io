"""Дві піксельні сцени для екранів iPhone, зібрані з картинок лабораторії гри (assets/lab). python3 px.py <assets/lab> <вихід>"""
import json,sys,random
from PIL import Image,ImageDraw,ImageFilter,ImageChops
A=sys.argv[1].rstrip('/')+'/';OUT=sys.argv[2].rstrip('/')+'/';R=random.Random(7)
L=json.load(open(A+'layout.json'));SP=Image.open(A+'sprites.png').convert('RGBA')
sp=lambda n:SP.crop((lambda x,y,w,h:(x,y,x+w,y+h))(*L['sprites']['map'][n]))
KIND={'cryp':3,'blue':4,'bitc':5};COL={'cryp':'#FF4FA8','blue':'#3FE0FF','bitc':'#FFAD3D'}
def rack(s,cards,lit=True):
    """Сервер s (0..2) з картами cards (6 назв), як його складає lab.js: стійка, карти, крок вентиляторів, світло."""
    sh=Image.open(A+f'server-{s+1}.png').convert('RGBA');im=Image.new('RGBA',(106,94));im.alpha_composite(sh.crop((0,0,106,94)))
    def slot(i,col):
        im.alpha_composite(sh.crop((col*62,94+i*45,col*62+62,94+i*45+45)),(1+i//3*42,2+i%3*25))
    for i,k in enumerate(cards):slot(i,KIND[k] if k else 1)
    light=Image.new('RGBA',(106,94))
    if lit:
        for i,k in enumerate(cards):
            if k:slot(i,KIND[k]+3*2);t=sh.crop(((KIND[k]+12)*62,94+i*45,(KIND[k]+12)*62+62,94+i*45+45));im.alpha_composite(t,(1+i//3*42,2+i%3*25));light.alpha_composite(t,(1+i//3*42,2+i%3*25))
    im.light=light;return im
def glow(im,r=3,k=1.0):
    g=im.filter(ImageFilter.GaussianBlur(r));a=g.getchannel('A').point(lambda v:int(v*k));g.putalpha(a);return g
SIGN={'cryp':["01110","10000","10110","10000","01110"],'blue':["1110","1001","1110","1001","1110"],'bitc':["0110","1111","0110","1111","0110"]}
def coin(k,d=11):
    """Піксельна монета: обідок кольору монети, темніше всередині, білий знак."""
    im=Image.new('RGBA',(d,d));dr=ImageDraw.Draw(im);c=COL[k]
    dr.ellipse((0,0,d-1,d-1),fill=c);dr.ellipse((1,1,d-2,d-2),fill=tuple(int(int(c[i:i+2],16)*.55) for i in(1,3,5)));dr.ellipse((1,1,d-2,d-2),outline=c)
    g=SIGN[k];oy=(d-len(g))//2;ox=(d-len(g[0]))//2
    for y,row in enumerate(g):
        for x,v in enumerate(row):
            if v=='1':im.putpixel((ox+x,oy+y),(255,255,255,255))
    im.putpixel((2,3),(255,255,255,170));return im
def building():
    b=Image.open(A+'building.png').convert('RGBA');b.alpha_composite(Image.open(A+'building-f1.png').convert('RGBA'))
    for n,v in L['layers'].items():x,y,w,h=v['x'],v['y'],v['w'],v['h'];st=Image.open(A+v['file']).convert('RGBA');b.alpha_composite(st.crop((0,0,w,h)),(x,y));b.alpha_composite(st.crop((w,0,2*w,h)),(x,y))
    for s,(x,y) in enumerate(L['servers']['at']):
        r=rack(s,['cryp','blue','bitc','blue','cryp','bitc']);b.alpha_composite(glow(r.light,5,1),(x-8,y-8));b.alpha_composite(r,(x-8,y-8))
    for x,y in L['lamp']['at']:b.alpha_composite(Image.open(A+'lamp.png').convert('RGBA').crop((0,0,12,8)),(x,y))
    return b
def up(im,k,name):
    im=im.convert('RGB').resize((im.width*k,im.height*k),Image.NEAREST);im.save(OUT+name,quality=90,method=6);print(name,im.size)
# Лабораторія: справжня будівля гри, з усіма машинами й повними серверами.
b=building();b.save(OUT+'building-full.png')
cat=Image.open(A+'cat.png').convert('RGBA').crop((0,28,32,60));cat=cat.crop(cat.getbbox());b.alpha_composite(cat,(392,536-cat.height));lab=b.crop((205,220,505,870));up(lab,3,'px-lab.webp')
# Майнінг: стіна серверного поверху, повний сервер, монети летять угору.
W,H=150,325;m=Image.new('RGBA',(W,H),'#140f3a');wall=b.crop((120,456,172,508))
for y in range(0,H,52):
    for x in range(0,W,52):m.alpha_composite(wall,(x,y))
sh=Image.new('RGBA',(W,H));d=ImageDraw.Draw(sh)
for y in range(H):d.line((0,y,W,y),fill=(10,6,34,int(200*max(0,1-y/150)**1.4)))
m.alpha_composite(sh)
fy=276;d=ImageDraw.Draw(m);d.rectangle((0,fy,W,H),fill='#1a1240');d.line((0,fy,W,fy),fill='#6d5fd0');d.line((0,fy+1,W,fy+1),fill='#3a2f8a')
for x0,c in((8,'#ff4fa8'),(52,'#3fe0ff'),(100,'#ffad3d')):d.line((x0,fy+3,x0+40,fy+3),fill=c)
r=rack(0,['cryp','blue','bitc','bitc','cryp','blue']);x,y=22,fy-94+2
m.alpha_composite(glow(r.light,8,1),(x,y));m.alpha_composite(glow(r.light,3,1),(x,y));m.alpha_composite(r,(x,y))
ref=r.transpose(Image.FLIP_TOP_BOTTOM).crop((0,0,106,40));ref.putalpha(ref.getchannel('A').point(lambda v:v//5));m.alpha_composite(ref,(x,fy+4))
for i in range(30):
    k=['cryp','blue','bitc'][i%3];t=(i/29)**.8;cy=int(fy-104-t*150);cx=int(75+R.uniform(-1,1)*(26+t*44))
    c=coin(k,[9,11,13,15][min(3,int(t*4))]);m.alpha_composite(glow(c,2,.8),(cx-c.width//2,cy));m.alpha_composite(c,(cx-c.width//2,cy))
for i in range(40):
    px,py=R.randrange(W),R.randrange(30,fy-90);m.putpixel((px,py),tuple(int(COL[R.choice(list(COL))][j:j+2],16) for j in(1,3,5))+(200,))
up(m,6,'px-mine.webp')
# Відеокарта: велика карта гри висить над столом збирання, позаду темна серверна.
m=Image.new('RGBA',(W,H),'#140f3a')
for y in range(0,H,52):
    for x in range(0,W,52):m.alpha_composite(wall,(x,y))
for s,x0 in((1,-40),(2,84)):
    r=rack(s,['cryp','blue','bitc','blue','bitc','cryp']);m.alpha_composite(glow(r.light,6,1),(x0,40));m.alpha_composite(r,(x0,40))
dim=Image.new('RGBA',(W,H));d=ImageDraw.Draw(dim)
for y in range(H):d.line((0,y,W,y),fill=(10,6,34,int(150+70*abs(y-170)/170)))
m.alpha_composite(dim)
d=ImageDraw.Draw(m);fy=286;d.rectangle((0,fy,W,H),fill='#1a1240');d.line((0,fy,W,fy),fill='#6d5fd0')
for x0,c in((8,'#ff4fa8'),(52,'#3fe0ff'),(100,'#ffad3d')):d.line((x0,fy+3,x0+40,fy+3),fill=c)
t=sp('table');tx,ty=(W-t.width)//2,fy-t.height+1
c=sp('card');ccx,ccy=(W-c.width)//2,140
# промінь голограми від столу до карти
beam=Image.new('RGBA',(W,H));bd=ImageDraw.Draw(beam);cx=W//2
bd.polygon([(cx-26,ty+31),(cx+26,ty+31),(cx+44,ccy+44),(cx-44,ccy+44)],fill=(63,224,255,55))
m.alpha_composite(beam.filter(ImageFilter.GaussianBlur(2)))
m.alpha_composite(t.crop((0,29,t.width,t.height)),(tx,ty+29))
halo=Image.new('RGBA',(W,H));hd=ImageDraw.Draw(halo);hd.ellipse((ccx-20,ccy-22,ccx+c.width+20,ccy+c.height+22),fill=(140,110,255,120));m.alpha_composite(halo.filter(ImageFilter.GaussianBlur(14)))
m.alpha_composite(glow(c,5,.9),(ccx,ccy));m.alpha_composite(c,(ccx,ccy))
for (k,x,y,dd) in(('cryp',22,112,13),('blue',118,104,13),('bitc',16,196,11),('cryp',126,190,11),('blue',40,86,9),('bitc',104,78,9),('cryp',70,70,9),('blue',96,222,9),('bitc',50,226,9)):
    q=coin(k,dd);m.alpha_composite(glow(q,2,.8),(x-dd//2,y));m.alpha_composite(q,(x-dd//2,y))
for i in range(36):
    px,py=R.randrange(W),R.randrange(20,fy-10);m.putpixel((px,py),tuple(int(COL[R.choice(list(COL))][j:j+2],16) for j in(1,3,5))+(200,))
up(m,6,'px-card.webp')
# Шматок лабораторії для головної: два освітлені поверхи, краї тонуть у темряві, решта лишається загадкою.
def peek(box,k,name,bg=(13,6,40)):
    im=b.crop(box).convert('RGB');im=im.resize((im.width*k,im.height*k),Image.NEAREST);w,h=im.size
    mask=Image.new('L',(w,h),0);ImageDraw.Draw(mask).ellipse((w*.1,h*.08,w*.9,h*.92),fill=255);mask=mask.filter(ImageFilter.GaussianBlur(min(w,h)*.16))
    out=Image.new('RGB',(w,h),bg);out.paste(im,(0,0),mask);out.save(OUT+name,quality=88,method=6);print(name,out.size)
peek((120,440,520,665),6,'peek-wide.webp');peek((290,420,420,702),6,'peek-phone.webp')
