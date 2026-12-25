import finder as f
from pathlib import Path
import tempfile
with tempfile.TemporaryDirectory() as t:
    f.FINDER_DB_PATH=Path(t)/'test.db'
    f.initialize_finder()
    print(f.load_rows([f.EXCEL_HEADERS,['1','ABC'],['2','abc']],'sample','test'))
    for i in [1,2]:
        assert f.match_finder_sku('abc','test','test')['matchCount']==i
    assert not f.match_finder_sku('xyz','test','test')['found']
    print(f.search_found_records({}))
    assert f.create_found_records_excel(f.search_found_records({}),Path(t)/'output.xlsx').exists()
