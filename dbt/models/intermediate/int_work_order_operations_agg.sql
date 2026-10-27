-- Routing operations rolled up to the work order: planned vs actual cost and hours.
select
    work_order_id,
    count(*)                    as operations,
    sum(planned_cost)           as planned_cost,
    sum(actual_cost)            as actual_cost,
    sum(actual_resource_hours)  as actual_resource_hours,
    min(actual_start_date)      as first_operation_start,
    max(actual_end_date)        as last_operation_end
from {{ ref('stg_erp__work_order_operations') }}
group by work_order_id
