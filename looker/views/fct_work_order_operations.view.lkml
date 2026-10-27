view: fct_work_order_operations {
  sql_table_name: marts.fct_work_order_operations ;;

  dimension: operation_key {
    primary_key: yes
    hidden: yes
    sql: CONCAT(CAST(${TABLE}.work_order_id AS STRING), '-', CAST(${TABLE}.product_id AS STRING), '-', CAST(${TABLE}.operation_sequence AS STRING)) ;;
  }
  dimension: work_order_id { type: number  sql: ${TABLE}.work_order_id ;; }
  dimension: product_id { type: number  hidden: yes  sql: ${TABLE}.product_id ;; }
  dimension: operation_sequence { type: number  sql: ${TABLE}.operation_sequence ;; }
  dimension: location_name { type: string  sql: ${TABLE}.location_name ;; }
  dimension_group: actual_end {
    type: time
    timeframes: [date, month, year]
    datatype: date
    convert_tz: no
    sql: ${TABLE}.actual_end_date ;;
  }

  measure: operations { type: count }
  measure: resource_hours { type: sum  value_format_name: decimal_0  sql: ${TABLE}.actual_resource_hours ;; }
  measure: planned_cost { type: sum  value_format_name: usd_0  sql: ${TABLE}.planned_cost ;; }
  measure: actual_cost { type: sum  value_format_name: usd_0  sql: ${TABLE}.actual_cost ;; }
  measure: cost_variance_pct {
    type: number
    value_format_name: percent_1
    sql: (${actual_cost} - ${planned_cost}) / NULLIF(${planned_cost}, 0) ;;
  }
}
