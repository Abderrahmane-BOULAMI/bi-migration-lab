"""Cut a small, consistent sample of the ERP extract for tests and CI (December 2024 to January 2025).

Orders and work orders of the two months, their lines and routing steps, the customers they reference,
and every master-data table in full. Files keep the source format (tab-separated, no header).
"""
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bml.config import RAW_DIR, SAMPLE_DIR  # noqa: E402
from bml.ingest import load_contract  # noqa: E402

START, END = "2024-12-01", "2025-02-01"


def main() -> None:
    contract = load_contract()
    con = duckdb.connect()
    for table, meta in contract["tables"].items():
        spec = "{" + ", ".join(f"'{c['name']}': 'VARCHAR'" for c in meta["columns"]) + "}"
        con.execute(f"create table {table} as select * from read_csv('{(RAW_DIR / meta['file']).as_posix()}', "
                    f"delim='\t', header=false, columns={spec}, quote='', escape='', auto_detect=false, all_varchar=true)")
    win = f"between '{START}' and '{END}'"
    filters = {
        "SalesOrderHeader": f"OrderDate {win}",
        "SalesOrderDetail": f"SalesOrderID in (select SalesOrderID from SalesOrderHeader where OrderDate {win})",
        "WorkOrder": f"StartDate {win}",
        "WorkOrderRouting": f"WorkOrderID in (select WorkOrderID from WorkOrder where StartDate {win})",
        "Customer": f"CustomerID in (select CustomerID from SalesOrderHeader where OrderDate {win})",
    }
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    for table, meta in contract["tables"].items():
        where = filters.get(table, "true")
        out = SAMPLE_DIR / meta["file"]
        con.execute(f"copy (select * from {table} where {where}) to '{out.as_posix()}' "
                    f"(delimiter '\t', header false, quote '', escape '')")
        n = con.execute(f"select count(*) from {table} where {where}").fetchone()[0]
        print(f"{meta['file']:28s} {n:7d} rows  {out.stat().st_size / 1e3:8.0f} kB")


if __name__ == "__main__":
    main()
