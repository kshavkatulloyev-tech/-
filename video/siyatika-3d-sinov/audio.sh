#!/bin/bash
# CC0 товушлар (assets/sfx, Freesound) + синтез қилинган паст фон
cd "$(dirname "$0")"
D(){ echo "adelay=$1:all=1"; }
ffmpeg -v error -y -i sfx/heartbeat_1.mp3 -i sfx/whoosh_1.mp3 -i sfx/riser_1.mp3 -i sfx/pop_1.mp3 -i sfx/chime_1.mp3 -i sfx/swoosh_transition_1.mp3 \
 -f lavfi -i "aevalsrc='0.05*sin(2*PI*55*t)+0.035*sin(2*PI*82.5*t+sin(2*PI*0.2*t))+0.02*sin(2*PI*165*t)*(0.6+0.4*sin(2*PI*0.3*t))|0.05*sin(2*PI*55*t+0.4)+0.035*sin(2*PI*82.7*t)+0.02*sin(2*PI*165.3*t)*(0.6+0.4*cos(2*PI*0.3*t))':s=48000:d=10" \
 -filter_complex "[0]atrim=0:3.2,afade=t=out:st=2.4:d=0.8,volume=0.9[h];[1]$(D 2100),volume=0.8[w];[2]afade=t=in:d=0.5,$(D 4900),volume=0.35[r];
 [3]volume=0.7,asplit=5[a][b][c][d][e];[a]$(D 3300)[a1];[b]$(D 4450)[b1];[c]$(D 5000)[c1];[d]$(D 5750)[d1];[e]$(D 6750)[e1];
 [4]$(D 7700),volume=0.7[ch];[5]$(D 7400),volume=0.6[s];
 [h][w][r][a1][b1][c1][d1][e1][ch][s][6]amix=inputs=11:normalize=0:duration=longest,atrim=0:10,afade=t=out:st=9.3:d=0.7,loudnorm=I=-16:TP=-1.5,aresample=48000" -ac 2 "$1"
