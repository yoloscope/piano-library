# 巴拉莱卡 · 钢琴伴奏跟弹

## [打开在线跟弹页](https://zhaohe33.github.io/balalaika-piano/)

手机、平板和电脑都可以直接打开。无需登录或安装，点「播放」听四拍后开始。

[<img src="./docs/practice-qr.png" width="166" height="166" alt="用平板相机扫描，直接进入公开跟弹页">](https://zhaohe33.github.io/balalaika-piano/)

门尼《巴拉莱卡》的初学弹唱伴奏，全曲 109 小节。右手弹和弦，左手弹低音，主旋律留给自己唱。

[下载离线网页](https://github.com/zhaohe33/balalaika-piano/releases/latest/download/balalaika-practice.html)　·　[下载 16 页琴谱](https://github.com/zhaohe33/balalaika-piano/releases/latest/download/balalaika-score.pdf)　·　[下载完整练习包](https://github.com/zhaohe33/balalaika-piano/releases/latest/download/balalaika-piano.zip)

[看懂和弦与指法](https://github.com/zhaohe33/balalaika-piano/releases/latest/download/balalaika-chords.pdf)　·　[和弦小课及三段听辨音频](https://github.com/zhaohe33/balalaika-piano/releases/latest/download/balalaika-chords.zip)

## 第一次跟弹

1. [进入跟弹页](https://zhaohe33.github.io/balalaika-piano/)，点「整首示范」听一遍，再选「入门 · 9-12 小节」和每分钟 60 拍。
2. 先用右手拇指、中指、小指同时按下 A4、C5、E5，轻弹四次。手形不变，向右挪一个白键，弹 B4、D5、F5。左手先休息。
3. 金色代表右手，青色代表左手。音块碰到琴键时按，灯灭时松开。圆圈里的 1 到 5 分别对应拇指到小指。
4. 点击五线谱跳到想练的小节。用「上一组」「下一组」逐个听和弦，熟悉后打开「只听节拍」自己弹。

## 在平板上练

用平板相机扫上方二维码，或在浏览器中收藏[公开网址](https://zhaohe33.github.io/balalaika-piano/)。电脑可以关机。横屏、竖屏都能显示双手五线谱。选「预看」调整可见小节数。竖屏时点「专注」能腾出更多空间，点「恢复」找回速度和段落选项。

如果平板只能预览本地 HTML，可以在 Windows 电脑上解压完整练习包，保留文件夹结构。让电脑和平板连到同一个可信的家庭 Wi-Fi，双击 `平板扫码打开.cmd`，点「生成临时二维码」，用平板扫码打开。

扫码工具用到 Python 3、Tk 和 ReportLab。它只临时提供练习页，链接 10 分钟后失效。等页面加载完就可以关闭电脑上的扫码窗口，刷新平板页面前需重新扫码。

## 文件与源码

| 内容 | 位置 |
| --- | --- |
| 单文件跟弹页，含琴声和 PDF | [巴拉莱卡-跟弹练习.html](巴拉莱卡-跟弹练习.html) |
| 纸质琴谱和键位对照 | [钢琴跟弹谱](output/pdf/巴拉莱卡-钢琴跟弹谱.pdf) |
| 可编辑乐谱与两版 MIDI | [琴谱源文件](琴谱源文件/) |
| 第一课、慢练、全曲示范 | 根目录的 3 个 MP4 和 3 个 MP3 |
| 全曲音符、指法和节奏 | [.work/piece.py](.work/piece.py) |
| 页面模板、五线谱、落键和样式 | [.work/practice.html](.work/practice.html)、[sheet.js](.work/sheet.js)、[roll.js](.work/roll.js)、[tablet.css](.work/tablet.css) |
| 电脑到平板的临时连接 | [tablet/connect.py](tablet/connect.py) |

下载单文件版后，琴声和五线谱可以离线使用。同步歌词按需从 [LRCLIB](https://lrclib.net/) 加载，也可以在「设置」中导入个人的 LRC、SRT 或 VTT 文件。

## 重新生成网页

制作环境为 Windows 和 Python 3.11。以下命令在仓库根目录执行，需能在命令行使用 FFmpeg 和 Node.js。生成网页会使用仓库中的 PDF 和钢琴采样。

```powershell
python -m pip install --target .work/lib verovio==6.4.1 mido==1.3.3
python -m pip install numpy scipy
python -X utf8 .work/pack.py
node .work/check_tablet.cjs
Copy-Item -LiteralPath '巴拉莱卡-跟弹练习.html' -Destination 'docs/index.html'
```

在线页由 GitHub Pages 从 `main` 分支的 `docs/` 目录发布。更新前确认测试通过，再提交与推送。

PDF 及视频生成脚本还会用到微软雅黑、Segoe UI、ReportLab、FontTools、PyMuPDF、pypdf、Pillow 和 FFprobe。运行 `.work/deliver.py` 可核对成品并重新打包。

## 音乐与采样

词曲及原唱为门尼。[原曲](https://www.youtube.com/watch?v=fh0Dpb4c_xQ) · [濮宇弹唱谱](https://www.qupu100.com/jitapudq/19346.html) · [Sunnic 分谱](https://musescore.com/user/72934324/scores/32151089)。为了方便初学合手，简化了节奏和装饰音。指法可按手型调整。

钢琴采样来自 Alexander Holm 的 [Salamander Grand Piano v3](https://sfzinstruments.github.io/pianos/salamander/)，经 Tone.js 分发，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 使用。练习音频经过裁剪、移调和混音。双手五线谱由 Verovio 排版。
