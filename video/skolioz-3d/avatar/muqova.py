"""Cover 1080x1920 from two neighbouring frames of the X-ray clip; everything important sits inside the 3:4 grid crop (y 240-1680).
python3 muqova.py face.png xray.png out.png kir|lot"""
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
fa,xr,out,al=sys.argv[1:];W,H=1080,1920
T={'kir':('СКОЛИОЗ','Физиотерапия','керакми?','Ҳабибулло Шамс клиникаси'),'lot':('SKOLIOZ','Fizioterapiya','kerakmi?','Habibullo Shams klinikasi')}[al]
a,b=[np.asarray(Image.open(f).convert('RGB')).astype('f4') for f in(fa,xr)]
k=np.clip((np.arange(H)-742)/28,0,1)[:,None,None];m=Image.fromarray((a*(1-k)+b*k).astype('u1')).crop((195,100,1075,1664)).resize((W,H),3)
m=ImageEnhance.Contrast(m).enhance(1.08).filter(ImageFilter.UnsharpMask(3,60,2))
y=np.arange(H);g=np.clip((y-1010)/330,0,1);d=np.array([5,13,30],'f4');p=np.asarray(m).astype('f4');q=(g*.93)[:,None,None];cv=Image.fromarray((p*(1-q)+d*q).astype('u1')).convert('RGBA')
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{n}.otf',s)
def fit(t,n,w,s):
    while F(n,s).getlength(t)>w: s-=1
    return F(n,s)
D=ImageDraw.Draw(cv)
def line(t,f,y,col):
    s=Image.new('RGBA',cv.size);ImageDraw.Draw(s).text((540,y+6),t,font=f,fill=(0,6,18,230),anchor='mm');cv.alpha_composite(s.filter(ImageFilter.GaussianBlur(14)));ImageDraw.Draw(cv).text((540,y),t,font=f,fill=col,anchor='mm')
line(T[0],fit(T[0],'Black',930,220),1190,"white")
line(T[1],fit(T[1],'ExtraBold',800,130),1352,(150,226,255))
f=fit(T[2],'Black',620,140);w=f.getlength(T[2])/2+52;D.rounded_rectangle([540-w,1450,540+w,1604],40,fill=(255,200,40));D.text((540,1525),T[2],font=f,fill=(10,20,40),anchor='mm')
D.text((540,1650),T[3],font=F('SemiBold',40),fill=(225,235,245),anchor='mm')
cv.convert('RGB').save(out)
