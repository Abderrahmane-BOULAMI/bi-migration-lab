select
    customer_id,
    account_number,
    case when store_id is not null then 'Reseller' else 'Individual' end as customer_type,
    territory_id
from {{ ref('stg_erp__customers') }}
