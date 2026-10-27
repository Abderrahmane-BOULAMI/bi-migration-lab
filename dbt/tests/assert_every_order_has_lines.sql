-- An order without lines would be counted in R02 (header based) but not in R01 (line based).
select o.sales_order_id
from {{ ref('stg_erp__sales_order_headers') }} o
left join {{ ref('fct_sales_order_lines') }} l on l.sales_order_id = o.sales_order_id
where l.sales_order_id is null
