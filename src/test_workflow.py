from pathlib import Path
import tempfile
import finder as f
import i18n
from scanner import Keyboard
from types import SimpleNamespace

with tempfile.TemporaryDirectory() as tmp:
    f.FINDER_DB_PATH=Path(tmp)/'test.db'
    i18n.CONFIG=Path(tmp)/'language.txt'
    i18n.lang='zh'
    exec(Path(__file__).with_name('main.py').read_text('utf-8-sig').replace('    root.mainloop()', '    root.update()'))
    errors=[]
    root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
    def widgets(parent):
        for child in parent.winfo_children():
            yield child
            yield from widgets(child)
    def click(key):
        d=root.grab_current()
        next(b for b in widgets(d) if isinstance(b,ttk.Button) and b.cget('text')==tr(key)).invoke()
    assert scan.cget('state')=='disabled'
    cfg=flex.defaults(['SKU','Notes','Notes','','Extra'])
    cfg.update(visible=[0,1])
    rows=[['001','blue','a','hidden','=2+2'],['002','red','b','','#N/A'],['002','red','c','','tail']]
    flex.save(rows,cfg,'test.xlsx','test','Sheet1')
    refresh()
    start_stop()
    assert reader.mode=='on'
    click('ok')
    close_main()
    click('cancel')
    assert reader.mode=='on'
    start_stop()
    start_stop()
    next(b for b in widgets(root.grab_current()) if isinstance(b,ttk.Checkbutton)).invoke()
    click('minimize')
    root.update()
    assert reader.mode=='on' and not load_monitor()['showStart']
    root.deiconify()
    root.update()
    keyword.set('hidden')
    assert targets.get_children()==('0',)
    output=Path(tmp)/'list.xlsx'
    fd.asksaveasfilename=lambda **kw:str(output)
    assert export_list()
    assert read(output)[0][1][-1]=="=2+2"
    assert flex.parse(read(output)[0],1)==(cfg['heads'],rows)
    fd.asksaveasfilename=lambda **kw:''
    d=dialog('test')
    root.after(100,lambda:click('exportFirst'))
    root.after(200,lambda:click('cancel'))
    assert not replace_prompt(d)
    d.destroy()
    assert flex.active()[1]==rows
    f.match_finder_sku('002','test','test')
    keyword.set('red')
    root.update()
    check_row(SimpleNamespace(x=15,y=15))
    assert checked=={'1','2'},checked
    confirm=lambda *args:False
    delete_rows()
    assert len(items)==3
    confirm=lambda *args:True
    delete_rows()
    assert items==[rows[0]] and reader.mode=='on'
    assert not f.match_finder_sku('002','test','test')['found']
    assert len(f.search_found_records({}))==1
    targets.selection_set('0')
    delete_rows()
    assert not items and reader.mode=='off' and scan.cget('state')=='disabled'
    assert not errors,errors
    root.destroy()
    print('Two steps, start tip, minimize, exit cancellation, literal Excel roundtrip, cancellation and deletion OK')

