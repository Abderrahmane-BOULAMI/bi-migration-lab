{{ config(
    partition_by=bq_month_partition('end_date'),
    cluster_by=bq_cluster(['product_id'])
) }}

select
    w.work_order_id,
    w.product_id,
    w.start_date,
    w.end_date,
    w.due_date,
    w.order_qty,
    w.stocked_qty,
    w.scrapped_qty,
    r.scrap_reason,
    case when w.end_date <= w.due_date then true else false end   as is_on_time,
    {{ dbt.datediff('w.due_date', 'w.end_date', 'day') }}          as days_late,
    {{ dbt.datediff('w.start_date', 'w.end_date', 'day') }}        as lead_time_days,
    coalesce(o.operations, 0)                                      as operations,
    o.planned_cost,
    o.actual_cost,
    o.actual_resource_hours
from {{ ref('stg_erp__work_orders') }} w
left join {{ ref('stg_erp__scrap_reasons') }} r on r.scrap_reason_id = w.scrap_reason_id
left join {{ ref('int_work_order_operations_agg') }} o on o.work_order_id = w.work_order_id
