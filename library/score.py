"""Shared timed score for the player, notation, MIDI and the listening mix.
Time inside a bar is in integer sixteenths. Audio and display use quarter beats.
"""
from dataclasses import dataclass
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
SITE_URL = 'https://yoloscope.github.io/piano-library/'
WORK = ROOT / '.work'
DOCS = ROOT / 'docs'
TMP = ROOT / 'tmp' / 'pdfs'
PDF = ROOT / 'output' / 'pdf'
SCORES = ROOT / '琴谱源文件'
for folder in (TMP, PDF, SCORES):
    folder.mkdir(parents=True, exist_ok=True)
sys.path[0:0] = [str(WORK / 'lib'), str(WORK)]

def pitch(name):
    letter, alt, octave = re.fullmatch(r'([A-G])([b#]?)([0-8])', name).groups()
    return 12*(int(octave)+1) + [0,2,4,5,7,9,11]['CDEFGAB'.index(letter)] + {'':0,'b':-1,'#':1}[alt]

def label(name):
    return name.replace('b','♭').replace('#','♯')

@dataclass(frozen=True)
class Hit:
    bar: int
    tick: int
    length: int
    side: str
    names: tuple
    fingers: tuple
    style: str
    gain: float
    meter: int

    @property
    def keys(self):
        return tuple(map(pitch, self.names))

    @property
    def beat(self):
        return (self.bar-1)*self.meter + self.tick/4

    @property
    def duration(self):
        return self.length/4

    @property
    def ring(self):
        ratio = {'-':.94, '.':.52, '>':.82, '~':.995}[self.style]
        return round(self.duration * ratio, 4)

    def row(self):
        return [self.beat,self.duration,self.ring,self.side,self.keys,self.fingers,self.style,self.gain]

class Piece:
    """A bar has one strictly timed part per hand. No implicit time padding."""
    def __init__(self, meter, length, bpm, keys, sections):
        self.meter = meter
        self.length = length
        self.bpm = bpm
        self.keys = keys   # [(first measure of key, signed number of fifths)]
        self.sections = sections
        self.bars = {}
        self.chords = {}
        self.tips = {}

    def signature(self, b):
        return next(key for start, key in reversed(self.keys) if start <= b)

    def phrase(self, b):
        return next(sec for sec in self.sections if sec[0] <= b <= sec[1])

    def parse(self, b, side, phrase, gain):
        """Pitch+pitch/fingers:duration. Prefix > accents. . short, ~ sustained. A dash is rest."""
        pos = 0
        seq = []
        for s in phrase.split():
            token, _, duration = s.partition(':')
            length = int(duration or 2)
            assert length in (1,2,3,4,6,8,12,16), (b,side,s)
            if token != '-':
                style = token[0] if token[0] in '>~.' else '-'
                if style != '-':
                    token = token[1:]
                pitches, digits = token.split('/')
                names = tuple(pitches.split('+'))
                fingers = tuple(map(int, digits))
                weight = (1.10 if style=='>' else .93 if style=='.' else 1)
                weight *= (1.04 if pos==0 else .97 if pos%4 else 1)
                weight *= (1 if side=='R' else .82)
                event = Hit(b,pos,length,side,names,fingers,style,round(gain*weight,3),self.meter)
                k = event.keys
                assert 0 < len(names) == len(fingers) <= 5, (event, s)
                assert tuple(sorted(set(k))) == k and k[-1]-k[0] <= 12, event
                assert all(1<=f<=5 for f in fingers) and tuple(sorted(set(fingers), reverse=side=='L'))==fingers, event
                seq.append(event)
            pos += length
        assert pos == self.meter*4, (b,side,pos,phrase)
        return seq

    def add(self,b,symbols,right,left,volume=1,tip=''):
        assert b not in self.bars, b
        symbols = symbols.split()
        assert len(symbols) in (1,2,4)
        self.chords[b] = [[i*self.meter/len(symbols), label(c)] for i,c in enumerate(symbols)]
        self.bars[b] = {h:self.parse(b,h,notes,volume) for h,notes in [('R',right),('L',left)]}
        self.tips[b] = tip or self.phrase(b)[3]

    def validate(self):
        assert sorted(self.bars) == list(range(1,self.length+1))
        assert [b for first,last,*_ in self.sections for b in range(first,last+1)] == sorted(self.bars)
        self.events = sorted([e for b in self.bars.values() for part in b.values() for e in part], key=lambda e:e.beat)
        self.ids = {e:i for i,e in enumerate(self.events)}
        for b, bar in self.bars.items():
            for rh in bar['R']:
                for lh in bar['L']:
                    if max(rh.tick,lh.tick) < min(rh.tick+rh.length,lh.tick+lh.length):
                        assert max(lh.keys)<min(rh.keys), ('hands collide',lh,rh)
        return self

    def grid(self,b,h,k):
        vals = []
        for t in range(4*k,4*k+4):
            e = next((v for v in self.bars[b][h] if v.tick<=t<v.tick+v.length),None)
            if e is not None and t==e.tick:
                vals.append(' '.join(map(label,e.names)))
            elif not vals:
                vals.append('延' if e else '休')
            elif not e and vals[-1] != '休':
                vals.append('休')
        return vals

    def data(self):
        # Borrowed notes can be spelled differently from the prevailing key,
        # e.g. the upbeat leading into a modulation.
        spellings = {}
        for e in self.events:
            for m, name in zip(e.keys, e.names):
                if ('#' in name and self.signature(e.bar)<0) or ('b' in name and self.signature(e.bar)>=0):
                    spellings.setdefault(e.bar,{})[m] = label(name)
        return {'notes':[e.row() for e in self.events], 'spellings':spellings,
                'sections':[sec[:3] for sec in self.sections],
                'guide':[self.tips[b] for b in sorted(self.bars)],
                'grid':[[[self.grid(b,h,k) for h in 'RL'] for k in range(self.meter)] for b in sorted(self.bars)]}
