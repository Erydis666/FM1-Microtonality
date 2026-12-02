"""Experimental RC1 live Scala transfer. No firmware update commands."""
import argparse, time
from pathlib import Path
from scala_import import parse_scl, parse_kbm, default_map, compile_scale, compile_hz, messages, require

def transmit(port, frames, make_message, sleep=time.sleep):
    for frame in frames:
        port.send(make_message(frame))
        sleep(1.0 if frame[4] in (5,13) else .35 if frame[4] in (4,6) else .05)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scale', nargs='?',type=Path); p.add_argument('--kbm',type=Path)
    p.add_argument('--port'); p.add_argument('--list',action='store_true'); p.add_argument('--slot',type=int); p.add_argument('--name'); p.add_argument('--unmapped',choices=['reject','12tet'],default='reject')
    a=p.parse_args()
    try:
        import mido
        mido.set_backend('mido.backends.rtmidi')
        ports=mido.get_output_names()
        if a.list:
            print('\n'.join(ports) or 'No MIDI outputs'); return
        require(a.scale is not None and a.port in ports,'Supply a scale and exact --port from --list')
        text=a.scale.read_text(encoding='utf-8-sig')
        if a.scale.suffix.lower()=='.csv':
            require(a.kbm is None,'CSV cannot use KBM'); words=compile_hz(text); fallback=[]
        else:
            require(a.scale.suffix.lower()=='.scl','Expected .scl or .csv'); words,fallback=compile_scale(parse_scl(text),parse_kbm(a.kbm.read_text(encoding='utf-8-sig')) if a.kbm else default_map(),a.unmapped)
        frames=messages(words,a.slot,a.name)
        print(f'Port: {a.port}; {len(frames)} messages; fallback keys: {fallback}')
        print('RAM-only audition' if a.slot is None else f'WARNING: overwrites tuning slot {a.slot} and optionally its name.')
        if input('Type SEND to confirm: ')!='SEND': return
        with mido.open_output(a.port) as port:
            transmit(port,frames,mido.Message.from_bytes)
        print('Sent. No device acknowledgement; verify by playing. Do not assume save succeeded.')
    except (ValueError,OSError,ImportError,RuntimeError,OverflowError,IndexError) as e: p.exit(2,f'Error: {e}\n')
    except KeyboardInterrupt: p.exit(130,'Interrupted; retry complete upload before saving.\n')
if __name__=='__main__': main()
