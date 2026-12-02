import unittest, math, json, copy
import regional,model
class RegionalTests(unittest.TestCase):
    def setUp(self):self.d=dict(kind='harmonic',root=53,period=2,notes=model.balanced(53,12))
    def test_outside_unchanged(self):
        x,l=regional.apply(self.d,set(),36,59,'5-limit just intonation',48);a=model.frequencies(self.d);b=model.frequencies(x);self.assertEqual(a[:36],b[:36]);self.assertEqual(a[60:],b[60:]);self.assertEqual(model.words(self.d)[:36],model.words(x)[:36]);self.assertEqual(model.words(self.d)[60:],model.words(x)[60:])
    def test_exact_chords(self):
        x,l=regional.apply(self.d,set(),36,59,'5-limit just intonation',48,120);h=x['hz'];self.assertEqual([h[k] for k in (48,52,55,60)][:3],[120,150,180]);self.assertEqual(h[36],60)
    def test_shared_reference(self):
        x,l=regional.split_example(self.d,set());h=x['hz'];self.assertAlmostEqual(h[60]/h[48],2);self.assertAlmostEqual(h[64]/h[60],11/9);self.assertAlmostEqual(h[70]/h[60],7/4);self.assertEqual(len(model.words(x)),128)
    def test_septimal(self):
        x,l=regional.apply(self.d,set(),60,71,'Septimal',60,240);self.assertAlmostEqual(x['hz'][63]/240,7/6);self.assertAlmostEqual(x['hz'][70]/240,7/4)
    def test_periodic_locks(self):
        x,l=regional.apply(self.d,{0,4},0,127,'Septimal',60,240);self.assertEqual(l,{k for k in range(128) if k%12 in (0,4)});a=model.frequencies(self.d);self.assertTrue(all(x['hz'][k]==a[k] for k in l))
    def test_region_locks(self):
        x,l=regional.split_example(self.d,set());before=copy.deepcopy(x);y,l=regional.apply(x,set(range(36,60)),36,84,'Septimal',48);self.assertEqual(y['hz'][36:60],before['hz'][36:60]);self.assertNotEqual(y['hz'][60:85],before['hz'][60:85]);self.assertEqual(x,before)
    def test_arbitrary_period(self):
        x,l=regional.apply(self.d,set(),48,86,regional.HARMONIC,48,100,root=127,count=19,period=3);self.assertAlmostEqual(x['hz'][67],300);self.assertAlmostEqual(x['hz'][86],900)
    def test_invalid(self):
        for a,b in [(-1,30),(80,20),(0,128)]:self.assertRaises(ValueError,regional.apply,self.d,set(),a,b,'Septimal')
        self.assertRaises(ValueError,regional.apply,self.d,set(),36,59,'Septimal',48,float('nan'))
    def test_roundtrip(self):
        x,l=regional.split_example(self.d,set());self.assertEqual(x,json.loads(json.dumps(x)));self.assertEqual(model.words(x),model.words(model.from_words(model.words(x))));self.assertEqual(x['region_labels'][48],'5-limit just intonation')
    def test_template_order(self):
        for name in regional.TEMPLATES:
            r,p=regional.ratios_for(name);self.assertEqual(len(r),12);self.assertEqual(r,sorted(set(r)));self.assertEqual(r[0],1);self.assertLess(r[-1],p)
if __name__=='__main__':unittest.main()
