from perform import *
from layout import *
import cv2
import subprocess as sp
cv2.setNumThreads(2)
def verify_file(mode):
    p=Performance(mode)
    a=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(p.mp4)]))
    video=next(s for s in a['streams'] if s['codec_type']=='video')
    audio=next(s for s in a['streams'] if s['codec_type']=='audio')
    assert video['width']==1920 and video['height']==1080 and video['codec_name']=='h264' and audio['codec_name']=='aac'
    assert int(video['nb_frames'])==p.frames and float(video['start_time'])==0 and abs(float(audio['duration'])-p.duration)<.04
    assert len(a['chapters'])==len(p.chapters)
    assert all(abs(float(c['start_time'])-d[0])<.003 for c,d in zip(a['chapters'],p.chapters))
    print(mode,video['nb_frames'],'frames,',video['duration'],'s,',len(a['chapters']),'chapters',flush=True)
    # Check attack and release on every key on every rendered frame, including silent practice.
    white,u,cen=piano_positions(48,1824,60 if p.lesson else 48)
    ns=sorted(set(white + ([68] if not p.lesson else [])))
    xy=[(int(cen[m])+16,766) if isblack(m) else (int(cen[m])+28,912) for m in ns]
    yy=np.array([q[1] for q in xy]);xx=np.array([q[0] for q in xy])
    want=np.zeros((p.frames,len(ns)),dtype=np.int8)
    for c in p.cues:
        for m in c.e.notes:want[math.ceil(c.t*FPS-1e-6):math.ceil(c.end*FPS-1e-6),ns.index(m)]=1 if c.e.hand=='R' else 2
    cap=cv2.VideoCapture(str(p.mp4))
    got=np.zeros_like(want);n=0
    # Compare the high-contrast finger glyphs to independently drawn numeral templates.
    from video import font
    from PIL import Image,ImageDraw
    slots={};checked=0
    for c in p.cues:
        t=round((c.t+c.end)*FPS*.5)
        for m,f in zip(c.e.notes,c.e.fingers):
            slots.setdefault(t,[]).append((m,f))
    numerals={}
    for sz in (26,28):
        for j in range(1,6):
            template=Image.new('L',(30,30))
            ft=font(sz,2);l,b,r,u=ft.getbbox(str(j))
            ImageDraw.Draw(template).text((round(15-(l+r)/2),round(15-(b+u)/2)),str(j),255,font=ft)
            numerals[sz,j]=np.array(template)>127
    while True:
        ok,im=cap.read()
        if not ok:break
        vals=im[yy,xx].astype(int)
        got[n]=(vals[:,2]-vals[:,0]>58)+2*(vals[:,1]-vals[:,2]>51)
        if n in slots:
            for m,f in slots[n]:
                y=797 if isblack(m) else 910
                sz=26 if isblack(m) else 28
                key=int(cen[m])
                digit=im[y-15:y+15,key-15:key+15,1]>140
                distances=[np.count_nonzero(digit!=numerals[sz,k]) for k in range(1,6)]
                assert np.argmin(distances)+1==f,(mode,n,m,f,distances)
                checked+=1
        n+=1
    cap.release()
    assert n==p.frames
    bad=np.argwhere(got!=want)
    print('frames',n,'keys',len(ns),'mismatches',len(bad),[(int(t),ns[k],int(got[t,k]),int(want[t,k])) for t,k in bad[:16]],flush=True)
    assert not len(bad)
    print('Finger glyphs checked:',checked,flush=True)
    data=sp.check_output(['ffmpeg','-loglevel','error','-i',str(p.mp4),'-ac','1','-ar','16000','-f','f32le','-'])
    x=np.frombuffer(data,np.float32)
    assert np.max(abs(x))<1.0
    if p.lesson:
        for pp in p.parts:
            if pp.title=='换你弹' and pp.bar==9:
                # 85 ms click + 167 ms room tail. Test the clear part of each beat.
                assert all(np.std(x[round((pp.start+i+.30)*16000):round((pp.start+i+.85)*16000)])<.0001 for i in range(16))
    else:
        count=[round(t*16000) for t,down,soft in p.ticks[:4]]
        for i in count:
            # AAC may have sub-millisecond pre-echo. Check onset, as well as the preceding quiet interval.
            assert np.max(abs(x[i-480:i-80]))<.002
            assert abs(np.argmax(abs(x[i-480:i+480])>.04)-480)<=2
            assert np.max(abs(x[i:i+480]))>.05
    print('Sound and lighting OK. Peak',round(np.max(abs(x)).item(),3),flush=True)
if __name__=='__main__':
    for name in sys.argv[1:]:verify_file(name)

