select
    scrapreasonid as scrap_reason_id,
    name          as scrap_reason
from {{ source('erp', 'scrap_reason') }}
