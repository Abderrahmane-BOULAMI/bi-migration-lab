{#
  One row per order line, with:
  * the order's freight and tax allocated to its lines by share of net sales (sums back to the order exactly);
  * the standard cost valid on the order date, from the cost history. When the history ends before the
    order (25 products stop on 2024-05-28 but kept selling), the last known cost is carried forward and
    the line is flagged, instead of falling back to today's cost.
#}
with lines as (
    select * from {{ ref('stg_erp__sales_order_lines') }}
),

orders as (
    select * from {{ ref('stg_erp__sales_order_headers') }}
),

cost_history as (
    select * from {{ ref('stg_erp__product_cost_history') }}
),

last_known_cost as (
    select product_id, standard_cost, valid_from
    from (
        select
            product_id,
            standard_cost,
            valid_from,
            row_number() over (partition by product_id order by valid_from desc) as recency
        from cost_history
    ) ranked
    where recency = 1
),

allocated as (
    select
        lines.sales_order_id,
        lines.sales_order_line_id,
        lines.product_id,
        lines.special_offer_id,
        orders.order_date,
        orders.customer_id,
        orders.territory_id,
        orders.ship_method_id,
        orders.is_online,
        lines.order_qty,
        lines.unit_price,
        lines.unit_price_discount,
        lines.line_total as net_sales,
        case
            when orders.subtotal = 0 then 1.0 / count(*) over (partition by lines.sales_order_id)
            else lines.line_total / orders.subtotal
        end as share_of_order,
        orders.freight,
        orders.tax_amount
    from lines
    inner join orders on lines.sales_order_id = orders.sales_order_id
)

select
    allocated.sales_order_id,
    allocated.sales_order_line_id,
    allocated.product_id,
    allocated.special_offer_id,
    allocated.order_date,
    allocated.customer_id,
    allocated.territory_id,
    allocated.ship_method_id,
    allocated.is_online,
    allocated.order_qty,
    allocated.unit_price,
    allocated.unit_price_discount,
    allocated.net_sales,
    allocated.freight * allocated.share_of_order    as allocated_freight,
    allocated.tax_amount * allocated.share_of_order as allocated_tax,
    coalesce(valid_cost.standard_cost, last_known_cost.standard_cost) as standard_cost_at_order,
    case
        when valid_cost.standard_cost is not null then 'valid_on_order_date'
        when last_known_cost.standard_cost is not null then 'carried_forward'
        else 'missing'
    end as cost_source
from allocated
left join cost_history as valid_cost
    on  valid_cost.product_id = allocated.product_id
    and allocated.order_date >= valid_cost.valid_from
    and (valid_cost.valid_to is null or allocated.order_date <= valid_cost.valid_to)
left join last_known_cost
    on  last_known_cost.product_id = allocated.product_id
    and allocated.order_date > last_known_cost.valid_from
