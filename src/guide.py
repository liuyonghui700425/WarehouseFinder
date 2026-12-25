"""Offline handbook. Each UTF-8 file uses a ## heading per chapter."""
import re
import tkinter as tk
from tkinter import ttk
import i18n
from i18n import tr, ASSETS
from about import VERSION
from alerts import NAVY, HOVER


def chapters(lang):
    data = (ASSETS/'help'/(lang+'.txt')).read_text('utf-8-sig')
    pages = []
    for part in re.split(r'^## ', data, flags=re.M)[1:]:
        title, _, body = part.strip().partition('\n')
        if not title or not body:
            raise ValueError('guideMissing')
        pages.append((title, body))
    if len(pages) != 10:
        raise ValueError('guideMissing')
    return pages


def open_window(root, center):
    w = getattr(root, 'handbook', None)
    if not w or not w.winfo_exists():
        w = root.handbook = Handbook(root)
        center(w, root)
    w.deiconify()
    w.lift()
    w.search.focus_set()
    return w


class Handbook(tk.Toplevel):
    def __init__(self, root):
        super().__init__(root)
        self.transient(root)
        self.iconbitmap(str(ASSETS/'scanner.ico'))
        self.geometry('960x625')
        self.minsize(720, 560)
        self.configure(bg='white')
        self.index = 0
        self.lang = None
        self.bind('<Escape>', lambda e: self.destroy())
        self.bind('<Control-f>', self.focus_search)
        self.bind('<F1>', self.focus_search)
        self.translate_popup()

    def focus_search(self, event):
        self.search.focus_set()
        self.search.selection_range(0, 'end')
        return 'break'

    def translate_popup(self):
        if self.lang == i18n.lang:
            return
        self.lang = i18n.lang
        for item in self.winfo_children():
            item.destroy()
        try:
            self.pages = chapters(self.lang)
        except (OSError, ValueError):
            self.pages = [(tr('guide'), tr('guideMissing'))]
        self.index = min(self.index, len(self.pages)-1)
        rtl = self.lang == 'ar'
        side = 'right' if rtl else 'left'
        anchor = 'e' if rtl else 'w'
        align = 'right' if rtl else 'left'
        self.title('WarehouseFinder   ·   '+tr('guide'))
        band = tk.Frame(self, bg=NAVY, padx=20, pady=12)
        band.pack(fill='x')
        tk.Label(band, text=tr('guide'), font=('Segoe UI',16,'bold'), fg='white',
                 bg=NAVY).pack(side=side)
        tk.Label(band, text='WarehouseFinder    /    V'+VERSION, fg='white',
                 bg=NAVY).pack(side='left' if rtl else 'right')
        bar = ttk.Frame(self, padding=(18,12))
        bar.pack(fill='x')
        ttk.Label(bar, text=tr('findText')).pack(side=side)
        self.term = tk.StringVar()
        self.search = ttk.Entry(bar, textvariable=self.term, justify=align, width=17)
        self.search.pack(side=side, padx=10, fill='x', expand=True)
        self.search.bind('<Return>', lambda e:self.find(1))
        self.search.bind('<Shift-Return>', lambda e:self.find(-1))
        for symbol, step in [('↑',-1),('↓',1)]:
            ttk.Button(bar, text=symbol, command=lambda n=step:self.find(n)).pack(side=side,padx=2)
        self.counter = ttk.Label(bar, anchor='center', width=18, foreground='#536F81')
        self.counter.pack(side=side)
        ttk.Button(bar,text=tr('clear'),command=lambda:self.term.set('')).pack(side=side)
        rail = tk.Frame(self,bg='#F0F4F7',padx=8,pady=8)
        rail.pack(side=side,fill='y')
        tk.Label(rail,text=tr('contents'),bg='#F0F4F7',fg=NAVY,anchor=anchor,
                 padx=10,pady=6,font=('Segoe UI',11,'bold')).pack(fill='x')
        self.nav = []
        for i,(title,_) in enumerate(self.pages):
            label = f'{title}   {i+1:02}' if rtl else f'{i+1:02}   {title}'
            btn = tk.Button(rail,text=label,bd=0,anchor=anchor,padx=10,pady=5,
                            command=lambda n=i:self.select(n),cursor='hand2',
                            activebackground=HOVER,activeforeground='white')
            btn.pack(fill='x',pady=1)
            self.nav.append(btn)
        frame = tk.Frame(self,bg='white',padx=20,pady=8)
        frame.pack(fill='both',expand=True)
        self.title_bar = tk.Label(frame,bg='white',fg=NAVY,font=('Segoe UI',15,'bold'),
                                  anchor=anchor,pady=6)
        self.title_bar.pack(fill='x')
        self.text = tk.Text(frame,wrap='char' if self.lang=='zh' else 'word',width=1,height=1,bd=0,highlightthickness=0,
                            font=('Microsoft YaHei UI',11) if self.lang=='zh' else ('Segoe UI',13 if rtl else 11),fg=NAVY,bg='white',
                            padx=4,pady=6,spacing2=4,spacing3=5,exportselection=False,
                            selectbackground=HOVER,selectforeground='white')
        scroll = ttk.Scrollbar(frame,command=self.text.yview)
        scroll.pack(side='left' if rtl else 'right',fill='y')
        self.text.configure(yscrollcommand=scroll.set)
        self.text.pack(fill='both',expand=True)
        self.text.tag_configure('body',justify=align)
        self.text.tag_configure('hit',background='#FFE5A1',foreground=NAVY)
        self.text.tag_raise('sel')
        self.text.tag_configure('subhead',font=('Microsoft YaHei UI',11,'bold'),spacing1=5)
        self.text.bind('<Control-c>',self.copy)
        self.text.bind('<Control-a>',self.select_all)
        self.text.bind('<Button-1>',lambda e:self.text.focus_set())
        self.matches = []
        self.position = -1
        self.term.trace_add('write', self.reset_search)
        self.select(self.index)
        self.update_idletasks()
        self.minsize(max(720,bar.winfo_reqwidth()+10),max(560,rail.winfo_reqheight()+band.winfo_reqheight()+bar.winfo_reqheight()))

    def select_all(self,event):
        self.text.tag_add('sel','1.0','end-1c')
        return 'break'

    def copy(self,event):
        if self.text.tag_ranges('sel'):
            value = self.text.get('sel.first','sel.last')
            self.clipboard_clear()
            self.clipboard_append(value)
        return 'break'

    def select(self,index,span=None):
        self.index = index
        title,body = self.pages[index]
        for i,button in enumerate(self.nav):
            button.configure(bg=NAVY if index==i else '#F0F4F7',fg='white' if index==i else NAVY)
        self.title_bar.configure(text=title,bg='#FFE5A1' if span and span[0]<0 else 'white')
        self.text.configure(state='normal')
        self.text.delete('1.0','end')
        self.text.insert('1.0',body,'body')
        if self.lang=='zh':
            for n,line in enumerate(body.splitlines(),1):
                if '｜' in line or line.startswith(('第 ','方法','请注意','选对编号','只想','想测试')) or line.endswith('？'):
                    self.text.tag_add('subhead',f'{n}.0',f'{n}.end')
        self.text.configure(state='disabled')
        self.text.yview_moveto(0)
        if span and span[0]>=0:
            start,end = span
            self.text.tag_add('hit',f'1.0+{start}c',f'1.0+{end}c')
            self.text.see('hit.first')
        if span is None:
            self.reset_search()

    def reset_search(self,*_):
        self.matches = []
        self.position = -1
        self.counter.configure(text='')
        self.text.tag_remove('hit','1.0','end')
        self.title_bar.configure(bg='white')

    def find(self,step):
        word = self.term.get().strip()
        if not word:
            self.search.focus_set()
            return
        if not self.matches:
            pattern = re.compile(re.escape(word), re.I)
            for i,(title,body) in enumerate(self.pages):
                if pattern.search(title):
                    self.matches.append((i,(-1,-1)))
                self.matches.extend((i,m.span()) for m in pattern.finditer(body))
            if not self.matches:
                self.counter.configure(text=tr('noHits'))
                return
            self.position = 0 if step>0 else len(self.matches)-1
        else:
            self.position = (self.position+step)%len(self.matches)
        self.select(*self.matches[self.position])
        self.counter.configure(text=f'{self.position+1} / {len(self.matches)}')
