import tempfile
from pathlib import Path
from openpyxl import load_workbook
import finder as f
import flexible as flex
import i18n

with tempfile.TemporaryDirectory() as tmp:
    f.FINDER_DB_PATH=Path(tmp)/'test.db'
    f.initialize_finder()
    for lang in i18n.LANGS:
        b=load_workbook(i18n.ASSETS/'templates'/f'{lang}.xlsx')
        heads=[c.value for c in b.active[1]]
        assert heads==[i18n.texts[k][lang] for k in flex.STANDARD]
        assert b.active['A2'].number_format=='@'
        cfg=flex.defaults(heads)
        assert [cfg[k] for k in ('key','focus','expiry')]==[0,3,5]
        b.close()

    heads,rows=flex.parse([['title'],['','SKU','x','x','Valid Until'],
         ['a','001','hold','red','2000-01-01'],
         ['b','001','notify','blue','2099-12-31'],
         ['c','001','send','green',''],
         ['d','002','expired','red','2000-01-01'],
         ['ignored','','','','']],2)
    cfg=flex.defaults(heads)
    cfg.update(popup=[1,3],focus=2,visible=[1,2])
    assert flex.save(rows,cfg,'test.xlsx','test','test')==(2,1)
    assert flex.active()==(cfg,rows[:4])
    assert flex.preset(heads)==cfg
    hit=f.match_finder_sku('001','PC','user')['hit']
    assert hit['rows']==rows[1:3]
    assert [v for v,important in flex.lines(hit) if important]==['C · x   notify','C · x   send']
    assert not f.match_finder_sku('002','PC','user')['found']
    try:
        flex.save([['','A','x','x','bad date']],cfg,'bad','','')
        raise AssertionError('invalid expiry accepted')
    except ValueError as exc:
        assert str(exc)=='badDate'
    assert flex.active()==(cfg,rows[:4])
    single=flex.defaults(['Code'])
    flex.save([['0000']],single,'single','','')
    assert f.match_finder_sku('0000','PC','user')['found']
    records=f.search_found_records({})
    path=f.create_found_records_excel(records,Path(tmp)/'export.xlsx')
    book=load_workbook(path)
    assert len(book.sheetnames)==3
    assert list(book[records[-1]['batch_code']].values)[1][1:4]==('001','notify','blue')
    book.close()
    print('11 templates, custom headers, duplicate codes, expiry, history and export OK')

