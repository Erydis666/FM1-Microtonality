"""Flexible harmonic modes and independent MIDI pitch tables."""
import math, random, csv, io
from fractions import Fraction
from scala_import import compile_hz, compile_scale, parse_scl, default_map, A, Q

def balanced(root, count, period=2):
    if not 1<=count<=128 or not 1<=root<=4096 or not 1<period<=8: raise ValueError('Root 1–4096, length 1–128, period >1 and <=8 required')
    top=math.ceil(root*period)-1
    if top-root+1<count: raise ValueError('Increase root harmonic or period to fit distinct harmonics')
    out=[root]
    for i in range(1,count): out.append(max(out[-1]+1,min(top-(count-1-i),round(root*period**(i/count)))))
    return out

def validate(d):
    if d['kind']=='harmonic':
        r=d['root']; p=d['period']; ns=d['notes']
        if not isinstance(r,int) or not 1<=r<=4096 or not math.isfinite(p) or not 1<p<=8 or not 1<=len(ns)<=128 or ns[0]!=r or any(not isinstance(h,int) or not r<=h<r*p for h in ns): raise ValueError('Invalid harmonic mapping (first degree fixed to root)')
    elif d['kind']=='absolute':
        if 'region_labels' in d and (not isinstance(d['region_labels'],list) or len(d['region_labels'])!=128 or any(not isinstance(x,str) for x in d['region_labels'])): raise ValueError('Invalid regional labels')
        if len(d['hz'])!=128 or any(not math.isfinite(f) or f<=0 for f in d['hz']): raise ValueError('Need 128 positive finite frequencies')
    else: raise ValueError('Invalid mapping type')

def scl(d):
    validate(d)
    if d['kind']!='harmonic': raise ValueError('Independent mappings export as frequency CSV, not repeating SCL')
    r=d['root']; ns=d['notes']; p=d['period']
    return '\n'.join(['! Studio generated','Harmonic mode '+str(r),str(len(ns)),'!',*[f'{h}/{r}' for h in ns[1:]],f'{1200*math.log2(p):.12f}',''])

def frequencies(d):
    validate(d)
    if d['kind']=='absolute': return list(d['hz'])
    ns=d['notes']; r=d['root']; p=d['period']
    def rel(n):
        q,i=divmod(n-60,len(ns)); return math.log2(ns[i]/r)+q*math.log2(p)
    return [440*2**(rel(n)-rel(69)) for n in range(128)]

def csv_text(hz):
    return 'midi,hz\n'+''.join(f'{i},{f:.17g}\n' for i,f in enumerate(hz))

def words(d): return compile_hz(csv_text(frequencies(d)))

def from_words(w): return {'kind':'absolute','hz':[440*2**((x-A)/Q) for x in w]}

def curve(span, power):
    if not .25<=span<=12 or not .1<=power<=5: raise ValueError('Span .25–12 octaves and curvature .1–5 required')
    return {'kind':'absolute','hz':[440*2**(span*((i/127)**power-(69/127)**power)) for i in range(128)]}

def score(d, weights):
    r=d['root']; ns=d['notes']; n=len(ns); end=1200*math.log2(d['period']); step=end/n
    cs=[1200*math.log2(h/r) for h in ns]; gaps=[b-a for a,b in zip(cs,cs[1:]+[end])]
    spread=sum(((g-step)/step)**2 for g in gaps)/n
    familiar=sum(((c-i*step)/step)**2 for i,c in enumerate(cs))/n
    novelty=sum(abs(c-round(c/100)*100) for c in cs)/(50*n)
    # Sample actual conventional chord shapes across physical keys, not degree indices.
    def harmonic(k):
        q,i=divmod(k,n); return ns[i]*d['period']**q
    pairs=[(base,base+offset) for base in range(min(n,24)) for offset in (3,4,7)]
    simple=0
    for a,b in pairs:
        ratio=harmonic(b)/harmonic(a); f=Fraction(ratio).limit_denominator(32)
        simple+=math.log2(f.numerator*f.denominator)/16+abs(math.log2(ratio/float(f)))*12
    simple/=len(pairs)
    return weights[0]*spread+weights[1]*simple-weights[2]*novelty+weights[3]*familiar

def mutate(d,locks,weights,rng=None,trials=160):
    validate(d); rng=rng or random.Random(); ns=d['notes']; n=len(ns); r=d['root']; upper=math.ceil(r*d['period'])-1
    unlocked=[i for i in range(1,n) if i not in locks]; best=None; best_score=math.inf
    if not unlocked:return dict(d,notes=list(ns))
    for _ in range(trials):
        cand=list(ns)
        for i in rng.sample(unlocked,rng.randint(1,min(4,len(unlocked)))):
            cand[i]=max(r,min(upper,cand[i]+rng.choice([-1,1])*rng.randint(1,max(1,round(r*.035)))))
        if cand==ns:continue
        x=dict(d,notes=cand); s=score(x,weights)+rng.random()*.025
        if s<best_score:best,best_score=x,s
    return best or dict(d,notes=list(ns))
