select
    productcategoryid as product_category_id,
    name              as product_category_name
from {{ source('erp', 'product_category') }}
