import tempfile
from pathlib import Path
import finder as f
with tempfile.TemporaryDirectory() as tmp:
    f.FINDER_DB_PATH=Path(tmp)/'test.db'
    import i18n
    i18n.CONFIG=Path(tmp)/'language.txt'
    i18n.lang='zh'
    exec(Path(__file__).with_name('main.py').read_text('utf-8-sig').replace('    root.mainloop()', '    root.update()'))
    assert tr('template')=='标准模板下载'
    assert tr('scanTip').startswith('请最小化本程序或切换到您的正常工作程序。')
    empty=Path(tmp)/'empty.csv'
    empty.write_text('SKU,Name',encoding='utf8')
    def midpoint(w):
        a,b,c,d=win32gui.GetWindowRect(win32gui.GetParent(w.winfo_id()))
        return ((a+c)//2,(b+d)//2)
    for monitor,_,_ in win32api.EnumDisplayMonitors():
        x,y,_,_=win32api.GetMonitorInfo(monitor)['Work']
        root.geometry(f'+{x+30}+{y+30}')
        root.update()
        try:
            configure_fields(empty)
        except ValueError as exc:
            owner=root.grab_current()
            positions=[]
            def check_error():
                popup=root.grab_current()
                positions.extend(map(midpoint,(root,owner,popup)))
                popup.destroy()
            root.after(300,check_error)
            report(type(exc),exc,None)
            print('centers',positions)
            assert root.grab_current()==owner
            assert len(positions)==3 and all(abs(a-b)<=1 for a,b in zip(*positions[1:]))
            owner.destroy()
        else:
            raise AssertionError('Expected an empty list error')
    edit('add')
    root.update()
    form_window=root.grab_current()
    boxes=[]
    def collect_boxes(parent):
        for widget in parent.winfo_children():
            if isinstance(widget,ttk.Entry):
                boxes.append(widget)
            collect_boxes(widget)
    collect_boxes(form_window)
    boxes[0].focus_force()
    root.update()
    boxes[0].insert(0,'WF-123')
    for i,box in enumerate(boxes):
        box.event_generate('<Return>')
        root.update()
        assert root.focus_get()==boxes[min(i+1,len(boxes)-1)]
    assert not f.list_finder_targets()['items']
    form_window.destroy()
    from about import COPYRIGHT
    about_page=open_about()
    root.update()
    assert about_page.master.title()=='关于'
    assert VERSION in root.title()
    assert "© 2026 Liu Yonghui" in COPYRIGHT
    assert any(COPYRIGHT in text for text in [w.cget('text') for w in about_page.winfo_children() if isinstance(w,ttk.Label)])
    about_page.master.destroy()
    tabs.select(first)
    assert len(steps)==2
    assert str(logo['image'])==str(icon) and icon.width()==icon.height()==48
    assert style.lookup('Accent.TButton','background')==NAVY
    assert style.lookup('Danger.TButton','background',('active',))=='#B32A35'
    for b in tools_bar.winfo_children():
        if isinstance(b,ttk.Button):
            assert style.lookup(b['style'] or 'TButton','background')==SURFACE
    for index,code in enumerate(i18n.LANGS):
        language.current(index)
        translate(True)
        root.update()
        assert reader.mode=='off'
        assert scan.cget('state')=='disabled' and i18n.detect()==code
        assert tr('test') in test.cget('text')
        print(code,root.minsize())

    p=Path(tmp)/'test.csv'
    p.write_text('code,info\n001,check','utf8')
    data,title=read(p)
    f.load_rows(mapped(data,'code','info'),p.name,operator,title)
    refresh()
    assert scan['bg']==NAVY and blocks[1]['bg']=='white'
    sound.set(True)
    audio.invoke()
    assert not sound.get() and not prefs['sound']
    submit('001')
    root.update()
    targets.selection_set('0')
    reader.mode='on'
    for index,code in enumerate(i18n.LANGS):
        language.current(index)
        translate(True)
        root.update()
        assert reader.mode=='on' and scan.cget('text')==tr('halt')
        assert lamp['bg']=='white' and scan['bg']=='#138A55'
        assert tr('monitorActive') in mode.get()
        assert lamp.winfo_reqwidth()<=blocks[1].winfo_width()
        assert scan.winfo_ismapped() and heading.winfo_ismapped()
        assert targets.selection()==('0',)
        assert targets.heading(KEY,'text')==tr(KEY)
        assert tr('hit','001',1)==status.get()
    reader.mode='off'
    assert len(log.get_children())==1
    assert len(targets.get_children())==1
    f.create_found_records_excel(records,Path(tmp)/'export.xlsx')
    assert read(Path(tmp)/'export.xlsx')[0][1][0]=='001'
    # Exercise the actual import controls with a non-first header row.
    def widgets(parent):
        for child in parent.winfo_children():
            yield child
            yield from widgets(child)
    root.report_callback_exception=lambda t,v,tb: (_ for _ in ()).throw(v)
    confirm=lambda *args:True
    replace_prompt=lambda parent:True
    p.write_text('Report\nNotes,SKU,Instructions,Notes\nA,0005,TEST,B','utf8')
    configure_fields(p)
    root.update()
    w=root.grab_current()
    def click(text):
        next(b for b in widgets(w) if isinstance(b,ttk.Button) and b.cget('text')==text).invoke()
        root.update()
    next(b for b in widgets(w) if isinstance(b,ttk.Spinbox)).set(2)
    click(tr('preview'))
    click(tr('import'))
    assert layout['key']==1 and layout['focus']==2
    assert items==[['A','0005','TEST','B']]
    configure_fields()
    root.update()
    w=root.grab_current()
    click(tr('save'))
    submit('0005')
    root.update()
    assert any('TEST' in t.get('1.0','end') and t.tag_ranges('focus') for t in widgets(root) if isinstance(t,tk.Text))
    for index,code in enumerate(i18n.LANGS):
        language.current(index)
        translate(True)
        root.update()
        assert targets.heading('c3','text')=='D · Notes'
    targets.selection_set('0')
    edit('edit')
    root.update()
    w=root.grab_current()
    click(tr('save'))
    assert items[0][3]=='B'

    import win32gui,win32con
    original=f.search_found_records({})
    for index,code in enumerate(i18n.LANGS):
        language.current(index)
        translate(True)
        w=open_options()
        root.update()
        assert w.title()==tr('alert')
        fields=[c for c in widgets(w) if isinstance(c,ttk.Combobox)]
        fields[0].current(index%3)
        fields[1].current(index%3)
        fields[2].current(0)
        fields[3].current(4)
        click(tr('test'))
        demo=root.grab_current()
        assert demo!=w
        preview_labels={t.cget('text'):t for t in widgets(demo) if isinstance(t,tk.Label)}
        assert preview_labels['WF-001'].cget('fg')=='#c00000'
        assert preview_labels[tr('demoItem')].cget('fg')==alerts.NAVY
        if code=='zh':
            assert '我找到了' in preview_labels
        assert demo.winfo_width()==(480,620,780)[index%3]
        hwnd=win32gui.GetParent(demo.winfo_id()) or demo.winfo_id()
        flags=win32gui.GetWindowLong(hwnd,-20)
        assert flags & win32con.WS_EX_NOACTIVATE and flags & win32con.WS_EX_TOPMOST
        assert any(tr('demoA') in t.get('1.0','end') for t in widgets(demo) if isinstance(t,tk.Text))
        next(t for t in widgets(demo) if isinstance(t,tk.Button) and t.cget('text')==tr('yes')).invoke()
        root.update()
        assert root.grab_current()==w
        click(tr('save'))
        assert alerts.load()==prefs and prefs['fontSize']==18 and prefs['timeout']==0
    timed=alerts.show(root,dict(prefs,timeout=3,pauseHover=False))
    root.after(3300,root.quit)
    root.mainloop()
    assert not timed.winfo_exists()
    assert original==f.search_found_records({})
    print('11 alert settings, previews, manual dismissal, timeout, data isolation OK')

    root.destroy()
    print('UI OK')
