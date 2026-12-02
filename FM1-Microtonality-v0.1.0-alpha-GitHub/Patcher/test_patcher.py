"""Offline acceptance: python test_patcher.py STOCK [REFERENCE_7IG]."""
import pathlib, subprocess, sys, tempfile, shutil
import patcher as p

def main():
    stock=pathlib.Path(sys.argv[1]).resolve(); original=stock.read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        d=pathlib.Path(tmp); out=d/'out.fwsc'; script=d/'patcher.py'
        shutil.copyfile(p.__file__,script); delta=d/'patch.json'; shutil.copyfile(pathlib.Path(p.__file__).with_name('patch.json'),delta)
        def run(src,dst,ok,extra=(),optimized=False):
            r=subprocess.run([sys.executable,*(['-O'] if optimized else []),str(script),str(src),'-o',str(dst),*extra],capture_output=True,text=True)
            if (r.returncode==0)!=ok: raise RuntimeError(r.stdout+r.stderr)
        def check(v,name):
            if not v: raise RuntimeError(name)
            print('PASS:',name)
        run(stock,out,True); result=out.read_bytes(); check(p.sha(result)==p.TARGET,'exact target SHA and CRCs')
        if len(sys.argv)>2: check(result==pathlib.Path(sys.argv[2]).read_bytes(),'byte-identical archived 7i-G')
        run(stock,out,False); check(out.read_bytes()==result,'existing output preserved')
        run(stock,stock,False); check(stock.read_bytes()==original,'input preserved')
        bad=d/'bad'; absent=d/'absent'; bad.write_bytes(b'wrong'); run(bad,absent,False); check(not absent.exists(),'wrong input rejected')
        bad.write_bytes(original[:100]+bytes([original[100]^1])+original[101:]); run(bad,absent,False,optimized=True); check(not absent.exists(),'corrupt input rejected even with -O')
        run(out,absent,False); check(not absent.exists(),'already patched rejected')
        run(stock,absent,True,('--verify-only',)); check(not absent.exists(),'verify-only writes nothing')
        b=delta.read_bytes(); delta.write_bytes(b+b' '); run(stock,absent,False); check(not absent.exists(),'corrupt patch rejected')
        delta.write_bytes(b); run(stock,absent,True,optimized=True); check(absent.read_bytes()==result,'optimized Python exact output')
        check(stock.read_bytes()==original,'stock unchanged after all tests')
if __name__=='__main__': main()
