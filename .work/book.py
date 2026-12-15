from layout import *
from staff import SYSTEMS,render_staff
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from pypdf import PdfReader
import pymupdf
W,H=A4
L=34;R=W-L;A=R-L;M=W/2
NAV='#122D42';INK='#16334B';DIM='#52687A';BORDER='#CAD8DF';PALE='#EFF4F6';MILD='#F7FAFB'
GOLD='#FFD383';HONEY='#FFF2D8';TURQ='#85E0D6';TINT='#E2F7F3';WHITE='#FFFFFF'
TEAL='#006B66';RUST='#884307';SHADE='#384F63';BLUE='#16537A';GRAY='#728393'
FG={'L':TEAL,'R':RUST}
TONE={'L':TINT,'R':HONEY}
FN='Zh';B='ZhBd';EN='Latin';ES='Semi'
for fam,file in ((FN,'msyh.ttc'),(B,'msyhbd.ttc'),(EN,'segoeui.ttf'),(ES,'seguisb.ttf')):
    pdfmetrics.registerFont(TTFont(fam,'C:/Windows/Fonts/'+file,subfontIndex=0))
FNAME='巴拉莱卡-钢琴跟弹谱.pdf'
OUTPDF=PDF/FNAME
c=canvas.Canvas(str(TMP/'edition.pdf'),pagesize=A4,pageCompression=1)
c.setTitle('巴拉莱卡 | 钢琴跟弹谱 · 109 小节')
c.setAuthor('门尼（词曲） · 钢琴伴奏教学简编')
c.setSubject('右手入门 / 键位与指法 / 双行五线谱')
page=0
allnotes=[]
def width(s,size,f):return pdfmetrics.stringWidth(str(s),f,size)
def t(x,y,s,size=10,f=FN,col=INK,align='l',limit=None):
    s=str(s);w=width(s,size,f)
    if limit and w>limit:
        size*=limit/w;w=width(s,size,f)
    assert size>=6.2,(page,s,size)
    if align=='r':x-=w
    if align=='c':x-=w/2
    assert x>9 and x+w<W-9 and 12<y<H-10,(page,x,y,x+w,s)
    c.setFont(f,size);c.setFillColor(HexColor(col))
    c.drawString(x,H-y-size*(.358 if f in (EN,ES) else .333),s)
    return w
def line(x,y,x2,y2,col=BORDER,w=.55):
    c.setLineWidth(w);c.setStrokeColor(HexColor(col));c.line(x,H-y,x2,H-y2)
def rect(x,y,w,h,col,r=0):
    c.setFillColor(HexColor(col))
    if r:c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
    else:c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def circ(x,y,r,col):
    c.setFillColor(HexColor(col));c.circle(x,H-y,r,fill=1,stroke=0)
def stamp(x,y):
    for i,(a,b) in enumerate([(-4,5),(-9,2),(-4,9),(-8,5)]):
        rect(x+4.5*i,y+a,2.85,b-a,TEAL if i<2 else RUST,1.38)
def badge(x,y,letter,fg=WHITE,bg=TEAL,r=7.5,sz=9):
    circ(x,y,r,bg);t(x,y-.16,letter,sz,ES,fg,'c')
def fit(x,y,s,n,sz=10,col=INK,f=FN):t(x,y,s,sz,f,col,limit=n)
def inner(x,y,s,p,align='l',size=9,fg=BLUE):
    w=t(x,y,s,size,B,fg,align)
    if align=='r':x-=w
    c.linkRect('',f'page{p}',(x-4,H-y-9,x+w+4,H-y+9),relative=0,thickness=0)
def web(x,y,s,link,size=9,limit=150):
    w=t(x,y,s,size,B,TEAL,limit=limit)
    line(x,y+7,x+w,y+7,'#86B9B7',.48)
    c.linkURL(link,(x-2,H-y-8,x+w+2,H-y+8),relative=0,thickness=0)
    return w
def start(title,sub,label,anchor,level=0):
    global page
    page+=1
    c.bookmarkPage('page'+str(page))
    c.addOutlineEntry(anchor,'page'+str(page),level=level,closed=False)
    stamp(L,29)
    t(L+26,29,'巴拉莱卡',11,B)
    t(L+88,29,'门尼    /    钢琴弹唱简编',9,FN,DIM)
    t(R,29,label,9,B,TEAL,'r')
    line(L,45,R,45,INK,1)
    t(L,65,title,17,B,NAV)
    t(R,66,sub,9.4,FN,DIM,'r',305)
def footer(msg='',target=None,caption=''):
    line(L,800,R,800,BORDER,.8)
    if msg:t(L,816,msg,8.6,FN,DIM,limit=330)
    if target:inner(R-53,816,caption,target,'r',8.6,TEAL)
    t(R,816,f'{page:02} / 16',9.2,ES,INK,'r')
    c.showPage()
def keymap(x,y,w,h,low,high,fing,hand='R',focus=None,labels=True):
    white,u,cs=piano_positions(x,w,low,high)
    rect(x-1.2,y-1.2,w+2.4,h+2.4,NAV,2.2)
    for i,n in enumerate(white):
        xx=cs[n]
        fill=GOLD if n in fing and hand=='R' else TURQ if n in fing else '#DBE8F2' if n==60 else WHITE
        rect(xx-u/2+.45,y,u-.9,h,fill,1.25)
        t(xx,y+h-9,note_name(n),min(10.8,u*.33),ES,INK,'c')
        if n in fing:badge(xx,y+h*.687,fing[n],WHITE,FG[hand],min(7.5,u*.226),min(9.4,u*.31))
        if n==60 and n not in fing:
            t(xx,y+h*.68,'中央',min(9,u*.32),B,BLUE,'c')
    for n,xx in cs.items():
        if n in white:continue
        w2=u*.59
        rect(xx-w2/2,y,w2,h*.556,GOLD if n in fing else NAV,1.2)
        if n in fing:
            t(xx,y+.405*h,note_name(n),min(8.2,w2*.44),ES,INK,'c')
            badge(xx,y+.19*h,fing[n],WHITE,FG[hand],min(w2*.39,6.5),8.2)
    if focus:
        x1=cs[focus]
        c.setLineWidth(.65);c.setStrokeColor(HexColor(TEAL))
        line(x1,y+h+2,x1,y+h+10,TEAL,.7);circ(x1,y+h+11,1.5,TEAL)
def short_time(b,mode):
    tempo0=72 if mode==72 else 115
    return clock_down(.6+240/tempo0+bar_time(b,mode))
def times(s):
    return '慢练 '+short_time(s.a,72)+'      跟弹 '+short_time(s.a,'target')
def page_intro():
    global page
    page=1;c.bookmarkPage('page1');c.addOutlineEntry('第一课  /  两个手位','page1',0)
    stamp(L,30);t(L+27,30,'零基础钢琴    /    第一课',10,B,TEAL)
    t(R,30,'4/4 拍     ·     A 小调     ·     109 小节',9.5,FN,DIM,'r')
    line(L,46,R,46,NAV,1)
    t(L,80,'巴拉莱卡',32,B,NAV)
    t(L+150,85,'The Rod',19,ES,TEAL)
    t(R,84,'词曲、原唱    门尼',10.5,FN,DIM,'r')
    t(L,118,'第 9 到 12 小节只用右手。两个手位相差一个白键。',13.6,B,NAV,limit=A)
    t(L,143,'在琴的中间找一组相邻的两颗黑键，它们左边紧挨的白键是中央 C（C4）。',10.7,FN,SHADE)
    t(L,162,'从 C4 往右走五个白键到 A4。看旁边那组三颗黑键，A4 就在第二颗和第三颗之间。',10.7,FN,SHADE,limit=A)
    for i,(base,head,sub) in enumerate([(69,'原位   A4   C5   E5','拇指放在 A4，中指放在 C5，小指放在 E5。'),
                              (71,'右移   B4   D5   F5','整只右手向右挪一个白键，手指间距保持不变。')]):
        y=197+i*143
        t(L,y,head,12.7,B,RUST)
        t(R,y,sub,10.1,FN,SHADE,'r')
        ns=(69,72,76) if i==0 else (71,74,77)
        keymap(L,y+19,A,99,60,79,dict(zip(ns,[1,3,5])))
    t(L,480,'三根手指同时按下，每拍弹一次，然后马上松开。先不用踏板。',10.6,B,NAV)
    for j,name in enumerate(['拇指','食指','中指','无名指','小指']):
        x=L+9+j*105
        badge(x,507,j+1,WHITE,RUST if j in [0,2,4] else DIM,7.1,9)
        t(x+13,507,name,10.3,FN,RUST if j in [0,2,4] else DIM)
    line(L,527,R,527)
    t(L,549,'跟着数  1、2、3、4',15,B,NAV)
    t(R,550,'第一课    0:24  只弹拇指      0:44  三指一起      1:04  自己弹',9.3,FN,TEAL,'r')
    w=(A-15)/4
    for k,(b,seq) in enumerate([(9,'aaaa'),(10,'bbbb'),(11,'aaaa'),(12,'bbaa')]):
        x=L+k*(w+5)
        rect(x,571,w,71,MILD,5)
        t(x+w/2,586,f'第 {b} 小节',10,B,NAV,'c')
        for j,a in enumerate(seq):
            xx=x+6+(w-12)/4*j
            rect(xx+.7,600,(w-12)/4-1.4,31,HONEY if a=='a' else '#FBE2B5',2)
            t(xx+(w-12)/8,615,'原' if a=='a' else '右',11,B,RUST,'c')
    t(L,662,'最后一小节最容易多停一拍。先在右边弹两下，第 3 拍就回原位，再弹两下。',10.5,FN,INK,limit=A)
    t(L,687,'按不齐时，先用拇指弹 A 四下、B 四下、A 四下，最后 B 两下、A 两下。数拍不断，再加另外两指。',10.4,FN,INK,limit=A)
    rect(L,712,A,64,TINT,7)
    t(L+14,730,'通过这一关',11.7,B,TEAL)
    t(L+14,752,'每分钟 60 拍，连续三遍换位都不停。再试第 13 到 16 小节，最后一拍加入左手 E3。',10.1,FN,INK,limit=A-28)
    footer('第 2 页查练习顺序和视频时间。第 3 页起看键位，第 10 页起看五线谱。',3,'去第 9 小节')
def page_map():
    start('先练哪里','可点表内页码跳转。时间已包含视频开头的预备拍。','练习顺序   /   视频索引','练习路线与时间索引')
    rect(L,86,A,87,MILD,6)
    for j,(n,s) in enumerate([('01','先练 9-16 的右手短和弦，再加 17-24 的左手低音，最后补练前奏。'),
                              ('02','接着练 25-32 的长音和 33-48 的轮流落键。第 65-72 小节可以沿用前面的指法。'),
                              ('03','副歌先单练第 57 小节，数“一、二哒、三、四”。连上尾声后，再把全曲分段接起来。')]):
        y=104+j*25
        t(L+12,y,n,10.6,ES,TEAL);fit(L+42,y,s,A-52,10.05,INK)
    t(L,198,'分段查找',13.3,B,NAV)
    t(R,198,'慢练全程 72 拍。跟弹从 115 拍起，第 33 小节 118 拍，第 106 小节回到 115 拍。',8.9,FN,DIM,'r',411)
    xs=[L+11,L+92,L+228,L+311,L+402,L+481]
    rect(L,216,A,24,NAV,3)
    for j,s in enumerate(['小节','段落','慢练视频','跟弹视频','键位谱','五线谱']):
        t(xs[j],228,s,9.4,B,WHITE,'l' if j<2 else 'c')
    for k,s in enumerate(SECS):
        y=252+k*21.7
        if k%2:rect(L,y-10.85,A,21.7,MILD)
        if k==1:rect(L,y-10.85,A,21.7,HONEY)
        for j,val in enumerate([f'{s.a} - {s.b}',s.name,short_time(s.a,72),short_time(s.a,'target')]):
            t(xs[j],y,val,10,ES if j!=1 else FN,INK,'l' if j<2 else 'c')
        for j,d in [(4,3),(5,10)]:
            target=d+k//2
            inner(xs[j]+8,y,f'{target:02}',target,'r',9.75,TEAL)
    line(L,545,R,545)
    t(L,566,'两只手的位置',13.1,B,NAV)
    t(R,566,'左边是左手的常用位置。右边是右手唯一用到的黑键。',9.3,FN,DIM,'r')
    keymap(L,588,A*.50,82,48,60,{50:5,52:4,53:3,55:2,57:1},'L')
    keymap(L+A*.55,588,A*.45,82,65,76,{68:2,71:4})
    fit(L,691,'左手拇指放 A3，依次往左排到 D3。',A*.50,9.6,TEAL,B)
    fit(L,709,'第 85、95 小节把左手往左挪一格，',A*.50,9.45)
    fit(L,726,'无名指弹 D3，小指就能摸到 C3。',A*.50,9.45)
    fit(L+A*.55,691,'G#4 是 A4 左边紧挨的黑键。',A*.45,9.6,RUST,B)
    fit(L+A*.55,709,'与 B4 一起弹时用 2、4 指。第 32 和',A*.45,9.45)
    fit(L+A*.55,726,'72 小节单音经过时改用拇指。',A*.45,9.45)
    rect(L,748,A,35,TINT,4)
    fit(L+12,765,'两手都从拇指算 1 指。手指编号是建议，换位时一起移动手和前臂，不要硬撑。',A-24,10,TEAL,B)
    footer('时间按秒向下取整，方便提前进入。全曲 MP3 没有四拍预备。',1,'回第一课')

def marker(x,y,value,hand,maxw):
    fg=FG[hand]
    if not isinstance(value,Event):
        t(x,y,value,8.5,FN,GRAY if value=='休' else INK,'c')
        return
    e=value;st=e.style=='s'
    assert e.hand==hand
    allnotes.extend((e.beat,n,e.hand,f) for n,f in zip(e.notes,e.fingers))
    sz=10.85
    def total(s):
        k=len(e.notes)
        return sum(width(note_name(n),s,ES)+s*.96 for n in e.notes)+(k-1)*s*.45+(.60*s if st else 0)
    if total(sz)>maxw-5:sz*=((maxw-5)/total(sz))
    xx=x-total(sz)*.5
    if st:
        circ(xx+sz*.18,y,sz*.139,fg);xx+=sz*.6
    for note,f in zip(e.notes,e.fingers):
        xx+=t(xx,y-.12,note_name(note),sz,ES,fg)
        badge(xx+sz*.512,y-.5,f,WHITE,fg,.421*sz,max(6.35,.66*sz))
        xx+=sz*1.41
def sec_header(s,y,five=False):
    t(L,y,s.name,13.25,B,INK)
    q=L+width(s.name,13.25,B)+13
    t(q,y,f'{s.a} - {s.b}',10.4,ES,TEAL)
    t(R,y,times(s),9.45,B,TEAL,'r')
    fit(L,y+19,s.guide,A,9.4,SHADE)
def beat_table(s,top):
    sec_header(s,top)
    gY=top+35;gx=L+54;colw=(R-gx)/4;row=33.3
    rect(L,gY,A,19,NAV,2.5)
    t(L+17,gY+9,'小节',8.15,B,WHITE,'c')
    t(L+44,gY+9,'手',8.15,B,WHITE,'c')
    for i in range(4):t(gx+(i+.5)*colw,gY+9,'第 '+str(i+1)+' 拍',8.55,B,WHITE,'c')
    gY+=19
    for b in range(s.a,s.b+1):
        y=gY+row*(b-s.a)
        if b%2==0:rect(L,y,A,row,MILD)
        rect(L,y,33,row,TINT if b%2 else '#D9EFEB')
        rect(L+33,y,21,row/2,HONEY);rect(L+33,y+row/2,21,row/2,TINT)
        t(L+16.5,y+row*.5,b,11.1,ES,NAV,'c')
        for r,hand in enumerate('RL'):
            cy=y+row*(.25+r*.5)
            t(L+43.5,cy,'右' if hand=='R' else '左',8.35,B,FG[hand],'c')
            for k in range(4):
                x=gx+k*colw
                vs=cell(b,hand,k)
                for j,v in enumerate(vs):
                    marker(x+colw*(j+.5)/len(vs),cy,v,hand,colw/len(vs))
                if len(vs)>1:
                    line(x+colw/2,cy-5.4,x+colw/2,cy+5.4,'#8BA4B4',.65)
        line(L+54,y+row/2,R,y+row/2,'#E3EBF0',.32)
        line(L,y+row,R,y+row,'#ACC4CD' if b%4==0 else BORDER,.76 if b%4==0 else .45)
    last=gY+(s.b-s.a+1)*row
    for i in range(5):line(gx+i*colw,gY,gx+i*colw,last,BORDER,.52)
    return last
def keys_page(idx):
    s1,s2=SECS[idx*2:idx*2+2]
    title=f'第 {s1.a} - {s2.b} 小节'
    start(title,'每格一拍  /  同格同时按  /  竖线分前后半拍','键位谱    '+str(idx+1)+' / 7','键位谱  '+title)
    beat_table(s1,98);end=beat_table(s2,446)
    if idx==6:
        rect(L,end+12,A,72,TINT,6)
        t(L+14,end+30,'练最后一次收音',11.1,B,TEAL)
        fit(L+14,end+48,'右手先弹两下 B4、D5、F5。第 3 拍，左手 E3 与右手 G#4、B4 一起短弹，马上松开。',A-28,9.65)
        fit(L+14,end+66,'第 4 拍仍然在心里数完。到此结束，不用再补一个和弦。',A-28,9.65)
    t(L,783,'音名后的圆圈是指法。音组前的小点表示短弹。看到“延”就继续按住，看到“休”就松开。',9.4,FN,SHADE,limit=A)
    footer('上排为右手，下排为左手。两排对齐的音要同时按下。',10+idx,'同段五线谱')
def chord_text(b):
    if b==8:return '休止'
    return '  '.join(s if pos==0 else f'{s}({pos+1})' for pos,s in CH[b])
def staff_row(i,top):
    bars=render_staff(c,i,L,top+25,A,H)
    for b,x,xx,pos in bars:
        w=xx-x
        label=chord_text(b)
        t(x+1,top,b,8.65,ES,DIM)
        t(x+min(w*.265,24),top,label,9.1,ES if b!=8 else FN,TEAL,limit=w-min(w*.265,24)-3)
        for hand in 'RL':
            prev=None
            for cx,e in pos[hand]:
                tag=''.join(str(j) for j in e.fingers)
                if (e.notes,tag)==prev:continue
                prev=(e.notes,tag)
                t(cx,top+(19.5 if hand=='R' else 115.1),tag,8.85,ES,FG[hand],'c')
def credits(y):
    line(L,y,R,y)
    t(L,y+18,'版本与参考',12.5,B,NAV)
    t(R,y+18,'点击下划线查看原页面',8.9,FN,DIM,'r')
    fit(L,y+37,'为初学者重编的钢琴伴奏。省略人声主旋律，简化原曲的装饰音、鼓点和副歌密集的节奏。',A,9.3)
    for i,(name,ref,txt) in enumerate([
        ('门尼原曲','https://www.youtube.com/watch?v=fh0Dpb4c_xQ','参照录音的段落、前奏留白和尾声速度。词曲与原唱为门尼。'),
        ('濮宇 · 吉他弹唱谱',REF1,'用于核对整首结构与和声走向，再按钢琴手位简编。'),
        ('Sunnic · MuseScore',REF2,'参考前段短和弦。这份分谱另有人声和架子鼓。'),
        ('弹琴吧 · 简易版','https://www.tan8.com/yuepu-121670.html','对照其开头后，删减快速装饰音，降低初学时的换位难度。'),
        ('人人钢琴网 · 门尼版','https://www.everyonepiano.cn/Music-19993.html','可对照有主旋律的弹法。此处把歌声的位置留给演唱者。')
    ]):
        yy=y+55+i*16.8
        web(L,yy,name,ref,8.8,119);fit(L+126,yy,txt,A-126,8.85,SHADE)
    web(L,y+141,'Salamander Grand Piano','https://sfzinstruments.github.io/pianos/salamander/',8.25,119)
    fit(L+126,y+141,'Alexander Holm 制作，采样来自 Tone.js，已剪裁、移调和混音。',A-204,8.4,SHADE)
    web(R-54,y+141,'CC BY 3.0','https://creativecommons.org/licenses/by/3.0/',8.4,54)
    web(L,y+158,'LRCLIB','https://lrclib.net/docs',8.8)
    fit(L+126,y+158,'同步歌词由练习页联网读取。五线谱由 Verovio 排版。',A-126,8.65,SHADE)
def staves_page(idx):
    s1,s2=SECS[idx*2:idx*2+2]
    title=f'第 {s1.a} - {s2.b} 小节'
    start(title,'上行右手  /  下行左手  /  和弦旁括号表示换和弦的拍数','五线谱    '+str(idx+1)+' / 7','五线谱  '+title)
    for j,s in enumerate((s1,s2)):
        y=102+338*j
        sec_header(s,y,True)
        line(L,y+32,R,y+32,BORDER,.45)
        for z in range(2):
            ix=idx*4+2*j+z
            if ix>=len(SYSTEMS):break
            staff_row(ix,y+50+141*z)
    if idx==6:credits(624)
    else:
        rect(L,757,A,29,PALE,4)
        fit(L+10,771,'指法按音高从低到高读，重复音组沿用上一次指法。音符上方或下方的点表示短弹，右侧附点延长一半时值。',A-20,9.05,SHADE)
    footer('A 小调     /     4 拍     /     踏板可省略',3+idx,'同段键位谱')
def validate():
    assert page==16
    assert sorted(allnotes)==sorted((e.beat,m,e.hand,f) for e in E for m,f in zip(e.notes,e.fingers))
    path=TMP/'edition.pdf'
    pdf=PdfReader(str(path));assert len(pdf.pages)==16
    data=[p.extract_text() for p in pdf.pages]
    assert all('巴拉莱卡' in cap for cap in data)
    assert '只弹拇指' in data[0] and '视频索引' in data[1] and '跟弹' in data[2] and 'CC BY 3.0' in data[15]
    doc=pymupdf.open(path);assert len(doc.get_toc())==16
    for i,p in enumerate(doc):
        links=p.get_links()
        assert all(0<=a['page']<=15 for a in links if a['kind']==1)
        assert links,(i,'missing navigation')
        if i in (0,1,2,8,12,15):
            p.get_pixmap(matrix=pymupdf.Matrix(1.4,1.4),alpha=False).save(TMP/f'proof{i+1}.png')
    print('Verified:',len(doc),'pages,',len(doc.get_toc()),'bookmarks,',sum(len(p.get_links()) for p in doc),'links,',len(allnotes),'fingered keys')
    OUTPDF.write_bytes(path.read_bytes())
if __name__=='__main__':
    page_intro();page_map()
    for i in range(7):keys_page(i)
    for i in range(7):staves_page(i)
    c.save();validate()


