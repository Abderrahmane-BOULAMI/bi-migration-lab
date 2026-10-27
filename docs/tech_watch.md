# Technology watch: options for the next steps

Each option is tied to something this project found, with the measure a pilot would have to move. No vendor figure
is quoted: the value has to be measured on our own data.

| Option | Problem it addresses here | Pilot measure |
|---|---|---|
| **BigQuery partitioning and clustering** (already declared on the facts, active only on BigQuery) | Dashboards filter by month and product; scanning whole tables costs money on every query | Bytes processed per dashboard refresh, before and after |
| **Incremental dbt models** (`materialized='incremental'` with `merge`) | The facts are rebuilt in full each night; only the latest months change | Build time and slot usage of the nightly run |
| **dbt semantic layer (MetricFlow) next to LookML** | KPI definitions live in two places (dbt marts and LookML measures); the project checks they agree, but a single definition would remove the risk | Number of KPI definitions maintained twice |
| **Dataform** (native to BigQuery) | Alternative to dbt if the team wants everything inside Google Cloud | Same models and tests rebuilt; run time and maintenance effort compared |
| **Data contracts at the source** | Master-data change dates are unusable as a load marker; schema changes arrive unannounced | Rejected rows and full reloads per month |
| **Data observability** (freshness, volume and distribution alerts) | A cost history that stops for 25 products went unnoticed for a year | Time between a data problem and its detection |
| **Conversational analytics on the semantic layer** | Business users ask questions the dashboards do not cover | Share of ad hoc requests answered without the data team, with answers checked against the marts |

Approach for any pilot: one measure, a baseline taken before, a go / no-go date, and the parity gate kept green.
