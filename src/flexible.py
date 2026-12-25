"""Original columns use ordinal positions. Legacy lookup remains the scan index."""
import json
from datetime import date, datetime
from pathlib import Path
from openpyxl.utils import get_column_letter
from i18n import texts

STANDARD=('code','item','ref','action','notes','until')


def schema(db):
    db.execute('CREATE TABLE IF NOT EXISTS wf_layout(batch INTEGER PRIMARY KEY, config TEXT NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS wf_rows(pos INTEGER PRIMARY KEY, code TEXT, cells TEXT, expiry TEXT)')
    db.execute('CREATE INDEX IF NOT EXISTS wf_code ON wf_rows(code)')
    db.execute('CREATE TABLE IF NOT EXISTS wf_presets(headers TEXT PRIMARY KEY, config TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS wf_hits(record INTEGER PRIMARY KEY, snapshot TEXT)')


def dump(obj):
    return json.dumps(obj,ensure_ascii=False)


def value(v):
    if v is None:
        return ''
    if isinstance(v,datetime) and not v.time():
        return v.date().isoformat()
    if isinstance(v,float) and v.is_integer():
        return str(int(v))
    return str(v)


def parse(rows,number):
    if not 1<=number<len(rows):
        raise ValueError('invalid')
    rows=rows[number-1:]
    width=max(map(len,rows))
    if not width:
        raise ValueError('invalid')
    def pad(row):
        return [value(v) for v in row]+['']*(width-len(row))
    heads=pad(rows[0])
    body=[pad(r) for r in rows[1:] if any(value(v).strip() for v in r)]
    if not body:
        raise ValueError('invalid')
    return heads,body


def labels(heads):
    return [f'{get_column_letter(i+1)} · {name}' for i,name in enumerate(heads)]


def find(heads,key,*aliases):
    options=[*texts[key].values(),*aliases]
    for option in options:
        for i,h in enumerate(heads):
            if h.strip().casefold()==option.casefold():
                return i
    return None


def defaults(heads):
    key=find(heads,'code','Parent SKU','SKU','EAN','Barcode','Artikelnummer','货号','条码','Code')
    focus=find(heads,'action','SKU/Parts','操作要求','Instructions','Hinweis')
    return dict(heads=heads,key=key if key is not None else 0,focus=focus,
                expiry=find(heads,'until'),visible=list(range(len(heads))),
                popup=list(range(len(heads))),remember=True)


def preset(heads):
    import finder as f
    with f.connect_finder() as db:
        row=db.execute('SELECT config FROM wf_presets WHERE headers=?',(dump(heads),)).fetchone()
    return json.loads(row[0]) if row else defaults(heads)


def expires(row,cfg):
    i=cfg['expiry']
    text=row[i].strip() if i is not None else ''
    if not text:
        return ''
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError:
        raise ValueError('badDate') from None


def layout(db,batch):
    row=db.execute('SELECT config FROM wf_layout WHERE batch=?',(batch,)).fetchone()
    return json.loads(row[0]) if row else None


def active():
    import finder as f
    with f.connect_finder() as db:
        db.execute('BEGIN')
        b=db.execute('SELECT id FROM import_batches WHERE is_active=1').fetchone()
        cfg=layout(db,b[0]) if b else None
        if not cfg:
            return None,[]
        return cfg,[json.loads(row[0]) for row in db.execute('SELECT cells FROM wf_rows ORDER BY pos')]


def save(rows,cfg,name,operator,sheet,batch=None):
    import finder as f
    heads=cfg['heads']
    if cfg['key']==cfg['expiry']:
        raise ValueError('different')
    mapping={h:heads.index(h) for h in f.EXCEL_HEADERS if h in heads}
    for h,k in [('Order NO','ref'),('SKU/Parts','item')]:
        col=find(heads,k)
        if col is not None:
            mapping[h]=col
    stored=[]
    index={}
    skipped=0
    for pos,row in enumerate(rows):
        code=f.normalize_sku(row[cfg['key']])
        if not code:
            skipped+=1
            continue
        stored.append((pos,code,dump(row),expires(row,cfg)))
        fields=index.setdefault(code,{h:'' for h in f.EXCEL_HEADERS})
        for h,i in mapping.items():
            fields[h]=f.append_distinct(fields[h],row[i])
        fields['Parent SKU']=code
    if batch is not None and skipped:
        raise ValueError('blankKey')
    if not index and (rows or batch is None):
        raise ValueError('required')
    with f.connect_finder() as db:
        db.execute('BEGIN IMMEDIATE')
        if batch is None:
            batch_code=f._batch_code(db)
            db.execute('UPDATE import_batches SET is_active=0 WHERE is_active=1')
            batch=db.execute("""INSERT INTO import_batches(batch_code,source_filename,sheet_name,
                source_rows,unique_skus,duplicate_skus,activated_at,activated_by,is_active)
                VALUES (?,?,?,?,?,?,?,?,1)""",(batch_code,Path(name).name,sheet,len(stored),len(index),
                len(stored)-len(index),f.now_text(),operator)).lastrowid
        else:
            changed=db.execute('UPDATE import_batches SET unique_skus=? WHERE id=? AND is_active=1',
                               (len(index),batch))
            if not changed.rowcount:
                raise ValueError('reload')
        db.execute('DELETE FROM temporary_lookup')
        db.execute('DELETE FROM wf_rows')
        db.execute('INSERT OR REPLACE INTO wf_layout VALUES (?,?)',(batch,dump(cfg)))
        if cfg['remember']:
            db.execute('INSERT OR REPLACE INTO wf_presets VALUES (?,?)',(dump(heads),dump(cfg)))
        else:
            db.execute('DELETE FROM wf_presets WHERE headers=?',(dump(heads),))
        db.executemany('INSERT INTO wf_rows VALUES (?,?,?,?)',stored)
        columns=','.join(f'"{h}"' for h in f.EXCEL_HEADERS)
        marks=','.join('?' for h in f.EXCEL_HEADERS)
        db.executemany(f'INSERT INTO temporary_lookup(batch_id,{columns}) VALUES (?,{marks})',
                       ([batch,*[fields[h] for h in f.EXCEL_HEADERS]] for fields in index.values()))
        db.commit()
    return len(index),skipped


def matching(db,batch,code):
    cfg=layout(db,batch)
    if not cfg:
        return None
    rows=db.execute("SELECT cells FROM wf_rows WHERE code=? AND (expiry='' OR expiry>=?) ORDER BY pos",
                    (code,date.today().isoformat()))
    return dict(config=cfg,rows=[json.loads(r[0]) for r in rows])


def lines(hit):
    cfg=hit['config']
    names=labels(cfg['heads'])
    for n,row in enumerate(hit['rows'],1):
        if len(hit['rows'])>1:
            yield f'— {n} —',False
        focus=cfg['focus']
        if focus is not None and row[focus]:
            yield f'{names[focus]}   {row[focus]}',True
        for i in cfg['popup']:
            if i not in (focus,cfg['key']) and row[i]:
                yield f'{names[i]}   {row[i]}',False



def export_list(dest,heads,rows):
    """Export every remaining row, including hidden fields, as literal text."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from tempfile import NamedTemporaryFile
    book=Workbook()
    sheet=book.active
    sheet.title='WarehouseFinder'
    for index,values in enumerate([heads,*rows],1):
        for col,v in enumerate(values,1):
            cell=sheet.cell(index,col)
            cell.value=value(v)
            cell.data_type='s'
            cell.number_format='@'
            if index==1:
                cell.font=Font(color='FFFFFF',bold=True)
                cell.fill=PatternFill('solid',fgColor='163247')
                sheet.column_dimensions[get_column_letter(col)].width=max(20,min(54,len(value(v))*2+6))
    sheet.freeze_panes='A2'
    sheet.auto_filter.ref=sheet.dimensions
    with NamedTemporaryFile(dir=dest.parent,suffix='.xlsx',delete=False) as handle:
        temp=Path(handle.name)
    try:
        book.save(temp)
        temp.replace(dest)
    finally:
        temp.unlink(missing_ok=True)
