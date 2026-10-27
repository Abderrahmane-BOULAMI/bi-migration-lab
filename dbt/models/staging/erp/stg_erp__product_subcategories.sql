select
    productsubcategoryid as product_subcategory_id,
    productcategoryid    as product_category_id,
    name                 as product_subcategory_name
from {{ source('erp', 'product_subcategory') }}
