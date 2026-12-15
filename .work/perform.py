from piece import *
from collections import defaultdict
import random
import mido
import sound
import numpy as np
from scipy.signal import sosfilt,butter
import subprocess as sp
SAMPLE_RATE=sound.SR
SHORT='第一课-从一个键到四小节'
FAST='全曲-钢琴伴奏跟弹'
SLOW='慢练-全曲72拍'
AUDIO='巴拉莱卡-全曲钢琴伴奏.mp3'
FPS=30
DELTA=.6
@dataclasses.dataclass
class Cue:
    t:float
    end:float
    e:Event
    heard:bool=True
    def __post_init__(self):
        self.dur=self.end-self.t
@dataclasses.dataclass
class Part:
    start:float
    n:int
    end:float
    title:str
    msg:str
    bar:int
    bpm:float
    def beat(self,t):return (t-self.start)*self.bpm/60
def full(speed):
    return [Cue(to_time(e.beat,speed),to_time(e.beat+e.ring,speed),e) for e in E]
def make_lesson():
    # Tempo sections occupy whole beats. The voice is deliberately left free for the learner.
    parts=[];a=[];ticks=[]
    t=DELTA
    def segment(n,title,tip,bar=0,bpm=60):
        nonlocal t
        p=Part(t,n,t+n*60/bpm,title,tip,bar,bpm)
        parts.append(p);t=p.end
        return p
    def strike(p,i,ns,fs,d=.55,gain=.9):
        e=Event(0,i,d,'R',ns,fs,'n',gain)
        a.append(Cue(p.start+i*60/p.bpm,p.start+(i+d)*60/p.bpm,e))
    def count(n,title,tip,bpm=60):
        p=segment(n,title,tip,-1,bpm)
        for i in range(n):ticks.append((p.start+i*60/bpm,i%4==0,False))
    p=segment(8,'找到第一个音','用右手拇指逐个找键。从中央 C 向右走五个白键，到 A。')
    for j,k in enumerate([60,62,64,65,67,69]):
        strike(p,j+1,(k,),(1,),1.43 if k==69 else .70)
    for k in ('a','b'):
        p=segment(8,'三根手指一起按' if k=='a' else '向右移一个白键','拇指、中指、小指分别放在 A、C、E。先分开听，再同时按。' if k=='a' else '手形不变，移到 B、D、F。先分开听，再同时按。')
        ns,fs=SHAPES[k]
        for j in range(3):strike(p,j+1,(ns[j],),(fs[j],),.80)
        for j in (4,5,6,7):strike(p,j,ns,fs,.40)
    for item,(bpm,cap,msg) in enumerate([
        (60,'只弹拇指','只用拇指找路线，跟着 A 和 B 的位置移动。'),
        (60,'三指一起弹','同一排同时按，每下弹完就松开。左手休息。'),
        (60,'换你弹','只听节拍，看落键提示。第 12 小节中间换位置。'),
        (115,'听目标速度','先听一遍就好。慢速能连弹三遍，再逐渐加快。')]):
        count(4,cap,msg,bpm)
        p=segment(16,cap,msg,9,bpm)
        for j,e in enumerate(e for e in E if 9<=e.bar<=12):
            if item==0:e=dataclasses.replace(e,notes=(e.notes[0],),fingers=(1,))
            a.append(Cue(p.start+j*60/bpm,p.start+(j+e.ring)*60/bpm,e,item!=2))
            if item in (0,1,2):ticks.append((p.start+j*60/bpm,j%4==0,True if item!=2 else False))
    segment(4,'接下来练第 13 小节','第 13 到 15 小节沿用这两个手形。第 16 小节末拍换左手。')
    return a,parts,ticks,t
class Performance:
    def __init__(self,mode):
        self.mode=mode
        self.lesson=mode=='lesson'
        self.slow=mode=='slow'
        self.audio_only=mode=='audio'
        self.speed=72 if self.slow else 'target'
        self.stem=SHORT if self.lesson else SLOW if self.slow else FAST
        self.lead=0
        if self.lesson:
            self.cues,self.parts,self.ticks,self.duration=make_lesson()
            self.chapters=[(p.start-.6 if j==0 else p.start,p.title) for j,p in enumerate(self.parts) if p.bar in (0,-1)]
        else:
            initial=72 if self.slow else 115
            self.lead=.125 if self.audio_only else DELTA+4*60/initial
            self.cues=[Cue(a.t+self.lead,a.end+self.lead,a.e) for a in full(self.speed)]
            self.parts=[]
            self.ticks=[] if self.audio_only else [(DELTA+i*60/initial,i==0,False) for i in range(4)]
            if self.slow:
                self.ticks.extend((self.lead+i*60/72,i%4==0,True) for i in range(436))
            self.duration=self.lead+bar_time(110,self.speed)+(.9 if self.audio_only else 1.8)
            self.chapters=[(0 if s.a==1 else self.lead+bar_time(s.a,self.speed),f'{s.name}  /  {s.a}-{s.b} 小节') for s in SECS]
        self.frames=math.ceil(self.duration*FPS)
        self.duration=self.frames/FPS
        self.ts=[c.t for c in self.cues]
        self.ps=[p.start for p in self.parts]
        self.attacks=sorted(set(self.ts))
        self.wav=HOME/(self.mode+'.wav')
        self.mp4=OUT/(self.stem+'.mp4')
        self.meta=HOME/(self.mode+'.meta')
        self.write_meta()
    def part(self,t):
        return self.parts[max(0,bisect.bisect_right(self.ps,t)-1)]
    def write_meta(self):
        lines=[';FFMETADATA1','title='+TITLE+' · '+self.stem,'artist=门尼（词曲） · 钢琴伴奏教学简编','comment='+LICENSE,'album=巴拉莱卡 / 零基础钢琴伴奏']
        for i,(start,title) in enumerate(self.chapters):
            end=self.chapters[i+1][0] if i+1<len(self.chapters) else self.duration
            lines+=['[CHAPTER]','TIMEBASE=1/1000','START='+str(round(start*1000)),'END='+str(round(end*1000)),'title='+title]
        self.meta.write_text('\n'.join(lines)+'\n','utf-8')
    def render_audio(self):
        # Keep attacks at the displayed times. Reduce the lowest notes slightly when the hands coincide.
        track=sound.Track(self.duration,0)
        rng=random.Random(116)
        union=collections.Counter(c.t for c in self.cues)
        for c in self.cues:
            if not c.heard:continue
            e=c.e
            density=.86 if union[c.t]>1 else 1
            if e.hand=='L':density*=.91
            if e.bar in (8,32,64,72,104,109):density*=.98
            duration=c.dur
            # A firm short attack has a little additional weight in the refrain.
            gain=e.gain*density*(1+rng.uniform(-.026,.026))
            track.group(e.notes,c.t,duration,gain)
        for t,down,soft in self.ticks:
            level=.73 if soft else (1.08 if down else .9)
            track.add(level*sound.click(down,soft),t)
        # Short stereo room reflections, not a sustain pedal.
        mix=track.a[:round(self.duration*SAMPLE_RATE)].astype(np.float32)
        del track
        for ch in range(2):
            x=mix[:,ch].copy()
            for ms,level in ((20+ch*3,.062),(48-ch*6,.04),(81+ch*3,.024),(130-ch*3,.017),(167+ch*4,.011)):
                shift=round(ms*SAMPLE_RATE/1000)
                mix[shift:,ch]+=x[:-shift]*level
        mix=sosfilt(butter(1,40,'highpass',fs=SAMPLE_RATE,output='sos'),mix,axis=0).astype(np.float32)
        mix=1.18*np.tanh(mix*1.42/1.18)
        mix*=.855/np.max(abs(mix))
        print(self.mode,round(len(mix)/SAMPLE_RATE,2),'seconds',len(self.cues),'events, rms dBFS',round(20*np.log10(np.std(mix)),1),flush=True)
        filepath=OUT/AUDIO if self.audio_only else self.wav
        args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','f32le','-ar',str(SAMPLE_RATE),'-ac','2','-i','-']
        if self.audio_only:args+=['-c:a','libmp3lame','-b:a','224k','-id3v2_version','3','-metadata','title=巴拉莱卡 / 钢琴伴奏（全曲教学简编）','-metadata','artist=门尼（词曲）','-metadata','comment='+CREDITS+' | '+LICENSE]
        else: args+=['-c:a','pcm_s16le','-ar','48000']
        sp.run(args+[str(filepath)],input=mix.astype('<f4').tobytes(),check=True)
def midi_out():
    for name,speed in [('巴拉莱卡-钢琴伴奏','target'),('巴拉莱卡-慢练',72)]:
        path=SCORES/(name+'.mid')
        score=mido.MidiFile(type=1,ticks_per_beat=960)
        meta=mido.MidiTrack();score.tracks.append(meta)
        meta.name='The Rod / piano accompaniment'
        meta.append(mido.MetaMessage('time_signature',numerator=4,denominator=4,time=0))
        meta.append(mido.MetaMessage('key_signature',key='Am',time=0))
        last=0
        for b in sorted([s.a for s in SECS]+[106]):
            tt=(b-1)*4*960
            if b==1 or (b in (33,106) and speed=='target'):
                meta.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(tempo(b) if speed=='target' else speed),time=tt-last));last=tt
            if b==106:continue
            s=section(b)
            meta.append(mido.MetaMessage('marker',text=f'Bars {s.a}-{s.b}',time=tt-last));last=tt
        meta.append(mido.MetaMessage('end_of_track',time=436*960-last))
        for chan,hand in enumerate('RL'):
            t=mido.MidiTrack();score.tracks.append(t);t.name='Piano - '+('right' if hand=='R' else 'left')
            t.append(mido.Message('program_change',channel=chan,program=0,time=0))
            items=[]
            for e in E:
                if e.hand!=hand:continue
                for j,n in enumerate(e.notes):
                    vel=int(e.gain*(74 if hand=='R' else 72)+(3 if j==len(e.notes)-1 else -2))
                    items.extend([(round(e.beat*960),1,n,vel),(round((e.beat+e.ring)*960),0,n,0)])
            prev=0
            for tick,on,n,v in sorted(items):
                t.append(mido.Message('note_on' if on else 'note_off',note=n,velocity=v,channel=chan,time=tick-prev))
                prev=tick
            t.append(mido.MetaMessage('end_of_track',time=436*960-prev))
        score.save(path)
        f=mido.MidiFile(path)
        assert abs(f.length-bar_time(110,speed))<.002
        assert sum(m.type=='note_on' for t in f.tracks for m in t)==sum(len(e.notes) for e in E)
        print(name,'- MIDI verified',round(f.length,2))
if __name__=='__main__':
    midi_out()
    for mode in (sys.argv[1:] or ['audio','lesson','target','slow']):Performance(mode).render_audio()

