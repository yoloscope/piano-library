"""Export Verovio's symbols as a compact responsive score with per-attack data."""
from notation import *

def nums(text):
    return [int(x) for x in re.findall(r'-?\d+',text)]

def glyph(use):
    code=use.attrib['{http://www.w3.org/1999/xlink}href'].split('-')[0][1:]
    m=re.fullmatch(r'translate\((-?\d+), (-?\d+)\) scale\(0.72, 0.72\)',use.get('transform'))
    assert m is not None, use.attrib
    return code, int(m.group(1)),int(m.group(2))

def notes_or_rests(b,h):
    k=0
    for e in BARS[b][h]:
        for d in rests(k,int(e.pos*2)):
            yield k/2,d/2,None
            k+=d
        assert k==e.pos*2
        yield e.pos,e.dur,e
        k+=int(e.dur*2)
    for d in rests(k,8):
        yield k/2,d/2,None
        k+=d
    assert k==8

def export(refresh=True):
    if refresh:engrave(xml(True))
    glyphs={};forms=[];sheets=[]
    ids={e:i for i,e in enumerate(E)}
    seen=[];rests_seen=0;all_beams=0
    for ix,(first,last) in enumerate(SYSTEMS):
        root=ET.parse(TMP/f'staff{ix:02}.svg').getroot()
        for el in root.iter():el.tag=el.tag.split('}')[-1]
        for entry in root.find('defs').findall('g'):
            code=entry.get('id').split('-')[0]
            assert len(entry)==1 and entry[0].tag=='path' and entry[0].get('transform')=='scale(1,-1)'
            path=entry[0].get('d')
            assert glyphs.get(code,path)==path
            glyphs[code]=path
        measures=root.findall('.//g[@class="measure"]')
        assert len(measures)==last-first+1
        for b,m in enumerate(measures,first):
            parts=[]
            assert b==len(sheets)+1
            for h,staff in zip('RL',m.findall('g[@class="staff"]')):
                dx,top,_,_=nums(staff.find('path').get('d'))
                for j,line in enumerate(staff.findall('path')):
                    assert nums(line.get('d'))[1]==top+j*180
                items=[];beams=[]
                for group in staff.find('g[@class="layer"]'):
                    if group.get('class')=='beam':
                        ps=nums(group.find('polygon').get('points'))
                        assert len(ps)==8
                        assert len(group.findall('g'))==2
                        beams.append((len(items),ps))
                        items.extend(group.findall('g'))
                    else:items.append(group)
                hits=[];centers=[]
                for item,(p,d,e) in zip(items,notes_or_rests(b,h),strict=True):
                    head=[glyph(el) for el in item.findall('.//g[@class="notehead"]/use')]
                    if e is not None:
                        assert len(head)==len(e.notes)
                        assert len({x for code,x,y in head})==1
                        xc=head[0][1]+113
                        assert all(c==('E0A3' if d>=2 else 'E0A4') for c,x,y in head)
                        def staff_y(n):
                            idx=7*(n//12-1)+'CDEFGAB'.index(NAME[n%12][0])
                            return (38 if h=='R' else 26)-idx
                        assert sorted((y-top) for c,x,y in head)==sorted(staff_y(n)*90 for n in e.notes),(b,h,head,e)
                        seen.append(ids[e])
                    else:
                        assert item.get('class') in ('mRest','rest') and not head
                        c,x,y=glyph(item.find('use'))
                        assert c=={4:'E4E3',2:'E4E4',1:'E4E5',.5:'E4E6'}[d],(b,d,c)
                        xc=x+(108 if d>=2 else 84)
                        rests_seen+=1
                    centers.append(xc)
                    primitives=[]
                    for el in item.iter():
                        if el.tag=='g':continue
                        if el.tag=='use':
                            code,x,y=glyph(el)
                            assert code in glyphs
                            primitives.append([code,x-xc,y-top])
                        elif el.tag=='ellipse':
                            x,y,r,ry=(int(el.get(k)) for k in ('cx','cy','rx','ry'))
                            assert r==ry
                            primitives.append(['.',x-xc,y-top,r])
                        elif el.tag=='path':
                            x,y,x1,y1=nums(el.get('d'))
                            assert x1==x and el.get('stroke-width')=='18'
                            primitives.append(['|',x-xc,y-top,y1-top])
                        else:raise ValueError(el.tag)
                    if primitives not in forms:forms.append(primitives)
                    hits.append([p,d,ids[e] if e is not None else -1,forms.index(primitives)])
                spans=[]
                for idx,poly in beams:
                    assert hits[idx][1]==hits[idx+1][1]==.5
                    shape=[[int(i in (1,2)),poly[2*i]-centers[idx+int(i in (1,2))],poly[2*i+1]-top] for i in range(4)]
                    spans.append([idx,shape]); all_beams+=1
                parts.append([hits,spans])
            assert len(parts)==2
            sheets.append([CH[b],*parts])
    assert len(sheets)==109 and sorted(seen)==list(range(len(E)))
    print(f'Web score: {len(E)} attacks / {sum(len(e.notes) for e in E)} pitches, {rests_seen} rests, {all_beams} beams, {len(forms)} shapes, {len(glyphs)} music glyphs.')
    return dict(glyphs=glyphs,forms=forms,bars=sheets)

if __name__=='__main__':export()

