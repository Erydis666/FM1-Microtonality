"""FM1 Alpha 8a: offline Scala-to-SysEx compiler. Emulator only."""
from dataclasses import dataclass
from pathlib import Path
import argparse, csv, io, json, math, re, sys, struct, zlib
Q=1<<24
A=147326768
MIN,MAX=0x02000000,0x10000000

def require(ok,msg):
    if not ok: raise ValueError(msg)

def lines(text):
    return [s for line in text.splitlines() if (s:=line.split('!',1)[0].strip())]

def integer(s):
    return int(s.split()[0])

def interval(s):
    t=s.split()[0]
    if '/' in t:
        a,b=map(int,t.split('/')); require(a>0 and b>0,'Ratios must be positive'); x=math.log2(a)-math.log2(b)
    elif '.' in t: x=float(t)/1200
    else:
        a=int(t); require(a>0,'Ratios must be positive'); x=math.log2(a)
    require(math.isfinite(x),'Nonfinite interval'); return x

@dataclass(frozen=True)
class Scale:
    description:str
    intervals:tuple
    def degree(self,d):
        q,r=divmod(d,len(self.intervals)); return q*self.intervals[-1]+(self.intervals[r-1] if r else 0)

def parse_scl(text):
    # Ignore leading blank and comment lines; require a nonempty description.
    raw=text.lstrip('\ufeff').splitlines(); i=0
    while i<len(raw) and (raw[i].lstrip().startswith('!') or not raw[i].strip()): i+=1
    require(i<len(raw),'Empty SCL'); desc=raw[i].split('!',1)[0].strip(); rows=lines('\n'.join(raw[i+1:])); require(bool(rows),'Missing SCL count')
    n=integer(rows[0]); require(1<=n<=65536 and len(rows)==n+1,'SCL count mismatch or unsupported size')
    vals=tuple(interval(s) for s in rows[1:]); require(vals[-1]>0,'Period must be positive'); return Scale(desc,vals)

@dataclass(frozen=True)
class Mapping:
    size:int; first:int; last:int; middle:int; reference:int; hz:float; formal:int; entries:tuple
    def degree(self,n):
        if not self.size: return n-self.middle
        q,r=divmod(n-self.middle,self.size); d=self.entries[r]; return None if d is None else d+q*self.formal

def parse_kbm(text):
    a=lines(text.lstrip('\ufeff')); require(len(a)>=7,'KBM needs seven header fields')
    size,first,last,middle,ref=map(integer,a[:5]); hz=float(a[5].split()[0]); formal=integer(a[6]); require(0<=size<=65536 and len(a)==7+size,'KBM entry count mismatch'); require(0<=first<=last<=127 and 0<=middle<=127 and 0<=ref<=127,'KBM MIDI range invalid'); require(math.isfinite(hz) and hz>0,'Invalid reference frequency'); require(formal>=0 and (size==0 or formal>0),'Zero/negative formal degree with repeating mapping not supported'); entries=tuple(None if s.split()[0].lower()=='x' else integer(s) for s in a[7:]); return Mapping(size,first,last,middle,ref,hz,formal,entries)

def default_map(): return Mapping(0,0,127,60,69,440.,0,())
def word(loghz):
    require(math.isfinite(loghz),'Nonfinite pitch'); w=A+round(Q*(loghz-math.log2(440))); require(MIN<=w<=MAX,'Pitch outside FM1 range'); return w

def compile_scale(scale,mapping,unmapped='reject'):
    ref=mapping.degree(mapping.reference); require(ref is not None,'Reference note is unmapped'); origin=math.log2(mapping.hz)-scale.degree(ref); result=[]; fallback=[]
    for n in range(128):
        d=mapping.degree(n) if mapping.first<=n<=mapping.last else None
        if d is None:
            require(unmapped=='12tet',f'MIDI {n} unmapped: FM1 cannot mute keys; use --unmapped 12tet explicitly'); w=(n*Q)//12+50857777; fallback.append(n)
        else:
            try: w=word(origin+scale.degree(d))
            except ValueError as e: raise ValueError(f'MIDI {n}: {e}; adjust mapping or reference frequency') from e
        result.append(w)
    return result,fallback

def compile_hz(text):
    rows=list(csv.reader(io.StringIO(text))); require(rows and rows[0]==['midi','hz'],'CSV header must be midi,hz'); table={}
    for row in rows[1:]:
        require(len(row)==2,'Expected two CSV columns'); n=int(row[0]); f=float(row[1]); require(0<=n<=127 and n not in table and math.isfinite(f) and f>0,'Invalid or duplicate CSV note/frequency'); table[n]=word(math.log2(f))
    require(set(table)==set(range(128)),'CSV must contain exactly MIDI 0..127'); return [table[n] for n in range(128)]

def cmd(c,*args):
    require(0<=c<128 and len(args)<=6 and all(0<=x<128 for x in args),'Invalid SysEx payload'); return bytes([0xf0,0x7d,0x53,0x43,c,*args,*([0]*(6-len(args))),0xf7])

def messages(words,slot=None,name=None):
    require(len(words)==128 and all(isinstance(w,int) and MIN<=w<=MAX for w in words),'Invalid pitch table'); m=[cmd(2)]+[cmd(3,n,*[(w>>(7*j))&127 for j in range(5)]) for n,w in enumerate(words)]+[cmd(4)]
    if slot is not None:
        require(1<=slot<=16,'Slot must be 1..16'); m.append(cmd(5,slot-1))
        if name is not None:
            require(1<=len(name)<=12 and all(32<=ord(c)<=126 for c in name),'Name must be 1..12 printable ASCII characters'); b=name.ljust(12).encode('ascii'); m.extend(cmd(13,slot-1,j,*b[j*4:j*4+4]) for j in range(3))
        m.append(cmd(6,slot-1))
    else: require(name is None,'Name requires --slot')
    return m

def events(msgs):
    t=1500; out=[]
    for m in msgs:
        out.append(f'{t}:midi:{m.hex()}'); t+=250 if m[4] in (4,5,6,13) else 25
    return ','.join(out),t+1000

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('input',type=Path); p.add_argument('--kbm',type=Path); p.add_argument('--unmapped',choices=['reject','12tet'],default='reject'); p.add_argument('--slot',type=int); p.add_argument('--name'); p.add_argument('--out',type=Path,required=True); a=p.parse_args()
    try:
        text=a.input.read_text(encoding='utf-8-sig'); fallback=[]
        if a.input.suffix.lower()=='.csv':
            require(a.kbm is None,'CSV cannot use KBM'); w=compile_hz(text)
        else:
            require(a.input.suffix.lower()=='.scl','Expected .scl or .csv'); w,fallback=compile_scale(parse_scl(text),parse_kbm(a.kbm.read_text(encoding='utf-8-sig')) if a.kbm else default_map(),a.unmapped)
        m=messages(w,a.slot,a.name); ev,ms=events(m); a.out.mkdir(exist_ok=False)
        (a.out/'tuning.syx').write_bytes(b''.join(m)); (a.out/'events.txt').write_text(ev,encoding='ascii'); (a.out/'pitch-table.json').write_text(json.dumps({'words':w,'crc32':f'{zlib.crc32(struct.pack("<128I",*w)):08x}','fallback_notes':fallback,'slot':a.slot,'name':a.name,'emulator_ms':ms},indent=2));
        with (a.out/'pitch-table.csv').open('w',newline='') as f:
            writer=csv.writer(f); writer.writerow(['midi','hz']); writer.writerows((n,format(440*2**((v-A)/Q),'.12g')) for n,v in enumerate(w))
        print(f'EMULATOR ONLY: {len(m)} messages; {len(fallback)} explicit fallback notes; run duration {ms} ms; output {a.out}')
    except (ValueError,OSError,OverflowError,IndexError) as e: p.exit(2,f'Error: {e}\n')
if __name__=='__main__': main()
