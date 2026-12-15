"""Assemble the personal study pack with no downloaded recordings, lyrics or web score images."""
from piece import *
import re,base64,zipfile,hashlib,subprocess as sp
import mido
from pypdf import PdfReader
from perform import FAST,SLOW,SHORT,AUDIO
from notation import XML,test
from layout import cell,points
import numpy as np
PDFPATH=PDF/'巴拉莱卡-钢琴跟弹谱.pdf'
HTML=OUT/'巴拉莱卡-跟弹练习.html'
files=[HTML,OUT/(SHORT+'.mp4'),OUT/(SLOW+'.mp4'),OUT/(FAST+'.mp4'),OUT/AUDIO,OUT/'01-钢琴伴奏-第9至12小节.mp3',OUT/'02-听一遍再跟弹-每分钟60拍.mp3',PDFPATH,XML,SCORES/'巴拉莱卡-慢练.mid',SCORES/'巴拉莱卡-钢琴伴奏.mid']
helpers=[OUT/'平板扫码打开.cmd',OUT/'tablet'/'connect.py']
assert all(f.is_file() for f in files+helpers)
data=HTML.read_text('utf8')
inline=re.search(r'const embeddedPDF="([A-Za-z0-9+/=]+)"',data)
assert base64.b64decode(inline[1])==PDFPATH.read_bytes()
assert len(PdfReader(str(PDFPATH)).pages)==16
assert '<iframe' not in data and data.count('fetch(')==1
page_data=json.loads(re.search(r'const score=(.*?), bank=',data)[1])
assert [e.serial() for e in E]==page_data['notes']
assert len(page_data['grid'])==109
assert len(page_data['staff']['bars'])==109
assert sorted(i for m in page_data['staff']['bars'] for seq,beams in m[1:] for off,d,i,form in seq if i>=0)==list(range(len(E)))
assert sum(len(t[4]) for t in page_data['notes'])==755
js=re.search(r'<script>([\s\S]*?)</script>',data)[1]
sp.run(['node','--check','-'],input=js.encode('utf8'),check=True)
sp.run(['node',str(HOME/'check_tablet.cjs')],check=True)
test(XML.read_text('utf8'),True)
for mpath in files[-2:]:
    mf=mido.MidiFile(mpath)
    n=[]
    for i,tr in enumerate(mf.tracks):
        at=0
        for msg in tr:
            at+=msg.time
            if msg.type=='note_on' and msg.velocity:n.append((i,at,msg.note))
    assert sorted(n)==sorted((1 if e.hand=='R' else 2,round(e.beat*960),k) for e in E for k in e.notes)
for x,expect in zip(files[1:7],[99.067,369.067,228.1,224.63,9,40.72]):
    dur=float(sp.check_output(['ffprobe','-v','quiet','-of','csv=p=0','-show_entries','format=duration',str(x)]))
    print(x.name,round(dur,3))
    assert abs(dur-expect)<.2
info="""巴拉莱卡　|　门尼　|　钢琴弹唱简编

先完整解压。电脑上用浏览器打开“巴拉莱卡-跟弹练习.html”。
点“整首示范”先听一遍，或直接练默认的第 9 到 12 小节。

用平板练习
方法一　只把“巴拉莱卡-跟弹练习.html”传到平板，用可运行网页的浏览器打开。
琴声、指法、双手五线谱和可下载的 PDF 已放在这一个文件里。只显示预览时可用方法二。
方法二　让电脑和平板连上同一个可信的家庭 Wi-Fi，在这台 Windows 电脑上双击“平板扫码打开.cmd”。
选中当前网络，点“生成临时二维码”，用平板相机扫码，在浏览器里打开。
链接只提供这一个页面，有效期为 10 分钟。平板加载完毕，就可以在电脑上点“停止连接”或关闭窗口。
关掉连接后，已经打开的页面仍可练习。如果平板刷新或重开页面，需要重新扫码。
如果网络不允许设备互访，请用方法一。电脑上的 127.0.0.1 地址只适用于电脑本身。
扫码工具使用电脑上的 Python 3、Tk 和 ReportLab。请保留 tablet 文件夹和启动文件的相对位置。

跟着五线谱练
横屏、竖屏都显示同步五线谱，点某个小节就可以从那里练。上行是右手，下行是左手。
金色音块用右手，青色用左手。碰到琴键就按，灯灭就松手。手指从拇指到小指依次是 1 至 5。
“预看”按屏幕高度自动调整，可以手动改成 1 至 12 小节。靠近琴键时音块会展开。
点“专注”可以腾出更多空间，再点“恢复”调速度和段落。左侧 ↺ 表示回到循环段首。
歌词由 LRCLIB 在线提供。没有网络时仍可看谱和练琴，也能在“设置”里导入自己的 LRC、SRT 或 VTT。

第一天只学两个手位
回到入门四小节，选 60 拍。左手休息，右手用拇指、中指和小指。
在 A4、C5、E5 同时轻弹四下，向右移一个白键，在 B4、D5、F5 弹四下。
回到第一组四下，最后第二组两下、第一组两下。每小节四拍，弹完就松手。
如果手指来不及，先只用拇指弹 A 和 B，再加另外两根手指。
连续三遍不多停一拍，就勾选“只听节拍”自己弹。接着练 13 到 16 小节。

找视频和琴谱
第一课 MP4 先教找键，再做四轮练习。0:44 开始合起三根手指，1:04 轮到你弹。
慢练 MP4 全程 72 拍。0:30 是第 9 小节，0:56 左手第一次按 E3，3:10 开始第一遍副歌。
全曲 MP4 按原曲的速度变化编排，有四拍预备。MP4 不含歌词，唱词提示在跟弹页里。
完整钢琴伴奏 MP3 没有预备拍和节拍器，适合熟练后跟唱。
output/pdf 文件夹中有 16 页跟弹谱。第 1 页是手位图，第 2 页可按段落查时间。
第 3 至 9 页是键位谱，第 10 至 16 页是同一伴奏的五线谱。
琴谱源文件夹里的 MusicXML 可用 MuseScore 打开，也可以把 MIDI 导入练琴软件。

本版给唱歌留出主旋律，鼓点、密集节奏和装饰音已简化。指法供练习参考。
原唱、词曲为门尼。和声与段落参考濮宇弹唱谱，前段参考 Sunnic 分谱。
原曲 https://www.youtube.com/watch?v=fh0Dpb4c_xQ
弹唱谱 https://www.qupu100.com/jitapudq/19346.html
分谱 https://musescore.com/user/72934324/scores/32151089
同步歌词服务 https://lrclib.net/docs
钢琴采样由 Alexander Holm 制作，经 Tone.js 分发，已剪裁、移调及混音。
Salamander Grand Piano v3 https://sfzinstruments.github.io/pianos/salamander/
CC BY 3.0 https://creativecommons.org/licenses/by/3.0/
"""
zfile=OUT/'巴拉莱卡-完整练习包.zip'
with zipfile.ZipFile(zfile,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
    z.writestr('巴拉莱卡/从这里开始.txt',info.replace('\n','\r\n').encode('utf-8-sig'))
    for f in files+helpers:
        z.write(f,'巴拉莱卡/'+f.relative_to(OUT).as_posix(),compress_type=zipfile.ZIP_STORED if f.suffix in ('.mp4','.mp3') else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(zfile) as z:
    assert z.testzip() is None and len(z.namelist())==len(files)+len(helpers)+1
    for f in files+helpers:
        assert z.read('巴拉莱卡/'+f.relative_to(OUT).as_posix())==f.read_bytes()
    print('Archive checked:',len(z.namelist()),'files,',zfile.stat().st_size,'bytes')

