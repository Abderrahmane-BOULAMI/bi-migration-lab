select
    {{ month_start('f.order_date') }}     as month_start,
    t.territory_name,
    t.territory_group,
    count(distinct f.sales_order_id)      as orders,
    sum(f.net_sales)                      as net_sales
from {{ ref('fct_sales_order_lines') }} f
inner join {{ ref('dim_territory') }} t on t.territory_id = f.territory_id
group by 1, 2, 3
