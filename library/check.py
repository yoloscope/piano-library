"""Check delivered files against each other, independently of the build."""
import base64
import json
import subprocess
from xml.etree import ElementTree as ET
from score import ROOT, DOCS, SCORES, PDF
import mido

def check_exports(data):
    slug=data['meta']['id']
    events=data['notes']
    expected=sorted((round(q*4),h,m,round(d*4),finger)
                    for q,d,_,h,keys,fingers,*_ in events
                    for m,finger in zip(keys,fingers,strict=True))
    xml=ET.parse(SCORES/(slug+'.musicxml'))
    actual=[]
    measures=xml.findall('part/measure')
    assert len(measures)==len(data['staff']['bars'])
    for b,measure in enumerate(measures):
        start=b*data['meter']*4
        t,prev=start,start
        for item in measure:
            if item.tag=='backup':
                t-=int(item.findtext('duration'))
            if item.tag!='note':
                continue
            d=int(item.findtext('duration'))
            if item.find('chord') is None:
                prev=t
                t+=d
            p=item.find('pitch')
            if p is not None:
                n=12*(1+int(p.findtext('octave')))+'C D EF G A B'.index(p.findtext('step'))+int(p.findtext('alter','0'))
                hand='RL'[int(item.findtext('staff'))-1]
                actual.append((prev,hand,n,d,int(item.findtext('.//fingering'))))
        assert t==start+data['meter']*4
    assert sorted(actual)==expected
    for ext,bpm in [('.mid',data['tempo'][0][1]),('-slow.mid',data['meta']['slow'])]:
        midi=mido.MidiFile(SCORES/(slug+ext))
        assert next(m.tempo for m in midi.tracks[0] if m.type=='set_tempo')==mido.bpm2tempo(bpm)
        played=[]
        for h,track in zip('RL',midi.tracks[1:],strict=True):
            ticks=0
            for m in track:
                ticks+=m.time
                if m.type in ('note_on','note_off'):
                    played.append((ticks,h,m.note,m.type=='note_on' and m.velocity>0))
        wanted=[(round(beat*midi.ticks_per_beat),h,m,on) for q,_,r,h,keys,*_ in events
                for m in keys for beat,on in [(q,True),(q+r,False)]]
        assert sorted(played)==sorted(wanted)
    if slug=='another-day-of-sun':
        assert data['keys']==[[1,-3],[93,4]] and data['spellings']['92']['68']=='G♯4'
        assert len(data['sections'])==17 and len(measures)==118
    if slug=='another-day-of-sun-easy':
        check_beginner(data)

def check_beginner(data):
    meta=data['meta']
    assert len(data['staff']['bars'])==118 and len(data['sections'])==17
    assert data['keys']==[[1,0]] and data['tempo']==[[0,96]]
    assert meta['lyrics']['referenceBpm']==126 and meta['slow']==48
    assert meta['hand']=='R' and meta['starter']==[1,1]
    assert all(1<=a<=b<=118 and h in 'RLB' and title and tip
               for a,b,h,title,tip in meta['steps'])
    low,high=meta['keyboard']
    bass=[[] for _ in range(118)]
    first=[]
    last={}
    for q,d,_,side,notes,fingers,*_ in data['notes']:
        assert len(notes)==len(fingers)==1
        pitch=notes[0]
        assert low<=pitch<=high and pitch%12 in (0,2,4,5,7,9,11)
        if side in last:
            at,prev=last[side]
            # No leaps wider than a minor sixth or fast jumps beyond a fifth.
            assert abs(pitch-prev)<=(7 if q-at<.5 else 8), (side,q,pitch,prev)
        last[side]=(q,pitch)
        if side=='L':
            assert q%4 in (0,2) and d==2
            bass[int(q//4)].append(pitch)
        elif q<4:
            first.append((q*4,pitch,fingers[0]))
    assert max(map(len,bass))==2 and bass[:4]==[[53],[55],[57],[52]]
    assert first==list(zip([0,2,4,6,7,9,10,12,14],
                            [65,69,72,72,65,65,69,72,72], [1,3,5,5,1,1,3,5,5]))
    assert last=={'R':(470,72),'L':(470,48)}

def check(item):
    slug=item['id']
    page=(DOCS/(slug+'.html')).read_text('utf8')
    raw,bank=page.split('const score=',1)[1].split(';\n',1)[0].split(', bank=')
    data=json.loads(raw)
    bank=json.loads(bank)
    notes=data['notes']
    assert all(data['meta'][k]==v for k,v in item.items())
    assert all(min(abs(k-int(n)) for n in bank)<=4 for row in notes for k in row[4])
    assert all(len(base64.b64decode(s,validate=True))>22050 for s in bank.values())
    embedded=json.loads(page.split('const embeddedPDF=',1)[1].split(';\n',1)[0])
    assert (PDF/item['pdf']).read_bytes()==(DOCS/(slug+'.pdf')).read_bytes()==base64.b64decode(embedded)
    bars=data['staff']['bars']
    assert len(bars)==len(data['grid'])==len(data['guide'])==item['length']
    assert [k for lo,hi,_ in data['sections'] for k in range(lo,hi+1)]==list(range(1,len(bars)+1))
    seen=[]
    for b,(_,rh,lh) in enumerate(bars):
        for h,(hits,beams) in zip('RL',[rh,lh]):
            t=0
            for pos,d,i,form in hits:
                assert pos==t
                t+=d
                if i<0:
                    continue
                q,dur,ring,hand,keys,fingers,*_=notes[i]
                assert q==b*item['meter']+pos and d==dur and hand==h and ring>0
                heads=sum(p[0] in ('E0A2','E0A3','E0A4') for p in data['staff']['forms'][form])
                assert heads==len(keys)==len(fingers) and all(1<=n<=5 for n in fingers)
                seen.append(i)
            assert t==item['meter']
    assert sorted(seen)==list(range(len(notes)))
    if data['meta']['source']!='piece':
        check_exports(data)
    assert (DOCS/item['audio']).stat().st_size>10000
    print(slug, len(bars),'bars,',len(notes),'attacks,',sum(len(n[4]) for n in notes),'pitches OK')

if __name__=='__main__':
    for script in ('catalog.js','library.js'):
        subprocess.run(['node','--check',str(DOCS/script)],check=True)
    catalog=json.loads((DOCS/'catalog.js').read_text('utf8').split('const songs = ')[1].rstrip(';\n'))
    source=json.loads((ROOT/'library/catalog.json').read_text('utf8'))
    for song,meta in zip(catalog,source,strict=True):
        assert all(v==song[k] for k,v in meta.items() if k in song)
        check(song)
