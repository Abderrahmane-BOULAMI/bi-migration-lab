select
    workorderid                                     as work_order_id,
    productid                                       as product_id,
    operationsequence                               as operation_sequence,
    locationid                                      as location_id,
    cast(scheduledstartdate as date)                as scheduled_start_date,
    cast(scheduledenddate as date)                  as scheduled_end_date,
    cast(actualstartdate as date)                   as actual_start_date,
    cast(actualenddate as date)                     as actual_end_date,
    cast(actualresourcehrs as {{ dbt.type_numeric() }}) as actual_resource_hours,
    cast(plannedcost as {{ dbt.type_numeric() }})   as planned_cost,
    cast(actualcost as {{ dbt.type_numeric() }})    as actual_cost
from {{ source('erp', 'work_order_routing') }}
