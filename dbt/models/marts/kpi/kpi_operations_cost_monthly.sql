select
    {{ month_start('actual_end_date') }}                            as month_start,
    count(*)                                                         as operations,
    sum(planned_cost)                                                as planned_cost,
    sum(actual_cost)                                                 as actual_cost,
    sum(actual_resource_hours)                                       as resource_hours,
    (sum(actual_cost) - sum(planned_cost)) / nullif(sum(planned_cost), 0) as cost_variance_pct
from {{ ref('fct_work_order_operations') }}
group by 1
