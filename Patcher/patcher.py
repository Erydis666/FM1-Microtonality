"""Microtonality v0.1.0-alpha: reproduce Alpha 7i-G. Experimental firmware. Python 3 standard library."""
import argparse
import binascii
import hashlib
import json
from pathlib import Path
import struct
import sys

STOCK = 'd017fb65e70aca97ee29d944470c3515a74581df5c0576bf70de917c7b2b61d5'
TARGET = '813e18815969bfc8d843ade6410a7b57d99885590b4b5a42847038374e2553ec'
PATCH = 'fb15de588d647c7e21ba82ceadf96ca06db3257be43ca73bdca95e0bc745f59a'
SIZE = 718196
START, END = 1024+0x4000, 1024+0xa9000
DEFAULT = 'Microtonality-v0.1.0-alpha.fwsc'

def sha(data): return hashlib.sha256(data).hexdigest()
def crc(data): return binascii.crc_hqx(data, 0)
def require(condition, message):
    if not condition: raise ValueError(message)
def enc(data, key=65535):
    out = bytearray(data)
    for i in range(len(out)):
        out[i] ^= key & 255
        key = ((key << 1) ^ (0x1021 if key & 0x8000 else 0)) & 65535
    return bytes(out)
def sfc(data):
    return b''.join(enc(data[i:i+32], 0x980f ^ (i >> 2)) for i in range(0,len(data),32))
def unpack(raw):
    return bytearray(b''.join(raw[i*48:i*48+47] for i in range(20))+raw[960:])
def pack(logical, raw):
    return b''.join(logical[i*47:(i+1)*47]+raw[i*48+47:i*48+48] for i in range(20))+logical[940:]
def get(b,o): return struct.unpack_from('<H',b,o)[0]
def put(b,o,v): struct.pack_into('<H',b,o,v)
def verify(raw):
    require(len(raw)==SIZE,'Unexpected firmware size')
    l=unpack(raw); h=enc(l[:64]); e=enc(l[64:144]); p=bytearray(sfc(l[START:END]))
    for name, actual, expected in (
        ('header',get(h,0),crc(h[2:])),('entries',get(h,2),crc(l[64:704])),
        ('flash',get(e,4),crc(l[1024:END])),('decoded header',get(p,0),crc(p[2:32])),
        ('decoded region',get(p,2),crc(p[32:0xa4071])),('app header',get(p,32),crc(p[34:64])),
        ('application',get(p,34),crc(p[0x140:0x140+0x91fa8]))):
        require(actual==expected, 'CRC mismatch: '+name)
    return l,p

def build(raw, patch_bytes):
    require(len(raw)==SIZE and sha(raw)==STOCK,'Input is not exact original V16 (wrong, corrupt or already patched)')
    require(sha(patch_bytes)==PATCH,'Patch data integrity check failed')
    d=json.loads(patch_bytes); l,p=verify(raw)
    require(d['stock_sha256']==STOCK and d['target_sha256']==TARGET and d['decoded_size']==len(p),'Patch metadata mismatch')
    last=0
    for r in d['ranges']:
        o=r['offset']; old=bytes.fromhex(r['old']); new=bytes.fromhex(r['new'])
        require(type(o)==int and last<=o and o+len(old)<=len(p) and len(old)==len(new)>0,'Invalid patch range')
        require(not any(o<b+4 and o+len(old)>b for b in (0,32)),'Patch overlaps computed CRC fields')
        require(p[o:o+len(old)]==old,'Original bytes mismatch at '+hex(o))
        p[o:o+len(old)]=new; last=o+len(old)
    put(p,34,crc(p[0x140:0x140+0x91fa8])); put(p,32,crc(p[34:64]))
    put(p,2,crc(p[32:0xa4071])); put(p,0,crc(p[2:32]))
    l[START:END]=sfc(p)
    e=bytearray(enc(l[64:144])); put(e,4,crc(l[1024:END])); l[64:144]=enc(e)
    h=bytearray(enc(l[:64])); put(h,2,crc(l[64:704])); put(h,0,crc(h[2:])); l[:64]=enc(h)
    result=pack(l,raw)
    require(verify(result)[1]==p,'Round-trip mismatch')
    require(sha(result)==TARGET,'Final SHA256 mismatch; refusing output')
    return result

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path); parser.add_argument('-o','--output',type=Path,default=Path(DEFAULT))
    parser.add_argument('--verify-only',action='store_true',help='Reconstruct and verify without writing')
    a=parser.parse_args(argv)
    try:
        if not a.verify_only:
            require(a.input.resolve()!=a.output.resolve(),'Output must not be input')
            require(not a.output.exists() and not a.output.is_symlink(),'Output already exists')
        with a.input.open('rb') as f: raw=f.read(SIZE+1)
        result=build(raw,Path(__file__).with_name('patch.json').read_bytes())
        if not a.verify_only:
            # Exclusive creation also rejects hard links and races with another creator.
            with a.output.open('xb') as f:
                if f.write(result)!=len(result): raise OSError('Incomplete output write')
            require(sha(a.output.read_bytes())==TARGET,'Output readback failed; do not use output')
            print('Created:',a.output)
        print('EXPERIMENTAL ALPHA — read INSTALLATION.md; recovery untested')
        print('Verified Alpha 7i-G SHA256:',sha(result)); return 0
    except (OSError,ValueError,KeyError,TypeError) as e:
        print('ERROR:',e,file=sys.stderr); return 1
if __name__=='__main__': sys.exit(main())
