from pathlib import Path
import tempfile
import finder as f
import i18n

with tempfile.TemporaryDirectory() as tmp:
    f.FINDER_DB_PATH=Path(tmp)/'test.db'
    i18n.CONFIG=Path(tmp)/'language.txt'
    i18n.lang='zh'
    exec(Path(__file__).with_name('main.py').read_text('utf-8-sig').replace('    root.mainloop()', '    root.update()'))
    errors=[]
    root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
    root.focus_force()
    root.update()
    root.event_generate('<F1>')
    root.update()
    w=root.handbook
    guide_btn.invoke()
    assert root.handbook is w
    for i,lang in enumerate(i18n.LANGS):
        language.current(i)
        translate(True)
        root.update()
        assert guide_btn.winfo_x()+guide_btn.winfo_width()<=options.winfo_x()
        assert options.winfo_x()+options.winfo_width()<=language.winfo_x()
        assert w.lang==lang and len(w.pages)==10 and tr('guide') in guide_btn['text']
        assert w.nav[-1].winfo_ismapped() and w.search.winfo_ismapped()
        for j,btn in enumerate(w.nav):
            btn.invoke()
            assert w.index==j and len(w.pages[j][1])>60
        w.term.set('wf-001')
        w.find(1)
        assert w.index==3 and w.text.get('hit.first','hit.last')=='WF-001'
        w.term.set('WarehouseFinder')
        w.find(1)
        w.find(-1)
        assert w.position==len(w.matches)-1 and len(w.matches)>1
        w.term.set('ZZ___missing')
        w.find(1)
        assert w.counter['text']==tr('noHits')
        w.term.set('')
        w.nav[1].invoke()
        root.update()
        print(lang,root.minsize(),w.nav[-1].winfo_y(),w.text.winfo_width())
    w.geometry('720x560')
    root.update()
    assert w.nav[-1].winfo_rooty()+w.nav[-1].winfo_height()<=w.winfo_rooty()+w.winfo_height()
    w.nav[4].invoke()
    root.update()
    w.text.event_generate('<MouseWheel>',delta=-120)
    root.update()
    assert w.text.yview()[0]>0
    root.update()
    w.text.focus_force()
    root.update()
    w.text.event_generate('<Control-a>')
    root.update()
    assert w.text.get('sel.first','sel.last')==w.pages[4][1]
    copied=[]
    w.clipboard_clear=lambda:None
    w.clipboard_append=copied.append
    w.text.event_generate('<Control-c>')
    root.update()
    assert copied==[w.pages[4][1]]
    w.text.event_generate('<Control-f>')
    root.update()
    assert w.focus_get()==w.search
    w.search.focus_force()
    root.update()
    w.search.event_generate('<Escape>')
    root.update()
    assert not w.winfo_exists() and not errors,errors
    root.destroy()
    print('Handbook OK')
