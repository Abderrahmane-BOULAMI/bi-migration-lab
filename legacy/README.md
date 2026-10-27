# Legacy layer: the "as-is" BI

This folder stands in for the solution being migrated: a report-based BI (the role Cognos plays on top of SAP)
where each report runs its own SQL straight on a replica of the ERP tables. There is no shared model, no test,
and the business rules live inside the report queries.

* `catalog.yml`: inventory of the four reports (audience, refresh, sources, KPIs), as collected in the as-is study.
* `reports/*.sql`: the report queries, run unchanged against the `raw` schema by `bml/parity.py`.

## What was written in on purpose

The queries were written the way report SQL is often written when nobody tests it. Three of them carry a classic
pitfall, so that the parity check can be judged on whether it catches them and explains them:

| Report | KPI | Pitfall |
|---|---|---|
| R01 | freight | Order-level freight summed after joining order lines, so it is counted once per line |
| R01 | gross margin | Cost of past sales taken from the product's current standard cost instead of the cost valid on the order date |
| R03 | scrap rate | Average of per-order scrap rates instead of total scrapped over total ordered |

Every other KPI is computed correctly, and the new stack must reproduce it to the cent. The results are in
[`docs/parity_report.md`](../docs/parity_report.md).
