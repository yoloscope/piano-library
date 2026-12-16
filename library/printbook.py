"""A4 practice edition, with staff and annotated fingering aligned to each attack."""
from score import PDF, SITE_URL
from webmusic import layers, mark, ints
from staff import draw_system
from collections import Counter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pathlib import Path
import math

W,H=A4
L=34
R=W-L
M=W/2
INK='#122A3D'
DIM='#536778'
HAIR='#CBD3D6'
TEAL='#006962'
RUST='#A44C11'
PAPER='#F5F4EE'
GOLD='#FBC562'
for name,file in [('Text','msyh.ttc'),('Bold','msyhbd.ttc'),('Sym','seguisym.ttf'),
                  ('Num','seguisb.ttf'),('Display','georgiab.ttf')]:
    fm.registerFont(TTFont(name,'C:/Windows/Fonts/'+file,subfontIndex=0))

def render(piece,meta,pages):
    path=PDF/meta['pdf']
    c=canvas.Canvas(str(path),pagesize=A4,pageCompression=1,invariant=1)
    easy=meta['id']=='another-day-of-sun-easy'
    c.setTitle(meta['title']+' | '+meta.get('edition','双手钢琴跟弹谱'))
    c.setAuthor(meta['artist']+' · 钢琴练习编曲')
    url=SITE_URL+meta['id']+'.html'
    def text(x,y,s,sz=10,font='Text',color=INK,align='l',limit=500):
        s=str(s)
        bits=[(ch,'Sym' if ch in '♭♯' else 'Bold' if font=='Num' and ord(ch)>255 else font) for ch in s]
        width=sum(fm.stringWidth(ch,f,1) for ch,f in bits)
        sz=min(sz,limit/max(width,.1))
        assert sz>=5.5,(sz,s,x,y)
        x-=sz*width*{'l':0,'c':.5,'r':1}[align]
        assert x>=12 and x+sz*width<=W-12 and 12<y<H-10,(s,x,y)
        c.setFillColor(HexColor(color))
        for ch,f in bits:
            c.setFont(f,sz)
            c.drawString(x,H-y-.34*sz,ch)
            x+=fm.stringWidth(ch,f,sz)
    def line(x,y,xx,yy,col=HAIR,w=.6):
        c.setStrokeColor(HexColor(col))
        c.setLineWidth(w)
        c.line(x,H-y,xx,H-yy)
    def rect(x,y,w,h,col,r=0):
        c.setFillColor(HexColor(col))
        c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
    front=2 if easy else 1
    total=front+math.ceil(len(pages)/4)
    def head(num,title,sub):
        c.bookmarkPage(f'p{num}')
        c.addOutlineEntry(title,f'p{num}')
        for j,offset in enumerate([3,0,5,2]):
            rect(L+j*4.5,21+offset,2.8,11,TEAL if j<2 else RUST,1.4)
        text(L+26,29,'我的钢琴谱库',10,'Bold')
        text(R,29,meta['title']+'   /   '+meta.get('edition',meta['artist']),10,'Num',DIM,'r')
        line(L,45,R,45,INK,.9)
        text(L,66,title,17,'Bold',INK,limit=326)
        text(R,67,sub,9.4,'Bold',TEAL,'r',188)
    def footer(num):
        line(L,800,R,800,INK,.8)
        text(L,815,'打开在线跟弹页',9,'Bold',TEAL)
        c.linkURL(url,(L,H-825,L+83,H-805),relative=0,thickness=0)
        if num>1:
            text(L+104,815,'回到段落目录',9,'Bold',TEAL)
            c.linkRect('','p1',(L+101,H-825,L+184,H-805),relative=0,thickness=0)
        text(R,815,f'{num:02}   /   {total:02}',10,'Num',INK,'r')
        c.showPage()
    head(1,meta['title'],meta['subtitle'].split(' · ')[0]+'   /   '+('白键入门版' if easy else meta['type']+'练习编曲'))
    text(L,93,'作曲   '+meta['artist']+('      作词   '+meta['lyricists'] if meta.get('lyricists') else ''),10,'Text',DIM,limit=326)
    text(R,93,f'{piece.meter}/4 拍     {piece.bpm} BPM     {piece.length} 小节',10,'Num',DIM,'r')
    rect(L,115,R-L,142,PAPER,10)
    sun=meta['id']=='another-day-of-sun'
    if easy:
        text(L+14,136,'先找三个白键',13,'Bold')
        text(L+14,162,'01    琴键中间，两枚黑键左边的白键是中央 C。',10)
        text(L+14,182,'02    从中央 C 往右走三个白键，就到 F4。',10)
        text(L+14,202,'03    拇指弹 F4，中指弹 A4，小指弹 C5。',10)
        text(L+14,222,'04    手指留在这三个键上，按顺序弹，别一起按。',10)
        text(L+14,243,'点这里看第 1 小节拆解    /    第 2 页',9,'Bold',TEAL)
        c.linkRect('','p2',(L+10,H-253,L+238,H-231),relative=0,thickness=0)
        u=24
        start=R-15-9*u
        for j,key in enumerate('C4 D4 E4 F4 G4 A4 B4 C5 D5'.split()):
            x=start+u*j
            rect(x,142,u-1,76,GOLD if j in (3,5,7) else '#FFFFFF',1.6)
            text(x+(u-1)/2,207,key,8.4,'Num',INK,'c')
        for j in (1,2,4,5,6,8):
            rect(start+u*j-7,142,13,39,INK,1.6)
        for j,f in [(3,1),(5,3),(7,5)]:
            text(start+u*(j+.5)-.5,191,f,11,'Num',INK,'c')
        text(start+u*4.5,238,'右手起始位置    /    1    3    5',9,'Bold',RUST,'c')
    elif sun:
        text(L+14,136,'第一天只练两小节',13,'Bold')
        text(L+14,162,'01    先选右手，调到每分钟 54 拍。',10)
        text(L+14,182,'02    拇指、中指、小指依次弹 A♭3、C4、E♭4。',10)
        text(L+14,202,'03    第 3 拍开头先空四分之一拍。',10)
        text(L+14,222,'04    连续弹稳三遍后，换左手，再合手。',10)
        text(L+14,242,'中央 C 就是 C4。降号表示把原音降低半音。',8.7,'Text',DIM)
        start=324
        u=27
        for j,key in enumerate(['G3','A3','B3','C4','D4','E4','F4','G4']):
            x=start+u*j
            rect(x,142,u-1,76,GOLD if j==3 else '#FFFFFF',2)
            text(x+u/2,207,key,8.2,'Num',INK,'c')
        for j in (1,2,4,5,7):
            rect(start+u*j-8,142,15,44,GOLD if j in (1,5) else INK,1.6)
        for j,f in [(1,'1'),(3.5,'3'),(5,'5')]:
            text(start+u*j,167 if j!=3.5 else 193,f,10,'Num',INK,'c')
        text(start+4*u,238,'右手起始手位   /   三个键依次弹',9,'Text',RUST,'c')
    else:
        lo,hi=meta['starter']
        text(L+14,138,f'起步练习    /    第 {lo} 至 {hi} 小节    /    每分钟 {meta["slow"]} 拍',13,'Bold')
        for i,hint in enumerate((meta['intro'],meta['introText'],meta['hint'])):
            text(L+14,167+28*i,hint,10,'Text',limit=R-L-28)
    text(L,283,'段落目录',13,'Bold')
    text(R,284,'点任意一行跳到对应的五线谱',9,'Text',TEAL,'r')
    for i,(a,b,title,hint) in enumerate(piece.sections):
        idx=next(ix for ix,(f,z,_) in enumerate(pages) if f<=a<=z)
        target=front+1+idx//4
        y=311+min(21.6,344/max(1,len(piece.sections)-1))*i
        line(L,y-11,R,y-11)
        t=round((a-1)*piece.meter*60/piece.bpm)
        text(L+2,y,f'{a:02} - {b:02}',9,'Num',DIM)
        text(L+62,y,title,10,'Bold',INK,limit=79)
        text(L+157,y,f'{t//60}:{t%60:02}',9.4,'Num',TEAL)
        text(L+202,y,hint,8.8,'Text',DIM,limit=279)
        text(R-3,y,f'{target:02} 页',9,'Bold',TEAL,'r')
        c.linkRect('',f'p{target}',(L,H-y-10,R,H-y+10),relative=0,thickness=0)
    line(L,668,R,668)
    text(L,686,'怎么看指法',11,'Bold')
    text(L,706,'上排橙色数字是右手，下排青色数字是左手。两手都从拇指到小指依次编号 1 到 5。',9.5)
    if easy:
        text(L,723,'F4 里的 4 表示音区。谱上方的 F、Am 等是和弦名，照着音符弹就够了，无需额外按和弦。',9.5)
        text(L,740,'全曲都用白键。先以每分钟 48 拍练右手，再加左手。能连弹三遍后，每次加 4 拍。',9.5)
    else:
        text(L,723,'同一位置的数字按低音到高音排列。比如 135 表示用拇指、中指、小指同时弹。按手型灵活调整。',9.5)
        text(L,740,'第 1 至 92 小节用 E♭ 大调，降 B、E、A。第 93 小节起换成 E 大调，升 F、C、G、D。' if sun else meta['key'],9.5)
    text(L,764,'本版为双手练习重编，保留主题与升调。低音、和弦、过门及舞段有改写。' if sun else meta['credits'],8.5,'Text',DIM)
    text(L,781,'参考资料',8.5,'Bold',DIM)
    for x,(title,link) in zip([90,158,260,372],meta['links']):
        text(x,781,title,8.5,'Text',TEAL)
        c.linkURL(link,(x,H-790,x+min(99,len(title)*7),H-773),relative=0,thickness=0)
    footer(1)
    if easy:
        from primer import opening_lesson
        head(2,'第 1 小节，分手练','4/4 拍    /    每分钟 48 拍')
        opening_lesson(c, piece, url, text, line, rect)
        footer(2)
    printed=0
    for i in range(0,len(pages),4):
        page=front+1+i//4
        systems=pages[i:i+4]
        low,high=systems[0][0],systems[-1][1]
        first,last=piece.phrase(low)[2],piece.phrase(high)[2]
        head(page,first if first==last else f'{first}  /  {last}',f'第 {low} - {high} 小节    ·    {piece.meter}/4 拍')
        text(L,94,'右手指法在上',9.3,'Bold',RUST)
        text(L+82,94,'左手指法在下',9.3,'Bold',TEAL)
        text(R,94,'C 大调    /    只弹白键    /    慢练 48 拍' if easy else '同一组的指号从低音读到高音，同时按下。',9,'Text',DIM,'r')
        for j,(a,b,root) in enumerate(systems):
            y=115+j*160
            mul=(R-L)/21470
            x0=L+385*mul
            line(L,y,R,y)
            draw_system(c,root,x0,y+52,mul,H)
            for bar,m in enumerate(root.findall('.//g[@class="measure"]'),a):
                upper,lower=m.findall('g[@class="staff"]')
                left,_,right,_=ints(upper.find('path').get('d'))
                x=x0+left*mul
                text(x,y+15,bar,8.5,'Num',DIM)
                for beat,chord in piece.chords[bar]:
                    px=x+20 if not beat else x+mul*(right-left)*beat/piece.meter
                    text(px,y+15,chord,10,'Num',INK)
                for h,st in zip('RL',(upper,lower)):
                    items,_=layers(st)
                    shaped=[]
                    for item in items:
                        heads=list(map(mark,item.findall('.//g[@class="notehead"]/use')))
                        if not heads:
                            continue
                        cx=Counter(xx for _,xx,_ in heads).most_common(1)[0][0]+113
                        shaped.append((x0+cx*mul,len(heads)))
                    for k,((xx,n),e) in enumerate(zip(shaped,piece.bars[bar][h],strict=True)):
                        assert n==len(e.fingers)
                        printed+=n
                        dy=36 if h=='R' else 140
                        nextx=shaped[k+1][0] if k+1<len(shaped) else x0+right*mul+3
                        prevx=shaped[k-1][0] if k else x-3
                        limit=min(xx-prevx,nextx-xx)-.8
                        text(xx,y+dy,''.join(map(str,e.fingers)),8.5,'Num',RUST if h=='R' else TEAL,'c',limit)
        line(L,755,R,755)
        text(L,776,'练习提示',9.5,'Bold',TEAL)
        cue=next((n for n,_ in piece.keys if low<=n<=high),low)
        text(L+57,776,(f'第 {cue} 小节    ' if easy else '')+piece.tips[cue],9.2,'Text',INK,limit=460)
        footer(page)
    c.save()
    assert printed==sum(len(e.keys) for e in piece.events)
    print('Printed',printed,'finger numbers on',total,'pages')
    return path
