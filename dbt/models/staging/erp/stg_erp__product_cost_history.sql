select
    productid                                       as product_id,
    cast(startdate as date)                         as valid_from,
    cast(enddate as date)                           as valid_to,
    cast(standardcost as {{ dbt.type_numeric() }}) as standard_cost
from {{ source('erp', 'product_cost_history') }}
