"""Овоз (паузалар билан) + CC0 товушлар + синтез фон. python audio.py out.wav"""
import subprocess, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
V, X = 'audio/voice.mp3', 'audio/fix.mp3'
SEG = [(V,0,4.9,.3),(V,4.9,12.8,5.7),(V,12.8,15.55,14.4),(X,0,4.5,17.15),(V,19.6,21.6,21.65),(V,21.6,29.1,24.4),(V,29.1,35.1,32.7),(V,35.1,37.1,39.3),(X,4.5,5.56,41.35)]
P, W, S, C, R, H = ['sfx/'+n+'.mp3' for n in ('pop_1','whoosh_1','swoosh_transition_1','chime_1','riser_1','heartbeat_1')]
SFX = [(H,0,.5),(W,2.1,.5),(S,5.4,.5),(P,9.0,.45),(P,9.9,.45),(P,11.9,.45),(P,12.9,.45),(S,14.1,.5),(P,18.1,.45),(P,19.4,.45),(P,20.0,.45),(P,21.65,.45),
       (S,24.0,.5),(R,26.6,.16),(P,26.7,.45),(P,29.5,.45),(P,30.3,.45),(W,32.2,.6),(H,32.4,.5),(P,33.5,.45),(P,34.8,.45),(P,36.0,.45),(P,37.1,.45),(S,38.9,.5),(P,41.4,.45),(W,42.6,.5),(C,43.2,.55)]
args, fl, a, b = [], [], '', ''
for i, (f, s, e, t) in enumerate(SEG):
    args += ['-i', f]; g = .94 if f == X else 1
    fl.append(f'[{i}]atrim={s}:{e},asetpts=PTS-STARTPTS,volume={g},afade=t=in:d=0.02,afade=t=out:st={e-s-.05}:d=0.05,adelay={int(t*1000)}:all=1,aresample=48000,aformat=channel_layouts=stereo[v{i}]'); a += f'[v{i}]'
n = len(SEG)
for j, (f, t, g) in enumerate(SFX):
    args += ['-i', f]; fl.append(f'[{n+j}]volume={g},adelay={int(t*1000)}:all=1,aresample=48000,aformat=channel_layouts=stereo[s{j}]'); b += f'[s{j}]'
args += ['-f','lavfi','-i',"aevalsrc='0.035*sin(2*PI*55*t)+0.025*sin(2*PI*82.5*t)+0.014*sin(2*PI*165*t)*(0.6+0.4*sin(2*PI*0.3*t))+0.008*sin(2*PI*220*t)*(0.5+0.5*sin(2*PI*0.13*t))|0.035*sin(2*PI*55*t+0.4)+0.025*sin(2*PI*82.7*t)+0.014*sin(2*PI*165.3*t)*(0.6+0.4*cos(2*PI*0.3*t))+0.008*sin(2*PI*220.4*t)':s=48000:d=48"]
fl.append(f'{a}amix=inputs={n}:normalize=0,loudnorm=I=-16:TP=-2:LRA=9,aresample=48000[vo]')
fl.append(f'{b}[{n+len(SFX)}]amix=inputs={len(SFX)+1}:normalize=0,volume=0.55[fx]')
fl.append('[vo][fx]amix=inputs=2:normalize=0:duration=longest,apad,atrim=0:48,afade=t=in:d=0.2,afade=t=out:st=47:d=1,alimiter=limit=0.84:level=0[o]')
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',';'.join(fl),'-map','[o]','-ac','2','-ar','48000',sys.argv[1]], check=True)
