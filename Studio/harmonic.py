"""Octave-repeating harmonic selection, with optional soft scoring."""
import math, random
from fractions import Fraction

def cents(h, root): return 1200*math.log2(h/root)
def validate(root, notes):
    if not 12 <= root <= 4096 or len(notes)!=12 or notes[0]!=root or any(not root<=h<2*root for h in notes):
        raise ValueError('Need 12 harmonics in [root, 2*root), with C fixed to root 12..4096')

def scl(root, notes):
    validate(root,notes)
    return '\n'.join(['! harmonic_mode.scl','!','Harmonic mode '+str(root),'12','!',*[str(h)+'/'+str(root) for h in notes[1:]],'2/1',''])

def complexity(a,b):
    f=Fraction(a,b)
    return math.log2(f.numerator*f.denominator)

def score(root, notes, balance, purity, novelty, familiarity):
    cs=[cents(h,root) for h in notes]; gaps=[b-a for a,b in zip(cs,cs[1:]+[1200])]
    # Scale-independent soft costs, not psychoacoustic predictions.
    spread=sum(((g-100)/100)**2 for g in gaps)/12
    pairs=[(0,4),(0,7),(2,5),(2,9),(5,9),(5,0),(7,11),(7,2),(9,0),(9,4)]
    simple=sum(complexity(notes[i],notes[j]) for i,j in pairs)/len(pairs)/16
    alien=sum(abs(c-round(c/100)*100) for c in cs)/600
    familiar=sum(((c-i*100)/100)**2 for i,c in enumerate(cs))/12
    return balance*spread+purity*simple-novelty*alien+familiarity*familiar

def initial(root):
    if not 12<=root<=4096: raise ValueError('Root must be 12..4096')
    out=[root]
    for i in range(1,12): out.append(max(out[-1]+1,min(2*root-(12-i),round(root*2**(i/12)))))
    return out

def mutate(root, notes, locks, weights, rng=None, trials=160, radius=0.035):
    validate(root,notes); rng=rng or random.Random(); unlocked=[i for i in range(1,12) if i not in locks]
    if not unlocked: return list(notes)
    best=None; best_score=float('inf'); span=max(1,round(root*radius))
    for _ in range(trials):
        candidate=list(notes)
        for i in rng.sample(unlocked,rng.randint(1,min(4,len(unlocked)))):
            candidate[i]=max(root,min(2*root-1,candidate[i]+rng.choice([-1,1])*rng.randint(1,span)))
        if candidate==list(notes): continue
        s=score(root,candidate,*weights)+rng.random()*.025
        if s<best_score: best,best_score=candidate,s
    return best if best is not None else list(notes)
