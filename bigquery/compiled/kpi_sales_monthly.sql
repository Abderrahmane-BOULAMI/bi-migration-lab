SELECT
  CAST(DATE_TRUNC(`fct_sales_order_lines`.`order_date`, MONTH) AS DATE) AS `month_start`,
  COUNT(DISTINCT `fct_sales_order_lines`.`sales_order_id`) AS `orders`,
  SUM(`fct_sales_order_lines`.`order_qty`) AS `units`,
  SUM(`fct_sales_order_lines`.`net_sales`) AS `net_sales`,
  SUM(`fct_sales_order_lines`.`allocated_freight`) AS `freight`,
  SUM(`fct_sales_order_lines`.`gross_margin`) AS `gross_margin`,
  SUM(`fct_sales_order_lines`.`gross_margin`) / NULLIF(SUM(`fct_sales_order_lines`.`net_sales`), 0) AS `gross_margin_pct`
FROM `bi`.`marts`.`fct_sales_order_lines` AS `fct_sales_order_lines`
GROUP BY
  CAST(DATE_TRUNC(`fct_sales_order_lines`.`order_date`, MONTH) AS DATE)
