-- Every order's line net sales add up to the order subtotal in the source (to the cent).
select o.sales_order_id, o.subtotal, sum(l.net_sales) as lines_net_sales
from {{ ref('stg_erp__sales_order_headers') }} o
inner join {{ ref('fct_sales_order_lines') }} l on l.sales_order_id = o.sales_order_id
group by o.sales_order_id, o.subtotal
having abs(sum(l.net_sales) - o.subtotal) > 0.01
