"""Optional local audio. No MIDI or persistence operations."""
import threading, math
class Preview:
    def __init__(self):
        self.stream=None; self.voices=[]; self.lock=threading.Lock(); self.rate=44100
    def start(self):
        if self.stream is not None:return
        import numpy as np
        import sounddevice as sd
        self.np=np
        stream=sd.OutputStream(samplerate=self.rate,channels=1,dtype='float32',blocksize=256,callback=self.callback)
        try:stream.start()
        except Exception:stream.close();raise
        self.stream=stream
    def play(self,hz,tone='Sine',duration=.75):
        if any(not math.isfinite(f) or not 1<=f<self.rate/2 for f in hz):raise ValueError('Preview frequency outside audio range')
        self.start()
        with self.lock:
            self.voices=(self.voices+[[f,0,int(duration*self.rate),tone] for f in hz])[-24:]
    def render(self,frames):
        np=self.np; mix=np.zeros(frames)
        with self.lock:
            for v in self.voices:
                f,pos,end,tone=v; i=np.arange(frames)+pos; t=i/self.rate; phase=2*np.pi*f*t
                if tone=='FM bell': signal=np.sin(phase+2.2*np.exp(-4*t)*np.sin(2.71*phase))
                elif tone=='Triangle':signal=2/np.pi*np.arcsin(np.sin(phase))
                else:signal=np.sin(phase)
                env=np.clip(i/220,0,1)*np.clip((end-i)/2200,0,1); mix+=signal*env; v[1]+=frames
            self.voices=[v for v in self.voices if v[1]<v[2]]
        return (.25*np.tanh(mix*.5)).astype('float32')
    def callback(self,outdata,frames,time,status):outdata[:,0]=self.render(frames)
    def stop(self):
        with self.lock:self.voices.clear()
    def close(self):
        self.stop()
        if self.stream is not None:self.stream.stop();self.stream.close();self.stream=None
