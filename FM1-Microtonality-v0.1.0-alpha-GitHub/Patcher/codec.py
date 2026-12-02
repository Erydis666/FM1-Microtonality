"""Archived FWSC codec and checksum verifier. EMULATOR ONLY. Python 3 standard library."""
import argparse
import binascii
import hashlib
import json
from pathlib import Path
import struct
import sys

STOCK = 'd017fb65e70aca97ee29d944470c3515a74581df5c0576bf70de917c7b2b61d5'
TARGET = 'a4ce4c162340a6f0c97f272f8a4e5def285d92e7afbc5bb05f254ffa62eee9ba'
PATCH = '0355f296be9b912e50091454efdaaf1875cb551bb0eeac39a453761ea43d133c'
SIZE = 718196
START, END = 1024+0x4000, 1024+0xa9000
DEFAULT = 'FM1-Alpha7h-EMULATOR-ONLY.fwsc'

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
