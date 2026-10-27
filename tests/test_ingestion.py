"""Ingestion: contract enforcement, incremental loads, idempotence."""
import shutil

import duckdb

from bml.config import SAMPLE_DIR
from bml.ingest import ingest, load_contract


def test_no_rejects_and_rerun_adds_nothing(built):
    audit = built["audit"]
    assert audit["rows_rejected"].sum() == 0
    rerun = audit[(audit.run_label == "rerun") & (audit["mode"] == "incremental")]
    assert rerun["rows_new"].sum() == 0


def test_delta_picks_up_rows_after_the_initial_cut(built):
    audit = built["audit"]
    delta = audit[(audit.run_label == "delta") & (audit.table_name == "SalesOrderHeader")].iloc[0]
    assert delta["rows_new"] > 0


def test_raw_counts_equal_source_files(built):
    con = duckdb.connect(str(built["warehouse"]), read_only=True)
    try:
        for table, meta in load_contract()["tables"].items():
            lines = sum(1 for _ in open(SAMPLE_DIR / meta["file"], encoding="utf-8"))
            n = con.execute(f"select count(*) from raw.{''.join('_' + c.lower() if c.isupper() and i else c.lower() for i, c in enumerate(table))}").fetchone()[0]
            assert n == lines, table
    finally:
        con.close()


def test_contract_rejects_bad_rows(tmp_path):
    src = tmp_path / "src"
    shutil.copytree(SAMPLE_DIR, src)
    f = src / "ScrapReason.csv"
    rows = f.read_text().splitlines()
    rows.append("abc\tNot a number id\t2019-04-30 00:00:00.000")      # wrong type on the key
    rows.append(rows[0])                                              # duplicate primary key
    f.write_text("\n".join(rows) + "\n")
    contract = load_contract()
    contract["tables"] = {"ScrapReason": contract["tables"]["ScrapReason"]}
    con = duckdb.connect(str(tmp_path / "w.duckdb"))
    rec = ingest(con, src, contract=contract)[0]
    reasons = {r[0] for r in con.execute("select reason from raw._rejects").fetchall()}
    assert rec["rows_rejected"] == 3   # the bad row and both copies of the duplicated key
    assert any(r.startswith("type: ScrapReasonID") for r in reasons)
    assert "duplicate primary key in batch" in reasons
