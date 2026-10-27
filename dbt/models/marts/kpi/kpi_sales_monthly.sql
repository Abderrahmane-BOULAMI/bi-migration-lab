select
    {{ month_start('order_date') }}                       as month_start,
    count(distinct sales_order_id)                        as orders,
    sum(order_qty)                                        as units,
    sum(net_sales)                                        as net_sales,
    sum(allocated_freight)                                as freight,
    sum(gross_margin)                                     as gross_margin,
    sum(gross_margin) / nullif(sum(net_sales), 0)         as gross_margin_pct
from {{ ref('fct_sales_order_lines') }}
group by 1
