# Ingestion steps and their Talend equivalents

The ingestion jobs are written in Python (`bml/ingest.py`) so that the project runs anywhere: the free Talend Open
Studio was retired on 31 January 2024 ([Qlik](https://www.qlik.com/us/products/talend-open-studio)). Each step maps to
a standard Talend component, so the same job can be rebuilt in Talend Studio or Qlik Talend Cloud one to one.

| Step in `bml/ingest.py` | What it does | Talend component |
|---|---|---|
| Read the extract as text | Every column read as a string, tab-separated, no header | `tFileInputDelimited` (schema all `String`) |
| Source date filter (`as_of`) | Only rows visible at the simulated extraction date | `tFilterRow` |
| Watermark | Rows changed since the last load (inclusive) | `tContextLoad` + `tFilterRow`; watermark saved with `tDBOutput` |
| Typed cast | `TRY_CAST` to the contract type | `tConvertType` |
| Contract checks | Type errors, empty NOT NULL columns | `tSchemaComplianceCheck` (reject flow) |
| Duplicate keys in the batch | Rows sharing a primary key | `tUniqRow` (duplicates flow) |
| Rejects table | Rejected rows with their reason | reject flows → `tDBOutput` to `raw._rejects` |
| Upsert | Insert or replace on the primary key | `tBigQueryOutput` (merge), or `tBigQueryBulkExec` + `MERGE` |
| Full reload of master data | Delete then insert | `tDBRow` (truncate) + `tBigQueryOutputBulk` |
| Load audit | Rows read, in scope, new, updated, rejected, duration, checksum | `tStatCatcher` + `tFlowMeterCatcher` → `tDBOutput` |
| File checksum | SHA-256 of the extract | `tFileProperties` (MD5) or `tSystem` |

In production the target is BigQuery: the `raw` dataset receives the same tables, and the dbt project runs on it
unchanged (`DBT_TARGET=prod`).
