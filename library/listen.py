"""Render clean practice demonstrations using the same note list as the player."""
from score import ROOT, DOCS, TMP, WORK
from pathlib import Path
import subprocess
import base64
import numpy as np
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
import sound

def samples(keys):
    # A player needs at most 17 reference notes even for a five-octave piece.
    # The Web Audio node retunes the nearest note by one semitone when needed.
    result={}
    for n in sorted({min(sorted(sound.BASE),key=lambda k:abs(k-m)) for m in keys}):
        wave=resample_poly(sound.note(n).mean(axis=1),1,2)[:int(3.75*22050)]
        wave[-2200:]*=np.linspace(1,0,2200)
        pcm=np.clip(np.round(wave*32767),-32767,32767).astype('<i2')
        result[n]=base64.b64encode(pcm.tobytes()).decode()
    return result

def render(piece,meta):
    sr=sound.SR
    seconds=60/piece.bpm
    total=piece.length*piece.meter*seconds
    mix=np.zeros((int((total+.85)*sr),2),dtype=np.float32)
    for e in piece.events:
        for k,n in enumerate(e.keys):
            # Bring out the highest note above the inner voices, preserve the bass pulse.
            weight=(1 if len(e.keys)==1 else .86 if k==len(e.keys)-1 else .63)
            level=weight*e.gain*(.9 if e.side=='L' else 1)
            start=round((.065+e.beat*seconds+.002*k)*sr)
            release=.086 if n<52 else .065
            sustain=seconds*e.ring
            a=sound.note(n)[:round(sr*(sustain+release*6))]
            env=level*np.exp(-np.maximum(0,np.arange(len(a))/sr-sustain)/release)
            mix[start:start+len(a)]+=a*env[:,None]
    rng=np.random.default_rng(126)
    for c in range(2):
        t=np.arange(int(.54*sr))/sr
        room=sosfilt(butter(1,[205,5750],'bandpass',fs=sr,output='sos'),
                     rng.normal(size=t.size)*np.exp(-10*t)*(t>.017))
        room*=.105/np.linalg.norm(room)
        mix[:,c]+=fftconvolve(mix[:,c],room.astype('float32'))[:len(mix)]
    mix*=.86/np.max(np.abs(mix))
    mix[-int(sr*.44):]*=np.linspace(1,0,int(sr*.44))[:,None]
    out=DOCS/meta['audio']
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','2','-i','-',
         '-codec:a','libmp3lame','-b:a','192k','-metadata','title='+meta['title']+' · 钢琴独奏练习',
         '-metadata','artist='+meta['artist']+' · Piano study','-metadata','album=我的钢琴谱库',
         '-metadata','comment='+sound.ATTR,'-id3v2_version','3',str(out)],input=mix.tobytes(),check=True)
    audio=sound.decode(out)
    print(out.name, round(len(audio)/sr,2),'seconds, peak',round(float(abs(audio).max()),3))
    assert abs(len(audio)-len(mix))<sr*.05 and .45<abs(audio).max()<.99
    for b in range(piece.length):
        frame=audio[int(b*seconds*piece.meter*sr):int((b+1)*seconds*piece.meter*sr)]
        assert abs(frame).max()>.03, b+1
    print('Audible signal in all measures.')
