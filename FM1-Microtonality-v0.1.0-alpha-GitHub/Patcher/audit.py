"""Read-only Beta 1 package and backup comparison. No USB access or flash writes."""
import argparse,json,struct
from pathlib import Path
from codec import verify,sha,enc,STOCK
TARGET='813e18815969bfc8d843ade6410a7b57d99885590b4b5a42847038374e2553ec'

def check(ok,msg):
    if not ok: raise ValueError(msg)

def image(raw):
    logical,decoded=verify(raw)
    entry=enc(logical[64:144]); off,size=struct.unpack_from('<II',entry,8)
    check(entry[64:80].rstrip(b'\0')==b'flash.bin' and (off,size)==(0x400,0xa9000),'Unexpected flash entry')
    return logical[off:off+size],decoded,logical

def audit(stock,target,backup=None):
    check(sha(stock)==STOCK,'Wrong stock V16');check(sha(target)==TARGET,'Wrong 7i-G')
    a,x,l=image(stock);b,y,m=image(target)
    sectors=[{'address':f'0x{i:05X}','changed_bytes':sum(u!=v for u,v in zip(a[i:i+4096],b[i:i+4096]))} for i in range(0,len(a),4096) if a[i:i+4096]!=b[i:i+4096]]
    check(a[:0x4000]==b[:0x4000] and l[0x400+len(a):]==m[0x400+len(b):],'Unexpected boot or package payload change')
    check(x[0x92267:0xa4071]==y[0x92267:0xa4071],'DX7 resource changed')
    out={'stock_sha256':sha(stock),'target_sha256':sha(target),'flash_size':len(b),'modified_sectors':sectors,'module_physical_range':'0xA8100..0xA88FF','factory_physical_range':'0xA8900..0xA8CD7','declared_region_end_exclusive':'0xA8071','package_end_exclusive':'0xA9000','status':'OFFLINE ONLY; NOT FLASH AUTHORIZATION'}
    if backup is not None:
        check(len(backup)==0x100000,'Backup must be exactly 1 MiB raw flash')
        out['backup']={'stock_app_matches':backup[0x4000:len(a)]==a[0x4000:], 'stock_app_sector_differences':[f'0x{i:05X}' for i in range(0x4000,len(a),4096) if backup[i:i+4096]!=a[i:i+4096]],'hypothetical_install_sectors':[f'0x{i:05X}' for i in range(0x4000,len(b),4096) if backup[i:i+4096]!=b[i:i+4096]],'boot_differs_from_stock':backup[:0x4000]!=a[:0x4000]}
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('stock',type=Path);p.add_argument('target',type=Path);p.add_argument('--backup',type=Path);a=p.parse_args()
    try: print(json.dumps(audit(a.stock.read_bytes(),a.target.read_bytes(),a.backup.read_bytes() if a.backup else None),indent=2))
    except (ValueError,OSError) as e: p.exit(1,f'ERROR: {e}\n')
if __name__=='__main__':main()
