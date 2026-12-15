from layout import *
import webstaff
import sound,numpy as np,base64
from scipy.signal import resample_poly
def pack():
    samples={}
    for m in sorted(set(k for e in E for k in e.notes)):
        key=HOME/'piano'/f'key{m}.pcm'
        if not key.exists():
            wave=resample_poly(sound.note(m).mean(axis=1),1,2)[:int(3.75*22050)]
            wave[-2200:]*=np.linspace(1,0,2200)
            pcm=np.clip(np.round(wave*32767),-32767,32767).astype('<i2')
            key.write_bytes(pcm.tobytes())
        samples[m]=base64.b64encode(key.read_bytes()).decode()
    return samples
def js(o):return json.dumps(o,separators=(',',':'),ensure_ascii=False)
if __name__=='__main__':
    sample=pack()
    code=(HOME/'practice.html').read_text('utf8')
    for tag,name in [('TABLET_CSS','tablet.css'),('SHEET_JS','sheet.js'),('ROLL_JS','roll.js')]:
        assert code.count('/*'+tag+'*/')==1
        code=code.replace('/*'+tag+'*/',(HOME/name).read_text('utf8'))
    data={'notes':[e.serial() for e in E],'staff':webstaff.export(),
          'sections':[[s.a,s.b,s.name] for s in SECS],
          'guide':[desc(b) if b!=1 else '右手拇指先弹 A4，再让 1、3、5 指同时按下。' for b in range(1,110)],
          'grid':[[[[written(z) for z in cell(b,h,k)] for h in ('R','L')] for k in range(4)] for b in range(1,110)]}
    code=code.replace('/*SCORE*/null',js(data)).replace('/*SOUND*/null',js(sample))
    code=code.replace('/*PDF*/null',js(base64.b64encode((PDF/'巴拉莱卡-钢琴跟弹谱.pdf').read_bytes()).decode()))
    assert '/*SCORE*/' not in code and '/*SOUND*/' not in code and '/*PDF*/' not in code
    out=OUT/'巴拉莱卡-跟弹练习.html'
    out.write_text(code,'utf8')
    print('Packed',len(sample),'keys, bytes',out.stat().st_size)

