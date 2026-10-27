- dashboard: production_performance
  title: Production performance
  layout: newspaper
  preferred_viewer: dashboards-next
  description: Punctuality, scrap and routing cost of work orders. Replaces legacy reports R03 and R04.
  filters:
  - name: end_year
    title: Completion year
    type: field_filter
    model: bi_migration
    explore: production
    field: fct_work_orders.end_year
  elements:
  - name: kpi_on_time
    title: On-time completion
    model: bi_migration
    explore: production
    type: single_value
    fields: [fct_work_orders.on_time_rate]
    listen: {end_year: fct_work_orders.end_year}
    row: 0
    col: 0
    width: 8
    height: 3
  - name: kpi_scrap
    title: Scrap rate
    model: bi_migration
    explore: production
    type: single_value
    fields: [fct_work_orders.scrap_rate]
    listen: {end_year: fct_work_orders.end_year}
    row: 0
    col: 8
    width: 8
    height: 3
  - name: kpi_work_orders
    title: Work orders completed
    model: bi_migration
    explore: production
    type: single_value
    fields: [fct_work_orders.work_orders]
    listen: {end_year: fct_work_orders.end_year}
    row: 0
    col: 16
    width: 8
    height: 3
  - name: on_time_by_month
    title: On-time completion by month
    model: bi_migration
    explore: production
    type: looker_line
    fields: [fct_work_orders.end_month, fct_work_orders.on_time_rate]
    sorts: [fct_work_orders.end_month]
    row: 3
    col: 0
    width: 24
    height: 8
  - name: scrap_by_reason
    title: Units scrapped by reason
    model: bi_migration
    explore: production
    type: looker_bar
    fields: [fct_work_orders.scrap_reason, fct_work_orders.units_scrapped]
    sorts: [fct_work_orders.units_scrapped desc]
    filters: {fct_work_orders.scrap_reason: "-NULL"}
    listen: {end_year: fct_work_orders.end_year}
    row: 11
    col: 0
    width: 12
    height: 8
  - name: late_by_subcategory
    title: On-time rate by product subcategory
    model: bi_migration
    explore: production
    type: looker_bar
    fields: [dim_product.product_subcategory, fct_work_orders.on_time_rate, fct_work_orders.work_orders]
    sorts: [fct_work_orders.on_time_rate]
    listen: {end_year: fct_work_orders.end_year}
    row: 11
    col: 12
    width: 12
    height: 8
