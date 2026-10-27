SELECT
  CAST(DATE_TRUNC(`fct_work_order_operations`.`actual_end_date`, MONTH) AS DATE) AS `month_start`,
  COUNT(*) AS `operations`,
  SUM(`fct_work_order_operations`.`planned_cost`) AS `planned_cost`,
  SUM(`fct_work_order_operations`.`actual_cost`) AS `actual_cost`,
  SUM(`fct_work_order_operations`.`actual_resource_hours`) AS `resource_hours`,
  (
    SUM(`fct_work_order_operations`.`actual_cost`) - SUM(`fct_work_order_operations`.`planned_cost`)
  ) / NULLIF(SUM(`fct_work_order_operations`.`planned_cost`), 0) AS `cost_variance_pct`
FROM `bi`.`marts`.`fct_work_order_operations` AS `fct_work_order_operations`
GROUP BY
  CAST(DATE_TRUNC(`fct_work_order_operations`.`actual_end_date`, MONTH) AS DATE)
