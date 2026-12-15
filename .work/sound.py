"""Piano and count-in rendering for the local teaching exercises."""
import numpy as np
from scipy.signal import resample_poly, sosfilt, butter, fftconvolve
from pathlib import Path
from functools import lru_cache
import subprocess as sp
from fractions import Fraction
HOME=Path(__file__).resolve().parent
OUT=HOME.parent
SR=44100
ATTR=('Salamander Grand Piano v3 — Alexander Holm · CC BY 3.0 '
      'https://creativecommons.org/licenses/by/3.0/ · https://sfzinstruments.github.io/pianos/salamander/ '
      '· via Tone.js. Samples trimmed, transposed, mixed and processed for these exercises.')
SOURCE='门尼《巴拉莱卡》· 钢琴伴奏练习 · 参照 Sunnic 的谱面 https://musescore.com/user/72934324/scores/32151089'
BASE={12*(int(p.stem[-1])+1)+{'C':0,'Ds':3,'Fs':6,'A':9}[p.stem[:-1]]:p for p in (HOME/'piano').glob('*.mp3')}
def decode(path):
    return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-ar',str(SR),'-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
@lru_cache(None)
def clean(n):
    a=decode(BASE[n])
    start=max(0,int(np.flatnonzero(np.max(abs(a),axis=1)>.013*abs(a).max())[0]-.002*SR))
    a=a[start:][:SR*6]
    a=sosfilt(butter(2,32,'highpass',fs=SR,output='sos'),a,axis=0)
    return a*(.097/np.std(a[:int(SR*.14)]))**.8
@lru_cache(None)
def note(n):
    src=min(BASE,key=lambda b:abs(n-b))
    f=Fraction(2**((src-n)/12)).limit_denominator(850)
    return resample_poly(clean(src),f.numerator,f.denominator,axis=0)

def click(first=False,quiet=False):
    t=np.arange(int(.085*SR))/SR; f=1550 if first else 990
    v=np.exp(-t*91)*(.73*np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*1.62*t))
    v*=.12 if quiet else .26
    return np.stack([v,v],-1)

class Track:
    def __init__(self,seconds,lead=.115):
        self.a=np.zeros((round((seconds+lead+.62)*SR),2))
        self.lead=lead
    def add(self,x,t):
        i=round((t+self.lead)*SR)
        assert i>=0 and i<len(self.a)
        self.a[i:i+len(x)]+=x[:len(self.a)-i]
    def key(self,n,t,d,level=1):
        release=.082 if n<52 else .062
        count=round((d+release*6)*SR)
        x=note(n)[:count].copy()
        u=np.arange(len(x))/SR
        x*=np.exp(-np.maximum(0,u-d)/release)[:,None]*level
        self.add(x,t)
    def group(self,ns,t,d,level=1):
        for j,n in enumerate(ns):
            v=level*(1 if len(ns)==1 else (.70 if j==0 else .61 if j<len(ns)-1 else .78))
            self.key(n,t+.0025*j,d,v)
    def export(self,filename,title):
        a=self.a
        rng=np.random.default_rng(10)
        k=np.arange(int(SR*.55))/SR
        for ch in range(2):
            r=rng.normal(size=k.size)*np.exp(-k*10.5)*(k>.02)
            r=sosfilt(butter(1,[240,5800],'bandpass',fs=SR,output='sos'),r)
            r*=.085/np.linalg.norm(r)
            a[:,ch]+=fftconvolve(a[:,ch],r)[:len(a)]
        a[-int(SR*.15):]*=np.linspace(1,0,int(SR*.15))[:,None]
        a*=.835/abs(a).max()
        mp3=OUT/filename
        sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-codec:a','libmp3lame','-b:a','192k',
           '-metadata','title='+title,'-metadata','album=巴拉莱卡 · 钢琴伴奏课','-metadata','comment='+SOURCE+' | '+ATTR,
           '-metadata','artist=钢琴练习示范 · 采样 Alexander Holm','-id3v2_version','3',str(mp3)],input=a.astype('<f4').tobytes(),check=True)
        x=decode(mp3)
        assert abs(len(a)-len(x))<SR*.05 and abs(x).max()<.99
        print(filename,round(len(x)/SR,2),'peak',round(abs(x).max().item(),3))
        return x

A=(69,72,76)
B=(71,74,77)
phrase=[A]*4+[B]*4+[A]*4+[B,B,A,A]

def lesson():
    for bpm,pattern,name,title in [
      (115,['chords'],'01-钢琴伴奏-第9至12小节.mp3','第一句 · 原速 115 · 钢琴独立示范'),
      (60,['in','chords','in','empty'],'02-听一遍再跟弹-每分钟60拍.mp3','先听后弹 · 预备四拍＋钢琴示范＋预备四拍＋自己弹')]:
        s=60/bpm
        out=Track((4*pattern.count('in')+16*(len(pattern)-pattern.count('in')))*s)
        b=0
        for p in pattern:
            for i,c in enumerate(phrase[:4] if p=='in' else phrase):
                if p in ['in','empty']:out.add(click(i%4==0,p=='empty'),b*s)
                if p=='chords':
                    out.group(c,b*s,min(.32,s*.4),[1,.84,.91,.82][i%4])
                b+=1
        x=out.export(name,title)
        def mag(sec,what):
            y=x[round((sec+.12)*SR):round((sec+.12+min(.28,s*.45))*SR)].mean(axis=1)
            spec=abs(np.fft.rfft(y*np.hanning(len(y)),n=SR))
            ans=[]
            for n in what:
                h=round(440*2**((n-69)/12))
                ans.append(spec[h-5:h+6].max())
            return np.array(ans)
        for i,c in enumerate(phrase):
            sec=(i+(4 if bpm==60 else 0))*s
            v=mag(sec,c)
            other=mag(sec,B if c==A else A)
            assert v.min()>other.max()*2,(i,c,v,other)
        print('verified: all 16 chord voicings and beat positions')
if __name__=='__main__':lesson()
