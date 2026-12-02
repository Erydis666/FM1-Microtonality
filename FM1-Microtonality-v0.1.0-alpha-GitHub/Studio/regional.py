"""Regional tuning operations: pure functions, no MIDI or GUI side effects."""
import math
from fractions import Fraction
import model

# Chromatic mappings anchored to the reference key. Each uses a pure octave.
TEMPLATES = {
    '5-limit just intonation': ('1/1','16/15','9/8','6/5','5/4','4/3','45/32','3/2','8/5','5/3','9/5','15/8'),
    'Neutral / undecimal': ('1/1','16/15','9/8','7/6','11/9','4/3','11/8','3/2','8/5','18/11','7/4','11/6'),
    'Septimal': ('1/1','16/15','8/7','7/6','9/7','4/3','7/5','3/2','8/5','12/7','7/4','15/8'),
}
HARMONIC = 'Balanced harmonic series'

def check_range(start,end):
    if not isinstance(start,int) or not isinstance(end,int) or not 0<=start<=end<=127:
        raise ValueError('Region must be MIDI 0–127, start <= end')

def physical_locks(d, locks):
    model.validate(d)
    if d['kind']=='absolute': return set(locks)
    return {i for i in range(128) if (i-60)%len(d['notes']) in locks}

def ratios_for(template, root=53, count=12, period=2):
    if template==HARMONIC:
        return [h/root for h in model.balanced(root,count,period)],float(period)
    if template not in TEMPLATES: raise ValueError('Unknown regional tuning')
    return [float(Fraction(x)) for x in TEMPLATES[template]],2.0

def apply(d, locks, start, end, template, anchor=60, reference_hz=None, root=53, count=12, period=2):
    check_range(start,end)
    if not isinstance(anchor,int) or not 0<=anchor<=127: raise ValueError('Reference MIDI key must be 0–127')
    hz=model.frequencies(d); locked=physical_locks(d,locks)
    ref=hz[anchor] if reference_hz is None else float(reference_hz)
    if not math.isfinite(ref) or ref<=0: raise ValueError('Reference frequency must be positive and finite')
    ratios,p=ratios_for(template,root,count,period)
    labels=list(d.get('region_labels',['']*128))
    if len(labels)!=128: labels=['']*128
    for k in range(start,end+1):
        if k in locked: continue
        q,i=divmod(k-anchor,len(ratios));hz[k]=ref*ratios[i]*p**q;labels[k]=template
    x=dict(kind='absolute',hz=hz,region_labels=labels)
    model.validate(x)
    return x,locked

def split_example(d,locks,anchor=48):
    # Both hands share the original C3 reference. Outside C2–C6 unchanged.
    ref=model.frequencies(d)[anchor]
    x,l=apply(d,locks,36,59,'5-limit just intonation',anchor,ref)
    return apply(x,l,60,84,'Neutral / undecimal',anchor,ref)
