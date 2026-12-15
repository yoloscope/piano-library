"""Engrave the event list as a piano grand staff. No lyric or voice line."""
from piece import *
import xml.etree.ElementTree as ET
import re
import verovio
XML=SCORES/'巴拉莱卡-钢琴伴奏.musicxml'
SYSTEMS=[(i,min(109,i+3 if i!=105 else 109)) for i in range(1,106,4)]
def node(el,tag,val='',**attr):
    o=ET.SubElement(el,tag,attrib={k.replace('_','-'):str(v) for k,v in attr.items()})
    if val!='':o.text=str(val)
    return o
def meta(root,printout):
    if not printout:
        node(node(root,'work'),'work-title','巴拉莱卡')
        node(root,'movement-title','巴拉莱卡 / 钢琴弹唱简编')
        inf=node(root,'identification')
        node(inf,'creator','门尼',type='composer')
        node(inf,'creator','门尼',type='lyricist')
        enc=node(inf,'encoding');node(enc,'software','Piano practice / 109 measures')
        node(enc,'supports',type='yes',element='print',attribute='new-system',value='yes')
        node(enc,'supports',type='yes',element='print',attribute='new-page',value='yes')
        defs=node(root,'defaults')
        scal=node(defs,'scaling');node(scal,'millimeters',7);node(scal,'tenths',40)
        layout=node(defs,'page-layout');node(layout,'page-height',1697);node(layout,'page-width',1200)
        mar=node(layout,'page-margins',type='both')
        for k in ['left-margin','right-margin','top-margin','bottom-margin']:node(mar,k,75)
    pl=node(root,'part-list')
    sp=node(pl,'score-part',id='P1')
    node(sp,'part-name','Piano' if not printout else '',print_object='no')
    ins=node(sp,'score-instrument',id='P1-I1')
    node(ins,'instrument-name','Piano')
    mi=node(sp,'midi-instrument',id='P1-I1');node(mi,'midi-channel',1);node(mi,'midi-program',1)
    return node(root,'part',id='P1')
def harmonies(m,b):
    labels={'Am':'minor','Dm':'minor','Bdim':'diminished','G7':'dominant','E7':'dominant','Fmaj7':'major-seventh'}
    for pos,txt in CH[b]:
        if not txt[0].isascii():continue
        c=txt.split('/')
        h=node(m,'harmony',placement='above')
        node(node(h,'root'),'root-step',c[0][0])
        node(h,'kind',labels.get(c[0],'major'),text=c[0][1:])
        if len(c)>1:node(node(h,'bass'),'bass-step',c[1])
        if pos:node(h,'offset',int(2*pos))
        node(h,'staff',1)
def rests(a,b):
    if a==0 and b==8:
        yield 8
        return
    while a<b:
        d=next(z for z in [4,2,1] if a%z==0 and a+z<=b)
        a+=d
        yield d
def put(m,staff,dur,n=None,chord=False,style='n',fingering=0,beam=None,showsharp=False):
    note=node(m,'note')
    if chord:node(note,'chord')
    if n is None:
        node(note,'rest',**({'measure':'yes'} if dur==8 else {}))
    else:
        pitch=node(note,'pitch')
        node(pitch,'step',NAME[n%12][0])
        if '#' in NAME[n%12]:node(pitch,'alter',1)
        node(pitch,'octave',n//12-1)
    node(note,'duration',dur)
    node(note,'voice',staff)
    if dur!=8:node(note,'type',{1:'eighth',2:'quarter',3:'quarter',4:'half',6:'half'}[dur])
    if dur in (3,6):node(note,'dot')
    if showsharp:node(note,'accidental','sharp')
    node(note,'staff',staff)
    if beam is not None:node(note,'beam',beam,number=1)
    if style=='s' and not chord or fingering:
        notation=node(note,'notations')
        if fingering:node(node(notation,'technical'),'fingering',fingering,placement='above' if staff==1 else 'below')
        if style=='s' and not chord:node(node(notation,'articulations'),'staccato')
def stamp(b,m):
    if b==1:
        attr=node(m,'attributes')
        node(attr,'divisions',2)
        key=node(attr,'key');node(key,'fifths',0);node(key,'mode','minor')
        time=node(attr,'time');node(time,'beats',4);node(time,'beat-type',4)
        node(attr,'staves',2)
        for st,clef,line in ((1,'G',2),(2,'F',4)):
            c=node(attr,'clef',number=st);node(c,'sign',clef);node(c,'line',line)
def xml(printout=False):
    root=ET.Element('score-partwise',version='4.0')
    part=meta(root,printout)
    for b in range(1,110):
        m=node(part,'measure',number=b)
        if b>1 and b%4==1 and b<=105:
            if printout or b%16==1:node(m,'print',new_page='yes')
            else:node(m,'print',new_system='yes')
        stamp(b,m)
        if not printout:
            if b in (1,33,106):
                d=node(m,'direction',placement='above')
                met=node(node(d,'direction-type'),'metronome')
                node(met,'beat-unit','quarter');node(met,'per-minute',tempo(b))
                node(d,'staff',1)
                node(d,'sound',tempo=tempo(b))
            harmonies(m,b)
        for staff,hand in enumerate('RL',1):
            if staff==2:node(node(m,'backup'),'duration',8)
            cursor=0;sharp=False;prev=None
            seq=BARS[b][hand]
            for i,e in enumerate(seq):
                pos=int(e.pos*2);dur=int(e.dur*2)
                for r in rests(cursor,pos):put(m,staff,r)
                beam=None
                if dur==1 and pos%2==0 and i+1<len(seq) and seq[i+1].pos==e.pos+.5 and seq[i+1].dur==.5:beam='begin'
                if dur==1 and pos%2 and i and seq[i-1].dur==.5 and seq[i-1].pos==e.pos-.5:beam='end'
                for j,(n,f) in enumerate(zip(e.notes,e.fingers)):
                    show=n==68 and not sharp
                    if show:sharp=True
                    finger=f if not printout and prev!=e.notes else 0
                    put(m,staff,dur,n,j>0,e.style,finger,beam if not j else None,show)
                cursor=pos+dur;prev=e.notes
            for r in rests(cursor,8):put(m,staff,r)
        if b==109:node(node(m,'barline',location='right'),'bar-style','light-heavy')
    ET.indent(root,space='  ')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 4.0 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">\n'+ET.tostring(root,encoding='unicode'))
def test(xmltext,full):
    root=ET.fromstring(xmltext)
    allp=[];speeds=[]
    for b,m in enumerate(root.findall('part/measure'),1):
        pos=0
        for n in m:
            if n.tag=='direction':
                speeds.append((b,int(n.find('sound').get('tempo'))))
            if n.tag=='backup':
                assert pos==8
                pos-=int(n.findtext('duration'))
            if n.tag!='note':continue
            if n.find('chord') is None:
                start=pos
                pos+=int(n.findtext('duration'))
            if n.find('rest') is not None:continue
            pt=n.find('pitch')
            mid=12*(int(pt.findtext('octave'))+1)+NAME.index(pt.findtext('step'))+int(pt.findtext('alter',0))
            allp.append(((b-1)*4+start/2,int(n.findtext('duration'))/2,n.findtext('staff'),mid))
        assert pos==8
    assert b==109
    assert sorted(allp)==sorted((e.beat,e.dur,'1' if e.hand=='R' else '2',n) for e in E for n in e.notes)
    if full:assert speeds==[(1,115),(33,118),(106,115)]
    print('XML OK',len(allp),'pitches,',len(speeds),'tempo marks')
def engrave(xmltext):
    verovio.setDefaultResourcePath('.work/lib/verovio/data')
    tk=verovio.toolkit()
    tk.setOptions(dict(breaks='encoded',pageWidth=2050,pageHeight=650,pageMarginTop=15,pageMarginBottom=15,pageMarginLeft=10,pageMarginRight=10,spacingStaff=8,spacingSystem=1,staffLineWidth=.17,scale=50,header='none',footer='none',adjustPageHeight=True,svgViewBox=True,mnumInterval=0))
    tk.setOptions(dict(minLastJustification=0.0))
    assert tk.loadData(xmltext)
    print('verovio systems',tk.getPageCount(),tk.getLog()[:180])
    assert tk.getPageCount()==len(SYSTEMS)
    for i,(a,b) in enumerate(SYSTEMS):
        svg=tk.renderToSVG(i+1)
        assert svg.count('class="measure"')==b-a+1,(i,svg.count('class="measure"'))
        (TMP/f'staff{i:02}.svg').write_text(svg,'utf8')
if __name__=='__main__':
    a=xml()
    test(a,True)
    XML.write_text(a,'utf8')
    b=xml(True);test(b,False)
    engrave(b)

