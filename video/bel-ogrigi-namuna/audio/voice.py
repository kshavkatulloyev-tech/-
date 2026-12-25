"""Places the three narration lines on the shared 13.5 s timeline -> voice.wav (48 kHz stereo)."""
import numpy as np, soundfile as sf, os, sys
D=os.path.dirname(os.path.abspath(__file__)); SR=48000; b=np.zeros((int(SR*13.5),2))
for n,at in ((1,.5),(2,2.8),(3,6.75)):
    x,sr=sf.read(f'{D}/t{n}.wav',always_2d=True); assert sr==SR; x=np.repeat(x[:,:1],2,1); i=int(at*SR); b[i:i+len(x)]+=x
sf.write(sys.argv[1] if len(sys.argv)>1 else f'{D}/voice.wav',b,SR)
