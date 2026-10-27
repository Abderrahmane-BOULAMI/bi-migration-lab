{{ config(
    partition_by=bq_month_partition('actual_end_date'),
    cluster_by=bq_cluster(['location_id'])
) }}

select
    o.work_order_id,
    o.product_id,
    o.operation_sequence,
    o.location_id,
    l.location_name,
    o.scheduled_start_date,
    o.scheduled_end_date,
    o.actual_start_date,
    o.actual_end_date,
    o.actual_resource_hours,
    o.planned_cost,
    o.actual_cost
from {{ ref('stg_erp__work_order_operations') }} o
left join {{ ref('stg_erp__locations') }} l on l.location_id = o.location_id
