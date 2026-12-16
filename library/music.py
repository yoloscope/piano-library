"""Engrave studies once. The tablet and PDF use the same Verovio noteheads."""
from score import TMP, WORK, SCORES, label
from collections import defaultdict
from itertools import groupby
from pathlib import Path
from xml.etree import ElementTree as ET
import math
import re
import mido
import verovio

def tag(el,name,value=None,**attrs):
    child = ET.SubElement(el,name,{k.replace('_','-'):str(v) for k,v in attrs.items()})
    if value is not None:
        child.text = str(value)
    return child

def systems_for(piece):
    if hasattr(piece, 'system_starts'):
        cuts = [*piece.system_starts, piece.length + 1]
        assert cuts[0] == 1 and all(a < b for a,b in zip(cuts,cuts[1:]))
        return [(a,b-1) for a,b in zip(cuts,cuts[1:])]
    systems = []
    start = 1
    while start <= piece.length:
        count = min(12,piece.length+1-start)
        n = math.ceil(count/3)
        cuts = [start+math.ceil(count*j/n) for j in range(n+1)]
        for bar,_ in piece.keys[1:]:
            if start < bar < start+count and bar not in cuts:
                k = min(range(1,n),key=lambda i:abs(cuts[i]-bar),default=None)
                if k is not None and bar-cuts[k-1]>=2 and cuts[k+1]-bar>=2:
                    cuts[k] = bar
                else:
                    cuts = sorted(cuts+[bar])
        systems.extend((a,b-1) for a,b in zip(cuts,cuts[1:]))
        start += count
    return systems

def spaces(start, end, meter):
    if start == 0 and end == 4*meter:
        yield 0,end,None
        return
    while start < end:
        n=next(k for k in [8,4,2,1] if start%k==0 and start+k<=end)
        yield start,n,None
        start += n

def fragments(piece, b, side):
    t=0
    for e in piece.bars[b][side]:
        yield from spaces(t,e.tick,piece.meter)
        yield e.tick,e.length,e
        t=e.tick+e.length
    yield from spaces(t,4*piece.meter,piece.meter)

def beam_marks(seq):
    """Beam within each quarter beat. Short hooks point to the adjacent note."""
    out=defaultdict(dict)
    for k,items in groupby(range(len(seq)),key=lambda i:seq[i][0]//4):
        for use, sub in groupby(items, key=lambda i:seq[i][1]<4 and seq[i][2] is not None):
            group=list(sub)
            if not use or len(group)<2:
                continue
            for j,i in enumerate(group):
                out[i][1]='begin' if j==0 else 'end' if j==len(group)-1 else 'continue'
                if seq[i][1]==1:
                    prev=j>0 and seq[i-1][1]==1
                    nxt=j<len(group)-1 and seq[i+1][1]==1
                    out[i][2]=('continue' if prev and nxt else 'begin' if nxt else 'end' if prev
                               else 'forward hook' if j==0 else 'backward hook')
    return out

def root_note(el,name,role):
    t = tag(el,role)
    tag(t,role+'-step',name[0])
    if len(name)>1:
        tag(t,role+'-alter',-1 if name[1]=='♭' else 1)

def harmonies(m,entries):
    for beat,name in entries:
        h = tag(m,'harmony',placement='above')
        if name=='N.C.':
            tag(h,'root').append(ET.Element('root-step',{'text':''}))
            h.find('root/root-step').text = 'C'
            tag(h,'kind','none',text=name)
        else:
            match=re.fullmatch('([A-G][♭♯]?)(.*)',name)
            root_note(h,match[1],'root')
            suffix=match[2]
            kind={'':'major','m':'minor','maj7':'major-seventh','7':'dominant','m7':'minor-seventh',
                  'm9':'minor-ninth','13':'dominant-13th','7♭9':'dominant','6':'major-sixth'}[suffix]
            tag(h,'kind',kind,text=suffix)
            if suffix=='7♭9':
                d=tag(h,'degree',print_object='no')
                tag(d,'degree-value',9)
                tag(d,'degree-alter',-1)
                tag(d,'degree-type','add')
        if beat:
            tag(h,'offset',int(beat*4))
        tag(h,'staff',1)

def xml(piece, meta, printout=False):
    root=ET.Element('score-partwise',version='4.0')
    if not printout:
        tag(tag(root,'work'),'work-title',meta['title'])
        tag(root,'movement-title',meta['title']+' · '+meta.get('edition',meta['type']))
        ident=tag(root,'identification')
        tag(ident,'creator',meta['artist'],type='composer')
        tag(ident,'creator',meta['lyricists'],type='lyricist')
        tag(tag(ident,'encoding'),'software','Piano library')
    sp=tag(tag(root,'part-list'),'score-part',id='P1')
    tag(sp,'part-name','Piano',print_object='no')
    tag(tag(sp,'score-instrument',id='P1-I1'),'instrument-name','Piano')
    midi=tag(sp,'midi-instrument',id='P1-I1')
    tag(midi,'midi-channel',1)
    tag(midi,'midi-program',1)
    part=tag(root,'part',id='P1')
    starts={a:i for i,(a,b) in enumerate(systems_for(piece))}
    for b in range(1,piece.length+1):
        m=tag(part,'measure',number=b)
        if b>1 and b in starts:
            tag(m,'print',**({'new_page':'yes'} if printout or starts[b]%4==0 else {'new_system':'yes'}))
        key=piece.signature(b)
        if b in dict(piece.keys):
            att=tag(m,'attributes')
            if b==1:
                tag(att,'divisions',4)
            sig=tag(att,'key')
            tag(sig,'fifths',key)
            tag(sig,'mode','major')
            if b==1:
                ts=tag(att,'time')
                tag(ts,'beats',piece.meter)
                tag(ts,'beat-type',4)
                tag(att,'staves',2)
                for num,sign,line in ((1,'G',2),(2,'F',4)):
                    clef=tag(att,'clef',number=num)
                    tag(clef,'sign',sign)
                    tag(clef,'line',line)
        if not printout:
            if b==1:
                d=tag(m,'direction',placement='above')
                met=tag(tag(d,'direction-type'),'metronome')
                tag(met,'beat-unit','quarter')
                tag(met,'per-minute',piece.bpm)
                tag(d,'staff',1)
                tag(d,'sound',tempo=piece.bpm)
            if b==piece.phrase(b)[0]:
                d=tag(m,'direction',placement='above')
                tag(tag(d,'direction-type'),'rehearsal',piece.phrase(b)[2])
                tag(d,'staff',1)
            harmonies(m,piece.chords[b])
        for number,hand in enumerate('RL',1):
            if number==2:
                tag(tag(m,'backup'),'duration',4*piece.meter)
            seq=list(fragments(piece,b,hand))
            beams=beam_marks(seq)
            accidentals={}
            for index,(tick,length,e) in enumerate(seq):
                for j,name in enumerate(e.names if e else [None]):
                    note=tag(m,'note')
                    if j:
                        tag(note,'chord')
                    rest=not e and length==4*piece.meter
                    show=None
                    if e:
                        pt=tag(note,'pitch')
                        letter,alt,octave=name[0],name[1:-1],name[-1]
                        tag(pt,'step',letter)
                        if alt:
                            tag(pt,'alter',1 if alt=='#' else -1)
                        tag(pt,'octave',octave)
                        default=('b' if key<0 and letter in 'BEADGCF'[:-key] else
                                 '#' if key>0 and letter in 'FCGDAEB'[:key] else '')
                        if accidentals.get(letter+octave,default)!=alt:
                            show={'':'natural','b':'flat','#':'sharp'}[alt]
                            accidentals[letter+octave]=alt
                    else:
                        tag(note,'rest',**({'measure':'yes'} if rest else {}))
                    tag(note,'duration',length)
                    tag(note,'voice',number)
                    if not rest:
                        tag(note,'type',{1:'16th',2:'eighth',3:'eighth',4:'quarter',6:'quarter',
                                         8:'half',12:'half',16:'whole'}[length])
                        if length in (3,6,12):
                            tag(note,'dot')
                    if show:
                        tag(note,'accidental',show)
                    tag(note,'staff',number)
                    if not j:
                        for level,mark in beams[index].items():
                            tag(note,'beam',mark,number=level)
                    if e and not printout:
                        notations=tag(note,'notations')
                        tag(tag(notations,'technical'),'fingering',e.fingers[j],
                            placement='above' if number==1 else 'below')
                        if j==0 and e.style in ('.','>'):
                            tag(tag(notations,'articulations'),'staccato' if e.style=='.' else 'accent')
        if b==piece.length:
            tag(tag(m,'barline',location='right'),'bar-style','light-heavy')
    ET.indent(root,space='  ')
    return ET.tostring(root,encoding='UTF-8',xml_declaration=True).decode()

def midi_file(piece, bpm, path):
    midi=mido.MidiFile(ticks_per_beat=960)
    track=midi.add_track('Piano')
    track.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(bpm)))
    track.append(mido.MetaMessage('time_signature',numerator=piece.meter,denominator=4))
    last=0
    for bar,sig in piece.keys:
        at=(bar-1)*piece.meter*960
        track.append(mido.MetaMessage('key_signature',key=['Cb','Gb','Db','Ab','Eb','Bb','F','C','G','D','A','E','B','F#','C#'][sig+7],time=at-last))
        last=at
    for i,h in enumerate('RL'):
        track=midi.add_track('Right hand' if i==0 else 'Left hand')
        track.append(mido.Message('program_change',program=0,channel=i))
        pending=[]
        for e in piece.events:
            if e.side!=h:
                continue
            for k,key in enumerate(e.keys):
                vel=round(84*e.gain*(1 if k==len(e.keys)-1 else .79))
                pending.append((round(e.beat*960),vel,key))
                pending.append((round((e.beat+e.ring)*960),0,key))
        last=0
        for pos,v,key in sorted(pending):
            track.append(mido.Message('note_on' if v else 'note_off',note=key,channel=i,velocity=v,time=pos-last))
            last=pos
        track.append(mido.MetaMessage('end_of_track',time=piece.length*piece.meter*960-last))
    midi.save(str(path))

def engrave(piece,meta):
    # The Windows toolkit expects a narrow path. Keep the resource path relative.
    verovio.setDefaultResourcePath('.work/lib/verovio/data')
    tk=verovio.toolkit()
    tk.setOptions(dict(breaks='encoded',pageWidth=2120,pageHeight=760,pageMarginTop=20,pageMarginBottom=20,
        pageMarginLeft=10,pageMarginRight=10,spacingStaff=9,spacingSystem=1,staffLineWidth=.165,
        scale=50,header='none',footer='none',adjustPageHeight=True,svgViewBox=True,
        mnumInterval=0,minLastJustification=0.0,spacingLinear=.33,spacingNonLinear=.62))
    assert tk.loadData(xml(piece,meta,True))
    systems=systems_for(piece)
    assert tk.getPageCount()==len(systems), (tk.getPageCount(),len(systems))
    pages = []
    for i,(a,b) in enumerate(systems,1):
        svg=tk.renderToSVG(i)
        assert svg.count('class="measure"')==b-a+1
        path=TMP/f"{meta['id']}-{i:02d}.svg"
        path.write_text(svg,'utf8')
        root=ET.fromstring(svg)
        for el in root.iter():
            el.tag = el.tag.split('}')[-1]
        pages.append((a,b,root))
    return pages

def export_files(piece, meta):
    base=SCORES/meta['id']
    base.with_suffix('.musicxml').write_text(xml(piece,meta),'utf8')
    midi_file(piece,piece.bpm,base.with_suffix('.mid'))
    midi_file(piece,meta['slow'],SCORES/(meta['id']+'-slow.mid'))
    return engrave(piece,meta)
