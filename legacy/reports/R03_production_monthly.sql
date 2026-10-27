-- R03 · Production performance by month of completion
-- Audience: plant management, methods. Refresh: nightly. Source: ERP replica (raw schema).
select
    strftime(w.EndDate, '%Y-%m')                                        as month,
    count(*)                                                             as work_orders,
    sum(w.OrderQty)                                                      as units_ordered,
    sum(w.ScrappedQty)                                                   as units_scrapped,
    avg(w.ScrappedQty * 1.0 / w.OrderQty)                                as scrap_rate,
    avg(case when w.EndDate <= w.DueDate then 1.0 else 0.0 end)          as on_time_rate
from raw.work_order w
group by 1
order by 1
