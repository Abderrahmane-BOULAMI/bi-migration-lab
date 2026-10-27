view: dim_product {
  sql_table_name: marts.dim_product ;;

  dimension: product_id { primary_key: yes  type: number  hidden: yes  sql: ${TABLE}.product_id ;; }
  dimension: product_name { type: string  sql: ${TABLE}.product_name ;; }
  dimension: product_number { type: string  sql: ${TABLE}.product_number ;; }
  dimension: product_category { type: string  sql: ${TABLE}.product_category ;; }
  dimension: product_subcategory { type: string  sql: ${TABLE}.product_subcategory ;; }
  dimension: product_line { type: string  sql: ${TABLE}.product_line ;; }
  dimension: is_manufactured { type: yesno  sql: ${TABLE}.is_manufactured ;; }
  dimension: list_price { type: number  value_format_name: usd  sql: ${TABLE}.list_price ;; }
}
