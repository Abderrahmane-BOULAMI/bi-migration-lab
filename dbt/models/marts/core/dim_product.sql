select
    p.product_id,
    p.product_name,
    p.product_number,
    coalesce(c.product_category_name, 'Unassigned')     as product_category,
    coalesce(s.product_subcategory_name, 'Unassigned')  as product_subcategory,
    p.product_line,
    p.color,
    p.is_manufactured,
    p.is_finished_good,
    p.days_to_manufacture,
    p.list_price,
    p.current_standard_cost,
    p.sell_start_date,
    p.sell_end_date
from {{ ref('stg_erp__products') }} p
left join {{ ref('stg_erp__product_subcategories') }} s on s.product_subcategory_id = p.product_subcategory_id
left join {{ ref('stg_erp__product_categories') }} c on c.product_category_id = s.product_category_id
