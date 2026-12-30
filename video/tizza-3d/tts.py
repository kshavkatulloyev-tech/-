import json,base64,subprocess,sys,os
if os.path.exists('voice.json'): sys.exit('exists')
P=[l.split('|')[2].strip() for l in open('ssenariy.md') if l.startswith('| ') and 'Ovoz' not in l]
t='\n\n'.join(P);print(len(t))
r=subprocess.run(['curl','-sS','-m','180','-X','POST','https://api.elevenlabs.io/v1/text-to-speech/gXvx1jTsdQxOtnGPGahM/with-timestamps?output_format=mp3_44100_128','-H','Content-Type: application/json','-d',json.dumps({'text':t,'model_id':'eleven_v4'})],capture_output=True,text=True)
d=json.loads(r.stdout)
if 'audio_base64' not in d: sys.exit(r.stdout[:600])
open('voice.json','w').write(r.stdout);open('voice.mp3','wb').write(base64.b64decode(d['audio_base64']))
a=d['alignment'];s=a['character_start_times_seconds'];e=a['character_end_times_seconds'];i=0
for p in P:
    j=t.index(p,i);print(round(s[j],2),round(e[j+len(p)-1],2),p[:50]);i=j+len(p)
