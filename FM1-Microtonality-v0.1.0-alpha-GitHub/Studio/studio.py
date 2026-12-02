"""FM1 Microtonal Keyboard Studio 8b3: regional harmonic design."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import threading, queue, random, math, json, copy
import model
import regional
from audio_preview import Preview
from scala_import import parse_scl, parse_kbm, default_map, compile_scale, compile_hz, messages, A, Q
from send_tuning import transmit
KEYS='C C# D D# E F F# G G# A A# B'.split()
def keyname(n):return KEYS[n%12]+str(n//12-1)
class Studio:
    def __init__(self,win):
        self.win=win; win.title('FM1 • Microtonal Keyboard Studio / 8b3'); win.geometry('1120x840'); win.minsize(900,760)
        self.root=tk.StringVar(value='53'); self.length=tk.StringVar(value='12'); self.period=tk.StringVar(value='2/1'); self.span=tk.StringVar(value='8'); self.power=tk.StringVar(value='1.6'); self.d={'kind':'harmonic','root':53,'period':2.,'notes':model.balanced(53,12)}; self.history=[]; self.node=-1; self.locks=set(); self.busy=False; self.results=queue.Queue(); self.rng=random.Random(); self.preview=Preview(); self.selection={60}; self.selected=60; self.hz=[]; self.imported=None; self.kbm=None
        self.weights=[tk.DoubleVar(value=v) for v in (.75,.65,.55,.70)]; self.status=tk.StringVar(value='Ready'); self.port=tk.StringVar(); self.slot=tk.StringVar(value='11'); self.name=tk.StringVar(value='Harmonic53'); self.pitch=tk.StringVar(); self.tone=tk.StringVar(value='Sine'); self.editmode=tk.StringVar(value='Play'); self.info=tk.StringVar(); self.lockvar=tk.BooleanVar()
        outer=ttk.Frame(win,padding=10); outer.pack(fill='both',expand=True)
        ttk.Label(outer,text='Microtonal Keyboard Studio',font=('Segoe UI',20,'bold')).pack(anchor='w'); ttk.Label(outer,text='Mathematical freedom • physical piano geometry • instant local sound').pack(anchor='w')
        top=ttk.LabelFrame(outer,text='Periodic harmonic generation',padding=5); top.pack(fill='x',pady=4)
        for label,var in [('Root harmonic',self.root),('Keys / period',self.length),('Period ratio',self.period)]:
            ttk.Label(top,text=label).pack(side='left',padx=3); ttk.Entry(top,textvariable=var,width=7).pack(side='left')
        ttk.Button(top,text='New balanced mode',command=self.new).pack(side='left',padx=5)
        line=ttk.LabelFrame(outer,text='Nonperiodic • independent MIDI pitches',padding=5); line.pack(fill='x')
        for label,var in [('Span (octaves)',self.span),('Curvature',self.power)]:
            ttk.Label(line,text=label).pack(side='left',padx=3); ttk.Entry(line,textvariable=var,width=7).pack(side='left')
        ttk.Button(line,text='Generate curve',command=self.new_curve).pack(side='left',padx=5); ttk.Button(line,text='Detach current → 128 keys',command=self.detach).pack(side='left',padx=5)
        ttk.Button(line,text='Regional designer…',command=self.region_dialog).pack(side='left',padx=5)
        filebar=ttk.Frame(outer); filebar.pack(fill='x',pady=4)
        for label,fn in [('Import SCL / CSV',self.load),('Export SCL',self.export),('Export CSV',self.export_csv),('Save session',self.save_session),('Open session',self.open_session)]:ttk.Button(filebar,text=label,command=fn).pack(side='left',padx=3)
        self.mode=ttk.Label(outer,text='');self.mode.pack(anchor='w')
        legend=ttk.Frame(outer);legend.pack(anchor='w')
        for txt,col in [('5-limit JI','#b9d8c6'),('Neutral / undecimal','#d5c0eb'),('Septimal','#e7bdd3'),('Harmonic series','#bbd4e4')]:
            tk.Label(legend,text=txt,bg=col,fg='#30243f',padx=6).pack(side='left',padx=(0,5))
        play=ttk.Frame(outer); play.pack(fill='x',pady=3)
        for v in ('Play','Edit'):ttk.Radiobutton(play,text=v,value=v,variable=self.editmode).pack(side='left')
        ttk.Label(play,text='Preview sound').pack(side='left',padx=(12,3)); ttk.Combobox(play,textvariable=self.tone,values=['Sine','Triangle','FM bell'],state='readonly',width=12).pack(side='left')
        ttk.Button(play,text='Play selected chord',command=lambda:self.play(self.selection)).pack(side='left',padx=4); ttk.Button(play,text='Stop audio',command=self.preview.stop).pack(side='left'); ttk.Label(play,text='Shift-click adds/removes chord notes').pack(side='left',padx=8)
        self.canvas=tk.Canvas(outer,height=151,bg='#231d2c',highlightthickness=0); self.canvas.pack(fill='x'); scroll=ttk.Scrollbar(outer,orient='horizontal',command=self.canvas.xview);scroll.pack(fill='x');self.canvas.configure(xscrollcommand=scroll.set);self.canvas.bind('<Button-1>',self.click);self.canvas.bind('<Shift-Button-1>',lambda e:self.click(e,True));self.canvas.bind('<Configure>',lambda e:self.draw())
        nav=ttk.Frame(outer);nav.pack(fill='x');
        for txt,n in [('Lowest',0),('C2',36),('Middle C',60),('C6',84),('Highest',127)]:ttk.Button(nav,text=txt,command=lambda n=n:self.jump(n)).pack(side='left',padx=2)
        ttk.Label(nav,textvariable=self.info).pack(side='left',padx=8)
        edit=ttk.Frame(outer);edit.pack(fill='x',pady=4); self.edit_label=ttk.Label(edit,text='Harmonic');self.edit_label.pack(side='left');ttk.Entry(edit,textvariable=self.pitch,width=14).pack(side='left',padx=4);ttk.Button(edit,text='Apply pitch',command=self.apply).pack(side='left');self.lock_button=ttk.Checkbutton(edit,text='Lock degree',variable=self.lockvar,command=self.set_locks);self.lock_button.pack(side='left',padx=5)
        mid=ttk.Frame(outer);mid.pack(fill='both',expand=True,pady=4);left=ttk.LabelFrame(mid,text='Evolution preferences • periodic modes',padding=6);left.pack(side='left',fill='both',expand=True);right=ttk.LabelFrame(mid,text='Ancestry / selected chord',padding=6);right.pack(side='left',fill='both',expand=True,padx=(6,0))
        for title,lo,hi,v in zip(['Pitch distribution','Harmonic simplicity','Microtonal novelty','Regular degree placement'],['Clustering allowed','Complex ratios allowed','Novelty not rewarded','Position unconstrained'],['Evenly spaced','Simple ratios','Further from 12-TET','Even step positions'],self.weights):
            row=ttk.Frame(left);row.pack(fill='x');ttk.Label(row,text=title).pack(side='left');value=ttk.Label(row);value.pack(side='right');v.trace_add('write',lambda *_ ,v=v,value=value:value.config(text=f'{v.get():.0%}'));value.config(text=f'{v.get():.0%}');ttk.Scale(left,from_=0,to=1,variable=v).pack(fill='x');row=ttk.Frame(left);row.pack(fill='x');ttk.Label(row,text=lo).pack(side='left');ttk.Label(row,text=hi).pack(side='right')
        btn=ttk.Frame(left);btn.pack(fill='x',pady=3);ttk.Button(btn,text='Generate child',command=self.child).pack(side='left');ttk.Button(btn,text='Back to parent',command=self.parent).pack(side='left',padx=4)
        self.tree=ttk.Combobox(right,state='readonly');self.tree.pack(fill='x');self.tree.bind('<<ComboboxSelected>>',lambda e:self.restore(self.tree.current()));self.analysis=tk.Text(right,height=5,width=42,wrap='word',font=('Consolas',10));self.analysis.pack(fill='both',expand=True)
        midi=ttk.LabelFrame(outer,text='FM1 MIDI transfer • explicit save only',padding=6);midi.pack(fill='x');self.ports=ttk.Combobox(midi,textvariable=self.port,state='readonly',width=25);self.ports.pack(side='left');ttk.Button(midi,text='Refresh ports',command=self.refresh_ports).pack(side='left');ttk.Button(midi,text='Audition (RAM)',command=lambda:self.send(False)).pack(side='left',padx=3);ttk.Label(midi,text='Slot').pack(side='left');ttk.Spinbox(midi,from_=1,to=16,textvariable=self.slot,width=4).pack(side='left');ttk.Entry(midi,textvariable=self.name,width=14).pack(side='left',padx=3);ttk.Button(midi,text='Save to FM1',command=lambda:self.send(True)).pack(side='left');ttk.Label(outer,textvariable=self.status,wraplength=1050).pack(anchor='w')
        self.record('Root',-1);self.refresh_ports();win.after(100,self.poll);win.protocol('WM_DELETE_WINDOW',self.close);win.after_idle(lambda:self.jump(48))
    def guard(self,fn):
        try:return fn()
        except Exception as e:messagebox.showerror('Studio',str(e));return None
    def refresh_ports(self):
        try:
            import mido;mido.set_backend('mido.backends.rtmidi');ports=mido.get_output_names();self.ports['values']=ports
            if self.port.get() not in ports:self.port.set(next((p for p in ports if 'fm-1' in p.lower() or 'fm1' in p.lower()),''))
            self.status.set('MIDI ports refreshed' if ports else 'No MIDI outputs detected; design/export still available')
        except Exception as e:self.status.set('MIDI unavailable: '+str(e)+' • design/export still available')
    def poll(self):
        try:self.status.set(self.results.get_nowait());self.busy=False
        except queue.Empty:pass
        self.win.after(100,self.poll)
    def close(self):
        if self.busy:messagebox.showwarning('Transfer in progress','Wait for the MIDI transfer to finish.');return
        self.preview.close();self.win.destroy()
    def record(self,label,parent):
        model.validate(self.d);self.history.append(dict(mapping=copy.deepcopy(self.d),parent=parent,label=label,locks=sorted(self.locks)));self.node=len(self.history)-1;self.update()
    def restore(self,i):
        if i<0:return
        h=self.history[i];self.d=copy.deepcopy(h['mapping']);self.locks=set(h['locks']);self.node=i;self.update()
    def parent(self):self.restore(self.history[self.node]['parent'])
    def new(self):
        def f():
            from fractions import Fraction
            r=int(self.root.get());n=int(self.length.get());p=float(Fraction(self.period.get()));d=dict(kind='harmonic',root=r,period=p,notes=model.balanced(r,n,p));model.validate(d);self.d=d;self.locks=set();self.name.set(('Harmonic'+str(r))[:12]);self.record('Balanced',-1)
        self.guard(f)
    def new_curve(self):
        def f():
            d=model.curve(float(self.span.get()),float(self.power.get()));model.validate(d);self.d=d;self.locks=set();self.record('Curve',-1)
        self.guard(f)
    def detach(self):
        if self.d['kind']=='absolute':return
        self.locks=regional.physical_locks(self.d,self.locks);self.d=dict(kind='absolute',hz=list(self.hz));self.record('Detached',self.node)
    def region_dialog(self):
        w=tk.Toplevel(self.win);w.title('Regional harmonic designer');w.transient(self.win);w.resizable(False,False)
        panel=ttk.Frame(w,padding=14);panel.pack(fill='both',expand=True)
        start=tk.StringVar(value=str(min(self.selection or {self.selected})));end=tk.StringVar(value=str(max(self.selection or {self.selected})));anchor=tk.StringVar(value='48');ref=tk.StringVar(value='');template=tk.StringVar(value='5-limit just intonation');root=tk.StringVar(value=self.root.get());length=tk.StringVar(value=self.length.get());period=tk.StringVar(value=self.period.get());lock=tk.BooleanVar(value=False);summary=tk.StringVar()
        ttk.Label(panel,text='One keyboard, many harmonic worlds',font=('Segoe UI',15,'bold')).grid(row=0,column=0,columnspan=3,sticky='w')
        ttk.Label(panel,text='Only unlocked keys inside the inclusive MIDI range will change.\nPeriodic mappings automatically become independent pitch tables.',wraplength=470).grid(row=1,column=0,columnspan=3,sticky='w',pady=6)
        for row,(label,var) in enumerate([('First MIDI key',start),('Last MIDI key',end),('Reference MIDI key',anchor),('Reference Hz (blank = current pitch)',ref)],2):
            ttk.Label(panel,text=label).grid(row=row,column=0,sticky='w',pady=2);ttk.Entry(panel,textvariable=var,width=17).grid(row=row,column=1,sticky='w')
        def describe(*_):
            try:
                a,b,c=int(start.get()),int(end.get()),int(anchor.get());regional.check_range(a,b)
                if not 0<=c<=127:raise ValueError()
                r=float(ref.get()) if ref.get().strip() else self.hz[c]
                summary.set(f'{keyname(a)}–{keyname(b)} ({b-a+1} keys) • reference {keyname(c)} = {r:.4f} Hz')
            except Exception:summary.set('Enter valid MIDI keys and reference frequency.')
        for v in (start,end,anchor,ref):v.trace_add('write',describe)
        ttk.Label(panel,textvariable=summary).grid(row=6,column=0,columnspan=3,sticky='w',pady=5);describe()
        ttk.Label(panel,text='Regional tuning').grid(row=7,column=0,sticky='w');ttk.Combobox(panel,textvariable=template,values=[*regional.TEMPLATES,regional.HARMONIC],state='readonly',width=27).grid(row=7,column=1,columnspan=2,sticky='w')
        ttk.Label(panel,text='Balanced harmonic settings only:').grid(row=8,column=0,columnspan=3,sticky='w',pady=(8,0))
        for row,(label,var) in enumerate([('Root harmonic',root),('Keys per period',length),('Period ratio',period)],9):
            ttk.Label(panel,text=label).grid(row=row,column=0,sticky='w');ttk.Entry(panel,textvariable=var,width=17).grid(row=row,column=1,sticky='w')
        ttk.Checkbutton(panel,text='Lock entire region after generation',variable=lock).grid(row=12,column=0,columnspan=3,sticky='w',pady=5)
        def commit(d,l,label):
            self.d=d;self.locks=l;self.record(label,self.node);describe()
        def generate():
            from fractions import Fraction
            a,b,c=int(start.get()),int(end.get()),int(anchor.get());kwargs={}
            if template.get()==regional.HARMONIC:kwargs=dict(root=int(root.get()),count=int(length.get()),period=float(Fraction(period.get())))
            d,l=regional.apply(self.d,self.locks,a,b,template.get(),c,float(ref.get()) if ref.get().strip() else None,**kwargs)
            if lock.get():l.update(range(a,b+1))
            commit(d,l,f'Region {a}–{b}: {template.get()}')
        def lock_region(value):
            a,b=int(start.get()),int(end.get());regional.check_range(a,b);l=regional.physical_locks(self.d,self.locks);d=copy.deepcopy(self.d) if self.d['kind']=='absolute' else dict(kind='absolute',hz=list(self.hz))
            if value:l.update(range(a,b+1))
            else:l.difference_update(range(a,b+1))
            commit(d,l,f'{"Lock" if value else "Unlock"} region {a}–{b}')
        def example():
            d,l=regional.split_example(self.d,self.locks);commit(d,l,'Split: JI + neutral')
        row=ttk.Frame(panel);row.grid(row=13,column=0,columnspan=3,sticky='w',pady=5)
        ttk.Button(row,text='Generate region',command=lambda:self.guard(generate)).pack(side='left');ttk.Button(row,text='Lock range',command=lambda:self.guard(lambda:lock_region(True))).pack(side='left',padx=5);ttk.Button(row,text='Unlock range',command=lambda:self.guard(lambda:lock_region(False))).pack(side='left')
        ttk.Button(panel,text='Example: C2–B3 JI / C4–C6 neutral',command=lambda:self.guard(example)).grid(row=14,column=0,columnspan=3,sticky='w',pady=5)
        ttk.Label(panel,text='Shared fundamental: reuse the same reference MIDI key AND Hz.\nFor independent tuning, choose another reference.\nClose to play, edit, audition or upload the resulting mapping.\nLocked pitches are skipped, including in the example.',wraplength=470).grid(row=15,column=0,columnspan=3,sticky='w',pady=5)
        ttk.Button(panel,text='Close',command=w.destroy).grid(row=16,column=2,sticky='e');w.grab_set()
    def degree(self,n):return (n-60)%len(self.d['notes']) if self.d['kind']=='harmonic' else n
    def set_locks(self):
        i=self.degree(self.selected)
        if self.lockvar.get():self.locks.add(i)
        else:self.locks.discard(i)
        self.history[self.node]['locks']=sorted(self.locks);self.draw()
    def apply(self):
        def f():
            i=self.degree(self.selected);d=copy.deepcopy(self.d)
            if i in self.locks:raise ValueError('Unlock this pitch first')
            if d['kind']=='harmonic':
                new=int(self.pitch.get())
                if i==self.degree(69) and new!=d['notes'][i] and self.locks:raise ValueError('Changing the A4 reference degree shifts other pitches; unlock them first')
                d['notes'][i]=new
            else:
                d['hz'][i]=float(self.pitch.get());d.pop('source_scl',None)
                if 'region_labels' in d:d['region_labels'][i]=''
            model.validate(d);self.d=d;self.record('Manual edit',self.node)
        self.guard(f)
    def child(self):
        def f():
            if self.d['kind']!='harmonic':raise ValueError('Evolution currently supports periodic harmonic modes only')
            d=model.mutate(self.d,self.locks|{self.degree(69)},[v.get() for v in self.weights],self.rng);model.validate(d);self.d=d;self.record('Mutation',self.node)
        self.guard(f)
    def update(self):
        self.hz=model.frequencies(self.d);d=self.d
        if d['kind']=='harmonic':
            self.root.set(str(d['root']));self.length.set(str(len(d['notes'])));self.period.set(str(d['period']));self.mode.config(text=f"Harmonic {d['root']} • {len(d['notes'])} keys / {d['period']:.6g}:1 period • MIDI 60 = degree 0; A4 = 440 Hz")
        else:self.mode.config(text='Independent 128-note frequency table • no repeating period')
        try:model.words(d)
        except ValueError:self.mode.config(text=self.mode.cget('text')+' • OUTSIDE FM1 RANGE (local preview only)')
        self.tree['values']=[f'{i}: {h["label"]} / parent {h["parent"]}' for i,h in enumerate(self.history)];self.tree.current(self.node);self.select(self.selected);self.draw()
    def select(self,n):
        self.selected=n;i=self.degree(n);d=self.d;self.info.set(f'{keyname(n)} · MIDI {n} · {self.hz[n]:.6g} Hz'+(' · '+d['region_labels'][n] if d.get('region_labels') and d['region_labels'][n] else '')+(f' · degree {i} · {1200*math.log2(d["notes"][i]/d["root"]):.1f}¢' if d['kind']=='harmonic' else ''));self.edit_label.config(text='Harmonic' if d['kind']=='harmonic' else 'Frequency Hz');self.lock_button.config(text='Lock degree' if d['kind']=='harmonic' else 'Lock key');self.pitch.set(str(d['notes'][i]) if d['kind']=='harmonic' else format(self.hz[n],'.12g'));self.lockvar.set(i in self.locks)
        self.analysis.configure(state='normal');self.analysis.delete('1.0','end');ns=sorted(self.selection);ref=self.hz[ns[0]] if ns else 440
        from fractions import Fraction
        for k in ns:
            ratio=self.hz[k]/ref;approx=Fraction(ratio).limit_denominator(64) if 1e-6<ratio<1e6 else '—';self.analysis.insert('end',f'{keyname(k):4} {self.hz[k]:9.3f} Hz  {1200*math.log2(ratio):8.2f}¢ ~{approx}\n')
        self.analysis.insert('end','Ratios approximated from frequencies.');self.analysis.configure(state='disabled')
    def draw(self):
        if not self.hz:return
        c=self.canvas;c.delete('all');self.positions={};white=0;step=58;d=self.d
        for n in range(128):
            black=n%12 in (1,3,6,8,10)
            if black:self.positions[n]=(white*step-step*.29,white*step+step*.29,88)
            else:self.positions[n]=(white*step,(white+1)*step-1,145);white+=1
        for black in (False,True):
            for n,(x,x2,y) in self.positions.items():
                if (n%12 in (1,3,6,8,10))!=black:continue
                i=self.degree(n);root=d['kind']=='harmonic' and i==0;locked=i in self.locks;selected=n in self.selection;fill=('#7353a0' if selected else '#4c3b60' if root else '#322b3c') if black else ('#c4abe8' if selected else '#b5cfe0' if root else '#efedf4' if d['kind']=='absolute' or (n-60)//len(d['notes'])%2==0 else '#e0d7ee');region=d.get('region_labels',['']*128)[n];palette={'5-limit just intonation':('#b9d8c6','#305848'),'Neutral / undecimal':('#d5c0eb','#594174'),'Septimal':('#e7bdd3','#713c57'),regional.HARMONIC:('#bbd4e4','#36576c')};fill=palette[region][int(black)] if region in palette and not selected else fill;tag=f'key{n}';c.create_rectangle(x,3,x2,y,fill=fill,outline='#bc9fea' if locked else '#716680',width=2 if locked else 1,tags=(tag,));label=(f'{d["notes"][i]}\n{1200*math.log2(d["notes"][i]/d["root"]):.0f}¢' if d['kind']=='harmonic' else f'{self.hz[n]:.4g}');c.create_text((x+x2)/2,y-27,text=f'{label}\n{keyname(n)}',font=('Segoe UI',8),fill='white' if black else '#30243f',tags=(tag,))
        c.configure(scrollregion=(0,0,white*step,151))
    def jump(self,n):
        if not hasattr(self,'positions'):return
        total=max(x2 for x,x2,y in self.positions.values());self.canvas.xview_moveto(max(0,(self.positions[n][0]-25)/total))
    def click(self,e,shift=False):
        items=self.canvas.find_withtag('current');tags=self.canvas.gettags(items[0]) if items else ();tag=next((t for t in tags if t.startswith('key')),None)
        if not tag:return
        n=int(tag[3:]);self.selection=(self.selection^{n}) if shift else {n};self.select(n);self.draw()
        if self.editmode.get()=='Play' and not shift:self.play([n])
    def play(self,ns):
        def f():
            if ns:
                try:self.preview.play([self.hz[n] for n in sorted(ns)],self.tone.get())
                except ImportError as e:raise ValueError('Local audio needs numpy and sounddevice. Run Install Audio Dependencies.bat first.') from e
        self.guard(f)
    def load(self):
        def f():
            p=filedialog.askopenfilename(filetypes=[('Tuning files','*.scl *.csv')]);
            if not p:return
            text=Path(p).read_text(encoding='utf-8-sig')
            source=None
            if Path(p).suffix.lower()=='.csv':w=compile_hz(text)
            else:
                k=default_map()
                if messagebox.askyesno('Mapping','Attach KBM?'):
                    kpath=filedialog.askopenfilename(filetypes=[('Keyboard mapping','*.kbm')]);
                    if kpath:k=parse_kbm(Path(kpath).read_text(encoding='utf-8-sig'))
                w,_=compile_scale(parse_scl(text),k)
                if k==default_map():source=text
            self.d=model.from_words(w);
            if source is not None:self.d['source_scl']=source
            self.locks=set();self.name.set(Path(p).stem[:12]);self.record('Import '+Path(p).stem,-1)
        self.guard(f)
    def export(self):
        def f():
            text=self.d.get('source_scl') or model.scl(self.d);p=filedialog.asksaveasfilename(defaultextension='.scl');
            if p:Path(p).write_text(text,encoding='utf-8')
        self.guard(f)
    def export_csv(self):
        def f():
            p=filedialog.asksaveasfilename(defaultextension='.csv');
            if p:Path(p).write_text(model.csv_text(self.hz),encoding='utf-8')
        self.guard(f)
    def save_session(self):
        def f():
            p=filedialog.asksaveasfilename(defaultextension='.json');
            if p:Path(p).write_text(json.dumps(dict(version=2,history=self.history,node=self.node,weights=[v.get() for v in self.weights]),indent=2))
        self.guard(f)
    def open_session(self):
        def f():
            p=filedialog.askopenfilename(filetypes=[('Studio session','*.json')]);
            if not p:return
            data=json.loads(Path(p).read_text());history=data['history'];node=data['node'];weights=data['weights']
            if not history or not 0<=node<len(history) or len(weights)!=4 or not all(0<=v<=1 for v in weights):raise ValueError('Invalid session')
            for i,h in enumerate(history):
                if 'mapping' not in h:h['mapping']=dict(kind='harmonic',root=h['root'],notes=h['notes'],period=2.);h['locks']=data.get('locks',[])
                model.validate(h['mapping']);limit=len(h['mapping']['notes']) if h['mapping']['kind']=='harmonic' else 128
                if not -1<=h['parent']<i or not set(h['locks'])<=set(range(limit)):raise ValueError('Invalid ancestry or locks')
            self.history=history
            for v,w in zip(self.weights,weights):v.set(w)
            self.restore(node)
        self.guard(f)
    def send(self,save):
        def f():
            if self.busy:raise ValueError('A transfer is already in progress')
            import mido;mido.set_backend('mido.backends.rtmidi');port=self.port.get()
            if port not in mido.get_output_names():raise ValueError('Select an available MIDI output')
            frames=messages(model.words(self.d),int(self.slot.get()) if save else None,self.name.get() if save else None)
            if not messagebox.askyesno('Confirm MIDI transfer',f'{port}\n'+(f'Overwrite slot {self.slot.get()} ({self.name.get()})?' if save else 'Upload pitch table to RAM only?')):return
            self.busy=True;self.status.set('Sending… do not disconnect or power off FM1')
            def run():
                try:
                    with mido.open_output(port) as output:transmit(output,frames,mido.Message.from_bytes)
                    self.results.put('Sent; no device acknowledgement. Verify by playing and recalling.')
                except Exception as e:self.results.put('Transfer failed: '+str(e)+'; retry complete upload before saving.')
            threading.Thread(target=run,daemon=False).start()
        self.guard(f)
if __name__=='__main__':
    win=tk.Tk();Studio(win);win.mainloop()
