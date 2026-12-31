"""Photo cards and emoji stickers over the film. Times are film seconds (vo-klinika.json clock). Photos: see README."""
import math,functools
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from intro import SPR,c01
# file, crop box (fractions), centre, photo size, tilt, in, out, label, emoji
CARDS=[('mashq.jpg',(.14,0,.94,1),(770,408),(440,470),3,14.45,19.75,'Махсус машқлар','💪'),
 ('massaj.jpg',(.08,0,.95,1),(292,400),(440,400),-4,20.0,25.4,'Массаж','👐'),
 ('apparat.jpg',(.2,0,1,1),(790,430),(440,400),4,20.8,25.4,'Аппарат муолажаси','⚡'),
 ('korset.jpg',(.013,.317,.306,.787),(770,408),(440,470),3,29.85,31.55,'Корсет','🦴')]
STICK=[('✅',(850,480),210,8,6.25,8.15),('⏰',(800,480),230,-8,28.2,29.3),('🩺',(800,480),230,8,31.95,35.2)]
FT=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf',s)
@functools.lru_cache(None)
def emoji(e,s,edge=9):
    g=Image.new('RGBA',(160,160));ImageDraw.Draw(g).text((12,14),e,font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109),embedded_color=True)
    g=g.crop(g.getbbox());g=g.resize((s,round(s*g.height/g.width)),3);p=edge*2;o=Image.new('RGBA',(g.width+2*p,g.height+2*p));o.paste(g,(p,p))
    a=o.getchannel('A').filter(ImageFilter.MaxFilter(2*edge+1)).filter(ImageFilter.GaussianBlur(1.2));w=Image.new('RGBA',o.size,(255,255,255,0));w.putalpha(a);w.alpha_composite(o);return w
@functools.lru_cache(None)
def card(i):
    f,(a,b,c,d),_,(w,h),tilt,_,_,label,e=CARDS[i];m=Image.open('px/'+f).convert('RGB');m=m.crop((int(a*m.width),int(b*m.height),int(c*m.width),int(d*m.height)))
    k=max(w/m.width,h/m.height);m=m.resize((math.ceil(m.width*k),math.ceil(m.height*k)),3);x,y=(m.width-w)//2,(m.height-h)//2;m=m.crop((x,y,x+w,y+h))
    o=Image.new('RGBA',(w+130,h+190));D=ImageDraw.Draw(o);D.rounded_rectangle([40,50,w+72,h+146],20,fill=(255,255,255,255))
    r=Image.new('L',(w,h));ImageDraw.Draw(r).rounded_rectangle([0,0,w-1,h-1],10,fill=255);o.paste(m,(56,66),r)
    s=46
    while D.textlength(label,font=FT(s))>w-10: s-=1
    D.text((56+w/2,h+105),label,font=FT(s),fill=(14,26,46),anchor='mm');o.alpha_composite(emoji(e,104,6),(w-26,8))
    sh=Image.new('RGBA',(o.width+40,o.height+40));q=Image.new('RGBA',o.size,(0,0,0,0));q.putalpha(o.getchannel('A').point(lambda v:v*140//255));sh.paste(q,(20,34));sh=sh.filter(ImageFilter.GaussianBlur(14));sh.alpha_composite(o,(20,20))
    return sh.rotate(tilt,3,expand=True)
def put(cv,g,xy,k,al,tilt=0):
    if k<=.02 or al<=0: return
    if tilt: g=g.rotate(tilt,3,expand=True)
    g=g.resize((max(1,round(g.width*k)),max(1,round(g.height*k))),2)
    if al<1: g.putalpha(g.getchannel('A').point(lambda v:int(v*al)))
    l=Image.new('RGBA',cv.size);l.paste(g,(round(xy[0]-g.width/2),round(xy[1]-g.height/2)));cv.alpha_composite(l)
def overlay(im,t):
    cv=None
    for i,(_,_,(x,y),_,_,a,b,_,_) in enumerate(CARDS):
        if a<t<b: cv=cv or im.convert('RGBA');q=c01((b-t)/.22);put(cv,card(i),(x,y+4*math.sin(t*1.9+i)),SPR(t-a,15,.62)*(.85+.15*q),q)
    for i,(e,(x,y),s,tl,a,b) in enumerate(STICK):
        if a<t<b: cv=cv or im.convert('RGBA');q=c01((b-t)/.2);put(cv,emoji(e,s),(x,y),SPR(t-a,16,.5)*(.85+.15*q),q,tl+4*math.sin(t*3.2))
    return cv.convert('RGB') if cv else im
