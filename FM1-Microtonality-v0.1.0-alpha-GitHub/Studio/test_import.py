import unittest, math, tempfile, subprocess, sys, json, csv, io
from pathlib import Path
from scala_import import *
P=Path(__file__).parent/'examples'
class Tests(unittest.TestCase):
 def scale(self): return parse_scl((P/'31edo.scl').read_text())
 def mapping(self): return parse_kbm((P/'strange-mode.kbm').read_text())
 def test_equal(self):
  w,_=compile_scale(parse_scl((P/'12tet.scl').read_text()),default_map()); self.assertEqual(w[69],A); self.assertTrue(all(abs(v-((n*Q)//12+50857777))<=2 for n,v in enumerate(w)))
 def test_ratios(self):
  s=parse_scl('JI\n3\n5/4\n3/2\n2\n'); self.assertAlmostEqual(s.degree(-1),math.log2(3/2)-1); self.assertAlmostEqual(s.degree(4),1+math.log2(5/4))
 def test_mapping(self):
  s,m=self.scale(),self.mapping(); w,_=compile_scale(s,m); self.assertEqual(w[69],A); self.assertLess(w[64],w[63]); self.assertEqual(w[72]-w[60],Q); self.assertEqual(m.degree(59),-1)
 def test_non_octave(self):
  s=parse_scl('13 EDT\n13\n'+'\n'.join(f'{1200*math.log2(3)*i/13:.12f}' for i in range(1,13))+'\n3/1'); self.assertAlmostEqual(s.degree(13),math.log2(3)); self.assertRaises(ValueError,compile_scale,s,default_map()); m=Mapping(19,0,127,60,69,440,13,tuple(i*13//19 for i in range(19))); w,_=compile_scale(s,m); self.assertAlmostEqual((w[79]-w[60])/Q,math.log2(3),places=6)
 def test_unmapped(self):
  m=Mapping(2,0,127,60,60,440,2,(0,None)); s=parse_scl('two\n2\n100.0\n200.0'); self.assertRaises(ValueError,compile_scale,s,m); w,f=compile_scale(s,m,'12tet'); self.assertEqual(len(f),64); self.assertEqual(w[61],61*Q//12+50857777)
 def test_range(self): self.assertRaises(ValueError,word,100)
 def test_ref(self):
  m=Mapping(0,0,127,60,69,432,0,()); w,_=compile_scale(parse_scl((P/'12tet.scl').read_text()),m); self.assertEqual(w[69],A+round(Q*math.log2(432/440)))
 def test_packet(self):
  w,_=compile_scale(self.scale(),self.mapping()); m=messages(w,9,'Alien Mode'); self.assertEqual(len(m),135); self.assertEqual(m[0],bytes.fromhex('f07d534302000000000000f7')); self.assertEqual(m[129][4],4); self.assertEqual(m[130][4:6],bytes([5,8])); self.assertEqual(b''.join(x[7:11] for x in m[131:134]),b'Alien Mode  '); self.assertEqual(m[-1][4:6],bytes([6,8])); self.assertEqual([sum(x[6+j]<<(7*j) for j in range(5)) for x in m[1:129]],w); self.assertTrue(all(len(x)==12 and max(x[1:-1])<128 for x in m))
 def test_bad(self):
  for x in ['bad\n2\n2/1','bad\n1\n0/1','bad\n1\n0.0','bad\n1\nNaN.0']: self.assertRaises(ValueError,parse_scl,x)
  self.assertRaises(ValueError, messages,[A]*128,17); self.assertRaises(ValueError,messages,[A]*128,9,'å'); self.assertRaises(ValueError,messages,[A]*127)
 def test_csv(self):
  txt='midi,hz\n'+''.join(f'{n},{440*2**((n-69)/12)}\n' for n in range(128)); self.assertEqual(compile_hz(txt)[69],A); self.assertRaises(ValueError,compile_hz,txt+'69,440\n')
 def test_cli(self):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d)/'result'; args=[sys.executable,str(P.parent/'scala_import.py'),str(P/'31edo.scl'),'--kbm',str(P/'strange-mode.kbm'),'--slot','9','--name','Alien Mode','--out',str(out)]; r=subprocess.run(args,capture_output=True); self.assertEqual(r.returncode,0,r.stderr); b=(out/'tuning.syx').read_bytes(); self.assertEqual(len(b),135*12); self.assertEqual(subprocess.run(args,capture_output=True).returncode,2); self.assertEqual((out/'tuning.syx').read_bytes(),b)
if __name__=='__main__': unittest.main(verbosity=2)
