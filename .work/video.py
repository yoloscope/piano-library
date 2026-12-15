"""Keyboard movies for 巴拉莱卡. Frames and sound use the same tempo map."""
from perform import *
from layout import *
import time
from PIL import Image,ImageDraw,ImageFont,ImageColor
from functools import lru_cache
import itertools
W,H=1920,1080
X,XR=48,1872
Y,HIT,END=266,746,993
UNIT=(HIT-Y)/4
NIGHT='#091524';HEAD='#102037';TILE='#162942';TILE_ON='#294663';INK='#0b2131'
DIM='#a4b6ca';PALE='#f0f5fe';CYAN='#58e2d6';GOLD='#ffbd5c'
COL={'L':CYAN,'R':GOLD}
SOFT={'L':'#adfcf2','R':'#ffe3ae'}
FG={'L':'#072f34','R':'#41260b'}
MAIN='#b3d7f5'
@lru_cache(None)
def font(size,style=1):
    file=['msyh.ttc','msyhbd.ttc','seguisb.ttf','segoeui.ttf'][style]
    return ImageFont.truetype('C:/Windows/Fonts/'+file,size,layout_engine=ImageFont.Layout.BASIC)
def txt(d,x,y,value,size,col=PALE,style=1,align='m'):
    s=str(value); f=font(size,style);lx,ly,rx,ry=f.getbbox(s)
    width=rx-lx
    left=round(x-lx-(width/2 if align=='m' else width if align=='r' else 0))
    d.text((left,round(y-(ly+ry)/2)),s,font=f,fill=col)
    assert left+lx>=-3 and left+rx<=d._image.width+3,(s,left,rx,d._image.width)
def grad(w,h,a,b):
    p=np.linspace(ImageColor.getrgb(a),ImageColor.getrgb(b),h,dtype='uint8')
    return Image.fromarray(np.repeat(p[:,None,:],w,axis=1))
def rounded(w,h,r,top,bottom):
    im=grad(w,h,top,bottom)
    m=Image.new('L',(w*2,h*2),0);d=ImageDraw.Draw(m)
    d.rounded_rectangle((0,0,2*w-1,2*h-1),radius=r*2,fill=255)
    return im,m.resize((w,h),Image.Resampling.LANCZOS)
def dot(d,x,y,w,c):
    d.ellipse((x-w,y-w,x+w,y+w),fill=c)
def logo(d):
    for i,(y1,y2) in enumerate(((38,72),(22,59),(35,84),(26,67))):
        d.rounded_rectangle((49+14*i,y1,58+14*i,y2),4,fill=CYAN if i<2 else GOLD)
@lru_cache(None)
def block(m,h,hand,wide,f):
    w=(124 if wide else 88) if not isblack(m) else 90
    img,mask=rounded(w,h,12 if h>46 else 9,SOFT[hand],COL[hand])
    d=ImageDraw.Draw(img)
    sz=33 if wide else 27
    if h<=40:sz=23
    if isblack(m):sz=21
    cy=h-min(h*.51,26)
    r=min(17 if wide else 14,(h-5)//2)
    cx=r+(12 if wide else 6)
    dot(d,cx,cy,r,FG[hand])
    txt(d,cx,cy,f,round(r*1.45),PALE,2)
    txt(d,(cx+r+w)/2-1,cy,note_name(m),sz,FG[hand],2)
    if h>87:
        d.rounded_rectangle((w//2-13,11,w//2+13,14),2,fill='#b5792c' if hand=='R' else '#219e99')
    return img,mask
class Keyboard:
    def __init__(self,wide):
        self.wide=wide
        self.white,u,self.x=piano_positions(X,XR-X,60 if wide else 48)
        self.u=int(u)
        self.all=sorted(self.x)
        self.black=[m for m in self.all if isblack(m)]
        self.bw=round(u*.595)//2*2
        self.bh=144
        self.kh=END-HIT
        self.x={k:int(v) for k,v in self.x.items()}
        self.backs=Image.new('RGB',(W,H),NIGHT)
        img=self.backs
        img.paste(grad(W,HIT-Y,'#0b1628','#142843'),(0,Y))
        for i,m in enumerate(self.white):
            x=self.x[m]-self.u//2
            if m==60:
                img.paste(grad(self.u,HIT-Y,'#192a40','#233e58'),(x,Y))
            elif i%2:
                img.paste(grad(self.u,HIT-Y,'#0d1a2e','#172b46'),(x,Y))
            ImageDraw.Draw(img).line((x,Y,x,HIT),fill='#30445d' if m%12 in (0,5) else '#233752',width=2 if m%12==0 else 1)
        ImageDraw.Draw(img).line((XR,Y,XR,HIT),fill='#263955')
        self.vkeys=Image.new('RGB',(W,self.kh),NIGHT)
        for m in self.white+self.black:self.drawkey(self.vkeys,m,'',0)
        self.backs.paste(self.vkeys,(0,HIT))
        d=ImageDraw.Draw(img)
        d.rectangle((X,HIT-4,XR-1,HIT),fill='#91abc5')
    def drawkey(self,im,m,hand,finger):
        x=self.x[m];wh=m in self.white
        w=(self.u-4 if wh else self.bw)
        h=self.kh if wh else self.bh
        a=x-w//2
        top,bot=('#c7d5e5','#ffffff') if wh else ('#142337','#050d19')
        if hand:top,bot=(COL[hand],SOFT[hand]) if wh else (SOFT[hand],COL[hand])
        fg=INK if wh or hand else PALE
        i,mask=rounded(w,h,8,top,bot)
        d=ImageDraw.Draw(i)
        edge=('#8296ac' if wh else '#030a10') if not hand else ('#219f99' if hand=='L' else '#dc862a')
        d.rounded_rectangle((0,h-13,w-1,h-1),5,fill=edge)
        d.rectangle((0,h-14,w-1,h-9),fill=edge)
        if wh:
            txt(d,w//2,h-37,note_name(m),32 if self.wide else 29,fg if hand or m==60 else '#38516c',2)
            if m==60:
                txt(d,w//2-14 if self.wide else w//2,h-134 if self.wide else h-80,'中央',25,'#195376',1)
            elif self.wide and not finger:
                txt(d,w//2,h-80,SOL[m%12],24,'#57708b',0)
        else:
            d.rounded_rectangle((4,4,w-5,h-17),6,outline=('#3a5065' if not hand else '#9c6016'),width=2)
            if m==68 and not self.wide:txt(d,w//2,h-40,'G#4',21,fg,2)
        if finger:
            yy=h-83 if wh else h-93
            dot(d,w//2,yy,22 if wh else 20,FG[hand])
            txt(d,w//2,yy,finger,28 if wh else 26,PALE,2)
        im.paste(i,(a,0),mask)
    @lru_cache(64)
    def layer(self,items):
        lay=self.vkeys.copy()
        for m,h,f in items:
            if not isblack(m):self.drawkey(lay,m,h,f)
        for m in self.black:
            if any(abs(n-m)==1 and not isblack(n) for n,h,f in items):self.drawkey(lay,m,'',0)
        for m,h,f in items:
            if isblack(m):self.drawkey(lay,m,h,f)
        return lay
    def draw(self,frame,d,now,active):
        if not active:return
        frame.paste(self.layer(tuple(active)),(0,HIT))
        for m,h,f in active:
            x=self.x[m];w=(self.bw if isblack(m) else self.u)//2-2
            d.rectangle((x-w,HIT-7,x+w-1,HIT+3),fill=COL[h])
            d.rectangle((x-w,HIT-6,x+w-1,HIT-4),fill=SOFT[h])
    def roll(self,im,d,beat,upcoming):
        floor=math.floor(beat+1e-7)
        for q in range(floor+1,floor+5):
            y=HIT-round((q-beat)*UNIT)
            if y>=HIT-3 or y<Y:continue
            d.line((X,y,XR-1,y),fill='#446079' if q%4==0 else '#2e445e',width=3 if q%4==0 else 2)
            if q%4==0:
                d.line((20,y,X,y),fill='#7295b8',width=3)
                d.line((XR,y,W-20,y),fill='#7295b8',width=3)
        active=[]
        for start,end,cue in upcoming:
            if end<=beat+1e-7:continue
            e=cue.e
            for m,f in zip(e.notes,e.fingers):
                if start<=beat+1e-7:active.append((m,e.hand,f))
                yb=HIT-round((start-beat)*UNIT)
                if yb<=Y:continue
                height=round((end-start)*UNIT)
                top=yb-height
                if top>=HIT-4:continue
                sprite,mask=block(m,height,e.hand,self.wide,f)
                x=self.x[m]-sprite.width//2
                if top<Y or yb>HIT-4:
                    box=(0,max(0,Y-top),sprite.width,min(height,HIT-4-top))
                    im.paste(sprite.crop(box),(x,max(Y,top)),mask.crop(box))
                else:
                    im.paste(sprite,(x,top),mask)
        self.draw(im,d,beat,active)

class Movie:
    def __init__(self,p):
        self.p=p
        self.k=Keyboard(p.lesson)
        self.offset=np.cumsum([0]+[pp.n for pp in p.parts])
        self.timeline=[(self.beat(c.t),self.beat(c.end),c) for c in p.cues]
        self.ts=[c[0] for c in self.timeline]
        self.seq=[]
        for pp in self.p.parts:
            if pp.title not in self.seq:self.seq.append(pp.title)
    def beat(self,t):
        if not self.p.lesson:return from_time(t-self.p.lead,self.p.speed)
        j=max(0,bisect.bisect_right(self.p.ps,t+1e-8)-1)
        return self.offset[j]+self.p.parts[j].beat(t)
    @lru_cache(48)
    def header(self,idx,b,ip,count,play):
        p=self.p
        im=Image.new('RGB',(W,Y),HEAD);d=ImageDraw.Draw(im)
        logo(d);txt(d,129,51,'巴拉莱卡',46,PALE,1,'l')
        d.line((359,30,359,76),fill='#456077',width=2)
        if p.lesson:
            pp=p.parts[idx]
            step=self.seq.index(pp.title)+1
            title=pp.title
            sub=(f'第 {b} 小节' if b>0 and not count else ('预备四拍' if count else f'第 {step} 步  /  共 8 步'))
            bpm=pp.bpm
            if not play:sub='第一课'
        else:
            title=section(b).name+('  ·  慢练' if p.slow else '  ·  跟弹')
            sub='预备四拍' if count else f'第 {b} / 109 小节'
            bpm=72 if p.slow else tempo(b)
            if not play:sub='全曲结束'
        txt(d,398,53,title,36,MAIN,1,'l')
        txt(d,1672,53,sub,30,PALE,0,'r')
        d.line((1708,32,1708,72),fill='#456077',width=2)
        txt(d,1871,54,str(bpm)+' BPM',30,MAIN,2,'r')
        for ii in range(4):
            x=853+82*ii
            dot(d,x,53,28,PALE if ip==ii else '#253c56')
            txt(d,x,53,ii+1,32,HEAD if ip==ii else DIM,2)
        d.rectangle((X,103,XR-1,107),fill='#28405b')
        if p.lesson and not b:
            msg=['从中央 C 出发','原位','向右移动一个白键','下一步'][min(idx,3)]
            txt(d,54,185,msg,37,PALE,1,'l')
            s=['C4    ›    D4    ›    E4    ›    F4    ›    G4    ›    A4',
                  '拇指  A4         中指  C5         小指  E5',
                  '拇指  B4         中指  D5         小指  F5',
                  '四小节连弹三遍，换位置时不多停一拍'][min(idx,3)]
            txt(d,1850,185,s,43 if idx<3 else 36,GOLD,2 if not idx else 1,'r')
        else:
            for h,cy in [('R',153),('L',216)]:
                col=COL[h];dot(d,62,cy,10,col)
                txt(d,92,cy,'右手' if h=='R' else '左手',30,col,1,'l')
            thumb=p.lesson and pp.title=='只弹拇指'
            for ii in range(4):
                x=190+ii*423
                on=ii==ip and not count and play
                d.rounded_rectangle((x,123,x+412,249),15,fill=TILE_ON if on else TILE)
                d.line((x+18,185,x+394,185),fill='#425a74' if on else '#2b415b',width=1)
                if on:d.rounded_rectangle((x+12,122,x+400,126),2,fill='#537695')
                for h,cy in [('R',154),('L',216)]:
                    v=cell(b,h,ii)
                    for j,value in enumerate(v):
                        cx=round(x+412/len(v)*(j+.5))
                        is_event=isinstance(value,Event)
                        cap=note_name(value.notes[0]) if thumb and is_event else written(value)
                        if is_event:
                            col=SOFT[h] if on else COL[h]
                            fontsz=(38 if len(v)==1 else 31)
                        else:
                            col=('#cce2f7' if on else '#97acc4') if value=='延' else ('#adc2db' if on else '#889db8')
                            fontsz=26
                        txt(d,cx,cy,cap,fontsz,col,2 if is_event else 0)
                    if len(v)==2:
                        d.line((x+206,cy-14,x+206,cy+14),fill='#6d829d',width=2)
        return im
    @lru_cache(32)
    def footer(self,msg):
        box=Image.new('RGB',(W,H-END),NIGHT);d=ImageDraw.Draw(box)
        mx=1152
        sz=30
        while font(sz,1).getlength(msg)>mx:sz-=1
        assert sz>=23,(msg,sz)
        txt(d,X,44,msg,sz,PALE,1,'l')
        x=1240
        for i,f in enumerate(('拇指','食指','中指','无名指','小指')):
            dot(d,x,44,19,'#34506b')
            txt(d,x,44,i+1,25,PALE,2)
            txt(d,x+30,44,f,24,DIM,0,'l')
            x+=127 if i!=3 else 148
        return box
    def frame(self,t):
        p=self.p;k=self.k
        beat=self.beat(t)+1e-7
        ip=int(math.floor(beat))%4
        if p.lesson:
            j=max(0,bisect.bisect_right(p.ps,t+1e-8)-1)
            pp=p.parts[j]
            count=pp.bar==-1
            play=j<len(p.parts)-1
            b=0 if not pp.bar else 9 if count else 9+min(3,int((beat-self.offset[j])//4))
            msg=pp.msg if not count else '先听四拍，准备从 A4 开始。'+('这一轮只有节拍声。' if pp.title=='换你弹' else '')
            if pp.title=='三指一起弹' and b>0 and not count:msg=desc(b)
            if j==0 and t<.6 or not play:ip=-1
        else:
            j=0
            b=min(109,max(1,int(beat//4+1)))
            count=beat<0;play=beat<436
            msg='先听四拍。音块碰到琴键时按下，灯灭就松手。' if count else desc(b) if play else '弹完了。回到最容易停顿的两小节，再慢练一次。'
            if b==1 and not count:msg='右手拇指弹 A4，最后半拍换到 D5 和 F5'
            if t<.6 or not play:ip=-1
        im=k.backs.copy()
        im.paste(self.header(j,b,ip,count,play),(0,0))
        im.paste(self.footer(msg),(0,END))
        d=ImageDraw.Draw(im)
        d.rectangle((X,103,X+int((XR-X)*max(0,min(1,t/p.duration))),107),fill=CYAN)
        if b and not count and play and ip>=0:
            x=190+ip*423
            d.rounded_rectangle((x+12,122,x+18+int(382*(beat%1)),126),2,fill=PALE)
        left=bisect.bisect_left(self.ts,beat-2.01)
        right=bisect.bisect_right(self.ts,beat+4)
        k.roll(im,d,beat,self.timeline[left:right])
        return im
    def video(self):
        p=self.p
        start=time.perf_counter()
        out=HOME/(p.mode+'.writing.mp4')
        args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(p.wav),'-f','ffmetadata','-i',str(p.meta),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','libx264','-threads','5','-preset','veryfast','-crf','16','-g','60','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709,format=yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',str(p.duration),str(out)]
        print(p.mode,p.frames,'frames,',p.duration,'s',flush=True)
        proc=sp.Popen(args,stdin=sp.PIPE,bufsize=1024*1024*8)
        try:
            for i in range(p.frames):
                frame=self.frame(i/FPS)
                proc.stdin.write(frame.tobytes())
                if (i+1)%900==0 or i==99:print('  frame',i+1,round((i+1)/(time.perf_counter()-start),1),'frames/s',flush=True)
        finally:proc.stdin.close()
        if proc.wait():raise RuntimeError(proc.returncode)
        out.replace(p.mp4)
        print(p.mode,'done',int(time.perf_counter()-start),'s',round(p.mp4.stat().st_size/1e6,1),'MB',flush=True)
    def release(self):
        self.k.layer.cache_clear();self.header.cache_clear();self.footer.cache_clear()
def run(mode,render):
    p=Performance(mode);m=Movie(p)
    if render:m.video()
    else:
        checkpoints=([.1,4,10.85,13.7,19.9,26,32.7,49.8,67,82.99,91.18,97.88] if p.lesson else
            [1,p.lead+.10]+[p.lead+bar_time(b,p.speed)+.075 for b in [4,7,8,9,17,18,26,31,33,57,81,97,105,106,109]]+[p.duration-.33])
        for i,t in enumerate(checkpoints):
            im=m.frame(t);im.resize((1200,675),Image.Resampling.LANCZOS).save(HOME/(mode+str(i)+'.png'))
        for t in np.arange(0,p.duration,.38):m.frame(t)
        print(mode,'trial render passed')
    m.release()
if __name__=='__main__':
    for mode in sys.argv[1:]:
        if mode=='test':
            for typ in ['lesson','target']:run(typ,False)
        else:run(mode,True)


