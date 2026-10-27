# KPI dictionary

Generated from [`semantic/kpis.yml`](../semantic/kpis.yml) by `experiments/run_all.py`.

| KPI | Definition | Legacy source | New source | Tolerance |
|---|---|---|---|---|
| Orders | Distinct sales orders placed in the month (order date). | R01 `orders` | `kpi_sales_monthly.orders` | 0 |
| Units sold | Sum of ordered quantities on order lines. | R01 `units` | `kpi_sales_monthly.units` | 0 |
| Net sales | Sum of line totals after unit discounts, before tax and freight. | R01 `net_sales` | `kpi_sales_monthly.net_sales` | 0.01 |
| Freight | Freight charged on the orders of the month, counted once per order. | R01 `freight` | `kpi_sales_monthly.freight` | 0.01 |
| Gross margin | Net sales minus quantity times the standard cost valid on the order date. | R01 `gross_margin` | `kpi_sales_monthly.gross_margin` | 0.01 |
| Orders by territory | Distinct orders per territory and month. | R02 `orders` | `kpi_sales_territory_monthly.orders` | 0 |
| Net sales by territory | Net sales per territory and month. | R02 `net_sales` | `kpi_sales_territory_monthly.net_sales` | 0.01 |
| Work orders completed | Work orders by month of completion (end date). | R03 `work_orders` | `kpi_production_monthly.work_orders` | 0 |
| Units launched | Quantity ordered on the work orders completed in the month. | R03 `units_ordered` | `kpi_production_monthly.units_ordered` | 0 |
| Units scrapped | Quantity scrapped on the work orders completed in the month. | R03 `units_scrapped` | `kpi_production_monthly.units_scrapped` | 0 |
| Scrap rate | Units scrapped over units ordered. | R03 `scrap_rate` | `kpi_production_monthly.scrap_rate` | 1e-06 |
| On-time completion rate | Share of work orders completed on or before their due date. | R03 `on_time_rate` | `kpi_production_monthly.on_time_rate` | 1e-06 |
| Routing operations | Routing operations completed in the month. | R04 `operations` | `kpi_operations_cost_monthly.operations` | 0 |
| Planned operations cost | Planned cost of the routing operations completed in the month. | R04 `planned_cost` | `kpi_operations_cost_monthly.planned_cost` | 0.01 |
| Actual operations cost | Actual cost of the routing operations completed in the month. | R04 `actual_cost` | `kpi_operations_cost_monthly.actual_cost` | 0.01 |
| Resource hours | Actual resource hours of the routing operations completed in the month. | R04 `resource_hours` | `kpi_operations_cost_monthly.resource_hours` | 0.01 |
