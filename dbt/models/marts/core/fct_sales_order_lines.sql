{{ config(
    partition_by=bq_month_partition('order_date'),
    cluster_by=bq_cluster(['product_id', 'territory_id'])
) }}

select
    sales_order_id,
    sales_order_line_id,
    order_date,
    product_id,
    customer_id,
    territory_id,
    ship_method_id,
    is_online,
    order_qty,
    unit_price,
    unit_price_discount,
    net_sales,
    allocated_freight,
    allocated_tax,
    standard_cost_at_order,
    cost_source,
    order_qty * standard_cost_at_order              as cost_of_goods_sold,
    net_sales - order_qty * standard_cost_at_order  as gross_margin
from {{ ref('int_sales_order_lines') }}
