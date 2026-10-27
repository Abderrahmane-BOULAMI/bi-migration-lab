<p align="center"><img src="docs/banner.png" alt="BI migration lab" width="100%"></p>

<p align="center">
  <a href="https://github.com/Abderrahmane-BOULAMI/bi-migration-lab/actions/workflows/tests.yml"><img src="https://github.com/Abderrahmane-BOULAMI/bi-migration-lab/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="python">
  <img src="https://img.shields.io/badge/dbt-1.10%2B-ff694b" alt="dbt">
  <img src="https://img.shields.io/badge/BigQuery-ready-4285f4" alt="BigQuery">
  <img src="https://img.shields.io/badge/LookML-validated-6b3fa0" alt="LookML">
  <img src="https://img.shields.io/badge/licence-MIT-lightgrey" alt="MIT">
</p>

**Migrating a BI solution without changing a single number by accident.** A report-based BI that runs its own SQL
on ERP tables (the role Cognos plays on top of SAP) is rebuilt as ingestion jobs, a dbt project and a LookML semantic
layer, on 121,317 real ERP order lines and 72,591 work orders. A **parity gate** then compares every legacy KPI with
the new stack, month by month: identical where the old report was right, and where it was wrong, the difference is
explained *and proven* by recomputing the legacy figure from the new model.

<p align="center"><img src="docs/tour.gif" alt="Dashboard tour" width="100%"></p>

## Results at a glance

| Question | Answer |
|---|---|
| Does the new stack give the same numbers? | **13 of 16 KPIs match the legacy reports on every month**, to the cent for amounts and exactly for counts: 1,275 points compared, including 376 territory-months. |
| What about the other 3? | Three **defects in the legacy reports**, each proven: freight counted once per order line (**24.7 times** the real freight), past margin valued at today's standard cost (**8.5 % instead of 11.4 %** gross margin), scrap rate averaged over orders (**0.024 % instead of 0.24 %**, ten times too low). |
| Is the ingestion safe to rerun? | Initial load as of end 2024, then the delta, then a rerun: **0 rows inserted by the rerun**, 0 rows rejected, every run audited (rows read, new, updated, rejected, checksum). |
| Is the data model tested? | `dbt build`: 25 models, **41 data tests and 3 unit tests pass**; 1 deliberate warning flags 64 order lines whose product cost history stops in May 2024. |
| Will it run on BigQuery? | **25 of 25 models** translate to BigQuery SQL that parses, and give back the same rows when translated back and run; 5 needed typed rewrites a naive translation gets wrong. Facts carry BigQuery partitioning and clustering. |
| Is the LookML right? | 6 views, 73 fields, 3 explores, 2 dashboards: **0 broken references** against the warehouse, and **13 of 13 LookML measures equal the parity-approved marts**. |
| What does the new model reveal? | Assembled products (bikes, wheels, forks) finish on time **44 to 49 %** of the time, against 83 to 100 % for frames: a split the old report could not show. |

## 1. As-is study

[`docs/as_is_study.md`](docs/as_is_study.md), [`legacy/catalog.yml`](legacy/catalog.yml). Inventory of the four
legacy reports (audience, refresh, sources, KPIs), a profile of the source tables, and five findings that shaped
the design: master-data change dates are stamped after the last order (so master data is reloaded in full), the cost
history stops for 25 products that kept selling, freight lives on the order header, and three KPIs are computed
wrongly. The [interview guide](docs/interview_guide.md) and the [backlog](docs/backlog.md) turn user needs into stories
with automated acceptance checks.

![Architecture](docs/architecture.png)

## 2. Ingestion

[`bml/ingest.py`](bml/ingest.py), [`contracts/erp_sources.yml`](contracts/erp_sources.yml). One job per ERP table,
driven by a contract generated from the source DDL: typed cast, NOT NULL and duplicate-key checks with a rejects
table, incremental load on the source change date with an inclusive watermark and an upsert on the primary key, and a
load audit. Each step maps to a Talend component in [`docs/talend_mapping.md`](docs/talend_mapping.md).

![Ingestion](results/figures/fig3_ingestion.png)

## 3. dbt models

[`dbt/`](dbt). Staging (renaming and types), intermediate (freight and tax allocated to lines by share of net sales;
standard cost valid on the order date, carried forward and flagged when the history stops), marts (dimensions, three
facts, four KPI marts that replace the legacy reports one for one). Generic and singular tests check keys, relations,
and that lines add up to orders and allocations add up to freight; unit tests pin the three business rules behind
the legacy defects. Exposures declare which marts each dashboard uses.

## 4. Parity gate

[`bml/parity.py`](bml/parity.py), [`semantic/kpis.yml`](semantic/kpis.yml), [`docs/parity_report.md`](docs/parity_report.md).
The legacy reports run unchanged; each KPI is compared month by month with its new mart. A difference only passes if
a decision covers it and its `reproduce_legacy` query, applying the legacy rule to the new model, gives back the
legacy number for every month. Anything else fails the gate.

![Parity](results/figures/fig1_parity.png)

![Defects](results/figures/fig2_defects.png)

## 5. BigQuery readiness

[`bml/bigquery_compat.py`](bml/bigquery_compat.py), [`bigquery/compiled/`](bigquery/compiled). Each compiled model is
typed against the warehouse catalogue, rewritten where a plain dialect translation goes wrong (`DATE_TRUNC` on a DATE
column, date arrays), emitted as BigQuery Standard SQL, then translated back and run to check it returns the same rows.
`profiles.yml` has a `prod` BigQuery target; partitioning and clustering activate only there.

## 6. LookML and dashboards

[`looker/`](looker). A model with three explores, six views and two LookML dashboards (sales, production) that replace
the four legacy reports. [`bml/lookml_check.py`](bml/lookml_check.py) checks every table, column, field and dashboard
reference against the warehouse. [`bml/lookml_query.py`](bml/lookml_query.py) compiles explore queries to SQL, so the
Streamlit preview below is rendered *from the LookML dashboard files*, and tests check its measures equal the marts.

<table>
<tr><td width="50%"><img src="docs/screenshots/cockpit.png" alt="Migration cockpit"></td>
<td width="50%"><img src="docs/screenshots/sales.png" alt="Sales dashboard"></td></tr>
</table>

![Business view](results/figures/fig4_business.png)

## 7. Migration plan and technology watch

[`docs/migration_plan.md`](docs/migration_plan.md): domain-by-domain waves, exit criteria, parallel run, cut-over
checklist and responsibilities. [`docs/tech_watch.md`](docs/tech_watch.md): incremental models, partitioning, the dbt
semantic layer next to LookML, Dataform, data contracts and observability, each tied to a finding and a pilot measure.

## Run it

```bash
pip install -r requirements.txt
python experiments/run_all.py            # downloads the ERP extract (42 MB, checksummed), runs everything in about a minute
streamlit run app/dashboard.py           # migration cockpit and LookML dashboard preview
pytest                                   # 13 tests on the committed two-month sample
python experiments/run_all.py --sample   # what CI runs
```

## Repository map

```
contracts/      data contract of the 13 ERP tables (generated from the source DDL)
bml/ingest.py   ingestion jobs: contract, rejects, watermark, upsert, audit
legacy/         the as-is BI: report inventory and the four report queries
dbt/            staging, intermediate, marts, tests, unit tests, exposures, BigQuery profile
semantic/       KPI dictionary, legacy-to-new mapping and decisions
bml/parity.py   parity gate
bml/bigquery_compat.py, bigquery/compiled/   BigQuery translation and round-trip check
looker/         LookML model, views and dashboards; bml/lookml_check.py and lookml_query.py
app/            Streamlit migration cockpit and dashboard preview
docs/           as-is study, interviews, backlog, migration plan, Talend mapping, tech watch, parity report
```

## Limits

* AdventureWorks is a sample ERP, not a real company's data; it stands in for SAP tables, and the four legacy reports
  were written for this project, with three defects planted on purpose to test the gate (see [`legacy/README.md`](legacy/README.md)).
* BigQuery and Looker are checked offline: SQL translated and replayed, LookML validated and compiled by a small
  compiler written here. A run on a real BigQuery dataset and the Looker validator are still required before cut-over.
* Ingestion is written in Python, not Talend; [`docs/talend_mapping.md`](docs/talend_mapping.md) gives the component
  for each step.
* The as-is interviews are a guide, not records: no users were interviewed.

## Data and licence

Data: AdventureWorks OLTP from [microsoft/sql-server-samples](https://github.com/microsoft/sql-server-samples)
(MIT licence), pinned to a commit and checksummed in [`data/manifest.json`](data/manifest.json). Code: MIT.
