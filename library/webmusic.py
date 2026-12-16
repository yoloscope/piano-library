"""Convert engraved attacks to reusable glyph outlines with per-note time IDs.
Each symbol keeps the vertical positions picked by Verovio. The player recomputes
horizontal positions from the actual beat, including multi-level 16th beams.
"""
from collections import Counter
import re
from music import fragments

def ints(s):
    return list(map(int,re.findall(r'-?\d+',s)))

def mark(el):
    name=el.get('{http://www.w3.org/1999/xlink}href').split('-')[0][1:]
    m=re.fullmatch(r'translate\((-?\d+), (-?\d+)\) scale\(0.72, 0.72\)',el.get('transform'))
    assert m,el.attrib
    return name,int(m[1]),int(m[2])

def layers(staff):
    items,polygons=[],[]
    for el in staff.find('g[@class="layer"]'):
        if el.get('class')=='beam':
            polys=el.findall('polygon')
            group=el.findall('g')
            for p in polys:
                polygons.append((len(items),len(group),ints(p.get('points'))))
            items.extend(group)
        else:
            items.append(el)
    return items,polygons

def staff_height(name,hand):
    idx=7*int(name[-1])+'CDEFGAB'.index(name[0])
    return ((38 if hand=='R' else 26)-idx)*90

def extract(piece,pages):
    glyphs,forms,bars,signs={},{},[],{}
    seen=[]
    for first,last,root in pages:
        for el in root.find('defs').findall('g'):
            name=el.get('id').split('-')[0]
            assert len(el)==1 and el[0].get('transform')=='scale(1,-1)'
            glyphs[name]=el[0].get('d')
        for b,m in enumerate(root.findall('.//g[@class="measure"]'),first):
            assert b==len(bars)+1
            bar=[piece.chords[b]]
            for hand,st in zip('RL',m.findall('g[@class="staff"]'),strict=True):
                top=ints(st.find('path').get('d'))[1]
                if b==first:
                    signature=[(g,x,y-top) for g,x,y in map(mark,st.findall('g[@class="keySig"]//use'))]
                    assert len(signature)==abs(piece.signature(b))
                    signs.setdefault(piece.signature(b),{})[hand]=signature
                items,polygons=layers(st)
                hits,centers,beams=[],[],[]
                for obj,(pos,d,e) in zip(items,fragments(piece,b,hand),strict=True):
                    heads=list(map(mark,obj.findall('.//g[@class="notehead"]/use')))
                    if e:
                        assert sorted(y-top for g,x,y in heads)==sorted(staff_height(n,hand) for n in e.names), (b,e,heads)
                        xc=Counter(x for g,x,y in heads).most_common(1)[0][0]+113
                        seen.append(piece.ids[e])
                    else:
                        assert not heads and obj.get('class') in ('rest','mRest')
                        xc=mark(obj.find('use'))[1]+(108 if d>=8 else 84)
                    centers.append(xc)
                    shape=[]
                    # Ledger lines must follow each head at the new horizontal spacing.
                    for g,x,y in heads:
                        for level in [*range(-180,y-top-1,-180),*range(900,y-top+1,180)]:
                            line=('_',x-xc-48,level,x-xc+274)
                            if line not in shape:
                                shape.append(line)
                    for item in obj.iter():
                        if item.tag=='g':
                            continue
                        if item.tag=='use':
                            code,x,y=mark(item)
                            assert code in glyphs
                            shape.append((code,x-xc,y-top))
                        elif item.tag=='ellipse':
                            x,y,rx,ry=map(lambda a:int(item.get(a)),('cx','cy','rx','ry'))
                            assert rx==ry
                            shape.append(('.',x-xc,y-top,rx))
                        elif item.tag=='path':
                            x,y,x2,y2=ints(item.get('d'))
                            assert x==x2
                            shape.append(('|',x-xc,y-top,y2-top))
                        else:
                            raise ValueError(item.tag)
                    form=forms.setdefault(tuple(shape),len(forms))
                    hits.append([pos/4,d/4,piece.ids[e] if e else -1,form])
                for index,size,poly in polygons:
                    assert len(poly)==8
                    span=[]
                    for x,y in zip(poly[::2],poly[1::2]):
                        near=min(range(index,index+size),key=lambda j:abs(centers[j]-x))
                        span.append([near-index,x-centers[near],y-top])
                    beams.append([index,span])
                bar.append([hits,beams])
            bars.append(bar)
        assert b==last
    assert sorted(seen)==list(range(len(piece.events)))
    return dict(glyphs=glyphs,forms=list(forms),bars=bars,signs=signs)
