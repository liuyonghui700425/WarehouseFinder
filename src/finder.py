from __future__ import annotations

import json
import flexible
import os
import secrets
import shutil
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterator

from openpyxl import Workbook


import sys
ROOT = Path(sys.executable).parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parents[1]
FINDER_DB_PATH = ROOT / 'data' / 'WarehouseFinder.db'
EXCEL_HEADERS = (
    "Order NO", "Parent SKU", "SKU/Parts", "Status", "Order Date", "Invoice No",
    "Carrier", "Tracking No", "Print Time", "Country", "Postcode", "Push Time",
)
MERGE_HEADERS = {"Order NO", "SKU/Parts", "Order Date", "Carrier", "Tracking No", "Country", "Push Time"}
DEFAULT_SETTINGS = {
    "popup_fields": json.dumps(["Parent SKU", "SKU/Parts", "Order NO", "Tracking No", "match_count"], ensure_ascii=False),
    "popup_seconds": "0",
    "no_stock_text": "XXXXXXXXXX",
    "no_stock_size": "16",
    "no_stock_color": "#182230",
    "success_sound": "1",
}
MATCH_SOURCES = ("SCANNER", "AB_BOX", "PARTS", "B_WARE")
B_WARE_SKU_ALIASES = ("货号", "SKU", "Artikelnummer", "Parent SKU")
B_WARE_LOCATION_ALIASES = ("库位号", "库位", "位置", "Location", "Lagerplatz")


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def clean(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def normalize_sku(value: object) -> str:
    return clean(value).upper()


def append_distinct(existing: str, value: str) -> str:
    if not value:
        return existing
    values = existing.split(";") if existing else []
    if value not in values:
        values.append(value)
    return ";".join(values)


def append_event(existing: str, value: str) -> str:
    return f"{existing};{value}" if existing else value


@contextmanager
def connect_finder() -> Iterator[sqlite3.Connection]:
    FINDER_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(FINDER_DB_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys=ON")
    connection.execute("PRAGMA busy_timeout=15000")
    try:
        yield connection
    finally:
        connection.close()


def initialize_finder() -> None:
    FINDER_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect_finder() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS import_batches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_code TEXT NOT NULL UNIQUE,
                source_filename TEXT NOT NULL,
                sheet_name TEXT NOT NULL,
                source_rows INTEGER NOT NULL,
                unique_skus INTEGER NOT NULL,
                duplicate_skus INTEGER NOT NULL,
                activated_at TEXT NOT NULL,
                activated_by TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1))
            );
            CREATE TABLE IF NOT EXISTS temporary_lookup (
                batch_id INTEGER NOT NULL,
                "Order NO" TEXT NOT NULL DEFAULT '',
                "Parent SKU" TEXT NOT NULL COLLATE NOCASE,
                "SKU/Parts" TEXT NOT NULL DEFAULT '',
                "Status" TEXT NOT NULL DEFAULT '',
                "Order Date" TEXT NOT NULL DEFAULT '',
                "Invoice No" TEXT NOT NULL DEFAULT '',
                "Carrier" TEXT NOT NULL DEFAULT '',
                "Tracking No" TEXT NOT NULL DEFAULT '',
                "Print Time" TEXT NOT NULL DEFAULT '',
                "Country" TEXT NOT NULL DEFAULT '',
                "Postcode" TEXT NOT NULL DEFAULT '',
                "Push Time" TEXT NOT NULL DEFAULT '',
                PRIMARY KEY(batch_id, "Parent SKU"),
                FOREIGN KEY(batch_id) REFERENCES import_batches(id)
            ) WITHOUT ROWID;
            CREATE INDEX IF NOT EXISTS idx_finder_lookup_sku ON temporary_lookup("Parent SKU" COLLATE NOCASE);
            CREATE TABLE IF NOT EXISTS found_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_id INTEGER NOT NULL,
                "Order NO" TEXT NOT NULL DEFAULT '',
                "Parent SKU" TEXT NOT NULL COLLATE NOCASE,
                "SKU/Parts" TEXT NOT NULL DEFAULT '',
                "Status" TEXT NOT NULL DEFAULT '',
                "Order Date" TEXT NOT NULL DEFAULT '',
                "Invoice No" TEXT NOT NULL DEFAULT '',
                "Carrier" TEXT NOT NULL DEFAULT '',
                "Tracking No" TEXT NOT NULL DEFAULT '',
                "Print Time" TEXT NOT NULL DEFAULT '',
                "Country" TEXT NOT NULL DEFAULT '',
                "Postcode" TEXT NOT NULL DEFAULT '',
                "Push Time" TEXT NOT NULL DEFAULT '',
                match_source TEXT NOT NULL DEFAULT 'SCANNER',
                box_numbers TEXT NOT NULL DEFAULT '',
                locations TEXT NOT NULL DEFAULT '',
                matched_at TEXT NOT NULL,
                match_count INTEGER NOT NULL DEFAULT 1,
                matched_computers TEXT NOT NULL DEFAULT '',
                matched_operators TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(batch_id, "Parent SKU", match_source),
                FOREIGN KEY(batch_id) REFERENCES import_batches(id)
            );
            CREATE INDEX IF NOT EXISTS idx_finder_found_sku ON found_records("Parent SKU" COLLATE NOCASE);
            CREATE INDEX IF NOT EXISTS idx_finder_found_order ON found_records("Order NO" COLLATE NOCASE);
            CREATE INDEX IF NOT EXISTS idx_finder_found_tracking ON found_records("Tracking No" COLLATE NOCASE);
            CREATE TABLE IF NOT EXISTS found_record_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                found_record_id INTEGER NOT NULL,
                source_type TEXT NOT NULL,
                source_record_key TEXT NOT NULL,
                box_number TEXT NOT NULL DEFAULT '',
                location TEXT NOT NULL DEFAULT '',
                matched_at TEXT NOT NULL,
                UNIQUE(found_record_id, source_type, source_record_key),
                FOREIGN KEY(found_record_id) REFERENCES found_records(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS b_ware_import_batches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_code TEXT NOT NULL UNIQUE,
                source_filenames TEXT NOT NULL,
                source_rows INTEGER NOT NULL,
                valid_rows INTEGER NOT NULL,
                invalid_rows INTEGER NOT NULL,
                duplicate_rows INTEGER NOT NULL,
                imported_at TEXT NOT NULL,
                imported_by TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1))
            );
            CREATE TABLE IF NOT EXISTS b_ware_inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_id INTEGER NOT NULL,
                sku TEXT NOT NULL COLLATE NOCASE,
                location TEXT NOT NULL,
                source_filename TEXT NOT NULL,
                source_sheet TEXT NOT NULL,
                source_row INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(batch_id, sku, location),
                FOREIGN KEY(batch_id) REFERENCES b_ware_import_batches(id) ON DELETE CASCADE
            );
            CREATE INDEX IF NOT EXISTS idx_b_ware_inventory_sku ON b_ware_inventory(sku COLLATE NOCASE);
            CREATE TABLE IF NOT EXISTS finder_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                updated_by TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS finder_connections (
                connection_key TEXT PRIMARY KEY,
                computer_name TEXT NOT NULL DEFAULT '',
                remote_address TEXT NOT NULL DEFAULT '',
                client_type TEXT NOT NULL DEFAULT 'WEB',
                last_seen TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_finder_connections_seen ON finder_connections(last_seen);
            """
        )
        columns = {row[1] for row in db.execute('PRAGMA table_info("found_records")')}
        unique_sql = (db.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='found_records'").fetchone() or [""])[0] or ""
        if "match_source" not in columns or 'UNIQUE(batch_id, "Parent SKU", match_source)' not in unique_sql:
            db.executescript(
                """
                PRAGMA foreign_keys=OFF;
                DROP TABLE IF EXISTS found_record_sources;
                ALTER TABLE found_records RENAME TO found_records_legacy;
                CREATE TABLE found_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    batch_id INTEGER NOT NULL,
                    "Order NO" TEXT NOT NULL DEFAULT '', "Parent SKU" TEXT NOT NULL COLLATE NOCASE,
                    "SKU/Parts" TEXT NOT NULL DEFAULT '', "Status" TEXT NOT NULL DEFAULT '',
                    "Order Date" TEXT NOT NULL DEFAULT '', "Invoice No" TEXT NOT NULL DEFAULT '',
                    "Carrier" TEXT NOT NULL DEFAULT '', "Tracking No" TEXT NOT NULL DEFAULT '',
                    "Print Time" TEXT NOT NULL DEFAULT '', "Country" TEXT NOT NULL DEFAULT '',
                    "Postcode" TEXT NOT NULL DEFAULT '', "Push Time" TEXT NOT NULL DEFAULT '',
                    match_source TEXT NOT NULL DEFAULT 'SCANNER', box_numbers TEXT NOT NULL DEFAULT '',
                    locations TEXT NOT NULL DEFAULT '', matched_at TEXT NOT NULL,
                    match_count INTEGER NOT NULL DEFAULT 1, matched_computers TEXT NOT NULL DEFAULT '',
                    matched_operators TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
                    UNIQUE(batch_id, "Parent SKU", match_source),
                    FOREIGN KEY(batch_id) REFERENCES import_batches(id)
                );
                INSERT INTO found_records(id,batch_id,"Order NO","Parent SKU","SKU/Parts","Status","Order Date","Invoice No","Carrier","Tracking No","Print Time","Country","Postcode","Push Time",match_source,box_numbers,locations,matched_at,match_count,matched_computers,matched_operators,created_at,updated_at)
                SELECT id,batch_id,"Order NO","Parent SKU","SKU/Parts","Status","Order Date","Invoice No","Carrier","Tracking No","Print Time","Country","Postcode","Push Time",'SCANNER','','',matched_at,match_count,matched_computers,matched_operators,created_at,updated_at FROM found_records_legacy;
                DROP TABLE found_records_legacy;
                CREATE INDEX IF NOT EXISTS idx_finder_found_sku ON found_records("Parent SKU" COLLATE NOCASE);
                CREATE INDEX IF NOT EXISTS idx_finder_found_order ON found_records("Order NO" COLLATE NOCASE);
                CREATE INDEX IF NOT EXISTS idx_finder_found_tracking ON found_records("Tracking No" COLLATE NOCASE);
                CREATE TABLE found_record_sources (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, found_record_id INTEGER NOT NULL,
                    source_type TEXT NOT NULL, source_record_key TEXT NOT NULL,
                    box_number TEXT NOT NULL DEFAULT '', location TEXT NOT NULL DEFAULT '', matched_at TEXT NOT NULL,
                    UNIQUE(found_record_id, source_type, source_record_key),
                    FOREIGN KEY(found_record_id) REFERENCES found_records(id) ON DELETE CASCADE
                );
                PRAGMA foreign_keys=ON;
                """
            )
        flexible.schema(db)
        for key, value in DEFAULT_SETTINGS.items():
            if key == "client_key" and not value:
                value = secrets.token_urlsafe(24)
            db.execute(
                "INSERT OR IGNORE INTO finder_settings(key,value,updated_at,updated_by) VALUES (?,?,?,?)",
                (key, value, now_text(), "system"),
            )
        db.commit()


def finder_settings() -> dict[str, object]:
    with connect_finder() as db:
        settings = {row["key"]: row["value"] for row in db.execute("SELECT key,value FROM finder_settings")}
    for key in ("no_stock_text", "no_stock_size", "no_stock_color"):
        settings.setdefault(key, DEFAULT_SETTINGS[key])
    settings["popup_fields"] = json.loads(settings.get("popup_fields") or "[]")
    settings["popup_seconds"] = int(settings.get("popup_seconds") or 0)
    settings["success_sound"] = settings.get("success_sound") == "1"
    return settings


def _batch_code(db: sqlite3.Connection) -> str:
    prefix = datetime.now().strftime("WF-%Y%m%d-")
    count = db.execute("SELECT COUNT(*) FROM import_batches WHERE batch_code LIKE ?", (prefix + "%",)).fetchone()[0]
    return f"{prefix}{count + 1:03d}"


def load_rows(rows, filename, operator, title='Sheet1'):
    if not rows:
        raise ValueError("Excel文件没有数据 / Excel file is empty")
    headers = tuple(clean(value) for value in rows[0])
    missing = [header for header in EXCEL_HEADERS if header not in headers]
    if missing:
        raise ValueError("Excel缺少字段 / Missing columns: " + ", ".join(missing))
    indexes = {header: headers.index(header) for header in EXCEL_HEADERS}
    merged: dict[str, dict[str, str]] = {}
    occurrences: dict[str, int] = {}
    blank_rows = 0
    for raw in rows[1:]:
        values = {header: clean(raw[indexes[header]]) if indexes[header] < len(raw) else "" for header in EXCEL_HEADERS}
        sku = normalize_sku(values["Parent SKU"])
        if not sku:
            if any(values.values()):
                blank_rows += 1
            continue
        values["Parent SKU"] = sku
        occurrences[sku] = occurrences.get(sku, 0) + 1
        if sku not in merged:
            merged[sku] = values
            continue
        current = merged[sku]
        for header in EXCEL_HEADERS:
            if header == "Parent SKU":
                continue
            value = values[header]
            if header in MERGE_HEADERS:
                current[header] = append_distinct(current[header], value)
            elif not current[header] and value:
                current[header] = value
    if not merged:
        raise ValueError('required')
    with connect_finder() as db:
        db.execute("BEGIN IMMEDIATE")
        batch_code = _batch_code(db)
        db.execute("UPDATE import_batches SET is_active=0 WHERE is_active=1")
        cursor = db.execute(
            "INSERT INTO import_batches(batch_code,source_filename,sheet_name,source_rows,unique_skus,duplicate_skus,activated_at,activated_by,is_active) VALUES (?,?,?,?,?,?,?,?,1)",
            (batch_code, Path(filename).name, title, sum(occurrences.values()), len(merged), sum(1 for count in occurrences.values() if count > 1), now_text(), operator),
        )
        batch_id = cursor.lastrowid
        db.execute("DELETE FROM temporary_lookup")
        columns = ",".join(f'"{header}"' for header in EXCEL_HEADERS)
        placeholders = ",".join("?" for _ in EXCEL_HEADERS)
        db.executemany(
            f"INSERT INTO temporary_lookup(batch_id,{columns}) VALUES (? ,{placeholders})",
            [[batch_id, *[record[header] for header in EXCEL_HEADERS]] for record in merged.values()],
        )
        db.commit()
    return {"batchId": batch_id, "batchCode": batch_code, "filename": Path(filename).name, "sheet": title,
            "sourceRows": sum(occurrences.values()), "uniqueSkus": len(merged),
            "duplicateSkus": sum(1 for count in occurrences.values() if count > 1), "blankSkuRows": blank_rows}


def list_finder_targets() -> dict:
    with connect_finder() as db:
        db.execute("BEGIN")
        batch = db.execute("SELECT id FROM import_batches WHERE is_active=1").fetchone()
        rows = db.execute('SELECT * FROM temporary_lookup WHERE batch_id=? ORDER BY "Parent SKU"',
                          (batch["id"],)).fetchall() if batch else []
        return {"batchId": batch["id"] if batch else None, "fields": EXCEL_HEADERS,
                "items": [dict(row) for row in rows]}


def edit_finder_target(payload: dict) -> None:
    operation = payload.get("operation")
    if operation not in ("add", "edit", "delete"):
        raise ValueError("无效操作 / Ungültige Aktion / Invalid operation")
    original = normalize_sku(payload.get("originalSku"))
    fields = payload.get("fields")
    if not isinstance(fields, dict):
        fields = {}
    values = [normalize_sku(fields.get(key)) if key == "Parent SKU" else clean(fields.get(key))
              for key in EXCEL_HEADERS]
    sku = values[EXCEL_HEADERS.index("Parent SKU")]
    if operation != "delete" and not sku:
        raise ValueError('required')
    with connect_finder() as db:
        db.execute("BEGIN IMMEDIATE")
        batch = db.execute("SELECT id FROM import_batches WHERE is_active=1").fetchone()
        if not batch or batch["id"] != payload.get("batchId"):
            raise ValueError('reload')
        batch_id = batch["id"]
        if operation != "add":
            deleted = db.execute('DELETE FROM temporary_lookup WHERE batch_id=? AND "Parent SKU"=?',
                                 (batch_id, original))
            if not deleted.rowcount:
                raise ValueError('reload')
        if operation != "delete":
            columns = ",".join(f'"{key}"' for key in EXCEL_HEADERS)
            placeholders = ",".join("?" for _ in values)
            try:
                db.execute(f"INSERT INTO temporary_lookup(batch_id,{columns}) VALUES (?,{placeholders})",
                           [batch_id, *values])
            except sqlite3.IntegrityError as exc:
                raise ValueError('exists')
        db.execute("UPDATE import_batches SET unique_skus=(SELECT COUNT(*) FROM temporary_lookup WHERE batch_id=?) WHERE id=?",
                   (batch_id, batch_id))
        db.commit()


def match_finder_sku(sku_value: object, computer: object, operator: object) -> dict:
    received_sku = "" if sku_value is None else str(sku_value)
    sku = normalize_sku(received_sku)
    diagnostics = {
        "receivedSku": received_sku,
        "normalizedSku": sku,
        "receivedLength": len(received_sku),
        "receivedCodePoints": [f"U+{ord(character):04X}" for character in received_sku],
    }
    if not sku:
        raise ValueError('required')
    computer_name = clean(computer) or "UNKNOWN"
    operator_name = clean(operator) or "Unknown"
    timestamp = now_text()
    with connect_finder() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute(
            'SELECT l.* FROM temporary_lookup l JOIN import_batches b ON b.id=l.batch_id WHERE b.is_active=1 AND l."Parent SKU"=? COLLATE NOCASE',
            (sku,),
        ).fetchone()
        if not row:
            db.rollback()
            return {"found": False, "sku": sku, "reason": "NO_EXACT_MATCH", **diagnostics}
        hit=flexible.matching(db,row['batch_id'],sku)
        if hit and not hit['rows']:
            db.rollback()
            return dict(found=False,reason='EXPIRED',sku=sku)
        existing = db.execute('SELECT * FROM found_records WHERE batch_id=? AND "Parent SKU"=? COLLATE NOCASE AND match_source=\'SCANNER\'', (row["batch_id"], sku)).fetchone()
        if existing:
            match_count = existing["match_count"] + 1
            db.execute(
                "UPDATE found_records SET matched_at=?,match_count=?,matched_computers=?,matched_operators=?,updated_at=? WHERE id=?",
                (append_event(existing["matched_at"], timestamp), match_count,
                 append_event(existing["matched_computers"], computer_name),
                 append_event(existing["matched_operators"], operator_name), timestamp, existing["id"]),
            )
            record_id = existing["id"]
        else:
            columns = ",".join(f'"{header}"' for header in EXCEL_HEADERS)
            placeholders = ",".join("?" for _ in EXCEL_HEADERS)
            cursor = db.execute(
                f"INSERT INTO found_records(batch_id,{columns},match_source,box_numbers,locations,matched_at,match_count,matched_computers,matched_operators,created_at,updated_at) VALUES (?,{placeholders},?,?,?,?,?,?,?,?,?)",
                [row["batch_id"], *[row[header] for header in EXCEL_HEADERS], "SCANNER", "", "", timestamp, 1, computer_name, operator_name, timestamp, timestamp],
            )
            record_id, match_count = cursor.lastrowid, 1
        if hit:
            db.execute("INSERT OR REPLACE INTO wf_hits VALUES (?,?)",(record_id,flexible.dump(hit)))
        db.commit()
        found = db.execute(
            'SELECT f.*,b.batch_code,b.source_filename FROM found_records f JOIN import_batches b ON b.id=f.batch_id WHERE f.id=?',
            (record_id,),
        ).fetchone()
    return {"found": True, "hit":hit, "record": {**dict(found), **{key: row[key] for key in EXCEL_HEADERS}},
            "settings": finder_settings(), "matchCount": match_count,
            "stockLocations": {},
            "reason": "EXACT_MATCH", **diagnostics}


def search_found_records(params: dict[str, list[str]]) -> list[dict]:
    where = ["1=1"]
    values: list[object] = []
    mappings = (("sku", 'f."Parent SKU"'), ("orderNo", 'f."Order NO"'), ("parts", 'f."SKU/Parts"'),
                ("trackingNo", 'f."Tracking No"'), ("computer", "f.matched_computers"),
                ("source", "f.match_source"), ("box", "f.box_numbers"), ("location", "f.locations"),
                ("operator", "f.matched_operators"), ("filename", "b.source_filename"), ("batch", "b.batch_code"))
    for parameter, column in mappings:
        value = clean(params.get(parameter, [""])[0])
        if value:
            where.append(f"{column} LIKE ? COLLATE NOCASE")
            values.append(f"%{value}%")
    source_group = clean(params.get("sourceGroup", [""])[0]).upper()
    if source_group == "SYSTEM":
        where.append("f.match_source IN ('AB_BOX','PARTS')")
    elif source_group == "B_WARE":
        where.append("f.match_source='B_WARE'")
    batch_id = clean(params.get("batchId", [""])[0])
    if batch_id:
        where.append("f.batch_id=?")
        values.append(int(batch_id))
    start = clean(params.get("from", [""])[0])
    end = clean(params.get("to", [""])[0])
    minimum = clean(params.get("minMatches", [""])[0])
    if start:
        where.append("f.updated_at>=?"); values.append(start + " 00:00:00")
    if end:
        where.append("f.updated_at<=?"); values.append(end + " 23:59:59")
    if minimum:
        where.append("f.match_count>=?"); values.append(max(1, int(minimum)))
    with connect_finder() as db:
        rows = db.execute(
            f'SELECT f.*,b.batch_code,b.source_filename,b.activated_at source_activated_at FROM found_records f JOIN import_batches b ON b.id=f.batch_id WHERE {" AND ".join(where)} ORDER BY f.updated_at DESC,f.id DESC',
            values,
        ).fetchall()
    return [dict(row) for row in rows]


def create_found_records_excel(rows: list[dict], destination) -> Path:
    target=destination
    book = Workbook()
    sheet = book.active
    from i18n import tr
    sheet.title = tr('history')
    headers = ["Parent SKU", "Order NO", "SKU/Parts", "Tracking No", "Match Source",
               "Box", "Location", "Match Count", "Matched At", "Operator", "Source File", "Batch"]
    sheet.append(headers)
    for row in rows:
        sheet.append([row.get("Parent SKU", ""), row.get("Order NO", ""), row.get("SKU/Parts", ""),
                      row.get("Tracking No", ""), row.get("match_source", ""), row.get("box_numbers", ""),
                      row.get("locations", ""), row.get("match_count", 0), row.get("matched_at", ""),
                      row.get("matched_operators", ""), row.get("source_filename", ""), row.get("batch_code", "")])
    sheets={}
    with connect_finder() as db:
        for record in rows:
            snap=db.execute('SELECT snapshot FROM wf_hits WHERE record=?',(record.get('id'),)).fetchone()
            if not snap:
                continue
            hit=json.loads(snap[0])
            batch=record['batch_code']
            if batch not in sheets:
                detail=book.create_sheet(batch)
                sheets[batch]=detail
                detail.append(hit['config']['heads'])
                detail.freeze_panes='A2'
            for values in hit['rows']:
                detail=sheets[batch]
                detail.append(values)
                for cell in detail[detail.max_row]:
                    if cell.data_type=='f':
                        cell.data_type='s'
    for detail in sheets.values():
        for cell in detail[1]:
            if cell.data_type=='f':
                cell.data_type='s'
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for column in sheet.columns:
        width = min(50, max(10, max(len(str(cell.value or "")) for cell in column) + 2))
        sheet.column_dimensions[column[0].column_letter].width = width
    for row in sheet:
        for cell in row:
            if cell.data_type == "f":
                cell.data_type = "s"
    book.save(target)
    return target
