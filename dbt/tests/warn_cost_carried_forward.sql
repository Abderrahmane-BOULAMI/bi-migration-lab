{{ config(severity='warn') }}
-- Lines whose cost had to be carried forward: a data-quality issue to raise with the ERP owners, not a blocker.
select sales_order_id, sales_order_line_id, product_id, order_date
from {{ ref('fct_sales_order_lines') }}
where cost_source = 'carried_forward'
