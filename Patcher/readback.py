"""Offline comparison of same-device raw 1 MiB backups. No device I/O."""
import argparse,json
from pathlib import Path
import patcher as p

def compare(stock,target,before,after,mode):
    p.require(p.sha(stock)==p.STOCK and p.sha(target)==p.TARGET,'Firmware hash mismatch')
    p.require(len(before)==len(after)==0x100000,'Expected two full raw flash backups')
    l,_=p.verify(stock); m,_=p.verify(target)
    a,b=l[1024:1024+0xa9000],m[1024:1024+0xa9000]
    p.require(before[0x4000:0xa9000]==a[0x4000:],'Before backup is not stock V16 application')
    expected=bytearray(before)
    if mode=='install': expected[0x4000:0xa9000]=b[0x4000:]
    differences=[{'sector':f'0x{i:05X}','bytes':sum(x!=y for x,y in zip(expected[i:i+4096],after[i:i+4096]))} for i in range(0,0x100000,4096) if expected[i:i+4096]!=after[i:i+4096]]
    return {'mode':mode,'before_sha256':p.sha(before),'after_sha256':p.sha(after),'boot_preserved':before[:0x4000]==after[:0x4000],'app_matches':after[0x4000:0xa9000]==expected[0x4000:0xa9000],'module_matches':after[0xa8100:0xa8900]==expected[0xa8100:0xa8900],'unexpected_sectors':differences,'exact_match':not differences}

def main():
    a=argparse.ArgumentParser(description=__doc__)
    for name in ('stock','target','before','after'): a.add_argument(name,type=Path)
    a.add_argument('--mode',choices=('install','restore'),default='restore'); v=a.parse_args()
    try:
        r=compare(*(getattr(v,n).read_bytes() for n in ('stock','target','before','after')),v.mode); print(json.dumps(r,indent=2)); return 0 if r['exact_match'] else 1
    except (OSError,ValueError) as e: a.exit(2,str(e)+'\n')
if __name__=='__main__': raise SystemExit(main())
