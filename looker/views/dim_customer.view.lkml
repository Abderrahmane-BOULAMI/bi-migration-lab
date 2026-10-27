view: dim_customer {
  sql_table_name: marts.dim_customer ;;

  dimension: customer_id { primary_key: yes  type: number  hidden: yes  sql: ${TABLE}.customer_id ;; }
  dimension: customer_type { type: string  sql: ${TABLE}.customer_type ;; }
  measure: customers { type: count_distinct  sql: ${customer_id} ;; }
}
