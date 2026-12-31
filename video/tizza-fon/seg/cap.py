import json
w=json.load(open('txt.words.json'));T0=1.3;END=23.4
t="Assalomu|alaykum,|aziz|yurtdoshlar!|Bugungi|maʼruzamiz|shu|haqda.|Bizni|ijtimoiy|tarmoqlarda|kuzatib|boring.|Eʼtiboringiz|uchun|rahmat.|Manzilimiz:|Buxoro|viloyati,|Vobkent|tumani,|Habibullo|Shams|klinikasi.|Bizda|50|dan|ortiq|fizioterapiya|usullari|mavjud.".split('|');assert len(t)==len(w)
G=[2,2,2,2,3,2,3,1,2,2,3,4,1,2]
f=lambda s:'%d:%02d:%05.2f'%(s//3600,s%3600//60,s%60)
o="""[Script Info]
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: C,Inter,70,&H00FFFFFF,&H00201408,&H96000000,1,1,7,3,2,90,90,400
[Events]
Format: Layer,Start,End,Style,Text
"""
i=0
for g in G:
    ix=range(i,i+g);i+=g;nxt=w[i]['start'] if i<len(w) else 99
    e=min(nxt,w[i-1]['end']+.5,END+T0)
    for j in ix:
        a=w[j]['start'];b=w[j+1]['start'] if j+1<i else e
        o+=f"Dialogue: 0,{f(a-T0)},{f(b-T0)},C,"+' '.join(('{\\c&H5CC8FF&}'+t[k]+'{\\c&HFFFFFF&}') if k==j else t[k] for k in ix)+'\n'
assert i==len(w);open('cap.ass','w').write(o)
