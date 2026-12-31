"""Ўзбекча нутқни матнга айлантириш (GigaAM-Multilingual-v2), кирилл SRT ва сўз вақтлари билан.

Ишлатиш:
  python transcribe_uz.py видео_ёки_аудио.mp4 [чиқиш_номи]
Натижа: <чиқиш_номи>.srt (кирилл субтитр), <чиқиш_номи>.words.json (ҳар бир сўз: text, start, end),
        <чиқиш_номи>.txt (лотин ва кирилл матн).
Модель: ai-sage/GigaAM-Multilingual-v2 (MIT), Hugging Face'дан биринчи ишлатишда юкланади (~1.6 GB).
Узун файллар 25 сониялик бўлакларга бўлиб ўқилади.
"""
import json, re, subprocess, sys, tempfile, os
L2C = [("o'",'ў'),("g'",'ғ'),('sh','ш'),('ch','ч'),('yo','ё'),('yu','ю'),('ya','я'),('ye','е')]
S = dict(a='а',b='б',d='д',e='е',f='ф',g='г',h='ҳ',i='и',j='ж',k='к',l='л',m='м',n='н',o='о',p='п',q='қ',r='р',s='с',t='т',u='у',v='в',x='х',y='й',z='з')
def l2c(t):
    t=t.replace('’',"'").replace('ʻ',"'").replace('ʼ',"'").replace('‘',"'")
    words=re.split(r"([^\w']+)", t, flags=re.U)
    res=[]
    for w in words:
        if not w or not re.match(r"[A-Za-z']",w): res.append(w); continue
        up = w[:1].isupper(); s=w.lower(); o=''; i=0
        while i<len(s):
            if i==0 and s[0]=='e': o+='э'; i+=1; continue
            for a,b in L2C:
                if s.startswith(a,i): o+=b; i+=len(a); break
            else:
                ch=s[i]; o+= 'ъ' if ch=="'" else S.get(ch,ch); i+=1
        res.append(o[:1].upper()+o[1:] if up else o)
    return ''.join(res)

def ts(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}"

def main():
    src=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else os.path.splitext(src)[0]
    import torch; torch.set_num_threads(os.cpu_count() or 4)
    from transformers import AutoModel
    m=AutoModel.from_pretrained("ai-sage/GigaAM-Multilingual-v2", revision="rnnt", trust_remote_code=True,
                                language="auto", device="cuda" if torch.cuda.is_available() else "cpu", fp16_encoder=False).eval()
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",src]))
    words=[]; lat=[]
    with tempfile.TemporaryDirectory() as td:
        t0=0.0
        while t0<dur:
            w=os.path.join(td,"c.wav")
            subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t0),"-t","25","-i",src,"-ac","1","-ar","16000",w],check=True)
            r=m.transcribe(w, word_timestamps=True, language="uz")["e2e"]
            lat.append(r.text)
            for x in r.words: words.append({"text":l2c(x.text),"latin":x.text,"start":round(t0+x.start,3),"end":round(t0+x.end,3)})
            t0+=25
    json.dump(words,open(out+".words.json","w"),ensure_ascii=False,indent=1)
    # субтитр: 4 сўздан ёки гап охиридан бўлинади
    lines=[]; cur=[]
    for x in words:
        cur.append(x)
        if len(cur)>=4 or re.search(r"[.?!,]$",x["text"]): lines.append(cur); cur=[]
    if cur: lines.append(cur)
    with open(out+".srt","w") as f:
        for k,l in enumerate(lines,1):
            f.write(f"{k}\n{ts(l[0]['start'])} --> {ts(l[-1]['end'])}\n{' '.join(x['text'] for x in l)}\n\n")
    with open(out+".txt","w") as f:
        f.write(" ".join(lat)+"\n\n"+l2c(" ".join(lat))+"\n")
    print(l2c(" ".join(lat)))

if __name__=="__main__": main()
