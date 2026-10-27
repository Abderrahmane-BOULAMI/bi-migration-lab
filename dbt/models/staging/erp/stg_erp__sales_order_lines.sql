select
    salesorderid                                        as sales_order_id,
    salesorderdetailid                                  as sales_order_line_id,
    productid                                           as product_id,
    specialofferid                                      as special_offer_id,
    orderqty                                            as order_qty,
    cast(unitprice as {{ dbt.type_numeric() }})         as unit_price,
    cast(unitpricediscount as {{ dbt.type_numeric() }}) as unit_price_discount,
    cast(linetotal as {{ dbt.type_numeric() }})         as line_total,
    modifieddate                                        as modified_at
from {{ source('erp', 'sales_order_detail') }}
