import unittest, random
from harmonic import *
from scala_import import *
class HarmonicTests(unittest.TestCase):
    def test_initial_all(self):
        for r in range(12,4097):
            h=initial(r); validate(r,h); self.assertEqual(len(set(h)),12); self.assertEqual(h,sorted(h))
    def test_roundtrip(self):
        for r in [12,17,53,127,997,4096]:
            w,_=compile_scale(parse_scl(scl(r,initial(r))),default_map()); self.assertEqual(w[69],A); self.assertTrue(all(w[i+12]-w[i]==Q for i in range(116)))
    def test_mutation_locks(self):
        for r in [12,53,997]:
            h=initial(r); child=mutate(r,h,{3,7},[.75,.65,.55,.7],random.Random(42)); validate(r,child); self.assertEqual(child[3],h[3]); self.assertEqual(child[7],h[7]); self.assertNotEqual(child,h); self.assertEqual(h,initial(r)); self.assertEqual(child,mutate(r,h,{3,7},[.75,.65,.55,.7],random.Random(42)))
    def test_all_locked(self):
        h=initial(53); self.assertEqual(mutate(53,h,set(range(12)),[1]*4),h)
    def test_nonascending_duplicates(self):
        h=initial(53); h[3]=h[5]; h[6]=h[5]; w,_=compile_scale(parse_scl(scl(53,h)),default_map()); self.assertEqual(w[63],w[65]); self.assertEqual(w[65],w[66]); self.assertGreater(w[63],w[64])
    def test_invalid(self):
        for h in [[53]*11,[54]*12,[53]+[106]*11]:
            with self.assertRaises(ValueError):scl(53,h)
    def test_protocol(self):
        w,_=compile_scale(parse_scl(scl(53,initial(53))),default_map()); self.assertEqual(len(messages(w)),130); self.assertEqual(len(messages(w,11,'Harmonic53')),135); self.assertTrue(all(m[4] in (2,3,4) for m in messages(w)))
if __name__=='__main__':unittest.main()
