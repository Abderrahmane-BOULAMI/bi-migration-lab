"""Generate contracts/erp_sources.yml from the AdventureWorks install script (run once, output committed).

The contract is what the ingestion enforces: column order of the source file, target types,
NOT NULL columns, primary key and change-tracking column of each table.
"""
import re
import sys
from pathlib import Path

import yaml

TABLES = {
    # table: (primary key, load mode)
    "SalesOrderHeader": (["SalesOrderID"], "incremental"),
    "SalesOrderDetail": (["SalesOrderID", "SalesOrderDetailID"], "incremental"),
    "WorkOrder": (["WorkOrderID"], "incremental"),
    "WorkOrderRouting": (["WorkOrderID", "ProductID", "OperationSequence"], "incremental"),
    "Customer": (["CustomerID"], "full"),
    "Product": (["ProductID"], "full"),
    "ProductSubcategory": (["ProductSubcategoryID"], "full"),
    "ProductCategory": (["ProductCategoryID"], "full"),
    "ProductCostHistory": (["ProductID", "StartDate"], "full"),
    "ScrapReason": (["ScrapReasonID"], "full"),
    "SalesTerritory": (["TerritoryID"], "full"),
    "ShipMethod": (["ShipMethodID"], "full"),
    "Location": (["LocationID"], "full"),
}
SKIP = {"rowguid", "Demographics", "CreditCardApprovalCode", "Comment"}
DECIMAL_COMPUTED = {"TotalDue", "LineTotal"}
INTEGER_COMPUTED = {"StockedQty"}


def target_type(name: str, sql_type: str) -> str:
    t = sql_type.lower()
    if t.startswith("as "):  # computed column
        if name in DECIMAL_COMPUTED:
            return "DECIMAL(19,4)"
        return "INTEGER" if name in INTEGER_COMPUTED else "VARCHAR"
    if t.startswith(("[int]", "[smallint]", "[tinyint]")):
        return "INTEGER"
    if t.startswith(("[money]", "[decimal]", "[numeric]", "[smallmoney]")):
        return "DECIMAL(19,4)"
    if t.startswith("[float]"):
        return "DOUBLE"
    if t.startswith(("[datetime]", "[smalldatetime]", "[datetime2]")):
        return "TIMESTAMP"
    if t.startswith("[date]"):
        return "DATE"
    if t.startswith(("[flag]", "[bit]")):
        return "BOOLEAN"
    return "VARCHAR"


def main(install_sql: Path, out: Path) -> None:
    sql = install_sql.read_text(encoding="utf-8", errors="replace")
    contract = {"source": "AdventureWorks OLTP (Microsoft sql-server-samples, MIT)", "delimiter": "\\t", "tables": {}}
    for m in re.finditer(r"CREATE TABLE \[(\w+)\]\.\[(\w+)\]\((.*?)\n\)\s*ON", sql, re.S):
        schema, table, body = m.groups()
        if table not in TABLES:
            continue
        cols = []
        for line in body.split("\n"):
            line = line.strip()
            mm = re.match(r"\[(\w+)\]\s+(.*)", line)
            if not mm or line.upper().startswith("CONSTRAINT"):
                continue
            name, rest = mm.group(1), mm.group(2)
            nullable = "NOT NULL" not in rest.upper() or rest.lower().startswith("as ")
            cols.append({"name": name, "type": target_type(name, rest), "nullable": nullable,
                         "keep": name not in SKIP})
        pk, mode = TABLES[table]
        contract["tables"][table] = {
            "schema": schema, "file": f"{table}.csv", "primary_key": pk, "mode": mode,
            "watermark": "ModifiedDate", "columns": cols,
        }
    missing = set(TABLES) - set(contract["tables"])
    assert not missing, missing
    out.write_text(yaml.safe_dump(contract, sort_keys=False, width=120))
    print(f"{out}: {len(contract['tables'])} tables")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
