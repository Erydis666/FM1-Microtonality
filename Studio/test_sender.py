import unittest
from scala_import import messages,compile_scale,parse_scl,default_map
from send_tuning import transmit
from pathlib import Path
class Sender(unittest.TestCase):
 def test_transfer(self):
  w,_=compile_scale(parse_scl(Path('examples/12tet.scl').read_text()),default_map()); m=messages(w)
  class Port:
   def __init__(self): self.sent=[]
   def send(self,x): self.sent.append(x)
  p=Port(); delays=[]; transmit(p,m,lambda x:x,delays.append)
  self.assertEqual(p.sent,m); self.assertEqual(len(m),130); self.assertEqual(m[-1][4],4); self.assertTrue(all(x[4] in (2,3,4) for x in m)); self.assertEqual(len(delays),130)
 def test_save(self):
  m=messages([147326768]*128,9,'Alien Mode'); self.assertEqual([x[4] for x in m[-5:]],[5,13,13,13,6]); self.assertEqual(m[-1][5],8)
if __name__=='__main__': unittest.main()
