select
    p.productid                                         as product_id,
    p.name                                              as product_name,
    p.productnumber                                     as product_number,
    p.makeflag                                          as is_manufactured,
    p.finishedgoodsflag                                 as is_finished_good,
    p.color                                             as color,
    cast(p.standardcost as {{ dbt.type_numeric() }})    as current_standard_cost,
    cast(p.listprice as {{ dbt.type_numeric() }})       as list_price,
    p.daystomanufacture                                 as days_to_manufacture,
    p.productline                                       as product_line,
    p.productsubcategoryid                              as product_subcategory_id,
    cast(p.sellstartdate as date)                       as sell_start_date,
    cast(p.sellenddate as date)                         as sell_end_date
from {{ source('erp', 'product') }} p
