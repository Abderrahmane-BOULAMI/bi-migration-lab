view: fct_sales_order_lines {
  sql_table_name: marts.fct_sales_order_lines ;;

  dimension: line_key {
    primary_key: yes
    hidden: yes
    sql: CONCAT(CAST(${TABLE}.sales_order_id AS STRING), '-', CAST(${TABLE}.sales_order_line_id AS STRING)) ;;
  }
  dimension: sales_order_id { type: number  sql: ${TABLE}.sales_order_id ;; }
  dimension: product_id { type: number  hidden: yes  sql: ${TABLE}.product_id ;; }
  dimension: customer_id { type: number  hidden: yes  sql: ${TABLE}.customer_id ;; }
  dimension: territory_id { type: number  hidden: yes  sql: ${TABLE}.territory_id ;; }
  dimension: is_online { type: yesno  sql: ${TABLE}.is_online ;; }
  dimension: cost_source {
    type: string
    description: "valid_on_order_date, or carried_forward when the product's cost history stopped before the order."
    sql: ${TABLE}.cost_source ;;
  }
  dimension_group: order {
    type: time
    timeframes: [date, week, month, quarter, year]
    datatype: date
    convert_tz: no
    sql: ${TABLE}.order_date ;;
  }

  measure: orders { type: count_distinct  sql: ${sales_order_id} ;; }
  measure: units { type: sum  sql: ${TABLE}.order_qty ;; }
  measure: net_sales { type: sum  value_format_name: usd_0  sql: ${TABLE}.net_sales ;; }
  measure: freight {
    type: sum
    value_format_name: usd_0
    description: "Order freight allocated to lines by share of net sales: sums back to the order (decision D1)."
    sql: ${TABLE}.allocated_freight ;;
  }
  measure: cost_of_goods_sold { type: sum  value_format_name: usd_0  sql: ${TABLE}.cost_of_goods_sold ;; }
  measure: gross_margin {
    type: sum
    value_format_name: usd_0
    description: "Net sales minus cost at the standard cost valid on the order date (decision D2)."
    sql: ${TABLE}.gross_margin ;;
  }
  measure: gross_margin_pct {
    type: number
    value_format_name: percent_1
    sql: ${gross_margin} / NULLIF(${net_sales}, 0) ;;
  }
  measure: average_order_value {
    type: number
    value_format_name: usd_0
    sql: ${net_sales} / NULLIF(${orders}, 0) ;;
  }
}
