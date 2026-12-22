# 我的钢琴谱库 · [Yoloscope](https://yoloscope.github.io/)

## [打开谱库](https://yoloscope.github.io/piano-library/)

平板、电脑和手机都能用。直接收藏上面的网址或扫码，电脑关机后仍可打开。可按歌名、电影名或作者搜索，点封面试听全曲，点爱心收藏。

[<img src="./docs/practice-qr.png" width="156" height="156" alt="扫码打开钢琴谱库">](https://yoloscope.github.io/piano-library/)

| 曲目 | 弹法 | 练习起点 | 跟弹 | 琴谱 | 试听 |
| --- | --- | --- | --- | --- | --- |
| Another Day of Sun · 白键入门版 | C 大调独奏，118 小节 | 第 1 小节，右手 48 拍 | [分五步练](https://yoloscope.github.io/piano-library/another-day-of-sun-easy.html) | [10 页 PDF](https://yoloscope.github.io/piano-library/another-day-of-sun-easy.pdf) | [MP3](https://yoloscope.github.io/piano-library/another-day-of-sun-easy.mp3) |
| Another Day of Sun · 爱乐之城 | 进阶独奏，118 小节 | 第 1–2 小节，右手 54 拍 | [开始练习](https://yoloscope.github.io/piano-library/another-day-of-sun.html) | [11 页 PDF](https://yoloscope.github.io/piano-library/another-day-of-sun.pdf) | [MP3](https://yoloscope.github.io/piano-library/another-day-of-sun.mp3) |
| 巴拉莱卡 · 门尼 | 入门弹唱伴奏，109 小节 | 第 9–12 小节，60 拍 | [开始练习](https://yoloscope.github.io/piano-library/balalaika.html) | [16 页 PDF](https://yoloscope.github.io/piano-library/balalaika.pdf) | [MP3](https://yoloscope.github.io/piano-library/balalaika.mp3) |

## 第一次跟弹

- **Another Day of Sun 白键入门版**　想先听全曲就点「整首示范」。点「① 右手」回到第一小节，用拇指、中指、小指依次弹 F4、A4、C5。第 3 拍开头空一小格，再弹 F4。点「② 左手」，中指只弹一次 F3，按两拍、松两拍。接着合手、连弹两小节、四小节。PDF 第 2 页有手位图和节奏拆解。全曲分 17 段，先用 48 拍练，弹稳后逐步加到 96 拍。
- **Another Day of Sun 进阶版**　点「整首示范」可以听双手演奏。回到起步练习，找到中央 C（C4），用右手拇指、中指、小指依次弹 A♭3、C4、E♭4。第三拍开头有十六分休止。开头弹稳了再换左手，最后合手。全曲分 17 段，第 92–94 小节可单独循环练转调。
- **巴拉莱卡**　自己唱旋律，右手伴奏。用拇指、中指、小指同时按下 A4、C5、E5，轻弹四次。手形不变，向右挪一个白键，弹 B4、D5、F5。第 16 小节再加入左手。
- **看谱与落键**　金色为右手，青色为左手。音块到琴键时按，灯灭时松开。两手都从拇指到小指依次编号 1 到 5，指法可按手型调整。点五线谱跳小节，用「上一组」「下一组」逐个听音。
- **自选小节**　点播放栏的「区间」，填开始和结束小节，按需勾选「循环这段」，再点「应用区间」。例如 13 到 18 会练完整的 6 小节，13 到 13 只练第 13 小节。也可直接选当前小节、从当前位置练 4 小节或选整首。专注模式里也能修改。
- **拖动时间轴**　时间轴覆盖整个练习区间。点按或拖动可定位到小节里的任意一拍，五线谱、歌词和亮键会一起更新。播放中拖动，松手直接续播。暂停时拖动，松手仍然暂停。练 1 小节时每拍一个刻度，练 2–16 小节时每小节一个刻度。选中时间轴后，方向键移动一拍，Page Up 和 Page Down 移动一小节，Home 和 End 到达区间两端。
- **平板练习**　横竖屏都显示双手五线谱。「预看」可调落键区的可见小节数，「专注」腾出更多空间。收藏、段落、速度、手别和进度保存在当前设备的当前浏览器里，从谱库点「继续练习」回到上次的小节。
- **歌词与离线使用**　歌词联网从 [LRCLIB](https://lrclib.net/) 加载，可在「设置」中校准或导入个人的 LRC、SRT、VTT 文件。每首曲目的 HTML 内置琴声和 PDF，下载后可以离线练琴。

## 巴拉莱卡原版资源

[离线网页](https://github.com/yoloscope/piano-library/releases/download/v1.0.0/balalaika-practice.html)　·　[琴谱](https://github.com/yoloscope/piano-library/releases/download/v1.0.0/balalaika-score.pdf)　·　[完整练习包](https://github.com/yoloscope/piano-library/releases/download/v1.0.0/balalaika-piano.zip)　·　[和弦与指法](https://github.com/yoloscope/piano-library/releases/download/v1.0.0/balalaika-chords.pdf)　·　[和弦小课和听辨音频](https://github.com/yoloscope/piano-library/releases/download/v1.0.0/balalaika-chords.zip)

根目录保留首版的独立网页和教学视频。若要在家庭 Wi-Fi 内临时打开旧版练习包，可在 Windows 解压后双击 `平板扫码打开.cmd`，生成 10 分钟有效的二维码。此工具使用 Python 3、Tk 和 ReportLab。

## 添加一首曲目

1. 在 [library](library/) 内新建编曲模块，参照 [another_day_of_sun.py](library/another_day_of_sun.py) 定义 `piece`。左右手单独记谱，时值以十六分音符为单位。例如 `Ab3/1 C4/3 Eb4/5` 是依次弹三个八分音符，`C4+E4+G4/135:4` 是同时按下三个键并记一拍，`-:1` 休息四分之一拍。
2. 在 [catalog.json](library/catalog.json) 添加一项，使用唯一的 `id` 和模块名 `source`，设置标题、调性、封面、起步小节、速度、分段、歌词信息与参考来源。封面可复用现有图案，或在 [docs](docs/) 新增 SVG 和对应样式。曲目顺序与目录一致。
3. 运行构建与核验。程序从同一份音符生成跟弹页、试听、琴谱、[MusicXML 和两种速度的 MIDI](琴谱源文件/)。首版《巴拉莱卡》复用原有编曲和录音。网页共用 [练习页模板](.work/practice.html)、[五线谱](.work/sheet.js)、[落键](.work/roll.js) 和 [样式](.work/tablet.css)。
4. 确认新曲发布范围和使用权，核对演奏及排版后，提交到 GitHub。Pages 从 `main` 分支的 `docs/` 发布。网站地址由 `library/score.py` 的 `SITE_URL` 指定，构建时一并生成平板二维码和 PDF 跟弹链接。

构建环境为 Windows、Python 3.11、Node.js、FFmpeg、微软雅黑和 Segoe UI。命令在仓库根目录执行。

```powershell
python -m pip install --target .work/lib verovio==6.4.1 mido==1.3.3
python -m pip install numpy scipy reportlab fonttools pymupdf pypdf pillow
python -X utf8 library/build.py
python -X utf8 library/check.py
```

只改布局且编曲与速度不变时，可用 `python -X utf8 library/build.py --reuse-audio` 复用试听音频。

## 编曲与资料

- **Another Day of Sun**　作曲 Justin Hurwitz，作词 Benj Pasek、Justin Paul。参考 [Holden Mui 声乐与钢琴谱](https://holdenmui.com/files/scores/arrangements/anotherdayofsun.pdf)和 [Faber 合唱谱样张](https://faber-product-media.s3.amazonaws.com/fc7c0ae6-3a1b-4986-b9a4-d85e382714e6)。进阶版保留主题、切分节奏和升调，低音、和弦配置、舞段和过门经过重编。白键入门版沿用进阶版的分段，统一到 C 大调，保留开场节奏，简化旋律和低音。两版的练习进度分开保存，歌词按原曲的拍数定位。
- **巴拉莱卡**　门尼词曲及原唱。[原曲](https://www.youtube.com/watch?v=fh0Dpb4c_xQ) · [濮宇弹唱谱](https://www.qupu100.com/jitapudq/19346.html) · [Sunnic 分谱](https://musescore.com/user/72934324/scores/32151089)。初学版简化了节奏和装饰音。
- **声音与排版**　钢琴采样来自 Alexander Holm 的 [Salamander Grand Piano v3](https://sfzinstruments.github.io/pianos/salamander/)，经 Tone.js 分发，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 使用。练习音频经过裁剪、移调和混音。双手五线谱由 Verovio 排版。采样许可仅适用于采样，歌曲及参考谱的权利归各自权利人。
