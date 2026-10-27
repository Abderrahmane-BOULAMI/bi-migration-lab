SELECT
  CAST(DATE_TRUNC(`f`.`order_date`, MONTH) AS DATE) AS `month_start`,
  `t`.`territory_name` AS `territory_name`,
  `t`.`territory_group` AS `territory_group`,
  COUNT(DISTINCT `f`.`sales_order_id`) AS `orders`,
  SUM(`f`.`net_sales`) AS `net_sales`
FROM `bi`.`marts`.`fct_sales_order_lines` AS `f`
INNER JOIN `bi`.`marts`.`dim_territory` AS `t`
  ON `t`.`territory_id` = `f`.`territory_id`
GROUP BY
  CAST(DATE_TRUNC(`f`.`order_date`, MONTH) AS DATE),
  `t`.`territory_name`,
  `t`.`territory_group`
