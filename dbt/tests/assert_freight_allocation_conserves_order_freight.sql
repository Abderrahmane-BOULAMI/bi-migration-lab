-- Allocated freight sums back to each order's freight.
select o.sales_order_id, o.freight, sum(l.allocated_freight) as allocated
from {{ ref('stg_erp__sales_order_headers') }} o
inner join {{ ref('fct_sales_order_lines') }} l on l.sales_order_id = o.sales_order_id
group by o.sales_order_id, o.freight
having abs(sum(l.allocated_freight) - o.freight) > 0.01
