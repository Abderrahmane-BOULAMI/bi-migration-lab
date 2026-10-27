select
    workorderid             as work_order_id,
    productid               as product_id,
    orderqty                as order_qty,
    stockedqty              as stocked_qty,
    scrappedqty             as scrapped_qty,
    cast(startdate as date) as start_date,
    cast(enddate as date)   as end_date,
    cast(duedate as date)   as due_date,
    scrapreasonid           as scrap_reason_id,
    modifieddate            as modified_at
from {{ source('erp', 'work_order') }}
