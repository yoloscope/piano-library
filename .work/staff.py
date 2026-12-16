"""Vector embedding of the engraved grand staff. Preserve exact music outlines at any zoom."""
from notation import *
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from reportlab.lib.colors import HexColor
class PathPen(BasePen):
    def __init__(self,canvas):
        BasePen.__init__(self,None);self.path=canvas.beginPath()
    def _moveTo(self,p):self.path.moveTo(*p)
    def _lineTo(self,p):self.path.lineTo(*p)
    def _curveToOne(self,a,b,c):self.path.curveTo(*a,*b,*c)
    def _closePath(self):self.path.close()
    def _endPath(self):pass
def coords(s):
    return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',s)]
def draw_system(c,svg,dx,dy,mul,ht):
    """Place a Verovio system on a ReportLab canvas, without rasterization."""
    g=svg.find('.//g[@class="system"]')
    refs={'#'+el.get('id'):el for el in svg.find('defs').findall('g')}
    c.saveState()
    c.translate(dx,ht-dy);c.scale(mul,-mul)
    c.setFillColor(HexColor('#152431'));c.setStrokeColor(HexColor('#152431'))
    c.setLineJoin(1);c.setLineCap(0);c.setLineWidth(1)
    def draw(el):
        tag=el.tag
        cls=el.get('class','')
        if 'placeholder' in cls or 'mNum' in cls or tag in ['text','tspan']:return
        tf=el.get('transform')
        if tf:
            c.saveState()
            for t,args in re.findall(r'(\w+)\(([^)]+)\)',tf):
                assert t in ('translate','scale')
                if t=='scale':c.scale(*coords(args))
                else:c.translate(*coords(args))
        if tag=='g':
            for z in el:draw(z)
        elif tag=='path':
            stroke=float(el.get('stroke-width',0))
            pen=PathPen(c);parse_path(el.get('d'),pen)
            if stroke:c.setLineWidth(stroke)
            c.drawPath(pen.path,stroke=int(bool(stroke)),fill=int(not stroke or 'C' in el.get('d')),fillMode=1)
        elif tag=='ellipse':
            cx,cy,rx,ry=(float(el.get(k)) for k in ('cx','cy','rx','ry'))
            c.ellipse(cx-rx,cy-ry,cx+rx,cy+ry,stroke=0,fill=1)
        elif tag=='use':
            target=el.get('{http://www.w3.org/1999/xlink}href')
            draw(refs[target])
        elif tag=='polygon':
            pts=coords(el.get('points'))
            path=c.beginPath();path.moveTo(*pts[:2])
            for j in range(2,len(pts),2):path.lineTo(*pts[j:j+2])
            path.close();c.drawPath(path,stroke=0,fill=1)
        else:raise RuntimeError(tag)
        if tf:c.restoreState()
    draw(g);c.restoreState()

def render_staff(c,ix,x,top,w,ht):
    svg=ET.parse(TMP/f'staff{ix:02}.svg').getroot()
    for e in svg.iter():e.tag=e.tag.split('}')[-1]
    g=svg.find('.//g[@class="system"]')
    mul=w/20680;dx=x+360*mul;dy=top+440*mul
    draw_system(c,svg,dx,dy,mul,ht)
    bars=[]
    total=0
    for b,m in enumerate(g.findall('g[@class="measure"]'),SYSTEMS[ix][0]):
        staves=m.findall('g[@class="staff"]')
        left,_,right,_=coords(staves[0].find('path').get('d'))
        pos={}
        for hand,s in zip('RL',staves):
            heads=s.findall('.//g[@class="notehead"]/use')
            xs=[coords(v.get('transform'))[0] for v in heads]
            total+=len(heads)
            xs=sorted(set(xs))
            assert len(xs)==len(BARS[b][hand]),(ix,b,hand,xs,BARS[b][hand])
            pos[hand]=[(dx+(xx+105)*mul,e) for xx,e in zip(xs,BARS[b][hand])]
        bars.append((b,dx+left*mul,dx+right*mul,pos))
    assert total==sum(len(e.notes) for e in E if SYSTEMS[ix][0]<=e.bar<=SYSTEMS[ix][1])
    return bars
if __name__=='__main__':
    from reportlab.pdfgen import canvas
    c=canvas.Canvas(str(TMP/'notecheck.pdf'),pagesize=(595,841))
    for i in range(len(SYSTEMS)):
        bars=render_staff(c,i,34,30+(i%6)*130,527,841)
        if i==0:print([(b,round(l),round(r)) for b,l,r,pos in bars])
        if i%6==5:c.showPage()
    c.save()

