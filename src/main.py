import csv, getpass, platform, sys, winsound
import tkinter as tk
import win32api, win32gui, win32con
from tkinter import ttk, filedialog as fd
from pathlib import Path
from openpyxl import load_workbook
import finder as f
import flexible as flex
import shutil
import json
from scanner import Reader
import about, i18n, alerts, guide
from alerts import NAVY,HOVER,BG
SURFACE="#E9EFF4"
from about import VERSION
from i18n import tr, ASSETS

def center_window(window,parent):
    # Work in Windows frame coordinates, including borders and title bars.
    window.update_idletasks()
    def handle(widget):
        return win32gui.GetParent(widget.winfo_id()) or widget.winfo_id()
    owner=handle(parent)
    hwnd=handle(window)
    left,top,right,bottom=win32gui.GetWindowRect(owner)
    a,b,c,d=win32api.GetMonitorInfo(win32api.MonitorFromWindow(owner,2))['Work']
    x,y,r,t=win32gui.GetWindowRect(hwnd)
    width,height=r-x,t-y
    px=max(a,min((left+right-width)//2,c-width))
    py=max(b,min((top+bottom-height)//2,d-height))
    win32gui.SetWindowPos(hwnd,0,px,py,0,0,win32con.SWP_NOSIZE|win32con.SWP_NOZORDER|win32con.SWP_NOACTIVATE)

def show_error(parent,title,text):
    previous=parent.grab_current()
    w=tk.Toplevel(parent,bg='white')
    w.title(title)
    w.transient(parent)
    w.resizable(False,False)
    w.iconbitmap(str(ASSETS/'scanner.ico'))
    tk.Label(w,text='✕',fg='#bf3515',bg='white',font=('Segoe UI',18,'bold')).grid(row=0,column=0,padx=(20,0))
    tk.Label(w,text=text,bg='white',wraplength=430,justify='left').grid(row=0,column=1,padx=22,pady=30)
    bar=ttk.Frame(w,padding=(16,10))
    bar.grid(row=1,column=0,columnspan=2,sticky='ew')
    btn=ttk.Button(bar,text=tr('yes'),style='Accent.TButton',command=w.destroy)
    btn.pack(side='right')
    for key in ('<Return>','<KP_Enter>','<Escape>'):
        w.bind(key,lambda event:w.destroy())
    center_window(w,parent)
    w.grab_set()
    btn.focus_set()
    parent.wait_window(w)
    if previous and previous.winfo_exists():
        previous.grab_set()

def confirm(parent,title,text):
    d=dialog(title)
    d.transient(parent)
    ttk.Label(d,text=text,wraplength=420,padding=20).pack()
    buttons=row(d)
    result=[]
    def accept():
        result.append(True)
        d.destroy()
    ttk.Button(buttons,text=tr('yes'),style='Accent.TButton',command=accept).pack(side='right',padx=10)
    ttk.Button(buttons,text=tr('cancel'),style='Muted.TButton',command=d.destroy).pack(side='right')
    d.bind('<Escape>',lambda e:d.destroy())
    center_window(d,parent)
    parent.wait_window(d)
    if parent!=root:
        parent.grab_set()
    return bool(result)

def report(kind,exc,tb):
    code=str(exc)
    if code not in i18n.texts:
        code='error'
    show_error(root.grab_current() or root,'WarehouseFinder',tr(code)+('' if str(exc)==code else '\n'+str(exc)))

def notify(key,*args):
    global last
    last=(key,*args)
    status.set(tr(*last))

def menu(owner,actions):
    if hasattr(owner,'panel'):
        owner.panel.destroy()
    owner.panel=panel=tk.Menu(owner,tearoff=False,bg='white',fg=NAVY,activebackground=SURFACE,activeforeground=NAVY)
    for key,fn in actions:
        panel.add_command(label='  '+tr(key)+'  ',command=fn)
    try:
        panel.tk_popup(owner.winfo_rootx(),owner.winfo_rooty()+owner.winfo_height())
    finally:
        panel.grab_release()


def open_about():
    window=dialog(tr('about'))
    page=ttk.Frame(window,padding=(24,18))
    page.pack(fill='both',expand=True)
    about.render(page,icon)
    return page


def open_options():
    return alerts.settings(dialog,prefs,sound)


def save_sound():
    prefs['sound']=sound.get()
    alerts.persist(prefs)


def switch(n):
    tabs.select(n)
    (search_entry if n==0 else query).focus_set()


def badge(index,count,selected):
    canvas=badges[index]
    canvas.delete('all')
    ink='white' if selected else '#627789'
    fill=NAVY if selected else SURFACE
    item=canvas.create_text(0,0,text=str(count),font=('Segoe UI',10,'bold'),fill=ink)
    x,y,r,b=canvas.bbox(item)
    h=max(22,b-y+4)
    w=max(h+4,r-x+16)
    canvas.configure(width=w,height=h)
    canvas.create_line(h/2,h/2,w-h/2,h/2,width=h-1,capstyle='round',fill=fill)
    canvas.coords(item,w/2,h/2)
    canvas.tag_raise(item)

def nav_color(event=None):
    for n,link in enumerate(links):
        selected=tabs.index('current')==n
        link.master.master.configure(bg=NAVY if selected else BG)
        badge(n,len(items) if n==0 else len(records),selected)
        link.configure(fg=NAVY if selected else '#627789')


def load_monitor():
    defaults=dict(gap=300,mean=80,showStart=True)
    try:
        config=json.loads(monitor_path.read_text('utf8'))
        if isinstance(config,dict) and type(config.get('showStart')) is bool and all(
                type(config.get(k)) is int and 1<=config[k]<=1000 for k in ('gap','mean')):
            return {k:config[k] for k in defaults}
    except (OSError,ValueError):
        pass
    return defaults


def save_monitor(**changes):
    updated=dict(monitor,**changes)
    monitor_path.parent.mkdir(exist_ok=True,parents=True)
    monitor_path.write_text(json.dumps(updated),encoding='utf8')
    monitor.update(updated)
    reader.timings(monitor['gap'],monitor['mean'])


def monitor_options():
    d=dialog(tr('scanPrefs'))
    form=ttk.Frame(d,padding=18)
    form.pack()
    boxes={}
    for i,k in enumerate(('gap','mean')):
        ttk.Label(form,text=tr(k)).grid(row=i,column=0,pady=8,sticky='w',padx=8)
        box=ttk.Spinbox(form,from_=1,to=1000,width=9)
        box.set(monitor[k])
        box.grid(row=i,column=1)
        boxes[k]=box
    tip=tk.BooleanVar(value=monitor['showStart'])
    ttk.Checkbutton(form,text=tr('showStart'),variable=tip).grid(row=2,columnspan=2,pady=10)
    ttk.Label(form,text=tr('speedNote'),wraplength=380,foreground='#627789').grid(row=3,columnspan=2)
    def save():
        for box in boxes.values():
            if not box.get().isascii() or not box.get().isdigit() or not 1<=int(box.get())<=1000:
                show_error(d,tr('scanPrefs'),'1 – 1000 ms')
                return
        save_monitor(showStart=tip.get(),**{k:int(box.get()) for k,box in boxes.items()})
        d.destroy()
    ttk.Button(form,text=tr('save'),style='Accent.TButton',command=save).grid(row=4,columnspan=2,pady=14)


def scan_state():
    active=reader.mode=='on'
    mode.set('●  '+tr('monitorActive') if active else tr('ready' if items else 'needList'))
    lamp.configure(fg='#086746' if active else '#627789')
    scan.configure(text=tr('halt' if active else 'listen'),state='normal' if items else 'disabled',
                   bg='#138A55' if active else NAVY if items else '#DCE5ED',
                   activebackground='#09663E' if active else HOVER)
    root.title(f"{'● '+tr('listening')+'   ·   ' if active else ''}WarehouseFinder   ·   {tr('name')}   ·   V{VERSION} {tr('edition')}")


def monitoring_dialog(exiting=False):
    d=dialog(tr('name'))
    ttk.Label(d,text='✓   '+tr('listening'),foreground='#008460',font=('Microsoft YaHei UI',14,'bold')).pack(pady=14)
    ttk.Label(d,text=tr('exitAsk' if exiting else 'scanTip'),wraplength=410,justify='center',padding=(24,8)).pack()
    skip=tk.BooleanVar()
    if not exiting:
        ttk.Label(d,text=tr('speedNote'),foreground='#627789',wraplength=400,justify='center',padding=10).pack()
        ttk.Checkbutton(d,text=tr('skipTip'),variable=skip).pack(pady=8)
    def finish(action):
        if skip.get():
            save_monitor(showStart=False)
        d.destroy()
        if action=='minimize':
            root.iconify()
        elif action=='quit':
            reader.stop()
            root.destroy()
    buttons=ttk.Frame(d,padding=18)
    buttons.pack()
    for key in (('minimize','quit','cancel') if exiting else ('minimize','ok')):
        ttk.Button(buttons,text=tr(key),style='Accent.TButton' if key=='minimize' else 'TButton',
                   command=lambda k=key:finish(k)).pack(side='left',padx=5)
    return d


def close_main():
    if reader.mode=='on':
        return monitoring_dialog(True)
    root.destroy()


def start_stop():
    if reader.mode=='on':
        reader.stop()
        notify('offNote')
    elif items:
        reader.start()
        notify('listening')
        if monitor['showStart']:
            monitoring_dialog()


def captions():
    for widget,key in zip(links,('list','history')):
        widget.configure(text=tr(key))
    nav_color()
    source.configure(text=(tr('rows',len(items))+' · '+imported if items else tr('noList')))
    filename_label.configure(text=filename or '—')


def full_list():
    if layout:
        return layout['heads'],items
    return list(f.EXCEL_HEADERS),[[record[k] for k in f.EXCEL_HEADERS] for record in items]


def export_list(parent=None):
    if not items:
        notify('noList')
        return False
    dest=fd.asksaveasfilename(parent=parent or root,defaultextension='.xlsx',
            filetypes=[('Excel','*.xlsx')],initialfile='WarehouseFinder-list.xlsx')
    if not dest:
        return False
    flex.export_list(Path(dest),*full_list())
    notify('saved',dest)
    return True


def replace_prompt(parent):
    d=dialog(tr('loadList'))
    d.transient(parent)
    ttk.Label(d,text=tr('replaceList',len(items)),padding=20,wraplength=480).pack()
    proceed=[]
    def accept(save):
        if save and not export_list(d):
            return
        proceed.append(True)
        d.destroy()
    buttons=row(d)
    for key,fn in [('exportFirst',lambda:accept(True)),('direct',lambda:accept(False)),('cancel',d.destroy)]:
        ttk.Button(buttons,text=tr(key),command=fn).pack(side='left',padx=6)
    center_window(d,parent)
    parent.wait_window(d)
    parent.grab_set()
    return bool(proceed)


def filter_rows(*_):
    term=keyword.get().strip().casefold()
    targets.delete(*targets.get_children())
    checked.clear()
    for i,r in enumerate(items):
        values=r if layout else [r[h] for h in cols]
        if term and not any(term in str(v).casefold() for v in values):
            continue
        targets.insert('', 'end',iid=str(i),text='☐',tags=('alt',) if i%2 else (),values=values)
    targets.heading('#0',text='☐')
    total.configure(text=f'{len(targets.get_children())} / {len(items)}')


def check_row(e):
    if targets.identify_column(e.x)!='#0':
        return
    iid=targets.identify_row(e.y)
    ids=targets.get_children()
    if not ids:
        return 'break'
    if iid:
        checked.symmetric_difference_update({iid})
    elif targets.identify_region(e.x,e.y)=='heading':
        if len(checked)==len(ids):
            checked.clear()
        else:
            checked.update(ids)
    for key in ([iid] if iid else ids):
        targets.item(key,text='☑' if key in checked else '☐')
    targets.heading('#0',text='☑' if len(checked)==len(ids) else '☐')
    return 'break'


def delete_rows():
    chosen=checked or set(targets.selection())
    if not chosen:
        notify('select')
        return
    if not confirm(root,tr('delete'),tr('deleteRows',len(chosen))):
        return
    heads,rows=full_list()
    remaining=[r for i,r in enumerate(rows) if str(i) not in chosen]
    flex.save(remaining,layout or flex.defaults(heads),filename,operator,'',current)
    refresh()


def translate(event=None):
    if event:
        i18n.select(i18n.LANGS[language.current()])
    heading.configure(text=tr('name'))
    guide_btn.configure(text='  '+tr('guide'))
    options.configure(text='⚙  '+tr('options'))
    for index,key in enumerate(('loadList','listen')):
        steps[index].configure(text=f'{index+1:02d}    {tr(key)}')
    add.configure(text='＋  '+tr('add'))
    imp.configure(text=tr('import')+'   ▾')
    test.configure(text='▷   '+tr('test'))
    for widget,key in labels:
        widget.configure(text=tr(key))
    headings()
    for h in hist:
        log.heading(h,text=tr(h),anchor='e' if i18n.lang=='ar' else 'w')
    captions()
    scan_state()
    notify(*last)
    for w in root.winfo_children():
        if hasattr(w,'translate_popup'):
            w.translate_popup()
    root.update_idletasks()
    # Choose the largest shared title font that leaves room for both actions.
    for size in (19,17,15,13):
        for label in (brand,heading):
            label.configure(font=('Microsoft YaHei UI',size,'bold'))
        root.update_idletasks()
        if header.winfo_reqwidth()<=min(1080,root.winfo_screenwidth()-60):
            break
    root.minsize(max(820,header.winfo_reqwidth()+20,setup.winfo_reqwidth()+90,tools_bar.winfo_reqwidth()+62),580)
    if event:
        root.focus_set()


KEY='Parent SKU'
operator=getpass.getuser()
computer=platform.node()
def read(path,selected=None):
    if path.suffix.lower()=='.csv':
        with path.open(encoding='utf-8-sig',newline='') as stream:
            sample=stream.read(4096)
            stream.seek(0)
            return list(csv.reader(stream,delimiter=';' if sample.count(';')>sample.count(',') else ',')), 'CSV'
    book=load_workbook(path,read_only=True,data_only=True)
    try:
        sheet=book[selected] if selected else book['配件管理'] if '配件管理' in book.sheetnames else book.worksheets[0]
        return list(sheet.values),sheet.title
    finally:
        book.close()

def mapped(rows,key,details):
    heads=[f.clean(x) for x in rows[0]]
    mapping={h:heads.index(h) for h in f.EXCEL_HEADERS if h in heads}
    mapping[KEY]=heads.index(key)
    if details:
        mapping['SKU/Parts']=heads.index(details)
    return [f.EXCEL_HEADERS]+[[r[mapping[h]] if h in mapping and mapping[h]<len(r) else '' for h in f.EXCEL_HEADERS] for r in rows[1:]]

def dialog(title):
    d=tk.Toplevel(root)
    d.title(title)
    d.configure(bg='white')
    d.iconbitmap(str(ASSETS/'scanner.ico'))
    tk.Label(d,text=title,bg=NAVY,fg='white',font=('Microsoft YaHei UI',13,'bold'),pady=11).pack(fill='x')
    d.bind('<Escape>',lambda e:d.destroy())
    d.transient(root)
    d.after_idle(lambda: center_window(d,root) if d.winfo_exists() else None)
    d.grab_set()
    return d

def template():
    name=fd.asksaveasfilename(defaultextension='.xlsx',initialfile=f'WarehouseFinder-{i18n.lang}.xlsx',
                              filetypes=[('Excel','*.xlsx')])
    if name:
        shutil.copyfile(ASSETS/'templates'/f'{i18n.lang}.xlsx',name)
        notify('saved',name)


def card_frame(parent,expand=False):
    base=tk.Canvas(parent,bg=BG,highlightthickness=0,bd=0,width=1,height=1)
    base.pack(fill='both' if expand else 'x',expand=expand)
    def draw(event):
        w,h=event.width-1,event.height-1
        radius=12
        base.delete('panel')
        base.create_polygon(radius,0,w-radius,0,w,0,w,radius,w,h-radius,w,h,w-radius,h,
                            radius,h,0,h,0,h-radius,0,radius,0,0,smooth=True,
                            fill='white',outline='#d7e3eb',tags='panel')
    base.bind('<Configure>',draw)
    content=tk.Frame(base,bg='white')
    content.pack(fill='both',expand=True,padx=9,pady=8)
    return content


def attach_scrollbars(frame,t):
    frame.rowconfigure(0,weight=1)
    frame.columnconfigure(0,weight=1)
    t.grid(row=0,column=0,sticky='nsew')
    for axis,side in (('x','horizontal'),('y','vertical')):
        scroll=ttk.Scrollbar(frame,orient=side,command=getattr(t,axis+'view'))
        scroll.grid(row=int(axis=='x'),column=int(axis=='y'),sticky='nsew')
        def update(start,end,bar=scroll):
            bar.set(start,end)
            if float(start)<=0 and float(end)>=1:
                if bar.winfo_manager():
                    bar.grid_remove()
            elif not bar.winfo_manager():
                bar.grid()
        t.configure(**{axis+'scrollcommand':update})


def grid(parent,heads,height):
    frame=ttk.Frame(parent)
    frame.pack(fill='both',expand=True,pady=4)
    ids=[f'field{i}' for i in range(len(heads))]
    t=ttk.Treeview(frame,columns=ids,show='headings',height=height,selectmode='browse')
    for col,name in zip(ids,heads):
        t.heading(col,text=name,anchor='w')
        t.column(col,width=155,stretch=False)
    attach_scrollbars(frame,t)
    return t


def load():
    name=fd.askopenfilename(filetypes=[('Excel / CSV','*.xlsx *.xlsm *.csv')])
    if name:
        configure_fields(Path(name))


def configure_fields(path=None):
    if not path and not current:
        notify('select')
        return
    if path and path.suffix.lower()!='.csv':
        book=load_workbook(path,read_only=True,data_only=True)
        try:
            sheets=book.sheetnames
        finally:
            book.close()
    else:
        sheets=['CSV'] if path else [tr('list')]
    d=dialog(tr('import' if path else 'settings'))
    d.geometry('900x700')
    d.minsize(720,520)
    main=ttk.Frame(d,padding=12)
    main.pack(fill='both',expand=True)
    top=row(main)
    ttk.Label(top,text=tr('sheet')).pack(side='left')
    sheet=ttk.Combobox(top,values=sheets,state='readonly',width=22)
    sheet.current(sheets.index('配件管理') if '配件管理' in sheets else 0)
    sheet.pack(side='left',padx=8)
    ttk.Label(top,text=tr('header')).pack(side='left')
    number=ttk.Spinbox(top,from_=1,to=1048576,width=6)
    number.set(1)
    number.pack(side='left',padx=8)
    if not path:
        top.pack_forget()
    body=ttk.Frame(main)
    footer=row(main)
    footer.pack_configure(side='bottom')
    body.pack(fill='both',expand=True)
    remember=tk.BooleanVar(value=True)
    ttk.Checkbutton(footer,text=tr('remember'),variable=remember).pack(side='left')
    submit_button=ttk.Button(footer,style='Accent.TButton',text=tr('import' if path else 'save'),state='disabled')
    submit_button.pack(side='right')
    ttk.Button(footer,text=tr('cancel'),style='Muted.TButton',command=d.destroy).pack(side='right',padx=8)
    def preview():
        submit_button.configure(state='disabled')
        for child in body.winfo_children():
            child.destroy()
        source=(sheet.get(),number.get())
        if path:
            if not number.get().isdigit():
                raise ValueError('invalid')
            raw,title=read(path,sheet.get())
            heads,rows=flex.parse(raw,int(number.get()))
            cfg=flex.preset(heads)
        else:
            title=''
            heads=layout['heads'] if layout else list(f.EXCEL_HEADERS)
            rows=items if layout else [[r[h] for h in heads] for r in items]
            cfg=layout or flex.defaults(heads)
        remember.set(cfg['remember'])
        names=flex.labels(heads)
        selectors=row(body)
        def pick(col,label,selected,optional):
            ttk.Label(selectors,text=tr(label)).grid(row=0,column=col,sticky='w')
            box=ttk.Combobox(selectors,values=(['—'] if optional else [])+names,state='readonly',width=24)
            box.grid(row=1,column=col,sticky='ew',padx=(0,8))
            selectors.columnconfigure(col,weight=1)
            box.current(0 if selected is None else selected+int(optional))
            return box
        key=pick(0,'choosekey',cfg['key'],False)
        focus=pick(1,'chooseemphasis',cfg['focus'],True)
        expiry=pick(2,'chooseuntil',cfg['expiry'],True)
        ttk.Label(body,text=tr('toggle'),foreground=NAVY).pack(anchor='w')
        choices=grid(body,[tr('column'),tr('visible'),tr('popup')],5)
        choices.column('field0',width=330,stretch=True)
        for col in ('field1','field2'):
            choices.column(col,anchor='center')
            choices.heading(col,anchor='center')
        flags=[set(cfg[k]) for k in ('visible','popup')]
        def redraw():
            for i,name in enumerate(names):
                values=[name]+['✓' if i in flag or i==key.current() else '—' for flag in flags]
                if choices.exists(str(i)):
                    choices.item(str(i),values=values)
                else:
                    choices.insert('','end',iid=str(i),values=values)
        def toggle(e):
            iid=choices.identify_row(e.y)
            col=choices.identify_column(e.x)
            if iid and col in ('#2','#3') and int(iid)!=key.current():
                flags[int(col[1])-2].symmetric_difference_update({int(iid)})
                redraw()
        choices.bind('<Button-1>',toggle)
        key.bind('<<ComboboxSelected>>',lambda e:redraw())
        redraw()
        ttk.Label(body,text=tr('preview')+'    ·    '+tr('rows',len(rows)),foreground=NAVY).pack(anchor='w')
        sample=grid(body,names,4)
        for r in rows[:20]:
            sample.insert('','end',values=r)
        def commit():
            if source!=(sheet.get(),number.get()):
                preview()
                return
            new=dict(heads=heads,key=key.current(),focus=focus.current()-1 if focus.current() else None,
                     expiry=expiry.current()-1 if expiry.current() else None,remember=remember.get(),
                     visible=sorted(flags[0]|{key.current()}),popup=sorted(flags[1]|{key.current()}))
            if path and items and not replace_prompt(d):
                return
            counts=flex.save(rows,new,path.name if path else '',operator,title,None if path else current)
            d.destroy()
            refresh()
            tabs.select(first)
            notify('loaded',*counts)
        submit_button.configure(command=commit,state='normal')
    ttk.Button(top,text=tr('preview'),command=preview).pack(side='left')
    sheet.bind('<<ComboboxSelected>>',lambda e:preview())
    number.bind('<Return>',lambda e:preview())
    d.update_idletasks()
    preview()


def bind_entry_navigation(entries,canvas=None):
    def advance(event):
        index=entries.index(event.widget)+1
        if index<len(entries):
            target=entries[index]
            target.focus_set()
            target.icursor('end')
            if canvas:
                top=canvas.canvasy(0)
                bottom=top+canvas.winfo_height()
                y=target.winfo_y()
                end=y+target.winfo_height()
                height=max(1,canvas.bbox('all')[3])
                if y<top or end>bottom:
                    canvas.yview_moveto(max(0,y-8)/height)
        return 'break'
    for field in entries:
        field.bind('<Return>',advance)
        field.bind('<KP_Enter>',advance)


def edit(action):
    if action=='delete':
        delete_rows()
        return
    if action=='edit' and checked:
        if len(checked)!=1:
            notify('oneRow')
            return
        targets.selection_set(next(iter(checked)))
    if current and not layout:
        legacy_edit(action)
        return
    selected=targets.selection()
    if action!='add' and not selected:
        notify('select')
        return
    cfg=layout or flex.defaults([tr(k) for k in flex.STANDARD])
    pos=int(selected[0]) if action!='add' else len(items)
    rows=items.copy()
    old=rows[pos] if pos<len(rows) else ['']*len(cfg['heads'])
    def save():
        flex.save(rows,cfg,'Manual',operator,'Manual',current)
        refresh()
    d=dialog(tr(action))
    d.geometry('640x480')
    footer=row(d)
    canvas=tk.Canvas(d,bg='white',highlightthickness=0)
    scroll=ttk.Scrollbar(d,command=canvas.yview)
    canvas.configure(yscrollcommand=scroll.set)
    scroll.pack(side='right',fill='y')
    canvas.pack(fill='both',expand=True)
    fields=ttk.Frame(canvas)
    canvas.create_window((0,0),window=fields,anchor='nw')
    fields.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all')))
    inputs=[]
    for i,name in enumerate(flex.labels(cfg['heads'])):
        ttk.Label(fields,text=name,wraplength=180).grid(row=i,column=0,padx=10,pady=5,sticky='w')
        box=ttk.Entry(fields,width=42)
        box.insert(0,old[i])
        box.grid(row=i,column=1)
        inputs.append(box)
    def commit():
        row=[box.get() for box in inputs]
        if not row[cfg['key']].strip():
            raise ValueError('required')
        rows[pos:pos+1]=[row]
        save()
        d.destroy()
    ttk.Button(footer,text=tr('save'),style='Accent.TButton',command=commit).pack(side='right',padx=10)
    bind_entry_navigation(inputs,canvas)
    inputs[cfg['key']].focus_set()


def headings():
    if layout:
        for i,name in enumerate(flex.labels(layout['heads'])):
            original=layout['heads'][i]
            title=original if original and layout['heads'].count(original)==1 else name
            targets.heading(f'c{i}',text=title,anchor='w')
    else:
        for i,h in enumerate(cols):
            targets.heading(h,text=tr(h if current or i>=6 else flex.STANDARD[i]),anchor='w')


def refresh():
    global current,items,layout,filename,imported
    data=f.list_finder_targets()
    current=data['batchId']
    with f.connect_finder() as db:
        active=db.execute('SELECT source_filename,activated_at FROM import_batches WHERE is_active=1').fetchone()
        filename=active[0] if active else ''
        imported=active[1] if active else ''
    layout,custom=flex.active()
    items=custom if layout else data['items']
    targets.delete(*targets.get_children())
    targets.configure(displaycolumns='#all')
    ids=[f'c{i}' for i in range(len(layout['heads']))] if layout else cols
    targets.configure(columns=ids)
    for n,h in enumerate(ids):
        width=165
        if layout and n==layout['focus']:
            width=290
        elif layout and n==layout['expiry']:
            width=124
        elif not current:
            width=[150,140,130,220,116,124][min(n,5)]
        targets.column(h,width=width,minwidth=min(width,136),anchor='w')
    if layout:
        targets.configure(displaycolumns=[ids[i] for i in layout['visible']])
    headings()
    if not current:
        targets.configure(displaycolumns=ids[:6])
    if keyword.get():
        keyword.set('')
    else:
        filter_rows()
    reader.targets(r[layout['key']] if layout else r[KEY] for r in items)
    if not items and reader.mode=='on':
        reader.stop()
    scan_state()
    history()


def legacy_edit(action):
    selected=targets.selection()
    if action!='add' and not selected:
        notify('select')
        return
    old=items[int(selected[0])] if action!='add' else {}
    batch=current
    def save(values):
        if not batch:
            f.load_rows([f.EXCEL_HEADERS,[values[h] for h in f.EXCEL_HEADERS]],'Manual',operator)
        else:
            f.edit_finder_target(dict(operation=action,batchId=batch,originalSku=old.get(KEY),fields=values))
        refresh()
    if action=='delete':
        if confirm(root,tr('delete'),tr('remove',old[KEY])):save({})
        return
    d=dialog(tr(action))
    form=ttk.Frame(d)
    form.pack()
    inputs={}
    for i,h in enumerate(f.EXCEL_HEADERS):
        ttk.Label(form,text=tr(h)).grid(row=i,column=0,padx=12,pady=4)
        e=ttk.Entry(form,width=42)
        e.insert(0,old.get(h,''))
        e.grid(row=i,column=1,padx=12)
        inputs[h]=e
    bind_entry_navigation(list(inputs.values()))
    inputs[KEY].focus_set()
    def commit():
        save({h:e.get() for h,e in inputs.items()})
        d.destroy()
    ttk.Button(form,text=tr('save'),style='Accent.TButton',command=commit).grid(row=12,column=1,pady=12)

def history():
    global records
    records=f.search_found_records({'sku':[query.get()]})
    log.delete(*log.get_children())
    for r in records:
        log.insert('','end',values=[r[h] for h in hist])
    captions()

def show_details():
    selected=log.selection()
    if not selected:
        notify('select')
        return
    record=records[log.index(selected[0])]
    with f.connect_finder() as db:
        data=db.execute('SELECT snapshot FROM wf_hits WHERE record=?',(record['id'],)).fetchone()
    if data:
        hit=json.loads(data[0])
        names=flex.labels(hit['config']['heads'])
        rows=hit['rows']
    else:
        names=[tr(h) for h in f.EXCEL_HEADERS]
        rows=[[record[h] for h in f.EXCEL_HEADERS]]
    d=dialog(tr('details')+' · '+record[KEY])
    d.geometry('780x360')
    table_view=grid(d,names,7)
    for row in rows:
        table_view.insert('','end',values=row)


def export():
    history()
    if not records:
        notify('empty')
        return
    path=fd.asksaveasfilename(defaultextension='.xlsx',filetypes=[('Excel','*.xlsx')],initialfile='WarehouseFinder.xlsx')
    if path:
        f.create_found_records_excel(records,Path(path))
        notify('saved',path)

def submit(code):
    result=f.match_finder_sku(code,computer,operator)
    if not result['found']:
        return
    r=result['record']
    notify('hit',r[KEY],result['matchCount'])
    history()
    return alerts.show(root,prefs,result)

def row(parent):
    bar=ttk.Frame(parent)
    bar.pack(fill='x',pady=8)
    return bar
def button(bar,label,fn):
    palette={'delete':'Danger','clear':'Muted'}
    b=ttk.Button(bar,command=fn,style=palette[label]+'.TButton' if label in palette else 'TButton')
    b.pack(side='left',padx=3)
    labels.append((b,label))

def table(parent,fields):
    frame=ttk.Frame(parent)
    frame.pack(fill='both',expand=True)
    t=ttk.Treeview(frame,columns=fields,show='headings',selectmode='browse')
    for h in fields:
        t.heading(h,text=tr(h))
        t.column(h,width=170,minwidth=138,anchor='w')
    attach_scrollbars(frame,t)
    return t

if __name__=='__main__':
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('LiuYonghui.WarehouseFinder')
    import instance
    instance_handle=instance.acquire()
    if not instance_handle:
        instance.prompt()
        sys.exit(0)
    root=tk.Tk()
    root.iconbitmap(default=str(ASSETS/'scanner.ico'))
    root.geometry('1120x760')
    root.report_callback_exception=report
    f.initialize_finder()
    root.configure(bg=BG)
    root.option_add('*Font',('Microsoft YaHei UI',10))
    root.option_add('*TCombobox*Listbox.background','white')
    style=ttk.Style()
    style.theme_use('clam')
    style.configure('.',background='white',foreground=NAVY,font=('Microsoft YaHei UI',10),
                    bordercolor='#d6e2eb',lightcolor='white',darkcolor='white')
    for key,fill,hover,ink in [
        ('TButton',SURFACE,'#D9E4EC',NAVY),
        ('Muted.TButton',SURFACE,'#D9E4EC',NAVY),
        ('Accent.TButton',NAVY,HOVER,'white'),
        ('Danger.TButton',SURFACE,'#B32A35',NAVY)]:
        style.configure(key,padding=(12,7),width=-1,background=fill,foreground=ink,
                        font=('Microsoft YaHei UI',10,'bold'),borderwidth=0,relief='flat')
        style.map(key,background=[('disabled','#E3EAF0'),('pressed',hover),('active',hover)],
                  foreground=[('disabled','#61778A')]+([('active','white'),('pressed','white')] if key=='Danger.TButton' else []))
    style.configure('TEntry',padding=6,fieldbackground='#f8fafc')
    style.configure('TCombobox',padding=5,arrowsize=13)
    style.map('TCombobox',fieldbackground=[('readonly','white')])
    style.configure('Treeview',rowheight=42,fieldbackground='white',background='white',borderwidth=0)
    style.configure('Treeview.Heading',padding=(9,10),font=('Microsoft YaHei UI',10,'bold'),background=SURFACE,
                    foreground=NAVY,borderwidth=0,relief='flat')
    style.configure('Treeview.Cell',padding=(8,0))
    style.map('Treeview',background=[('selected','#DDE8F0')],foreground=[('selected',NAVY)])
    style.configure('TNotebook',borderwidth=0,background='white',tabmargins=0)
    style.layout('TNotebook.Tab',[])
    style.configure('Nav.TCheckbutton',background=BG)
    style.configure('TScrollbar',background='#d9e4ec',troughcolor='#f6f9fc',arrowsize=12)
    labels=[]
    icon=tk.PhotoImage(file=str(ASSETS/'scanner.png'))
    prefs=alerts.load()
    sound=tk.BooleanVar(value=prefs['sound'])
    header=tk.Frame(root,bg=NAVY,padx=26,pady=15)
    header.pack(fill='x')
    logo=tk.Label(header,image=icon,bg=NAVY,bd=0,padx=0,pady=0)
    logo.pack(side='left',padx=(0,12))
    brand_font=('Microsoft YaHei UI',19,'bold')
    brand=tk.Label(header,text='WarehouseFinder',bg=NAVY,fg='white',font=brand_font)
    brand.pack(side='left')
    tk.Frame(header,width=1,height=26,bg='#7494A7').pack(side='left',padx=(18,8))
    heading=tk.Label(header,bg=NAVY,fg='white',font=brand_font)
    heading.pack(side='left',padx=10)
    options=tk.Button(header,bg='#214962',padx=10,pady=4,fg='white',bd=0,activebackground=HOVER,activeforeground='white',
                      cursor='hand2',command=lambda:menu(options,[('alert',open_options),
                      ('scanPrefs',monitor_options),('about',open_about)]))
    options.pack(side='right',padx=(10,0))
    options.bind('<Enter>',lambda e:options.configure(bg=HOVER))
    options.bind('<Leave>',lambda e:options.configure(bg='#214962'))
    book=tk.PhotoImage(width=18,height=16)
    for x in (1,9):
        book.put('white',to=(x,2,x+8,14))
        book.put('#214962',to=(x+1,3,x+7,13))
    book.put('white',to=(8,13,10,15))
    def open_guide(event=None):
        guide.open_window(root,center_window)
        return 'break'
    guide_btn=tk.Button(header,image=book,compound='left',bg='#214962',fg='white',bd=0,
                        padx=9,pady=4,activebackground=HOVER,activeforeground='white',
                        cursor='hand2',command=open_guide)
    guide_btn.pack(side='right')
    guide_btn.bind('<Enter>',lambda e:guide_btn.configure(bg=HOVER))
    guide_btn.bind('<Leave>',lambda e:guide_btn.configure(bg='#214962'))
    root.bind('<F1>',open_guide)
    language=ttk.Combobox(header,state='readonly',width=13,values=list(i18n.texts['languages'].values()))
    language.current(i18n.LANGS.index(i18n.lang))
    language.pack(side='right',before=options,padx=(12,0))
    language.bind('<<ComboboxSelected>>',translate)
    language.bind('<MouseWheel>',lambda e:'break')
    main=tk.Frame(root,bg=BG,padx=28,pady=18)
    main.pack(fill='both',expand=True)
    last=('speedNote',)
    status=tk.StringVar()
    mode=tk.StringVar()
    reader=Reader(root,submit,scan_state)
    monitor_path=i18n.CONFIG.with_name('monitor.json')
    monitor=load_monitor()
    reader.timings(monitor['gap'],monitor['mean'])
    setup=tk.Frame(main,bg=BG)
    setup.pack(fill='x')
    steps=[]
    blocks=[]
    for n in range(2):
        part=tk.Frame(setup,bg='white',padx=10,pady=12,highlightthickness=1,highlightbackground='#DCE4EA')
        part.grid(row=0,column=2*n,sticky='nsew')
        setup.columnconfigure(2*n,weight=1,uniform='step')
        if n:
            setup.columnconfigure(1,minsize=12)
        caption=tk.Label(part,bg='white',fg=NAVY,font=('Microsoft YaHei UI',11,'bold'))
        caption.pack()
        steps.append(caption)
        blocks.append(part)
    source=tk.Label(blocks[0],bg='white',fg='#627789',width=31)
    source.pack(pady=(4,9))
    imp=ttk.Button(blocks[0],style='Accent.TButton',command=lambda:menu(imp,[('import',load),('template',template)]))
    imp.pack(ipady=3)
    lamp=tk.Label(blocks[1],bg='white',textvariable=mode)
    lamp.pack(pady=(4,9))
    blocks[1].bind('<Configure>',lambda e:lamp.configure(wraplength=max(200,e.width-28)))
    scan=tk.Button(blocks[1],command=start_stop,fg='white',disabledforeground='#63788b',
                   activebackground=HOVER,activeforeground='white',relief='flat',
                   font=('Microsoft YaHei UI',10,'bold'),padx=20,pady=7,bd=0,cursor='hand2')
    scan.pack()
    def hover_scan(inside):
        if scan['state']=='normal':
            scan.configure(bg=scan['activebackground'] if inside else
                           '#138A55' if reader.mode=='on' else NAVY)
    scan.bind('<Enter>',lambda e:hover_scan(True))
    scan.bind('<Leave>',lambda e:hover_scan(False))
    nav=tk.Frame(main,bg=BG)
    nav.pack(fill='x',pady=(12,10))
    links=[]
    badges=[]
    for n in range(2):
        accent=tk.Frame(nav,bg=BG,pady=0)
        accent.pack(side='left',padx=(0,24))
        tab_row=tk.Frame(accent,bg=BG)
        tab_row.pack(pady=(0,3))
        link=tk.Button(tab_row,bd=0,bg=BG,activebackground=BG,padx=4,pady=10,cursor='hand2',
                       font=('Microsoft YaHei UI',11,'bold'),command=lambda n=n:switch(n))
        link.pack(side='left')
        pill=tk.Canvas(tab_row,bg=BG,highlightthickness=0,bd=0,cursor='hand2')
        pill.pack(side='left',padx=5)
        pill.bind('<Button-1>',lambda e,n=n:switch(n))
        badges.append(pill)
        links.append(link)
    sound.trace_add('write',lambda *_:prefs.update(sound=sound.get()))
    toggle=tk.Canvas(nav,width=40,height=24,bg=BG,highlightthickness=0,cursor='hand2')
    toggle.pack(side='right',padx=5)
    def draw_toggle(*args):
        toggle.delete('all')
        on=sound.get()
        toggle.create_line(11,12,29,12,width=20,capstyle='round',fill=NAVY if on else '#879BAD')
        x=29 if on else 11
        toggle.create_oval(x-7,5,x+7,19,fill='white',outline='')
    sound.trace_add('write',draw_toggle)
    draw_toggle()
    audio=tk.Checkbutton(nav,indicatoron=False,bd=0,highlightthickness=0,variable=sound,
                         bg=BG,selectcolor=BG,activebackground=BG,fg=NAVY,cursor='hand2',command=save_sound)
    audio.pack(side='right')
    toggle.bind('<Button-1>',lambda e:audio.invoke())
    labels.append((audio,'sound'))
    bottom=tk.Frame(main,bg=SURFACE,padx=8,pady=4)
    bottom.pack(side='bottom',fill='x',pady=(10,0))
    test=ttk.Button(bottom,command=lambda:alerts.show(root,prefs))
    test.pack(side='right')
    status_label=tk.Label(bottom,textvariable=status,bg=SURFACE,fg='#627789',anchor='w',justify='left')
    status_label.pack(side='left',fill='x',expand=True)
    status_label.bind('<Configure>',lambda e:status_label.configure(wraplength=max(200,e.width-12)))
    card=card_frame(main,True)
    tabs=ttk.Notebook(card)
    tabs.pack(fill='both',expand=True)
    first,second=ttk.Frame(tabs),ttk.Frame(tabs)
    tabs.add(first)
    tabs.add(second)
    tabs.bind('<<NotebookTabChanged>>',nav_color)
    bar=tools_bar=ttk.Frame(first,padding=(14,12))
    bar.pack(fill='x')
    filename_label=ttk.Label(bar,width=18,anchor='w',font=('Microsoft YaHei UI',10,'bold'))
    filename_label.pack(side='left',fill='x',expand=True)
    add=ttk.Button(bar,command=lambda:edit('add'))
    add.pack(side='left',padx=3)
    for k,fn in [('edit',lambda:edit('edit')),('delete',delete_rows),('settings',configure_fields),('listExport',export_list)]:
        button(bar,k,fn)
    search_bar=ttk.Frame(first,padding=(14,0,14,9))
    search_bar.pack(fill='x')
    search_label=ttk.Label(search_bar)
    search_label.pack(side='left')
    labels.append((search_label,'filter'))
    keyword=tk.StringVar()
    checked=set()
    search_entry=ttk.Entry(search_bar,textvariable=keyword,width=30)
    search_entry.pack(side='left',padx=8)
    button(search_bar,'clear',lambda:keyword.set(''))
    total=ttk.Label(search_bar,foreground=NAVY)
    total.pack(side='right')
    keyword.trace_add('write',filter_rows)
    cols=[KEY,'SKU/Parts','Order NO','Tracking No']+[h for h in f.EXCEL_HEADERS if h not in [KEY,'SKU/Parts','Order NO','Tracking No']]
    targets=table(first,cols)
    targets.tag_configure('alt',background='#FAFBFC')
    targets.configure(show='tree headings')
    targets.column('#0',width=50,stretch=False,anchor='center')
    targets.bind('<Button-1>',check_row)
    def double_click(e):
        if targets.identify_column(e.x)!='#0' and targets.identify_row(e.y):
            targets.selection_set(targets.identify_row(e.y))
            checked.clear()
            for iid in targets.get_children():
                targets.item(iid,text='☐')
            targets.heading('#0',text='☐')
            edit('edit')
    targets.bind('<Double-1>',double_click)
    bar=row(second)
    code_title=ttk.Label(bar)
    code_title.pack(side='left')
    labels.append((code_title,KEY))
    query=ttk.Entry(bar)
    query.pack(side='left',padx=6)
    query.bind('<Return>',lambda e:history())
    button(bar,'query',history)
    button(bar,'export',export)
    button(bar,'details',show_details)
    hist=[KEY,'match_count','updated_at','SKU/Parts','Order NO','Tracking No','matched_operators','batch_code']
    log=table(second,hist)
    log.bind('<Double-1>',lambda e:show_details())
    refresh()
    translate()
    def compact_layout(event):
        if event.widget!=root:
            return
        compact=event.height<680
        if getattr(root,'compact',None)==compact:
            return
        root.compact=compact
        main.configure(pady=8 if compact else 18)
        header.configure(pady=6 if compact else 15)
        nav.pack_configure(pady=(3,3) if compact else (12,10))
        for part in blocks:
            part.configure(pady=6 if compact else 12)
        tools_bar.configure(padding=(14,6 if compact else 12))
    root.bind('<Configure>',compact_layout,add='+')
    root.protocol('WM_DELETE_WINDOW',close_main)
    instance.mark(root)
    root.mainloop()
