from piece import *
from functools import lru_cache
def isblack(n): return (n%12) in (1,3,6,8,10)
def points(v):
    return v.notes if isinstance(v,Event) else ()
@lru_cache(None)
def cell(b,hand,col):
    pair=[]
    for t in (col,col+.5):
        e=next((e for e in BARS[b][hand] if e.pos<=t<e.pos+e.dur),None)
        pair.append('休' if e is None else '延' if e.pos<t else e)
    a,z=pair
    if (a==z) or (isinstance(a,Event) and z=='延'):return (a,)
    return a,z
def written(v,octv=True):
    if isinstance(v,Event):return pretty(v.notes,octv)
    return v
def clock_down(sec):
    sec=int(max(0,sec));return f'{sec//60}:{sec%60:02d}'
def piano_positions(x,width,lowest=48,highest=79):
    white=[k for k in range(lowest,highest+1) if not isblack(k)]
    unit=width/len(white)
    centers={m:x+(i+.5)*unit for i,m in enumerate(white)}
    for m in range(lowest,highest+1):
        if isblack(m): centers[m]=centers[m-1]+unit/2
    return white,unit,centers
if __name__=='__main__':
    for b in range(1,110):
        for h in 'RL':
            read=[val for k in range(4) for val in cell(b,h,k) if points(val)]
            assert read==BARS[b][h]
    print('All 872 beat cells checked.')

