select
    territoryid       as territory_id,
    name              as territory_name,
    countryregioncode as country_code,
    {{ adapter.quote("Group") }} as territory_group
from {{ source('erp', 'sales_territory') }}
