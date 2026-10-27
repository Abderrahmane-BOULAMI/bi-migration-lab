# Migration plan

Migrate domain by domain (sales, then production), never report by report: a domain shares its sources and its
definitions, so its KPIs move together and are checked together.

## Phases and exit criteria

| Phase | What happens | Exit criterion |
|---|---|---|
| 1. As-is study | Inventory, profiling, interviews | KPI dictionary signed by each report owner |
| 2. Foundation | Ingestion jobs, raw schema, dbt project, CI | Two loads and a rerun audited; dbt build green |
| 3. Domain build | Staging, marts, tests, LookML for the domain | dbt tests green; LookML check without error |
| 4. Parity gate | Legacy reports and new marts compared month by month | No KPI `unexplained`; each `explained` KPI has a decision accepted by its owner |
| 5. Parallel run | Users work on the new dashboard, legacy stays available | One month with the gate green every night |
| 6. Cut-over | Legacy reports frozen (read-only), then removed | Usage of the frozen reports at zero for two weeks |

## Parity gate

`bml/parity.py` runs each legacy report unchanged and compares it with the new mart, month by month (and
territory by territory). A KPI is:

* **match**: every point within tolerance (0 for counts, 0.01 for amounts, 10⁻⁶ for rates);
* **explained**: it differs, a decision in `semantic/kpis.yml` covers it, and the decision's `reproduce_legacy` query
  gives back the legacy figure for every month from the new model. The explanation is proven, not asserted;
* **unexplained**: anything else. The gate fails.

Decisions D1 to D3 change figures users know. They are presented to the report owners before the parallel run,
with the month-by-month comparison, so that nobody discovers a new margin figure on cut-over day.

## Cut-over checklist

* Nightly load and dbt build scheduled; freshness test on the sources.
* Dashboard links sent with a one-page note per decision (what changed, why, by how much).
* Legacy reports set to read-only with a banner pointing to the new dashboard.
* Rollback: the legacy reports stay readable during the parallel run; switching back is a link change.

## Responsibilities

| Activity | Data team | Report owner | Key users | IT (ERP, cloud) |
|---|---|---|---|---|
| KPI definitions | proposes | approves | consulted | |
| Ingestion, models, tests | does | | | consulted |
| Parity decisions | documents | approves | informed | |
| Parallel run and acceptance | supports | approves | test | |
| Access, BigQuery, Looker | requests | | | does |
