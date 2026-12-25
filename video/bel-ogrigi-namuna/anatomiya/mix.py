"""Runs the explainer-video mixer with FFT convolution (its direct np.convolve takes minutes on a 12 s film). Usage: python3 mix.py OUT.wav"""
import json,os,sys,numpy as np
from scipy.signal import oaconvolve
np.convolve=lambda a,v,mode='full':oaconvolve(a,v,mode=mode) if len(a)>=len(v) else oaconvolve(v,a,mode=mode)
root=os.environ.get('EXPLAINER_ROOT',os.path.join(os.environ.get('XDG_CACHE_HOME',os.path.expanduser('~/.cache')),'doorlessai/explainer-video')); sys.path.insert(0,root+'/core/audio')
from mix_master import build_master_mix
D=os.path.dirname(os.path.abspath(__file__))
print(build_master_mix(13.5,sys.argv[1],bgm_gain=.22,events=json.load(open(D+'/events.json')),voice_path=D+'/../audio/voice.wav',voice_offset=0))
