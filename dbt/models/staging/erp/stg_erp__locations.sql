select
    locationid as location_id,
    name       as location_name
from {{ source('erp', 'location') }}
