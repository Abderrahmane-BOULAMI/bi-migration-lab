-- Stocked plus scrapped equals the quantity ordered on every work order.
select work_order_id, order_qty, stocked_qty, scrapped_qty
from {{ ref('fct_work_orders') }}
where stocked_qty + scrapped_qty <> order_qty
