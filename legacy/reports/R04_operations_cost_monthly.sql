-- R04 · Planned vs actual cost of routing operations, by month of completion
-- Audience: cost controlling. Refresh: weekly. Source: ERP replica (raw schema).
select
    strftime(r.ActualEndDate, '%Y-%m')   as month,
    count(*)                              as operations,
    sum(r.PlannedCost)                    as planned_cost,
    sum(r.ActualCost)                     as actual_cost,
    sum(r.ActualResourceHrs)              as resource_hours
from raw.work_order_routing r
group by 1
order by 1
