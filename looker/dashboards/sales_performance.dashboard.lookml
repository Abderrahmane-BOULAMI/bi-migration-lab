- dashboard: sales_performance
  title: Sales performance
  layout: newspaper
  preferred_viewer: dashboards-next
  description: Monthly net sales, margin and territories. Replaces legacy reports R01 and R02.
  filters:
  - name: order_year
    title: Order year
    type: field_filter
    model: bi_migration
    explore: sales
    field: fct_sales_order_lines.order_year
  elements:
  - name: kpi_net_sales
    title: Net sales
    model: bi_migration
    explore: sales
    type: single_value
    fields: [fct_sales_order_lines.net_sales]
    listen: {order_year: fct_sales_order_lines.order_year}
    row: 0
    col: 0
    width: 6
    height: 3
  - name: kpi_gross_margin_pct
    title: Gross margin
    model: bi_migration
    explore: sales
    type: single_value
    fields: [fct_sales_order_lines.gross_margin_pct]
    listen: {order_year: fct_sales_order_lines.order_year}
    row: 0
    col: 6
    width: 6
    height: 3
  - name: kpi_orders
    title: Orders
    model: bi_migration
    explore: sales
    type: single_value
    fields: [fct_sales_order_lines.orders]
    listen: {order_year: fct_sales_order_lines.order_year}
    row: 0
    col: 12
    width: 6
    height: 3
  - name: kpi_aov
    title: Average order value
    model: bi_migration
    explore: sales
    type: single_value
    fields: [fct_sales_order_lines.average_order_value]
    listen: {order_year: fct_sales_order_lines.order_year}
    row: 0
    col: 18
    width: 6
    height: 3
  - name: sales_and_margin_by_month
    title: Net sales and gross margin by month
    model: bi_migration
    explore: sales
    type: looker_line
    fields: [fct_sales_order_lines.order_month, fct_sales_order_lines.net_sales, fct_sales_order_lines.gross_margin]
    sorts: [fct_sales_order_lines.order_month]
    row: 3
    col: 0
    width: 24
    height: 8
  - name: sales_by_territory
    title: Net sales by territory
    model: bi_migration
    explore: sales
    type: looker_bar
    fields: [dim_territory.territory_name, fct_sales_order_lines.net_sales]
    sorts: [fct_sales_order_lines.net_sales desc]
    listen: {order_year: fct_sales_order_lines.order_year}
    row: 11
    col: 0
    width: 12
    height: 8
  - name: margin_by_category
    title: Gross margin by product category
    model: bi_migration
    explore: sales
    type: looker_bar
    fields: [dim_product.product_category, fct_sales_order_lines.gross_margin, fct_sales_order_lines.gross_margin_pct]
    sorts: [fct_sales_order_lines.gross_margin desc]
    listen: {order_year: fct_sales_order_lines.order_year}
    row: 11
    col: 12
    width: 12
    height: 8
  - name: sales_by_customer_type
    title: Net sales by customer type
    model: bi_migration
    explore: sales
    type: looker_pie
    fields: [dim_customer.customer_type, fct_sales_order_lines.net_sales]
    listen: {order_year: fct_sales_order_lines.order_year}
    row: 19
    col: 0
    width: 12
    height: 6
