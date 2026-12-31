"""Soundtrack for the 30 s film, synthesised: python3 sound.py out.wav
Music bed for the 37 s narrated version: python3 sound.py out.wav vo"""
import sys, wave, numpy as np
from scipy.signal import butter, sosfilt
R=48000; VO=len(sys.argv)>2; T=39 if len(sys.argv)>3 else 37 if VO else 30; t=np.arange(R*T)/R; g=np.random.default_rng(3)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
def env(a,b,c): return np.interp(t,[a,b,c],[0,1,0],0,0)
def pad(fs,a,b,c,d,v): return sum(np.sin(2*np.pi*f*t+.6*np.sin(2*np.pi*(.11+.03*i)*t)+i)/(1+i*.35) for i,f in enumerate(fs))*np.interp(t,[a,b,c,d],[0,1,1,0],0,0)*v
L=pad([73.4,110,146.8,220,293.7],0,2,14,20,.075); Rr=pad([73.7,110.3,146.6,220.5,293.1],0,2,14,20,.075)
low=pad([55,82.6,110.2,130.8],16,21,27.5,30,.10); n=g.normal(size=len(t))
def whoosh(a,b,c,lo,hi,v): return bp(n,lo,hi)*env(a,b,c)**2*v
mono=whoosh(4.4,7,9.6,120,500,.55)+whoosh(14.4,18.2,20.8,250,1800,.75)+whoosh(17.4,18,19.4,60,220,.9)
rise=np.cumsum(60+260*np.clip((t-14.6)/3.6,0,1)**2)/R; mono+=np.sin(2*np.pi*rise)*env(14.6,18,18.6)**2*.10
for s in (9.4,17.8): x=t-s; mono+=np.where(x>0,np.sin(2*np.pi*(46*x+3*(1-np.exp(-18*np.clip(x,0,9)))))*np.exp(-3.2*np.clip(x,0,9)),0)*.42
for b in np.arange(20.8,29,1.05):
    for d,v in((0,.34),(.29,.2)): x=t-b-d; mono+=np.where(x>0,np.sin(2*np.pi*52*x)*np.exp(-13*np.clip(x,0,9))*np.clip(x*90,0,1),0)*v
mono+=bp(g.normal(size=len(t)),90,420)*np.interp(t,[19,22,27.5,30],[0,1,1,0],0,0)*.10
if VO:
    m=lambda v:v
    if len(sys.argv)>3: import json; rt=json.load(open(sys.argv[3])); m=lambda v:float(np.interp(v,rt['old'],rt['new']))
    L=pad([73.4,110,146.8,220,293.7],m(0),m(2),m(20),m(24),.075)+pad([73.4,110,146.8,220,293.7],m(29),m(31),m(34),m(37),.075); Rr=pad([73.7,110.3,146.6,220.5,293.1],m(0),m(2),m(20),m(24),.075)+pad([73.7,110.3,146.6,220.5,293.1],m(29),m(31),m(34),m(37),.075)
    low=pad([55,82.6,110.2,130.8],m(21),m(24.5),m(29),m(31),.10); mono=whoosh(m(7.9),m(10.4),m(12.9),120,500,.5)+whoosh(m(19.6),m(22.7),m(24.8),250,1800,.6)+whoosh(m(29.7),m(30.3),m(31.2),200,1400,.6)
    for s in (12.6,22.5,30.35): x=t-m(s); mono+=np.where(x>0,np.sin(2*np.pi*(46*x+3*(1-np.exp(-18*np.clip(x,0,9)))))*np.exp(-3.2*np.clip(x,0,9)),0)*.36
    for b in np.arange(m(24.4),m(29.6),1.05):
        for d,v in((0,.26),(.29,.15)): x=t-b-d; mono+=np.where(x>0,np.sin(2*np.pi*52*x)*np.exp(-13*np.clip(x,0,9))*np.clip(x*90,0,1),0)*v
o=np.stack([L+low+mono,Rr+low+mono],1); o*=np.interp(t,[0,.4,T-1.6,T],[0,1,1,0])[:,None]; o=np.tanh(o/np.abs(o).max()*1.6)*.8
w=wave.open(sys.argv[1],'wb'); w.setparams((2,2,R,0,'NONE','')); w.writeframes((o*32767).astype('<i2').tobytes()); w.close()
