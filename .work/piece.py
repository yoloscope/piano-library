"""Original easy accompaniment, all visual media and notation use these attacks."""
import sys,bisect,math,dataclasses,collections,os,json
from pathlib import Path
HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME/'lib'))
OUT=HOME.parent
PDF=OUT/'output'/'pdf'
TMP=OUT/'tmp'/'pdfs'
SCORES=OUT/'琴谱源文件'
for folder in [PDF,TMP,SCORES]:folder.mkdir(exist_ok=True,parents=True)
TITLE='巴拉莱卡'
LICENSE='Salamander Grand Piano v3 by Alexander Holm, CC BY 3.0, https://creativecommons.org/licenses/by/3.0/ . Via Tone.js, https://sfzinstruments.github.io/pianos/salamander/ . Trimmed, retuned, shaped and mixed.'
CREDITS='词曲 / 门尼　钢琴伴奏教学简编　和声参考 / 濮宇　前段参考 / Sunnic'
REF1='https://www.qupu100.com/jitapudq/19346.html'
REF2='https://musescore.com/user/72934324/scores/32151089'
NAME=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
SOL=['哆','升哆','来','升来','咪','发','升发','嗦','升嗦','拉','升拉','西']
def note_name(n,octv=True):
    return NAME[n%12]+(str(n//12-1) if octv else '')
def pitch(v):
    return 12*(int(v[-1])+1)+NAME.index(v[:-1])
def pretty(ns,octv=True,sep=' '):
    return sep.join(note_name(n,octv) for n in ns)
@dataclasses.dataclass(frozen=True)
class Section:
    a:int
    b:int
    name:str
    guide:str
    def label(self):
        return str(self.a)+'–'+str(self.b)+'  '+self.name
SECS=[
 Section(1,8,'前奏','只弹右手。第 1、3、5 小节最后半拍换音，第 8 小节数满四拍。'),
 Section(9,16,'主歌一','右手三指同时轻点。第 16 小节最后一拍换左手。'),
 Section(17,24,'低音进入','左手和右手的第 1 拍对齐。右手短弹，左手留住两拍。'),
 Section(25,32,'轻声过渡','右手第 1、3 拍换音。每个长音都等够两拍。'),
 Section(33,40,'节奏过渡','先弹左手，再用右手回应。空拍让给歌声。'),
 Section(41,48,'主歌二','第 1、3 拍一起下键。碰到单个低音就让右手休息。'),
 Section(49,56,'渐强','左手沿 A、G、F、E 下行，第二轮稍微加强。'),
 Section(57,64,'副歌一','右手第 2 拍分成两下，嘴里数“一、二哒、三、四”。末小节除外。'),
 Section(65,72,'轻声过渡再现','重用第 25 小节的长音。第 72 小节末尾空一拍。'),
 Section(73,80,'叙述段','左手每两小节换一次位置。右手交替弹两个单音。'),
 Section(81,88,'推进','两只手轮流弹。左手到低 C 时，整只手向左挪一个白键。'),
 Section(89,96,'副歌前','先弹稳两拍一组的节奏。第 95 小节中间换低音。'),
 Section(97,104,'副歌二','重复第一次副歌的指法。最后一次一起落到 A，给尾声留空。'),
 Section(105,109,'尾声','第 106 小节回到每分钟 115 拍。第 109 小节第 3 拍收住，末拍全休。')]
def section(b):
    return next(s for s in SECS if s.a<=b<=s.b)
def tempo(b):return 115 if b<33 or b>=106 else 118
def to_time(beat,speed='target'):
    if speed=='target':
        return (min(beat,128)+max(0,beat-420))*60/115+max(0,min(beat,420)-128)*60/118
    return beat*60/float(speed)
def from_time(t,speed='target'):
    if speed=='target':
        q=128*60/115;r=q+292*60/118
        return (min(t,q)+max(0,t-r))*115/60+max(0,min(t,r)-q)*118/60
    return t*float(speed)/60
def bar_time(b,speed='target'):
    return to_time((b-1)*4,speed)
def clock(t):
    t=max(0,int(t+.5));return f'{t//60}:{t%60:02d}'
@dataclasses.dataclass(frozen=True)
class Event:
    bar:int
    pos:float
    dur:float
    hand:str
    notes:tuple
    fingers:tuple
    style:str
    gain:float
    @property
    def beat(self):return (self.bar-1)*4+self.pos
    @property
    def end(self):return self.beat+self.dur
    @property
    def ring(self):
        if self.style=='s':return min(self.dur*.55,.42)
        if self.style=='t':return self.dur
        return self.dur*(.94 if self.dur>=1.5 else .87)
    def serial(self):
        return [self.beat,self.dur,round(self.ring,3),self.hand,list(self.notes),list(self.fingers),self.style,round(self.gain,3)]
E=[]
BARS={i:{'R':[],'L':[]} for i in range(1,110)}
CH={i:[] for i in range(1,110)}
def add(b,h,p,d,ns,fs,style='n',vol=1.):
    if isinstance(ns,int):ns=(ns,)
    if isinstance(fs,int):fs=(fs,)
    e=Event(b,p,d,h,tuple(ns),tuple(fs),style,vol)
    E.append(e);BARS[b][h].append(e)
def ch(b,name,p=0): CH[b].append((p,name))
def freq(label):return tuple(pitch(n) for n in label.split())
# Hand shapes are deliberate. C4 is middle C. G#4 is the only black key.
SHAPES={'a':((69,72,76),(1,3,5)),'b':((71,74,77),(1,3,5)),
        'c':((72,76),(2,4)),'d':((71,74),(1,3)),
        'f':((69,72),(2,4)),'e':((68,71),(2,4)),
        'h':((74,77),(3,5)),'j':((71,74),(3,5)),'m':((69,72),(3,5)),
        'u':((69,),(1,)),'v':((71,),(1,))}
def R(b,p,k,d=1,s='s',v=1,f=None):
    if type(k)==int:ns,fs=(k,),(f,)
    else:ns,fs=SHAPES[k]
    add(b,'R',p,d,ns,fs,s,v)
def L(b,p,k,d=1,s='n',v=.91,f=None):
    num={'C':48,'D':50,'E':52,'F':53,'G':55,'A':57}[k]
    if f is None:f={'C':5,'D':5,'E':4,'F':3,'G':2,'A':1}[k]
    add(b,'L',p,d,num,f,s,v)
def chord_pulse(b,s,level=1):
    for i,k in enumerate(s):
        if k!='-':R(b,i,k,v=level*[1,.84,.91,.82][i])
# First eight bars. The upper voice is lighter than the three-note verse punches.
for b in [1,5]:
    ch(b,'Am');ch(b+1,'G');ch(b+2,'F')
    R(b,0,69,1,'n',.97,1);R(b,1,'a',.5);R(b,2,'a',1.5,'n',.9);R(b,3.5,'h',.5,'n',.9)
    R(b+1,0,'c',1,'n',.95);R(b+1,1,'d',.5);R(b+1,2,'d',2,'n',.86)
    R(b+2,0,65,1,'n',.88,1)
ch(4,'E')
R(3,1,'f',.5);R(3,2,'f',1.5,'n',.9);R(3,3.5,'j',.5,'n',.91)
R(4,0,'m',1,'n',.92);R(4,1,'e',.5);R(4,2,'e',2,'n',.88)
R(7,1,71,.5,'s',.87,4);R(7,2,'e',1.5,'n',.86);ch(7,'E',2);ch(8,'休止')
# Measures 9-12 retain the two original upper-voice shapes and no bass.
for b in [9,13,106]:
    for j,(label,pattern) in enumerate([('Am','aaaa'),('Bdim','bbbb'),('Am','aaaa'),('Bdim','bbaa' if b==9 else 'bba-' if b==13 else 'bbe-')]):
        ch(b+j,label);chord_pulse(b+j,pattern,.93 if b==106 else 1)
    ch(b+3,'E' if b==106 else 'Am',2)
L(16,3,'E',1,'s',1.04);ch(16,'E',3)
L(109,2,'E',1,'s',1.08)
for i,(bass,name,k) in enumerate(zip('AEFEAGFE',['Am','E','Fmaj7','E','Am','G7','Fmaj7','E'],'aeaeabae')):
    b=17+i
    ch(b,name);L(b,0,bass,2,v=.87)
    if b!=24:chord_pulse(b,k*4,.94 if k!='e' else 1.)
    else:
        chord_pulse(24,'eea-',.96);L(24,2,'A',1,'s',.96);ch(24,'Am',2)
for start in (25,65):
    for i,(name,k,upper) in enumerate(zip(['Am','G','F','E','Am','Dm','E7','Am'],'AGFEADEA',[
        [(76,5),(72,3)],[(74,4),(71,2)],[(72,3),(69,1)],[(71,4),(68,2)],
        [(76,4),(72,2)],[(77,5),(74,3)],[(76,5),(74,4)],[(71,4),(68,2)]])):
        b=start+i
        ch(b,name)
        L(b,0,k,2,v=.70)
        a,f=upper[0];c,g=upper[1]
        if i<6:
            R(b,0,a,2,'n',.89,f);R(b,2,c,2,'n',.82,g)
        if i==6:
            R(b,0,a,2,'n',.89,f);R(b,2,c,1.5,'n',.85,g);R(b,3.5,72,.5,'n',.78,3)
        if i==7:
            R(b,0,a,1,'n',.86,2);R(b,1,c,1,'n',.77,1);R(b,2,69,1,'n',.82,2)
# In the percussion-led passage the piano fills the beat when playing alone.
for i,k in enumerate('AAEEGGEE'):
    b=i+33;ch(b,{'A':'Am','G':'Am/G','E':'E'}[k])
    L(b,0,k,1,'s',.83)
    R(b,1,'c' if k!='E' else 'e',v=.91)
    if i%2:
        L(b,2,'E' if k=='A' else k,1,'s',.78)
    if b in [38,40]:
        R(b,3,'c' if k!='E' else 'e',v=.88)
for i,(k,name,r) in enumerate(zip('AAEEAAFE',['Am','Am','E7','E7','Am','Am','F','E'],'ccddccfe')):
    b=i+41
    ch(b,name)
    for p in (0,2):
        L(b,p,k,1,'s',.96 if not p else .89)
        if not (i%2 and p):R(b,p,r,v=1.02 if not p else .93)
    if i%2:L(b,3,('G' if b==42 else 'E' if b==44 else 'F' if b==46 else 'E'),1,'s',.74)
def descend(i):return ['Am','G','F','E'][i%4],'AGFE'[i%4],'cdfe'[i%4]
for i in range(8):
    b=i+49;name,k,r=descend(i)
    ch(b,name)
    L(b,0,k,2,v=.79+i*.032)
    R(b,0,r,1,'s',.87+i*.027)
    if i<4:R(b,2,r,1,'s',.9)
    else:L(b,2,k,1,'s',.80)
    if i in [1,3,4,5,6]:L(b,3,k,1,'s',.76+i*.021)
    if i==7:
        R(b,3,76,.5,'s',.94,4);R(b,3.5,76,.5,'s',1.05,4)
for start in [57,97]:
    for i in range(8):
        b=start+i;name,k,r=descend(i)
        ch(b,name)
        vv=1.05 if start==57 else 1.13
        L(b,0,k,1,'s',vv)
        if i<7:
            R(b,0,r,v=vv*1.06)
            R(b,1,r,.5,'s',vv*.92);R(b,1.5,r,.5,'s',vv*.84);R(b,2,r,v=vv*1.04)
            L(b,2,k,1,'s',vv*.92)
            if i in [3,5]:L(b,3,k,1,'s',vv*.76)
        else:
            R(b,0,r,v=vv);R(b,1,r,v=vv*.92)
            L(b,2,'A',1,'n',vv*.87);R(b,2,'a',1,'n',vv);ch(b,'Am',2)
for i,k in enumerate('AAEEGGFF'):
    b=73+i
    ch(b,{'A':'Am','E':'Am/E','G':'Am/G','F':'Fmaj7'}[k])
    L(b,0,k,2,v=.74)
    R(b,1,72,1,'n',.75,2);R(b,2,76,1,'n',.84,4)
    if i%2:R(b,3,72,1,'n',.74,2)
for i,(k,r,label) in enumerate(zip('AGFADCFE','cdfchcfe',['Am','G','F','Am','Dm','C','F','E'])):
    b=81+i;ch(b,label)
    for p in [0,2]:
        L(b,p,k,1,'s',.97 if not p else .82,f=4 if k=='D' else None)
        R(b,p+1,r,v=.99 if not p else .91)
for i,(k,r,label) in enumerate(zip('AAGGFFDE','ccddffhe',['Am','Am','G','G','F','F','Dm','E'])):
    b=i+89;ch(b,label)
    for p in (0,2):
        kk='C' if b==95 and p==2 else k
        rk='c' if kk=='C' else r
        L(b,p,kk,1,'s',.89+i*.021,f=4 if kk=='D' else None)
        R(b,p,rk,v=.92+i*.025)
        if b in [90,92,94,96]:R(b,p+1,rk,v=.85+i*.016)
    if b==95:ch(b,'C',2)
L(105,0,'A',2,v=.89);R(105,0,'a',2,'n',.84);ch(105,'Am')
# Keep the hand over A4-B4-C5-D5-E5 for repeating descents and their two-note subsets.
# The opening uses its own position including F5. The black-key dyad is played deeper.
for idx,e in enumerate(E):
    if e.hand!='R' or e.bar<33:continue
    fs=None
    if e.notes in [(72,76),(71,74),(69,72)]:
        fs={(72,76):(3,5),(71,74):(2,4),(69,72):(1,3)}[e.notes]
    if 73<=e.bar<=80:fs=(3,) if e.notes==(72,) else (5,)
    if fs and fs!=e.fingers:
        alt=dataclasses.replace(e,fingers=fs)
        k=BARS[e.bar]['R'].index(e)
        E[idx]=BARS[e.bar]['R'][k]=alt
E.sort(key=lambda e:(e.beat,e.hand))
for dct in BARS.values():
    for part in dct.values():part.sort(key=lambda e:e.beat)
def ch_at(b,p=0):
    return [label for beat,label in CH[b] if beat<=p][-1]
def desc(b):
    for start,txt in reversed(CUES):
        if start<=b:return txt
CUES=[
(1,'先听四拍，右手从 A4 开始'),(2,'第 3 拍按住两拍'),(3,'第 4 拍后半拍还有一下'),(4,'G# 在 A 左边的黑键上'),
(5,'再来一次，最后半拍换音'),(6,'第 3 拍按住两拍'),(7,'第 3 拍按住，最后半拍松开'),(8,'两手都休息，数满四拍再弹'),
(9,'右手三指同时按，弹完就松开'),(10,'手形不变，向右移一个白键'),(11,'往左回一个白键'),(12,'右边两下，左边两下'),
(13,'再弹一轮，手腕保持放松'),(14,'整只手向右挪一格'),(15,'回到 A、C、E'),(16,'第 4 拍换左手 E3'),
(17,'左手按两拍，右手每拍弹一次'),(18,'黑键 G# 和白键 B 一起按'),(19,'左手换低音，右手保持短促'),(21,'先看左手，再让两手同时落键'),(24,'第 3 拍回到 A，末拍休息'),
(25,'第 1 拍合手，第 3 拍只弹右手'),(27,'让两个长音自然衔接'),(28,'第 3 拍按右手黑键 G#'),(29,'先听低音，再接住右手'),(31,'第 4 拍后半拍换到 C，手往琴里靠'),(32,'食指弹 B，拇指弹 G#，食指回到 A'),
(33,'左手问，右手答，留空也要数拍'),(37,'右手轻点，两手交替'),(41,'第 1、3 拍落键，保持短促'),(45,'看清低音，右手不要抢拍'),
(49,'左手走下行，右手轻轻回应'),(53,'第二轮逐渐加强，速度保持不变'),(56,'最后一拍轻弹两次 E'),
(57,'数“一、二哒、三、四”'),(59,'左手守住第 1、3 拍'),(61,'同样的手形再来一轮'),(64,'第 3 拍回到 A，末拍留空'),
(65,'放轻，回到两拍一个音'),(68,'第 3 拍按右手黑键 G#'),(69,'右手慢慢换音'),(71,'第 4 拍后半拍换到 C，手往琴里靠'),(72,'食指弹 B，拇指弹 G#，食指回到 A'),
(73,'左手先落，右手用两个单音回应'),(77,'右手不挪，左手换位置'),(81,'左、右、左、右，轮流弹'),(85,'左手无名指在 D3，准备小指弹 C3'),(86,'小指弹 C3，比中央 C 低一组'),(87,'左手回到 F3'),
(89,'两手一起落在第 1、3 拍'),(91,'左手向左移，右手注意节奏'),(95,'第 3 拍一起换，左手到 C3'),(96,'准备回到副歌的节奏'),
(97,'数“一、二哒、三、四”'),(101,'让重拍更清楚，手腕放松'),(104,'第 3 拍齐落，然后留空'),(105,'把声音收轻，右手准备回到原位'),
(106,'只用右手，再弹开头的短和弦'),(107,'手形不变，向右一个白键'),(108,'回到 A、C、E'),(109,'第 3 拍收住，末拍安静')]
def verify():
    assert set(e.bar for e in E)==set(range(1,110))-{8}
    assert [b for s in SECS for b in range(s.a,s.b+1)]==list(range(1,110))
    for b in CH:
        assert CH[b] and CH[b][0][0]==0
    for h in ['L','R']:
        prev=0
        for e in [e for e in E if e.hand==h]:
            assert e.beat>=prev and e.dur in [.5,1,1.5,2] and e.pos*2==int(e.pos*2),e
            assert (e.pos+e.dur<=4 or e.style=='t') and 1<=e.bar<=109,e
            assert 1<=len(e.notes)<=3 and len(e.notes)==len(e.fingers)
            assert all(isinstance(f,int) and 1<=f<=5 for f in e.fingers)
            assert (len(set(e.fingers))==len(e.fingers) and tuple(sorted(e.fingers,reverse=h=='L'))==e.fingers)
            if len(e.notes)>1:
                assert all(2<=v-u<=4 for u,v in zip(e.notes,e.notes[1:]))
                assert all(v-u==2 for u,v in zip(e.fingers,e.fingers[1:]))
            assert e.notes==tuple(sorted(set(e.notes))) and max(e.notes)-min(e.notes)<=7
            assert all(n%12 in [0,2,4,5,7,8,9,11] for n in e.notes)
            assert (48<=min(e.notes)<=max(e.notes)<=57 and len(e.notes)==1) if h=='L' else (65<=min(e.notes)<=max(e.notes)<=77)
            prev=e.end
    assert [e.notes for e in E if 9<=e.bar<=12]==[SHAPES[k][0] for k in 'aaaabbbbaaaabbaa']
    assert [e.beat for e in E if 9<=e.bar<=12]==list(range(32,48))
    assert {n for e in E for n in e.notes if '#' in note_name(n)}=={68}
    assert max(e.end for e in E)==435
    for b in [31,71]:
        assert [e.fingers[0] for k in (b,b+1) for e in BARS[k]['R']]==[5,4,3,2,1,2]
    assert all(abs(from_time(to_time(i/2))-i/2)<1e-8 for i in range(873))
verify()
if __name__=='__main__':
    print(len(E),'attacks',sum(len(e.notes) for e in E),'notes',bar_time(110),'seconds')
    print([(s.label(),clock(bar_time(s.a)),clock(bar_time(s.a,72))) for s in SECS])
    print(collections.Counter([pretty(e.notes) for e in E]))
    (HOME/'notes.json').write_text(json.dumps([e.serial() for e in E]),encoding='utf-8')

