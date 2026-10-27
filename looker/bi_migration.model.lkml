connection: "bigquery_analytics"

include: "/views/*.view.lkml"
include: "/dashboards/*.dashboard.lookml"

datagroup: nightly_load {
  sql_trigger: SELECT MAX(_loaded_at) FROM raw.sales_order_header ;;
  max_cache_age: "24 hours"
}
persist_with: nightly_load

explore: sales {
  label: "Sales"
  from: fct_sales_order_lines
  view_name: fct_sales_order_lines
  description: "Order lines with net sales, freight, cost at order date and margin."
  join: dim_product {
    type: left_outer
    relationship: many_to_one
    sql_on: ${fct_sales_order_lines.product_id} = ${dim_product.product_id} ;;
  }
  join: dim_customer {
    type: left_outer
    relationship: many_to_one
    sql_on: ${fct_sales_order_lines.customer_id} = ${dim_customer.customer_id} ;;
  }
  join: dim_territory {
    type: left_outer
    relationship: many_to_one
    sql_on: ${fct_sales_order_lines.territory_id} = ${dim_territory.territory_id} ;;
  }
}

explore: production {
  label: "Production"
  from: fct_work_orders
  view_name: fct_work_orders
  description: "Work orders: punctuality, scrap and routing cost."
  join: dim_product {
    type: left_outer
    relationship: many_to_one
    sql_on: ${fct_work_orders.product_id} = ${dim_product.product_id} ;;
  }
}

explore: operations {
  label: "Routing operations"
  from: fct_work_order_operations
  view_name: fct_work_order_operations
  join: dim_product {
    type: left_outer
    relationship: many_to_one
    sql_on: ${fct_work_order_operations.product_id} = ${dim_product.product_id} ;;
  }
}
