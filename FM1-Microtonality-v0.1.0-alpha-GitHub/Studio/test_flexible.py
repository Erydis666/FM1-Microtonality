import unittest, random, math
import model
from scala_import import compile_scale,parse_scl,default_map,compile_hz,A,Q,messages
from audio_preview import Preview
class FlexibleTests(unittest.TestCase):
    def test_lengths(self):
        for n in range(1,129):
            h=model.balanced(257,n);self.assertEqual(len(set(h)),n);self.assertEqual(h,sorted(h))
    def test_periods(self):
        for n,p in [(12,2),(19,2),(31,2),(19,3),(53,1.5),(128,2)]:
            d=dict(kind='harmonic',root=257,period=p,notes=model.balanced(257,n,p));w=model.words(d);other,_=compile_scale(parse_scl(model.scl(d)),default_map());self.assertEqual(w,other);self.assertEqual(w[69],A)
    def test_nonascending(self):
        d=dict(kind='harmonic',root=53,period=2,notes=model.balanced(53,12));d['notes'][3]=d['notes'][5];w=model.words(d);self.assertEqual(w[63],w[65]);self.assertGreater(w[63],w[64])
    def test_locked(self):
        d=dict(kind='harmonic',root=257,period=2,notes=model.balanced(257,31));x=model.mutate(d,{3,7},[.75,.65,.55,.7],random.Random(42));self.assertEqual(x['notes'][3],d['notes'][3]);self.assertEqual(x['notes'][7],d['notes'][7]);self.assertNotEqual(x,d)
    def test_absolute(self):
        d=model.curve(8,1.6);w=model.words(d);self.assertEqual(w[69],A);self.assertEqual(model.words(model.from_words(w)),w);self.assertNotEqual(w[12]-w[0],w[24]-w[12]);self.assertEqual(len(messages(w)),130)
    def test_detach(self):
        d=dict(kind='harmonic',root=53,period=2,notes=model.balanced(53,12));x=dict(kind='absolute',hz=model.frequencies(d));self.assertEqual(model.words(x),model.words(d));before=model.words(x);x['hz'][60]*=1.01;after=model.words(x);self.assertEqual([i for i in range(128) if before[i]!=after[i]],[60])
    def test_range(self):
        d=dict(kind='harmonic',root=53,period=2,notes=model.balanced(53,5));self.assertRaises(ValueError,model.words,d)
    def test_audio(self):
        import numpy as np
        p=Preview();p.np=np;p.voices=[[440,0,1000,'Sine'],[660,0,1000,'FM bell'],[550,0,1000,'Triangle']];v=p.render(512);self.assertTrue(np.isfinite(v).all());self.assertGreater(np.max(np.abs(v)),0);self.assertLessEqual(np.max(np.abs(v)),.25);p.render(512);self.assertEqual(p.voices,[])
if __name__=='__main__':unittest.main()
