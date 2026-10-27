select
    salesorderid                                   as sales_order_id,
    salesordernumber                               as sales_order_number,
    cast(orderdate as date)                        as order_date,
    cast(duedate as date)                          as due_date,
    cast(shipdate as date)                         as ship_date,
    status                                         as status,
    onlineorderflag                                as is_online,
    customerid                                     as customer_id,
    salespersonid                                  as sales_person_id,
    territoryid                                    as territory_id,
    shipmethodid                                   as ship_method_id,
    cast(subtotal as {{ dbt.type_numeric() }})     as subtotal,
    cast(taxamt as {{ dbt.type_numeric() }})       as tax_amount,
    cast(freight as {{ dbt.type_numeric() }})      as freight,
    cast(totaldue as {{ dbt.type_numeric() }})     as total_due,
    modifieddate                                   as modified_at
from {{ source('erp', 'sales_order_header') }}
