view: fct_work_orders {
  sql_table_name: marts.fct_work_orders ;;

  dimension: work_order_id { primary_key: yes  type: number  sql: ${TABLE}.work_order_id ;; }
  dimension: product_id { type: number  hidden: yes  sql: ${TABLE}.product_id ;; }
  dimension: scrap_reason { type: string  sql: ${TABLE}.scrap_reason ;; }
  dimension: is_on_time { type: yesno  sql: ${TABLE}.is_on_time ;; }
  dimension: days_late { type: number  sql: ${TABLE}.days_late ;; }
  dimension: lead_time_days { type: number  sql: ${TABLE}.lead_time_days ;; }
  dimension_group: end {
    type: time
    timeframes: [date, week, month, quarter, year]
    datatype: date
    convert_tz: no
    sql: ${TABLE}.end_date ;;
  }
  dimension_group: due {
    type: time
    timeframes: [date, month]
    datatype: date
    convert_tz: no
    sql: ${TABLE}.due_date ;;
  }

  measure: work_orders { type: count }
  measure: units_ordered { type: sum  sql: ${TABLE}.order_qty ;; }
  measure: units_scrapped { type: sum  sql: ${TABLE}.scrapped_qty ;; }
  measure: scrap_rate {
    type: number
    value_format_name: percent_2
    description: "Units scrapped over units ordered: a ratio of sums, not an average of per-order rates (decision D3)."
    sql: ${units_scrapped} / NULLIF(${units_ordered}, 0) ;;
  }
  measure: on_time_rate {
    type: average
    value_format_name: percent_1
    sql: CASE WHEN ${TABLE}.is_on_time THEN 1.0 ELSE 0.0 END ;;
  }
  measure: average_days_late_when_late {
    type: average
    value_format_name: decimal_1
    sql: CASE WHEN ${TABLE}.is_on_time THEN NULL ELSE ${TABLE}.days_late END ;;
  }
  measure: planned_cost { type: sum  value_format_name: usd_0  sql: ${TABLE}.planned_cost ;; }
  measure: actual_cost { type: sum  value_format_name: usd_0  sql: ${TABLE}.actual_cost ;; }
}
