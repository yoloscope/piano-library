"""Another Day of Sun · C major, beginner piano solo.

A new, fully written-out counterpart to the library's 118-bar concert study.
The vocal cues stay in the same bars. Only the recurring piano figure uses
sixteenths. Each hand plays at most one white key at a time.
"""
from score import Piece

SECTIONS = [
    (1, 4, '钢琴引子', '先练右手的短句，左手只在每小节第一拍加入。'),
    (5, 8, '引子变化', '前两小节和开头一样。第 8 小节留出换手位的时间。'),
    (9, 16, '主歌 A', '右手像唱歌，左手的长音轻一点。'),
    (17, 24, '主歌 B', '先听句尾的变化，手指提前靠近下一句的第一个键。'),
    (25, 32, '走向副歌', '右手每个音弹两下，最后一个音占一拍。'),
    (33, 36, '副歌开头', '右手逐个向上弹，左手只管第 1、3 拍。'),
    (37, 44, '副歌问答', '右手在 A5 和 E5 间来回，接着弹回答句。'),
    (45, 52, '主歌再现', '回到主歌的手位，先看句末再换手。'),
    (53, 60, '再进副歌', '沿用第 25 小节的节奏，把速度稳住。'),
    (61, 72, '第二遍副歌', '复用第 33 小节的指法，最后两小节另练。'),
    (73, 80, '舞段 A', '重用引子。第 3 拍开头右手短暂停一下。'),
    (81, 88, '舞段 B', '先慢弹四小节变化，再回到开头的手位。'),
    (89, 92, '过门', '左手休息时继续数拍，右手稳稳弹四下。'),
    (93, 100, '最后的合唱', '仍用白键。先弹四下长音，再接熟悉的回答句。'),
    (101, 107, '合唱收束', '听准每组的开头，左手只弹正拍。'),
    (108, 115, '钢琴尾奏', '旋律回到第 1 小节，左手仍然只弹单音。'),
    (116, 118, '最后三小节', '数满休止，最后两手一起落在 C 上。'),
]
piece = Piece(4, 118, 96, [(1, 0)], SECTIONS)
# Give the first eight bars twice the space. Subsequent systems line up with
# the four-bar phrases, including the two three-bar cadences near the end.
piece.system_starts = [1, 3, 5, 7, *range(9, 106, 4), 108, 112, 116]

# The left hand stays near D3–A3. The little finger moves one white key
# to the left for C3. Only the starts of beats 1 and 3 can contain an attack.
LEFT = dict(C='C3/5', D='D3/5', E='E3/4', F='F3/3', G='G3/2', A='A3/1')

def put(b, chord, melody, bass, gain=.90, tip=''):
    if not bass:
        left = '-:16'
    elif len(bass) == 1:
        left = '~' + LEFT[bass] + ':8 -:8'
    else:
        assert len(bass) == 2
        left = ' '.join('~' + LEFT[n] + ':8' for n in bass)
    piece.add(b, chord, melody, left, gain, tip)

# Four groups of one beat each. The same little skip is used throughout.
def figure(notes):
    a, b, c, d, e, f, g, h, i = notes.split()
    return f'>{a} {b} {c} .{d}:1 .{e}:1 -:1 .{f}:1 {g} >{h} ' + ('.'+i if i != '-' else '-')

opening = [
    ('F',  figure('F4/1 A4/3 C5/5 C5/5 F4/1 F4/1 A4/3 C5/5 C5/5'), 'F'),
    ('G',  figure('G4/1 B4/3 D5/5 D5/5 G4/1 B4/2 D5/3 G5/5 F5/4'), 'G'),
    ('Am', figure('E5/3 C5/2 A4/1 A4/1 E5/5 E5/5 C5/3 A4/1 A4/4'), 'A'),
    ('Em', figure('B4/5 G4/3 E4/1 E4/1 B4/5 B4/5 G4/3 E4/1 -'), 'E'),
]
alternate = ('C', figure('E5/3 C5/2 G4/1 G4/1 C5/3 E5/5 C5/3 G4/1 G4/2'), 'C')
turn = ('Em', 'B4/5 G4/3 E4/1:4 G4/2 A4/3 - C5/2', 'E')
intro_tips = [
    '右手只用 1、3、5 指。第 3 拍开头空一下。',
    '手向右移一个白键。第 3 拍稍等，再用食指弹 B4。',
    '最后两个 A4，先用拇指，再换无名指，准备下一小节。',
    '手放在 E4 到 B4，按小指、中指、拇指的顺序往回弹。',
    '重复第一小节。左手中指按 F3，数两拍后松开。',
    '左手食指按 G3 两拍。右手从 B4 接到 D5。',
    '左手小指向左挪一格弹 C3。右手末尾在 G4 换指。',
    '第 3 拍弹 G4、A4。第 4 拍先歇半拍再弹 C5。',
]
for j, row in enumerate(opening + opening[:2] + [alternate, turn]):
    put(j + 1, *row, .88 if j < 4 else .92, intro_tips[j])

# The sung phrases use eighths or longer. Keep the melodic contour and
# answer notes, with the chromatic approaches brought back to white keys.
verse = [
    ('Dm', 'D5/3 C5/2 D5/3 F5/5 A4/1:4 - A4/2', 'D'),
    ('G',  'G4/1 G4/1 B4/2 D5/3 G5/5 F5/4 E5/3 D5/2', 'G'),
    ('C',  'E5/3 D5/2 E5/3 G5/5 C5/1:4 - E5/5', 'CE'),
    ('Am', 'E5/5 D5/4 D5/4 C5/3 C5/3:4 B4/2 A4/1', 'AE'),
    ('Dm', 'D5/3 C5/2 D5/3 F5/5 A4/1:4 C5/3 A4/2', 'D'),
    ('G',  'G4/1 G4/1 B4/2 D5/3 G5/5:4 F5/4 E5/3', 'G'),
    ('C',  'E5/3:4 G5/5 G5/5 F5/4 G5/5 C5/1:4', 'CG'),
    ('Am', 'E5/5:4 A4/1:4 C5/2 E5/4 D5/3 C5/2', 'AE'),
]
reply = [
    ('Dm', 'D5/3 C5/2 D5/3 F5/5 A4/1:4 - A4/2', 'DF'),
    verse[1],
    ('C',  'E5/3 D5/2 E5/3 G5/5 C5/1:4 G5/5 C5/1', 'CE'),
    ('Am', 'E5/4 E5/4 D5/3 C5/2 E5/4:4 D5/3 C5/2', 'AE'),
    ('Dm', 'D5/3 C5/2 D5/3 F5/5 D5/3:4 A4/1 A4/2', 'DF'),
    verse[5],
    ('C',  'G5/5:4 E5/3 D5/2 C5/1:4 G5/5:4', 'CG'),
    ('Am', 'C5/2 B4/1 C5/2 E5/4 A4/1:4 - A4/1', 'AE'),
]
for j, row in enumerate(verse + reply):
    put(9 + j, *row, .83 if j < 8 else .87)

build = [
    ('F',  'A4/1 A4/1 B4/2 B4/2 C5/3 C5/3 D5/4:4', 'F'),
    ('G',  'A4/1 A4/1 B4/2:4 C5/3 C5/3 D5/4:4', 'G'),
    ('Am', 'A4/1 A4/1 B4/2 B4/2 C5/3 C5/3 D5/4:4', 'A'),
    ('Em', '- E5/5 E5/5 D5/4 E5/5:4 - B4/2', 'E'),
    ('F',  'A4/1 A4/1 B4/2 B4/2 C5/3 C5/3 D5/4:4', 'FA'),
    ('G',  'A4/1 A4/1 B4/2:4 C5/3 C5/3 D5/4:4', 'GD'),
    ('C',  'C5/3 G4/1 C5/3 G4/1 C5/3 G4/1 C5/3 D5/4', 'CE'),
    ('Em', 'E5/5:4 B4/3:4 A4/2:4 -:4', 'E'),
]
for j, row in enumerate(build):
    put(25 + j, *row, .86 + .017*j)

# Lift the refrain with the tune rather than large blocks of chords.
question = 'A5/5:4 E5/2:4 A5/5:4 E5/2:4'
answer = 'G5/4:4 - E5/2 E5/2 D5/1 D5/1 E5/2'
chorus = [
    ('F',    '>A4/1:4 C5/2:4 F5/4:4 A5/5:4', 'FA'),
    ('G Am', 'G5/4 A5/5 G5/4 F5/3 E5/2:4 C5/1 E5/3', 'GA'),
    ('Dm G', 'F5/4 G5/5 F5/4 E5/3 D5/2:4 C5/1 E5/3', 'DG'),
    ('C',    'E5/3:6 - C5/1 D5/2 E5/3 G5/4', 'CG'),
    ('Am',   question, 'AE'),
    ('G',    answer, 'GD'),
    ('Am',   question, 'AE'),
    ('G',    answer, 'GD'),
    ('Am',   question, 'AE'),
    ('G',    'G5/4 E5/2 E5/2 E5/2 D5/1:4 D5/1 E5/2', 'GD'),
    ('C',    'E5/3 C5/1:6 E5/3 - C5/1:4', 'CE'),
    ('Em',   'E5/5:4 D5/4 E5/5 D5/4 B4/2 A4/1:4', 'E'),
]
for j, row in enumerate(chorus):
    put(33 + j, *row, 1.01)

for j, row in enumerate(verse):
    if j == 6:
        row = ('C', 'E5/3:4 E5/3 F5/4 G5/5:4 E5/3 G5/5', 'CE')
    if j == 7:
        row = ('Am', 'C5/2 B4/1 C5/2 E5/4 A4/1:4 - A4/1', 'AE')
    put(45 + j, *row, .89)
for j, row in enumerate(build):
    if j == 0:
        row = ('Dm', row[1], 'D')
    put(53 + j, *row, .89 + .016*j)
for j, row in enumerate(chorus):
    if j == 10:
        row = ('C', 'E5/3 C5/2:6 B4/1 C5/2 D5/3 E5/4', 'CE')
    if j == 11:
        row = ('Em', 'D5/3:4 - B4/1 -:4 E4/1 G4/3', 'E')
    put(61 + j, *row, 1.04)

# The dance reuses the first hand positions. The third pass changes the
# contour, with no new rapid rhythms to learn.
dance_change = [
    ('F',  'C5/3 F5/5 C5/3 A4/1 C5/2 A4/1 C5/2 F5/5', 'FA'),
    ('G',  'D5/3 G5/5 D5/3 B4/1 D5/3 B4/1 D5/3 F5/4', 'GD'),
    ('Am', 'E5/3 C5/2 A4/1 C5/3 E5/5 C5/3 A4/1 -', 'AE'),
    ('Em', 'B4/5 G4/3 E4/1 G4/3 B4/5 G4/3 E4/1 G4/3', 'E'),
]
for j in range(16):
    row = opening[j % 4]
    if j in (6, 14):
        row = alternate
    if j == 7:
        row = turn
    if 8 <= j <= 11:
        row = dance_change[j-8]
    if j == 15:
        row = ('Em', 'B4/3 E5/5 B4/3 G4/1 B4/3 E5/5:4 -', 'E')
    put(73 + j, *row, .97 + .02*(j//4))

put(89, 'N.C.', question, '', .88)
put(90, 'G', 'G5/4:4 -:4 C5/1 D5/2 E5/3 G5/4', 'G', .90,
    '第 2 拍休息，准备从 C5 往右弹。')
put(91, 'N.C.', question, '', .89)
put(92, 'G', answer, 'G', .96, '这里继续用白键。下一小节拇指落在 C5。')

call = 'C5/1:4 E5/2:4 F5/3:4 A5/5:4'
for j in range(3):
    b = 93 + 4*j
    put(b, 'F', call if j != 1 else question, 'FA', 1.02)
    put(b+1, 'G', answer, 'GD', 1.01)
    put(b+2, 'Am', 'E5/2 C5/1 C5/1:4 E5/2:4 A5/5:4', 'AE', 1.02)
    reply_end = ['D5/1:4 - E5/2 E5/2 D5/1 D5/1 E5/2', answer,
                 'D5/1:4 - E5/2 G5/4 E5/2 A5/5 E5/2'][j]
    put(b+3, 'Em', reply_end, 'EG', 1.00)

put(105, 'F', 'A5/5:4 F5/3:4 G5/4:4 A5/5:4', 'FA', 1.04)
put(106, 'G', 'G5/4:4 A5/5 G5/4 G5/4:4 D5/1 F5/3', 'GD', 1.02)
put(107, 'G', 'G5/5:4 E5/4 E5/4 D5/3 B4/2 G4/1 -', 'G', 1.04,
    '最后半拍把右手向左挪一格，回到开头的 F4。')

for j, row in enumerate(opening + opening[:2] + [alternate, turn]):
    put(108 + j, *row, 1.00 if j < 4 else 1.04)
put(116, 'G', '-:4 C5/1 D5/2 G5/5:4 C5/1:4', '', .86,
    '第 1 拍两手都休息，第 2 拍右手再进。')
put(117, 'G', 'G5/5:4 - E5/3 E5/3 D5/2 D5/2 E5/3', '', .95,
    '左手食指预备 G3，小指预备 C3。')
put(118, 'C', '>G5/5:4 E5/3 D5/2 ~C5/1:8', 'GC', 1.02,
    '右手从 G5 回到 C5。最后一个音数两拍再松。')

piece.tips.update({
    8: intro_tips[7],
    9: 'F5 弹完放松手腕，向左移，让拇指落在 A4。',
    10: '左手食指弹 G3，右手从 G4 开始往上走。',
    12: '最后三个不同的白键是 C5、B4、A4，依次用 3、2、1 指。',
    25: '右手放在 A4 到 E5。前 3 拍每拍两下，最后一拍一下。',
    26: '这次 B4 只弹一次，按满一拍。',
    28: '右手先等半拍再进。左手第 1 拍先走。',
    32: '最后一拍休息。下一小节右手拇指弹 A4。',
    33: '拇指从 A4 起，手腕随旋律向右移动，四个音分开弹。',
    36: '第 2 拍后半松开，右手拇指移到 C5。',
    38: '第 2 拍右手先休息半拍，接着从 E5 开始回答。',
    60: '最后一拍休息。准备重复第 33 小节。',
    71: '右手从 B4 开始，四个白键连续上行。',
    72: '右手歇一拍时把拇指移到 E4，准备回到开头。',
    73: intro_tips[0],
    74: intro_tips[1],
    81: '这四小节右手每拍两下。第一拍从 C5 弹到 F5。',
    88: '最后半拍两手都休息。右手小指预备 A5。',
    93: 'C5、E5、F5、A5，每拍一个白键。左手仍在第 1、3 拍轻弹。',
    108: intro_tips[0],
})
piece.validate()
