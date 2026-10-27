# Backlog and delivery plan

A six-month plan in two-week Scrum sprints, with a Kanban board for run issues once the first domain is live.
Stories carry an acceptance check that runs in CI wherever possible.

## Epics

| Epic | Goal | Done when |
|---|---|---|
| E1 As-is study | Inventory, data profile, interviews, KPI dictionary | Every report has an owner and every KPI a definition |
| E2 Ingestion | ERP tables landed in the warehouse with contracts and audit | Rerun inserts 0 rows; rejects and load audit visible |
| E3 Sales domain | R01 and R02 rebuilt in dbt and LookML | Parity gate green or explained for every sales KPI |
| E4 Production domain | R03 and R04 rebuilt | Same, for production KPIs |
| E5 Cut-over | Users on the new dashboards, legacy reports frozen | Parallel run with no unexplained gap for one month |
| E6 Run | Monitoring, documentation, training | Freshness and test alerts routed; users trained |

## Stories (extract)

| ID | Story | Acceptance check |
|---|---|---|
| S1 | As the data team, I want each ERP table loaded by a job driven by a contract, so that a schema change is rejected instead of silently loaded. | Ingestion tests: wrong type and duplicate key rows land in `raw._rejects` |
| S2 | As the data team, I want incremental loads on the source change date, so that the nightly load reads only what changed. | Rerun after a delta inserts 0 rows |
| S3 | As finance, I want freight counted once per order, so that freight per month matches the invoices. | Parity: freight explained by D1; dbt test: allocation sums back to orders |
| S4 | As finance, I want margin at the standard cost valid on the order date, so that past months do not move when costs change. | Unit test on carried-forward cost; parity D2 |
| S5 | As plant management, I want scrap rate as units scrapped over units ordered. | dbt unit test `scrap_rate_is_a_ratio_of_sums`; parity D3 |
| S6 | As a regional manager, I want net sales by territory to stay identical after the migration. | Parity: 376 territory-months match |
| S7 | As a business user, I want one dashboard per domain with the KPIs of my old reports. | LookML check: every dashboard field exists; LookML measures equal the marts |
| S8 | As the data team, I want the models to run on BigQuery without rewrite. | BigQuery check: 25/25 models; one run on a BigQuery dataset before cut-over |

## Sprint plan

| Sprints | Weeks | Content |
|---|---|---|
| 1 | 1 to 2 | E1: inventory, profiling, interviews, KPI dictionary |
| 2 to 3 | 3 to 6 | E2: contracts, ingestion jobs, audit, rejects |
| 4 to 6 | 7 to 12 | E3: sales staging, marts, tests, LookML, parity |
| 7 to 9 | 13 to 18 | E4: production domain, same steps |
| 10 to 11 | 19 to 22 | E5: parallel run, user acceptance, training, cut-over |
| 12 | 23 to 24 | E6: decommission legacy reports, run handover |
