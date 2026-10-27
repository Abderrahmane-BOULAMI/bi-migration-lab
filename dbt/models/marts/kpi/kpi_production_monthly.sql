-- Scrap rate is total scrapped over total ordered: an average of per-order rates gives a 1-unit order
-- the same weight as a 1,000-unit order.
select
    {{ month_start('end_date') }}                                         as month_start,
    count(*)                                                              as work_orders,
    sum(order_qty)                                                        as units_ordered,
    sum(scrapped_qty)                                                     as units_scrapped,
    sum(scrapped_qty) * 1.0 / nullif(sum(order_qty), 0)                   as scrap_rate,
    avg(case when is_on_time then 1.0 else 0.0 end)                       as on_time_rate,
    avg(case when is_on_time then null else days_late end)                as avg_days_late_when_late
from {{ ref('fct_work_orders') }}
group by 1
