from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys
S=sys.argv[1]; OUT=sys.argv[2]
W,H=1080,1920
BG=(253,240,229); NAVY=(30,42,74); CORAL=(240,99,63); TEAL=(31,169,154); PEACH=(252,215,180); MINT=(214,238,234); GOLD=(246,183,60)
F='/usr/share/fonts/opentype/inter/Inter-'
def f(w,s): return ImageFont.truetype(F+w+'.otf',s)
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
d.ellipse((-260,-260,330,330),fill=PEACH); d.ellipse((760,560,1360,1160),fill=MINT); d.ellipse((-200,1480,260,1940),fill=PEACH)
for x,y in [(880,120),(130,520),(960,1420),(90,1250),(700,90)]: d.ellipse((x-7,y-7,x+7,y+7),fill=(240,200,170))
def ctext(y,t,font,fill):
    w=d.textlength(t,font=font); d.text(((W-w)/2,y),t,font=font,fill=fill)
# pill
pf=f('ExtraBold',46); t='Тиззангиз оғрийдими?'; tw=d.textlength(t,font=pf)
pw=tw+90; x0=(W-pw)/2
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((x0,128,x0+pw,228),50,fill=(31,169,154,90)); sh=sh.filter(ImageFilter.GaussianBlur(14))
im.paste(sh,(0,10),sh); d=ImageDraw.Draw(im)
d.rounded_rectangle((x0,120,x0+pw,220),50,fill=TEAL); d.text((x0+45,142),t,font=pf,fill='white')
ctext(282,'ТИЗЗА АРТРОЗИ',f('Black',108),CORAL)
ctext(415,'учун',f('Bold',56),NAVY)
# big 5 + text
n=f('Black',400); d.text((95,445),'5',font=n,fill=TEAL)
d.text((395,555),'энг муҳим',font=f('Black',100),fill=NAVY)
d.text((395,670),'машқ',font=f('Black',100),fill=NAVY)
d.rounded_rectangle((398,800,700,860),30,fill=GOLD); d.text((424,806),'уйда қилинг',font=f('ExtraBold',40),fill=NAVY)
# plasticine card
fr=Image.open(S+'/full20.png').convert('RGB').crop((60,392,1020,912))
cw=1000; ch=int(fr.height*cw/fr.width); fr=fr.resize((cw,ch),Image.LANCZOS)
cy=960
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((40,cy+18,40+cw,cy+18+ch),44,fill=(30,42,74,80)); sh=sh.filter(ImageFilter.GaussianBlur(22))
im.paste(sh,(0,0),sh)
m=Image.new('L',(cw,ch),0); ImageDraw.Draw(m).rounded_rectangle((0,0,cw,ch),44,fill=255)
im.paste(fr,(40,cy),m); d=ImageDraw.Draw(im)
d.rounded_rectangle((40,cy,40+cw,cy+ch),44,outline='white',width=8)
# knee highlight ring (approx knee position in leg raise)
# bottom brand bar
by=1600
d.rounded_rectangle((40,by,1040,by+250),40,fill=NAVY)
lg=Image.open(S+'/full102.png').convert('RGB').crop((280,330,800,850)).resize((200,200),Image.LANCZOS)
lm=Image.new('L',(200,200),0); ImageDraw.Draw(lm).ellipse((0,0,199,199),fill=255)
im.paste(lg,(75,by+25),lm); d=ImageDraw.Draw(im)
d.text((305,by+42),'Ҳабибулло Шамс',font=f('Black',62),fill='white')
d.text((307,by+118),'физиотерапия клиникаси',font=f('Bold',40),fill=GOLD)
d.text((307,by+175),'Вобкент  •  +998 93 963 10 95',font=f('SemiBold',34),fill=(200,210,230))
im.save(OUT,quality=95)
