import json
import math
import time
import re
import tkinter as tk
from tkinter import ttk, colorchooser
import winsound
import win32api, win32gui, win32con
import flexible
import i18n
from i18n import tr

NAVY='#153950'
BG='#F4F6F8'
HOVER='#27536C'
GREEN='#008348'
CHOICES={'size':('small','medium','large'),'position':('center','topRight','bottomRight'),
         'timeout':(0,3,5,10,15,20,30,60),'fontSize':(12,14,15,16,18,20,24,28)}
DEFAULT=dict(size='medium',position='center',timeout=10,pauseHover=True,fontSize=15,fontColor=NAVY,sound=True)


def config_path():
    return i18n.CONFIG.with_name('alerts.json')


def load():
    prefs=DEFAULT.copy()
    try:
        saved=json.loads(config_path().read_text('utf8'))
        if isinstance(saved,dict):
            for k,options in CHOICES.items():
                if saved.get(k) in options:
                    prefs[k]=saved[k]
            if re.fullmatch('#[a-fA-F0-9]{6}',str(saved.get('fontColor'))):
                prefs['fontColor']=saved['fontColor']
            if isinstance(saved.get('pauseHover'),bool):
                prefs['pauseHover']=saved['pauseHover']
            if isinstance(saved.get('sound'),bool):
                prefs['sound']=saved['sound']
    except (ValueError,OSError):
        pass
    return prefs


def persist(prefs):
    path=config_path()
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(prefs),encoding='utf8')
    tmp.replace(path)


def settings(dialog,prefs,sound):
    d=dialog(tr('alert'))
    form=ttk.Frame(d,padding=(24,18))
    form.pack(fill='both',expand=True)
    draft=prefs.copy()
    fields={}
    def label(key,v):
        if key=='timeout':
            return tr('seconds',v) if v else tr('never')
        return f'{v} pt' if key=='fontSize' else tr(v)
    for n,(key,options) in enumerate(CHOICES.items()):
        ttk.Label(form,text=tr(key)).grid(row=n,column=0,sticky='w',pady=9,padx=(0,32))
        box=ttk.Combobox(form,width=23,state='readonly',values=[label(key,x) for x in options])
        box.current(options.index(prefs[key]))
        box.grid(row=n,column=1,sticky='ew')
        fields[key]=box
    ttk.Label(form,text=tr('fontColor')).grid(row=4,column=0,sticky='w',pady=8)
    def choose():
        color=colorchooser.askcolor(draft['fontColor'],parent=d,title=tr('fontColor'))[1]
        if color:
            draft['fontColor']=color
            swatch.configure(text='●   '+color,fg=color)
    swatch=tk.Button(form,text='●   '+draft['fontColor'],fg=draft['fontColor'],bg='#E9EFF4',activebackground='#CDDEED',
                     command=choose,relief='solid',bd=1,cursor='hand2')
    swatch.grid(row=4,column=1,sticky='ew')
    audible=tk.BooleanVar(value=sound.get())
    ttk.Checkbutton(form,text=tr('sound'),variable=audible).grid(row=5,column=1,sticky='w',pady=8)
    pause=tk.BooleanVar(master=d,value=prefs.get('pauseHover',True))
    hover=ttk.Checkbutton(form,text=tr('pauseHover'),variable=pause)
    hover.grid(row=6,columnspan=2,sticky='w',pady=6)
    def enable_pause(event=None):
        hover.configure(state='normal' if fields['timeout'].current() else 'disabled')
    fields['timeout'].bind('<<ComboboxSelected>>',enable_pause)
    enable_pause()
    def values():
        draft.update({k:CHOICES[k][box.current()] for k,box in fields.items()})
        return dict(draft,sound=audible.get(),pauseHover=pause.get())
    def save():
        chosen=values()
        persist(chosen)
        prefs.update(chosen)
        sound.set(chosen['sound'])
        d.destroy()
    actions=ttk.Frame(form)
    actions.grid(row=7,columnspan=2,sticky='ew',pady=(14,0))
    ttk.Button(actions,text=tr('test'),command=lambda:show(d,values())).pack(side='left')
    ttk.Button(actions,text=tr('save'),style='Accent.TButton',command=save).pack(side='right')
    ttk.Button(actions,text=tr('cancel'),style='Muted.TButton',command=d.destroy).pack(side='right',padx=8)
    return d


def content(result):
    if result is None:
        return 'WF-001',tr('demoItem'),1,[([(tr('ref'),'SO-202601')],tr('demoA')),
                                        ([(tr('ref'),'SO-202615')],tr('demoB'))]
    r=result['record']
    hit=result.get('hit')
    if not hit:
        return r['Parent SKU'],'',result['matchCount'],[(
            [(tr(h),r[h]) for h in ('Order NO','Tracking No') if r[h]],r['SKU/Parts'])]
    cfg=hit['config']
    heads=cfg['heads']
    rows=hit['rows']
    item=flexible.find(heads,'item','Artikelbezeichnung','Bezeichnung')
    focus=cfg['focus']
    name=''
    if item in cfg['popup'] and item not in (focus,cfg['key']) and len({row[item] for row in rows})==1:
        name=rows[0][item]
    groups=[]
    for row in rows:
        meta=[]
        for i in cfg['popup']:
            if i in (cfg['key'],focus) or (name and i==item) or not row[i]:
                continue
            label=heads[i] if heads[i] and heads.count(heads[i])==1 else flexible.labels(heads)[i]
            meta.append((label,row[i]))
        groups.append((meta,row[focus] if focus is not None else ''))
    return r['Parent SKU'],name,result['matchCount'],groups


class Countdown:
    def __init__(self,pop,button,prefs):
        self.pop,self.button=pop,button
        self.over=False
        self.face=tk.Canvas(button.master,bg=NAVY,highlightthickness=0,bd=0,cursor='hand2')
        self.face.place(in_=button,relwidth=1,relheight=1)
        self.face.bind('<Configure>',lambda e:self.paint())
        self.face.bind('<Enter>',lambda e:self.highlight(True))
        self.face.bind('<Leave>',lambda e:self.highlight(False))
        self.face.bind('<ButtonRelease-1>',lambda e:button.invoke() if
                       0<=e.x<self.face.winfo_width() and 0<=e.y<self.face.winfo_height() else None)
        self.remaining=prefs['timeout']
        self.hover=prefs.get('pauseHover',True)
        self.paused=False
        self.last=time.monotonic()
        self.tick()

    def inside(self):
        x,y=self.pop.winfo_pointerxy()
        widget=self.pop.winfo_containing(x,y)
        return widget is not None and widget.winfo_toplevel()==self.pop

    def pointer_over_button(self):
        # A non-activating popup can appear under a stationary pointer.
        # Check the actual visible control even when Tk misses a crossing.
        if not self.face.winfo_ismapped():
            return False
        return win32gui.WindowFromPoint(win32api.GetCursorPos())==self.face.winfo_id()

    def highlight(self,over):
        self.over=over
        self.paint()

    def paint(self):
        n=math.ceil(self.remaining)
        color=GREEN if self.over else NAVY
        seconds=tr('countUnit',n)
        c=self.face
        w,h=c.winfo_width(),c.winfo_height()
        state=(seconds,color,i18n.lang,w,h)
        if getattr(self,'painted',None)==state:return
        self.painted=state
        self.button.config(text=tr('yes'),bg=color)
        c.config(bg=color)
        c.delete('all')
        left,right=('（','）') if i18n.lang=='zh' else ('  (',')')
        x=0
        for tag,text,fg in [('confirm',tr('yes')+left,'white'),('seconds',seconds,'#FF6464'),('end',right,'white')]:
            item=c.create_text(x,h/2,text=text,anchor='w',font=self.button['font'],fill=fg,tags=tag)
            x=c.bbox(item)[2]-1
        c.move('all',(w-x)//2,0)

    def tick(self):
        now=time.monotonic()
        if not self.paused:self.remaining-=now-self.last
        if self.remaining<=0:
            self.pop.destroy()
            return
        self.last=now
        self.over=self.pointer_over_button()
        self.paused=self.hover and (self.over or self.inside())
        self.paint()
        self.pop.after(80,self.tick)


def show(parent,prefs,result=None):
    if prefs['sound']:
        winsound.MessageBeep()
    pop=tk.Toplevel(parent)
    pop.withdraw()
    pop.overrideredirect(True)
    pop.attributes('-topmost',True)
    pop.configure(bg='#c6d6de',padx=1,pady=1)
    left,top,right,bottom=win32api.GetMonitorInfo(win32api.MonitorFromWindow(
        parent.winfo_id(),win32con.MONITOR_DEFAULTTONEAREST))['Work']
    width=min({'small':480,'medium':620,'large':780}[prefs['size']],right-left-30)
    def label(frame,bg,fg,size,weight='normal'):
        return tk.Label(frame,bg=bg,fg=fg,font=('Microsoft YaHei UI',size,weight),wraplength=width-80)
    body=tk.Frame(pop,bg=BG)
    body.pack(fill='both',expand=True)
    band=tk.Frame(body,bg=NAVY)
    band.pack(fill='x')
    title=label(band,NAVY,'white',16,'bold')
    title.pack(pady=13)
    close=tk.Button(band,text='×',bg=NAVY,fg='white',font=('Segoe UI',16),bd=0,
                    cursor='hand2',command=pop.destroy,activebackground=HOVER,activeforeground='white')
    close.place(relx=1,x=-12,rely=.5,anchor='e')
    success=label(body,BG,'#00845e',13,'bold')
    success.pack(pady=(13,9))
    identity=tk.Frame(body,bg='#E9EFF4')
    identity.pack(fill='x',padx=28)
    code=label(identity,'#E9EFF4','#c00000',21,'bold')
    code.pack(pady=(6,1))
    item=label(identity,'#E9EFF4',NAVY,11)
    item.pack(pady=(0,6))
    panel=tk.Frame(body,bg='white')
    panel.pack(fill='both',expand=True,padx=28,pady=(12,0))
    bottom_area=tk.Frame(body,bg=BG)
    bottom_area.pack(side='bottom',fill='x',before=panel)
    counts=label(bottom_area,BG,'#516c7b',11)
    counts.pack(pady=12)
    dismiss=tk.Button(bottom_area,bg=NAVY,fg='white',bd=0,activebackground=GREEN,
                      activeforeground='white',width=20,pady=8,font=('Microsoft YaHei UI',11,'bold'),
                      cursor='hand2',command=pop.destroy)
    dismiss.pack(pady=(0,18))
    text=tk.Text(panel,wrap='char',bg='white',fg='#526d81',bd=0,highlightthickness=0,
                 padx=10,pady=8,width=1,height=1,font=('Microsoft YaHei UI',10))
    scroll=ttk.Scrollbar(panel,command=text.yview)
    text.configure(yscrollcommand=scroll.set)
    text.pack(fill='both',expand=True)
    text.tag_configure('meta',justify='center',spacing1=4,spacing3=4)
    text.tag_configure('focus',justify='center',foreground=prefs['fontColor'],
                       font=('Microsoft YaHei UI',prefs['fontSize'],'bold'),spacing1=4,spacing3=6)
    text.tag_configure('rule',justify='center',foreground='#dce6ed',font=('Segoe UI',7))
    def render():
        sku,name,number,groups=content(result)
        title.configure(text=tr('name'))
        success.configure(text='✓   '+tr('success')+('   ·   '+tr('test') if result is None else ''))
        code.configure(text=sku)
        item.configure(text=name)
        if not name:
            item.pack_forget()
        counts.configure(text=f"{tr('entries')}   {len(groups)}      │      {tr('scans')}   {number}")
        if hasattr(pop,'timer'):pop.timer.paint()
        else:dismiss.configure(text=tr('yes'))
        text.configure(state='normal')
        text.delete('1.0','end')
        lines=[]
        for meta,focus in groups:
            if lines and (meta or focus):
                lines.append(('─'*36,'rule'))
            for field,value in meta:
                lines.append((f'{field}    {value}','meta'))
            if focus:
                lines.append((focus,'focus'))
        for i,(line,tag) in enumerate(lines):
            text.insert('end',line+('\n' if i<len(lines)-1 else ''),tag)
        text.configure(state='disabled')
        text.yview_moveto(0)
        pop.update_idletasks()
    pop.translate_popup=lambda:(render(),pop.after(100,fit))
    render()
    base=pop.winfo_reqheight()-text.winfo_reqheight()
    maxh=bottom-top-32
    height=min(maxh,base+{ 'small':140,'medium':180,'large':250 }[prefs['size']])
    def position(h):
        loc=prefs['position']
        x=(left+right-width)//2 if loc=='center' else right-width-16
        y=(top+bottom-h)//2 if loc=='center' else (top+16 if loc=='topRight' else bottom-h-16)
        pop.geometry(f'{width}x{h}+{x}+{y}')
    position(height)
    pop.update_idletasks()
    hwnd=win32gui.GetParent(pop.winfo_id()) or pop.winfo_id()
    win32gui.SetWindowLong(hwnd,-20,win32gui.GetWindowLong(hwnd,-20)|win32con.WS_EX_NOACTIVATE)
    pop.deiconify()
    pop.update_idletasks()
    def fit():
        if not pop.winfo_exists():
            return
        if text.yview()[1]-text.yview()[0]<.999:
            if not scroll.winfo_manager():
                scroll.pack(side='right',fill='y',before=text)
        else:
            scroll.pack_forget()
    pop.after(100,fit)
    if result is None and parent.grab_current()==parent:
        pop.grab_set()
        def restore(e):
            if e.widget==pop and parent.winfo_viewable():
                parent.grab_set()
        pop.bind('<Destroy>',restore)
    if prefs['timeout']:
        pop.timer=Countdown(pop,dismiss,prefs)
    return pop

