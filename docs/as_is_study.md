# As-is study

The first phase of the migration: understand what the current BI does, who uses it, and where its numbers come
from, before rebuilding anything. Inputs: the report inventory (`legacy/catalog.yml`), the report queries, a profile
of the source tables, and the user interviews ([guide](interview_guide.md)).

## Architecture today

Four reports read a replica of the ERP tables directly. Each report holds its own SQL; there is no shared model,
so the same KPI can be computed differently in two reports, and no test protects any figure.

| Report | Audience | Refresh | Sources | KPIs |
|---|---|---|---|---|
| R01 Monthly sales overview | Sales management, finance | nightly | order headers, order lines, products | orders, units, net sales, freight, gross margin |
| R02 Sales by territory | Regional sales managers | nightly | order headers, territories | orders, net sales |
| R03 Production performance | Plant management, methods | nightly | work orders | work orders, units, scrap, scrap rate, on-time rate |
| R04 Operations cost | Cost controlling | weekly | routing operations | operations, planned and actual cost, hours |

## Source profile (full extract)

| Table | Rows | Period | Notes |
|---|---:|---|---|
| Sales order headers | 31,465 | May 2022 to June 2025 | all status 5 (shipped); subtotal equals the sum of lines to 0.0001 |
| Sales order lines | 121,317 | | 3.9 lines per order on average |
| Work orders | 72,591 | June 2022 to June 2025 | stocked + scrapped = ordered on every row |
| Routing operations | 67,131 | | actual cost equals planned cost on every row |
| Products | 504 | | 239 manufactured |
| Product cost history | 395 | until May 2024 | see finding 2 |

## Findings

1. **Change dates on master data are not usable as a load marker.** Every product row is stamped
   2025-02-07 and every customer row 2025-09-11, after the last order. An incremental load keyed on those dates would
   miss the products entirely on a first load at end of 2024. Master data is therefore reloaded in full; only
   transactional tables (orders, lines, work orders, routing) load incrementally.
2. **The cost history stops on 2024-05-28 for 25 products that kept selling.** 64 order lines, up to April 2025,
   have no cost valid on their order date. The new model carries the last known cost forward and flags the line
   (`cost_source = 'carried_forward'`); a dbt test raises a warning so the gap is visible, and the ERP owners have
   a list to fix.
3. **Three report KPIs are computed wrongly** (freight, gross margin, scrap rate). Found by the parity gate and
   documented as decisions D1 to D3 in the [parity report](parity_report.md).
4. **Freight and tax live on the order header.** Any line-level analysis needs an allocation rule; the new model
   splits them by share of net sales, which sums back to the order exactly.
5. **31 % of work orders finish after their due date** (8.4 days late on average when late), and 58 % of routing
   operations end after their scheduled date. R03 shows the on-time rate correctly but not where the delay builds
   up. Split by product subcategory in the new production explore, assembled products (bikes, wheels, forks,
   handlebars) finish on time 44 to 49 % of the time, against 83 to 100 % for frames and unassigned parts: a
   question for the methods team that the old report could not raise.

## What must not change for users

The figures that are right today (13 of 16 KPIs) must give the same number after the migration, to the cent and
month by month. That is the exit criterion of every migration wave, checked automatically by `bml/parity.py`.
