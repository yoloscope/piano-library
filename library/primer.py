"""Printable first-bar guide for the white-key edition."""
from reportlab.graphics.barcode import qrencoder
from printbook import H, L, R, INK, TEAL, DIM, HAIR, RUST, GOLD, PAPER

def opening_lesson(c, piece, url, text, line, rect):
    def step(y, num, title):
        text(L,y,num,13,'Num',TEAL)
        text(L+27,y,title,13,'Bold')

    def finger(x, y, num, color, diameter=15):
        rect(x-diameter/2,y-diameter/2,diameter,diameter,color,diameter/2)
        text(x,y-.25,num,diameter*.63,'Num','#FFFFFF','c')

    bar=piece.bars[1]
    step(103,'01','把手放好')
    text(L,126,'先找到中央 C。右手放在橙色的三个键上，左手中指找到低一个八度的 F3。',10)
    keys='C3 D3 E3 F3 G3 A3 B3 C4 D4 E4 F4 G4 A4 B4 C5 D5 E5'.split()
    hand={e.names[0]:(h,e.fingers[0]) for h in 'RL' for e in bar[h]}
    assert hand=={'F3':('L',3),'F4':('R',1),'A4':('R',3),'C5':('R',5)}
    u=(R-L)/len(keys)
    rect(L-1,144,R-L+1,102,HAIR,3)
    for j,n in enumerate(keys):
        x=L+u*j
        h,f=hand.get(n,('',None))
        col=GOLD if h=='R' else '#86D7C8' if h=='L' else '#E6EDF5' if n=='C4' else '#FFFFFF'
        rect(x,145,u-1,100,col,2)
        cx=x+(u-1)/2
        if f:
            finger(cx,211,f,RUST if h=='R' else TEAL,16)
        elif n=='C4':
            text(cx,212,'中央',8,'Bold',DIM,'c')
        text(cx,233,n,9,'Num',INK,'c')
    for j,n in enumerate(keys[:-1]):
        if n[0] in 'CDFGA':
            rect(L+(j+1)*u-9,145,17,53,INK,2)
    text(L+u*3.5,262,'左手',10,'Bold',TEAL,'c')
    text(L+u*7.5,262,'中央 C',9,'Num',DIM,'c')
    text(L+u*12.5,262,'右手',10,'Bold',RUST,'c')
    line(L,281,R,281)
    step(306,'02','右手先练一小节')
    text(L,330,'一拍分成四小格。读到色块的左边就弹一下。同一个音有两个色块，就弹两次。',10)
    x0=L+46
    tick=(R-x0)/16
    for j in range(4):
        xx=x0+j*4*tick
        rect(xx+1,351,4*tick-2,25,INK,4)
        text(xx+2*tick,363,f'第 {j+1} 拍',10,'Bold','#FFFFFF','c')
        for k in range(4):
            x=xx+tick*k
            rect(x+1,382,tick-2,58,PAPER,2)
            rect(x+1,446,tick-2,48,PAPER,2)
            text(x+tick/2,506,k+1,8.5,'Num',DIM,'c')
    text(L,411,'右手',10,'Bold',RUST)
    text(L,470,'左手',10,'Bold',TEAL)
    text(L,506,'小格',8.7,'Text',DIM)
    for h in 'RL':
        for e in bar[h]:
            x=x0+tick*e.tick
            width=tick*e.length
            mid=x+width/2
            if h=='R':
                rect(x+1,382,width-2,58,GOLD,4)
                text(mid,397,e.names[0],10,'Num',INK,'c')
                finger(mid,423,e.fingers[0],RUST)
            else:
                rect(x+1,446,width-2,48,'#91D9CD',4)
                text(x+17,470,e.names[0],10,'Num',INK,'c')
                finger(x+38,470,e.fingers[0],TEAL)
                text(x+width/2+15,470,'按住两拍',10,'Bold',TEAL,'c')
    assert [e.tick for e in bar['R']]==[0,2,4,6,7,9,10,12,14]
    assert [(e.tick,e.length) for e in bar['L']]==[(0,8)]
    text(x0+8.5*tick,411,'休',10,'Bold',DIM,'c')
    text(x0+12*tick,470,'松开，休息两拍',10,'Bold',DIM,'c')
    text(L,534,'第 2 拍末尾连弹 C5、F4。第 3 拍的第一小格空着，第二小格再弹一次 F4。',10,'Bold')
    text(L,556,'手指顺序',9.5,'Bold',RUST)
    text(L+72,556,'1    3      /      5    5    1      /      休    1    3      /      5    5',11,'Num',INK)
    line(L,577,R,577)
    step(602,'03','左手只加一个音')
    text(L,626,'两只手一起开始。左手中指按 F3，右手拇指按 F4。数到第 3 拍时，左手松开。',10)
    text(L,648,'合手弹稳三遍后，试第 2 小节。右手向右移一个白键，左手改用食指弹 G3。',10)
    rect(L,674,R-L,106,PAPER,9)
    text(L+14,696,'在平板上跟弹',12,'Bold',INK)
    text(L+14,719,'扫码或点下方链接，听四下预备拍后再弹。',9.8)
    text(L+14,740,'点“下一组”可以逐个听音。想合手时，切换到“双手”。',9.8)
    text(L+14,762,'跳到第 3 页，开始读谱',9.5,'Bold',TEAL)
    c.linkRect('','p3',(L+10,H-774,L+155,H-750),relative=0,thickness=0)
    code=qrencoder.QRCode(None,qrencoder.QRErrorCorrectLevel.Q)
    code.addData(url)
    code.make()
    n=code.getModuleCount()
    size=90
    x,y=R-size-10,682
    rect(x,y,size,size,'#FFFFFF')
    cell=size/(n+8)
    for row in range(n):
        for col in range(n):
            if code.isDark(row,col):
                rect(x+(col+4)*cell,y+(row+4)*cell,cell+.05,cell+.05,INK)
    c.linkURL(url,(x,H-y-size,x+size,H-y),relative=0,thickness=0)
