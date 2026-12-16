"""Another Day of Sun · a two-hand concert study. Sounding key, entirely written out.
The melody is on top. Bass lines, comping, fills, register, voicing and fingering
are for this player. No vocal audio, lyrics or third-party score is bundled.
"""
from score import Piece

SECTIONS = [
    (1,4,'钢琴引子','第 3 拍先空四分之一拍，再接两个短音。'),
    (5,8,'人声进入','右手沿用开头的节奏，左手在弱拍轻轻回应。'),
    (9,16,'主歌 A','最高音唱出来，左手连走八分音符，落指比右手轻。'),
    (17,24,'主歌 B','旋律回到原位。留出手腕移动的时间，再接句尾的跑句。'),
    (25,32,'预副歌一','听清每句末尾提前进入的音，先练左手再合手。'),
    (33,36,'副歌开头','把右手和弦最上面的音弹清楚，低音保持均匀。'),
    (37,44,'副歌问答','长音数满，两下十六分音符要轻。留意下一句弱起。'),
    (45,52,'主歌 C','左手改变走向，右手仍以第一段的旋律为主。'),
    (53,60,'预副歌二','留住切分重音，别让右手跟着左手一起加速。'),
    (61,72,'副歌再现','低音与反拍分开练。第 72 小节留出进舞段的空间。'),
    (73,80,'舞段 A','先弹每拍第一个音，再补弱拍和中间的十六分音符。'),
    (81,88,'舞段 B','右手短和弦保持放松，手腕带着手指横向移动。'),
    (89,92,'留白与转调','休止时继续数拍。第 92 小节第 2 拍后半准备新调。'),
    (93,100,'升调合唱','换到 E 大调，升 F、C、G、D。先认四个黑键。'),
    (101,107,'合唱收束','用右手最上方的音接住旋律，四拍稳住后再提速。'),
    (108,115,'器乐尾奏','开头的节奏升高半音，八度和弦弹完立刻放松。'),
    (116,118,'最后三小节','留白时手别离开键盘，等最后的上行音阶。'),
]
piece = Piece(4,118,126,[(1,-3),(93,4)],SECTIONS)
put = piece.add

# Signature attack cell. Indices in sixteenths: 0 2 4 6 7 / 9 10 12 14.
def riff(a,b,c,d,e,f,g,h,i):
    return f'>{a} {b} {c} .{d}:1 .{e}:1 -:1 .{f}:1 {g} >{h} .{i}'

a = riff('Ab3/1','C4/3','Eb4/5','Eb4/5','Ab3/1','Ab3/1','C4/3','Eb4/5','Eb4/5')
b = riff('Ab3/1','D4/3','F4/4','F4/4','Bb3/1','D4/2','F4/3','Bb4/5','Ab4/4')
c = riff('G4/5','Eb4/3','C4/1','C4/1','G4/5','G4/5','Eb4/3','C4/1','C4/1')
d = riff('D4/5','Bb3/3','G3/1','G3/1','D4/5','D4/5','Bb3/3','G3/1','G3/1')
put(1,'Abmaj7',a,'>Ab2/5 Eb3/2 .G3/1:1 .Eb3/2:1 C3/3 - Ab2/5 .Eb3+G3/21 -',
    .91,'拇指找中央 C 左边的降 A，接中指 C4、小指降 E。')
put(2,'Bb7',b,'>Bb2/5 F3/2 .Ab3/1 F3/2:1 D3/3:1 -:1 D3/3:1 F3/2 .Ab3/1 F3/2',
    .96,'前两拍第一个音是降 A，第二拍的最后一个音换成降 B。')
put(3,'Cm7',c,'>C3/5 G3/2 .Bb3/1 G3/2:1 Eb3/4:1 -:1 C3/5:1 G3/2 .Bb3/1 G3/2',.95)
put(4,'Gm7',d,'>G2/5 D3/2 F3/1:1 D3/2:1 Bb2/3 .G2/5 Bb2/3 C3/2 D3/1',.95)
put(5,'Abmaj7',a,'>Ab2+Eb3/52 - .G3/1 Eb3/2 C3/3 Eb3/2 .G3/1 .Ab2/5',.86)
put(6,'Bb13',b.replace('Ab3/1','Bb3/1'),'>Bb2/5 .D3+Ab3/31 F3/2 .D3+Ab3/31 Bb2/5 F3/2 Ab3/1 F3/2',.88)
put(7,'Ebmaj7',riff('G4/5','Eb4/3','Bb3/1','Bb3/1','G4/5','G4/5','Eb4/3','Bb3/1','Bb3/1'),
    '>Eb2/5 Bb2/2 .D3/1 G2/3 Bb2/2 D3/1 Bb2/2 Eb2/5',.93)
put(8,'Gm7','>D4/5 Bb3/3 G3/1:3 -:1 Bb3/2:1 C4/1:1 D4/2:1 Eb4/3:1 F4/4:1 G4/5:1 Eb4/2',
    'G2/5 Bb2/3 D3/2 F3/1 G2/5 .D3+F3/21 - C3/2',.94,'第 3 拍开始上行，右手拇指穿到降 B 下方弹 C4，句末弱起。')

# Sung statements and an independently moving bass. In each later statement
# the top line is reinforced, or answered during the breathing space.
verse = [
  ('Fm9','>C4+F4/13 Eb4/2:1 ~F4/3:3 Ab4/5 C4/1:4 - C4/2',
   'F2/5 C3/2 Eb3/1 C3/2 Ab2/3 C3/2 Eb3/1 A2/5'),
  ('Bb13','Bb3/1 Bb3/1 D4/2 F4/3:1 >Bb4/5:3 Ab4/4 G4/3 F4/2',
   'Bb2/4 F3/1 D3/2 Bb2/3 F2/5 G2/4 Ab2/3 D3/1'),
  ('Ebmaj7','>Bb3+G4/15 F4/3 G4/4 Bb4/5:1 ~Eb4/2:4 -:3 G4/4',
   'Eb2/5 Bb2/2 D3/1 Bb2/2 G2/3 Bb2/2 D3/1 Db3/2'),
  ('C7 C7b9','G4/4 F4/3 F4/3:1 E4/1:2 Eb4/3:3 Db4/2 D4/3 C4/1',
   'C3/5 E3/3 G3/2 Bb3/1 G3/2 E3/3 C3/4 Bb2/5'),
  ('Fm9','>Ab3+F4/14 Eb4/2 F4/3 Ab4/5:1 ~C4/1:3 Eb4+G4/24 - C4/2',
   'F2/5 Ab2/3 C3/2 Eb3/1 C3/2 Ab2/3 C3/2 A2/5'),
  ('Bb13','Bb3/1 Bb3/1 D4/2 F4/3 Bb4/5:3 Ab4/4:3 G4/3',
   'Bb2/5 D3/3 F3/2 Ab3/1 F3/2 D3/3 C3/4 Bb2/5'),
  ('Ebmaj7','~Bb3+D4+G4/125:4 - .G4+Bb4/24:1 .Ab4+C5/35:1 G4+Bb4/24 F4+Ab4/13 Bb4/5 Eb4/1',
   'Eb2/5 G2/3 Bb2/3 D3/2 Eb3/1 D3/2 Bb2/3 G2/5'),
  ('Cm7','-:4 G4/5 >Bb3/1:4 Eb4/3 G4/4:1 F4/3:1 ~Eb4/2',
   'C3/5 G3/2 Bb3/1 G3/2 Eb3/3 C3/5 D3/4 E3/3'),
]
for j, (ch, r, l) in enumerate(verse):
    put(9+j,ch,r,l,.81 if j<4 else .87)
responses = [
  'F4/3 Eb4/2 F4/3 Ab4/5:1 C4/1:3 ~Eb4+Ab4/25 - C4/2',
  'Bb3/1 Bb3/1 D4/2 F4/3:1 >D4+Bb4/25:3 Ab4/4 G4/3 F4/2',
  'Bb3+G4/15 F4/3 G4/4 Bb4/5:1 ~Eb4/2:3 .G4+Bb4/35 - Eb4/1',
  'G4/4 G4/4 F4/3:1 E4/2 G4/4:3 G4/4 F4/3 Eb4/2',
  'F4/3 Eb4/2 F4/3 Ab4/5:1 >C4+F4/14:3 ~Ab3+C4/13 - C4/2',
  'Bb3/1 Bb3/1 D4/2 F4/3 D4+Bb4/25:3 Ab4/4:3 G4/3',
  '>G4+Bb4/24:4 - .D5/5:1 Bb4/3:1 G4/1 F4/2 Eb4/1 Bb4/5',
  'Eb4/2:1 D4/1:3 Eb4/2 G4/5 >Bb3/1:4 - G4/4',
]
bassB = [
  'F2/5 .C3+Eb3/21 Ab2/3 C3/2 F2/5 .Ab2+Eb3/31 F2/5 Ab2/4',
  'Bb2/5 .D3+Ab3/31 F3/2 D3/3 Bb2/1 Ab2/2 G2/3 F2/4',
  'Eb2/5 G2/3 Bb2/2 G2/3 Eb2/5 G2/3 Bb2/2 B2/1',
  'C3/5 G3/2 Bb3/1 E3/3 G3/2 E3/3 C3/5 E3/3',
  'F2/5 C3/2 Ab2/3 C3/2 Eb3/1 C3/2 Ab2/3 A2/2',
  'Bb2/5 Ab3/1 F3/2 D3/3 Bb2/5 C3/4 D3/3 F3/2',
  'Eb3/1 D3/2 C3/3 Bb2/4 G2/5 Ab2/4 Bb2/3 B2/2',
  'C3/5 G3/2 Eb3/3 C3/5 >C3/5 E3/3 G3/2 Bb3/1',
]
for j,r in enumerate(responses):
    put(17+j, verse[j][0] if j!=7 else 'Cm7 C7',r,bassB[j],.89)

build = [
  ('Abmaj7','C4/1 C4/1 D4/2:1 D4/2:3 Eb4/3 Eb4/3:1 >C4+F4/14:4 -:1',
   'Ab2/5 Eb3/2 G3/1 Eb3/2 C3/3 Ab2/5 C3/3 Eb3/2'),
  ('Bb7','C4/1 C4/1 D4/2:4 Eb4/3:1 Eb4/3:2 F4/4:4 F4/4:1',
   'Bb2/5 D3/3 F3/2 D3/3 Bb2/1 Ab2/2 G2/3 D2/4'),
  ('Cm9','C4/1 C4/1 D4/2 D4/2 Eb4/3 Eb4/3 >C4+F4/14:4',
   'C2/5 G2/2 Bb2/1 G2/2 Eb2/4 G2/2 Bb2/1 A2/2'),
  ('Gm7','- G4/4 G4/4 F4/3 ~Bb3+D4+G4/125:4 - Bb3/1',
   'G2/5 Bb2/3 D3/2 F3/1 G2/5 D3/2 F3/1 G2/5'),
  ('Abmaj7','C4/1 C4/1 D4/2 D4/2 Eb4/3 Eb4/3:1 F4/4:3 F4/4',
   'Ab2/5 C3/3 Eb3/2 G3/1 Eb3/2 C3/3 Eb3/2 G3/1'),
  ('Bb13','C4/1 C4/1 D4/2:3 Bb3/1:1 Eb4/3 Eb4/3:1 F4/4:4 F4/4:1',
   'Bb2/5 F3/2 Ab3/1 F3/2 D3/3 Bb2/1 Ab2/2 F2/4'),
  ('Ebmaj7','Eb4/3 Bb3/1 Eb4/3 Bb3/1 Eb4/3 Bb3/1:1 Eb4/3:3 F4/4',
   'Eb2/5 G2/3 Bb2/2 D3/1 Eb2/5 Bb2/2 .D3+Eb3/21 F2/5'),
  ('G7','>D4+G4/25:4 D4/2:4 C4/1:4 G3+B3/13:4',
   'G2/5 D3/2 F3/1 B2/3 G2/1 F2/2 D2/4 G2/3'),
]
for j,(ch,r,l) in enumerate(build):
    put(25+j,ch,r,l,.88+j*.018)

# Two refrains. A high-register melody stays clear of the bass;
# the answering chords enter in the rests rather than doubling every note.
chorus = [
 ('Abmaj7','>Eb4+Ab4+C5/135:4 G4+C5+Eb5/135:4 C5+Ab5/15:4 Eb5+C6/15:4',
  'Ab2/5 C3/3 Eb3/2 G3/1 C3/4 Eb3/3 G3/2 Ab3/1'),
 ('Bb13 Cm7','D5+Bb5/15 C6/5 Bb5/4 Ab5/3:1 >Bb4+G5/15:3 .C5+Eb5/13 - G5/4',
  'Bb2/5 D3/3 F3/2 Ab3/1 C3/5 Eb3/3 G3/2 Bb3/1'),
 ('Fm7 Bb7','C5+Ab5/15 Bb5/5 Ab5/4 G5/3 >Ab4+D5+F5/135:4 Eb5/2:3 G5/4:1',
  'F2/5 C3/2 Eb3/1 Ab2/3 Bb2/5 D3/3 F3/2 Ab3/1'),
 ('Ebmaj7','~Bb4+D5+G5/135:6 - G4/1 Bb4/2 Eb5/4 G5/5',
  'Eb2/5 Bb2/2 D3/1 G2/3 Eb2/5 G2/3 Bb2/2 D3/1'),
 ('Cm7','>Eb5+G5+C6/125:4 Bb4+Eb5+G5/135:4 Eb5+G5+C6/125:4 Bb4+Eb5+G5/135:4',
  'C3/5 G3/2 Bb3/1 G3/2 Eb3/3 D3/4 C3/5 G3/2'),
 ('Bb7','~D5+F5+Bb5/135:6 G5/4:1 G5/4:1 G5/4 F5/3 F5/3 G5/4',
  'Bb2/5 F3/2 Ab3/1 F3/2 D3/3 F3/2 Ab3/1 B2/5'),
 ('Cm7','>Eb5+C6/15:4 Eb5+G5/13:4 G5+C6/25:4 Bb4+G5/15:4',
  'C3/5 Eb3/3 G3/2 Eb3/3 C3/5 G3/2 Bb3/1 G3/2'),
 ('Bb13','~D5+F5+Bb5/135:6 G5/4:1 G5/4:1 G5/4 F5/3 F5/3 G5/4',
  'Bb2/5 D3/3 F3/2 Ab3/1 F3/2 D3/3 Bb2/5 B2/4'),
 ('Cm7','Eb5+G5+C6/135:4 Bb4+G5/15:4 Eb5+C6/15:4 G5/3:3 Bb5/5:1',
  'C3/5 G3/2 Bb3/1 G3/2 C3/5 Eb3/3 G3/2 Eb3/3'),
 ('Bb7','~F5+Bb5/25 G5/4 G5/4 G5/4 D5+G5/14:1 F5/3:2 F5/3:2 G5/4:3',
  'Bb2/5 D3/3 F3/2 Ab3/1 Bb2/2 Ab2/3 G2/4 F2/5'),
 ('Eb6','G5/5 >G4+Bb4+Eb5/135:6 .Bb4+Eb5+G5/135 - G4+Bb4+Eb5/135:3 -:1',
  'Eb2/5 Bb2/2 G2/3 Bb2/2 Eb2/5 G2/3 Bb2/2 D3/1'),
 ('G7','>B4+D5+G5/135 - .D5+F5/24:1 .Eb5+G5/35:1 D5+F5/24 B4+D5/13 G4/1 - Eb4/2',
  'G2/5 D3/2 F3/1 D3/2 B2/3 G2/5 Bb2/3 C3/2'),
]
for j,(ch,r,l) in enumerate(chorus):
    put(33+j,ch,r,l,1.03)

male = [
 'F4/3 Eb4/2:1 F4/3:3 Ab4/5 C4/1:4 - Bb3/1',
 'Bb3/1:1 Bb3/1:3 D4/2:1 F4/3:2 Bb4/5:3 Ab4/4 G4/3 F4/2',
 'G4/4 F4/3 G4/4 Bb4/5:1 Eb4/2:4 -:1 Eb4/2:1 G4/4:3',
 'G4/4 F4/3 F4/3:1 E4/1:1 Eb4/3:4 Db4/2 D4/3 C4/1',
 'F4/3 Eb4/2 F4/3 Ab4/5:1 Ab3+C4/13:3 G4/4 - C4/2',
 'Bb3/1 Bb3/1 D4/2 F4/3 D4+Bb4/25:3 Ab4/4:3 G4/3',
 'Bb3+Eb4+G4/135:4 - .G4/1:1 .A4/2:1 .Bb4/3:1 .B4/4:1 C5/5 G4/2 Bb4/5',
 'Eb4/2 D4/1 Eb4/2 G4/5:1 Bb3/1:3 D4+G4/25 - C4/2',
]
for j,r in enumerate(male):
    put(45+j,verse[j][0] if j!=7 else 'Cm7 C7',r,bassB[j] if j%2 else verse[j][2],.9)
for j,(ch,r,l) in enumerate(build):
    if j==0:
        r = 'C4/1 C4/1 D4/2 D4/2:1 Eb4/3:3 Eb4/3 F4/4 F4/4'
        ch = 'Fm9'
        l = 'F2/5 F2/5 G2/4 G2/4 Ab2/3 Ab2/3 A2/2 A2/2'
    if j==1:
        r = 'C4/1 C4/1 D4/2:1 D4/2:3 Eb4/3:1 Eb4/3:2 F4/4:4 F4/4:1'
    if j==3:
        r = '- G4/4 G4/4 F4/3 >Bb3+D4+G4/125:4 - D4/2'
    if j==6:
        r = 'Eb4/3 Bb3/1 Eb4/3 Bb3/1:1 Eb4/3:3 Bb3/1 Eb4/3 F4/4'
    if j==7:
        r = '>B3+D4+G4/135:4 B3+D4/24:4 G3+C4/14:4 G3+B3/13:4'
    put(53+j,ch,r,l,.92+j*.017)
for j,(ch,r,l) in enumerate(chorus):
    if j in (0,2,4,6,8):
        # Octave punctuation on the second refrain, no octave in the fast cells.
        l = l.replace('Ab2/5 ','Ab2+Ab3/51 ',1).replace('F2/5 ','F2+F3/51 ',1).replace('C3/5 ','C3+C4/51 ',1)
    if j==3:
        r = '~Bb4+D5+G5/135:6 - G4+Bb4/13 Bb4+Eb5/24 G4+Eb5/15 G5/5'
    if j==10:
        r = 'G5/5 >G4+Bb4+Eb5/135:6 -:1 Bb4/1:1 D5/2:1 Eb5/3:1 F5/4:1 G5/5:1 Bb4/1'
    if j==11:
        r = '>B4+D5+F5/135:4 - .G4+B4/13 -:4 .G4/1 .B4/2'
        l = 'G2+G3/51:4 -:4 D3/2 F3/1 D3/2 G2/5'
    put(61+j,ch,r,l,1.075)

# Four-bar dance variations: single-note reply, chords, compressed fragments,
# and a bass ostinato. Keep the upper pulse the same even when the bass changes.
dance = [
 riff('Ab4/1','C5/3','Eb5/5','Eb5/5','Ab4/1','Ab4/1','C5/3','Ab4+Eb5/15','C5+Eb5/35'),
 riff('Bb4/1','D5/3','F5/5','F5/5','Bb4/1','D5/2','F5/3','D5+Bb5/25','C5+Ab5/14'),
 riff('C5+G5/15','Eb5/3','C5/1','C5/1','G5/5','G5/5','Eb5/3','G4+C5/14','Ab4+C5/24'),
 riff('Bb4+D5/35','Bb4/3','G4/1','G4/1','D5/5','D5/5','Bb4/3','G4/1','Bb4/2'),
]
ground = [
 'Ab2/5 .C3+G3/31 Eb3/2 .C3+G3/31 Ab2/5 .Eb3+G3/21 >C3/3 Eb3/2',
 'Bb2/5 .D3+Ab3/31 F3/2 .D3+Ab3/31 Bb2/5 D3/3 .F3+Ab3/21 F3/2',
 'C3/5 .Eb3+G3/32 Bb3/1 .Eb3+G3/32 C3/5 Eb3/3 G3/2 Bb3/1',
 'G2/5 .Bb2+F3/31 D3/2 .Bb2+F3/31 G2/5 D3/2 .Bb2+F3/31 G2/5',
]
alternate = [
 'Ab2/5 Eb3/2 C3/4:1 Eb3/3:1 G3/1:1 Eb3/3:1 C3/4:1 Eb3/3:1 G3/1 Eb3/2 Ab2/5',
 'Bb2/5 F3/2 D3/4:1 F3/3:1 Ab3/1:1 F3/3:1 D3/4:1 F3/3:1 Ab3/1 F3/2 Bb2/5',
 'Eb2/5 Bb2/2 G2/4:1 Bb2/3:1 D3/1:1 Bb2/3:1 G2/4:1 Bb2/3:1 D3/1 Bb2/2 Eb2/5',
 'G2/5 D3/2 Bb2/4:1 D3/3:1 F3/1:1 D3/3:1 Bb2/4:1 D3/3:1 F3/1 D3/2 G2/5',
]
for j in range(16):
    i = j%4
    ch = ['Abmaj7','Bb13','Cm7','Gm7'][i]
    r,l = dance[i],ground[i]
    if j in (4,5,6,7,12,13,14,15):
        l=alternate[i]
        if i==2:
            ch='Ebmaj7'
            r=riff('Bb4+G5/15','Eb5/3','Bb4/1','Bb4/1','G5/5','G5/5','Eb5/3','Bb4/1','Bb4/1')
    if j==7:
        r='>Bb4+D5/25 Bb4/3 G4/1 G4/1:1 D5/5:1 -:1 D5/5:1 Bb4/3 C5/4 D5/5'
    if 8<=j<12:
        r=[
          '>C5+Eb5/13 Ab5/5 Eb5/3 C5/1:1 Eb5/3:1 -:1 C5/1:1 Eb5/3 G5/4 Ab5/5',
          'D5+F5/13 Bb5/5 F5/3 D5/1:1 F5/3:1 -:1 D5/1:1 F5/3 Bb5/5 Ab5/4',
          '>Eb5+G5/35 C5/3 G4/1 Bb4/2:1 Eb5/4:1 -:1 Eb5/4:1 C5/2 Bb4/1 C5/2',
          'G4+Bb4+D5/135 Bb4/3 G4/1 G4/1:1 D5/5:1 -:1 D5/5:1 Bb4/3 G4/1 D5/5',
        ][i]
    if j==15:
        r='>Bb4+D5/13 G5/5 D5/3 Bb4/1:1 D5/3:1 -:1 G5/5:1 D5/3 >G4+Bb4+D5/135 -'
        l='G2+G3/51 D3/2 .Bb2+F3/31 D3/2 G2/5 D3/2 >G2+G3/51 -'
    put(73+j,ch,r,l,1.01+(.03 if j>=8 else 0))

put(89,'N.C.','>C5/5:4 G4/1:4 C5/5:4 G4/1:4','-:16',.85,'这小节左手全休，右手四个音稳稳落在正拍上。')
put(90,'Bb7','>D4+F4+Bb4/135:4 - Eb4/1:1 F4/2:1 G4/3:1 Ab4/4:1 Bb4/1:1 C5/2:1 D5/3:1 Eb5/4:1 F5/5',
    'Bb2+Ab3/51 -:6 -:8',.9,'上行时把拇指带到降 B，上方最后一个音用小指。')
put(91,'N.C.','>C5/5:4 G4/1:4 C5/5:4 G4/1:4','-:16',.87)
put(92,'Bb7 N.C.','>D4+F4+Bb4/135:4 - G#4/4:1 G#4/4:1 G#4/4 F#4/2 F#4/2 G#4/3',
    '>Bb2+Ab3/51:4 -:4 -:4 -:4',.97,'第 2 拍后半就换到升 G、升 F，下一小节是 E 大调。')

# The modulation is written in E major, not as flats with a pitch shifter.
newbass = [
 'A2/5 C#3/3 E3/2 G#3/1 A2/5 E3/2 G#3/1 E3/2',
 'B2/5 D#3/3 F#3/2 A3/1 B2/5 D#3/3 F#3/2 A3/1',
 'C#3/5 E3/3 G#3/2 B3/1 C#3/5 E3/3 G#3/2 B3/1',
 'G#2/5 B2/3 D#3/2 F#3/1 G#2/5 D#3/2 B2/3 G#2/5',
]
answer='G#4/4:1 G#4/4:1 G#4/4 F#4/2 F#4/2 G#4/4'
call='>C#4+E4/13:4 .C#4+G#4/14:4 .E4+A4/24:4 E4+G#4+C#5/135:4'
for j in range(3):
    i=93+4*j
    x,y,z,u=newbass
    if j==1:
        x='A2/4 A2/4 B2/3 B2/3 A2/4 E2/5 A2/3 C#3/1'
        z='C#3/4 G#3/1 E3/2 C#3/3 G#2/5 B2/4 C#3/3 E3/2'
    if j==2:
        y='B2/5 F#3/2 A3/1 F#3/2 D#3/3 F#3/2 A3/1 F#3/2'
        z='C#3/5 G#3/2 B3/1 G#3/2 E3/3 D#3/4 C#3/5 G#3/2'
    put(i,'Amaj7',call if j!=1 else 'E4+A4+C#5/135:4 G#4+B4/24:4 E4+A4+C#5/135:4 E4+G#4/13:4',x,1.04)
    put(i+1,'B13','~D#4+F#4+B4/135:6 '+answer if j!=1 else 'D#4+F#4+B4/135:3 G#4/4:3 G#4/4:2 G#4/4:1 F#4/2:3 F#4/2 G#4/4',y,1.04)
    put(i+2,'C#m7','G#4/4 >B3+E4/13 .C#4+E4/13:4 E4+G#4/13:4 G#4+C#5/25:4',z,1.05)
    if j==0:
        r='~B3+D#4+F#4/135:6 '+answer
    if j==1:
        r='B4/5:3 G#4/4:3 G#4/4:2 G#4/4:1 F#4/2:3 F#4/2 G#4/4'
    if j==2:
        r='>B3+D#4+F#4/135:4 - G#4/4 B4/5 F#4/2 D#4+C#5/15 G#4/3'
    put(i+3,'G#m7',r,u,1.03)
put(105,'Amaj7','>E4+A4+C#5/135:4 E4+A4/14:4 G#4+B4/24:4 A4+C#5/35:4',newbass[0],1.09)
put(106,'B13','~F#4+B4+D#5/135:6 C#5/4:1 B4/3:1 F#4+G#4+B4/125:4 .D#4+F#4/13 .F#4+A4/24',newbass[1],1.05)
put(107,'B7','~D#4+F#4+B4/135:6 '+answer,
    'B2/5 B2/5 B2/5 B2/5 B2/5 F#3/2 A3/1 D#3/3',1.11,'先唱清最后一次问句，接着把手移到 A4 附近。')

ending = [
 riff('E4+A4/14','C#5/3','E5/5','C#5+E5/35','A4/1','A4/1','C#5/3','A4+C#5+E5/135','C#5+E5/35'),
 riff('D#4+B4/15','D#5/3','F#5/5','D#5+F#5/35','B4/1','D#5/2','F#5/3','D#5+B5/25','C#5+A5/14'),
 riff('C#5+E5+G#5/135','E5/3','C#5/1','C#5/1','G#5/5','G#5/5','E5/3','G#4+C#5/14','A4+C#5/24'),
 riff('G#4+B4+D#5/135','B4/3','G#4/1','G#4/1','D#5/5','D#5/5','B4/3','G#4/1','B4/3'),
]
for j in range(8):
    i=j%4
    ch=['Amaj7','B13','C#m7','G#m7'][i]
    r=ending[i]
    l=['A2+E3/52 .C#3+G#3/31 A2/5 .C#3+G#3/31 A2/5 .C#3+G#3/31 - E3/2',
       'B2+F#3/52 .D#3+A3/31 B2/5 .D#3+A3/31 B2/5 .D#3+A3/31 - F#3/2',
       'C#3+G#3/52 .E3+B3/31 C#3/5 .E3+B3/31 C#3/5 .E3+B3/31 - G#3/2',
       'G#2+D#3/52 .B2+F#3/31 G#2/5 .B2+F#3/31 G#2/5 .B2+F#3/31 - D#3/2'][i]
    if j==6:
        ch='Emaj7'
        r=riff('B4+E5+G#5/135','E5/3','B4/1','B4/1','G#5/5','G#5/5','E5/3','B4/1','B4/1')
        l='E2+B2/52 .G#2+D#3/31 E2/5 .G#2+D#3/31 E2/5 .G#2+D#3/31 - B2/2'
    if j==7:
        ch='G#7'
        r='>G#4+C5+D#5/135 C5/3 G#4/1 G#4/1:1 D#5/5:1 -:1 D#5/5:1 C5/3 G#4+C5/13:4'
        l='G#2/5 C3/3 D#3/2 F#3/1 G#2/5 D#3/2 C3/3 G#2/5'
    put(108+j,ch,r,l,1.06 if j<4 else 1.11)
put(116,'B7','-:4 .C4+E4/13 .D4+F#4/24 .F#4+B4/15:4 .E4/2:4','-:16',.88)
put(117,'B7','>G#4+B4/24:4 - '+answer,'-:16',.95,'最后一句从第 2 拍后半进入。右手两下升 G，别抢拍。')
put(118,'E6','>E4+G#4+B4/135:4 E5/1:1 F#5/2:1 G#5/3:1 A5/1:1 B5/2:1 C#6/3:1 D#6/4:1 E6/5:1 >E5+G#5+B5/135 -',
    '>E2+E3/51:4 B3/1 G#3/2 E3/3 B2/5 >E2+E3/51 -',1.03,'两手反向，最后的和弦一起落下、一起松开。')

piece.validate()
if __name__ == '__main__':
    print(f'{piece.length} bars, {len(piece.events)} attacks, {sum(len(e.keys) for e in piece.events)} pitches')
