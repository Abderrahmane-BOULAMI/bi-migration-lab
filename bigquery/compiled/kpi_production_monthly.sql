/* Scrap rate is total scrapped over total ordered: an average of per-order rates gives a 1-unit order */
/* the same weight as a 1,000-unit order. */
SELECT
  CAST(DATE_TRUNC(`fct_work_orders`.`end_date`, MONTH) AS DATE) AS `month_start`,
  COUNT(*) AS `work_orders`,
  SUM(`fct_work_orders`.`order_qty`) AS `units_ordered`,
  SUM(`fct_work_orders`.`scrapped_qty`) AS `units_scrapped`,
  SUM(`fct_work_orders`.`scrapped_qty`) * 1.0 / NULLIF(SUM(`fct_work_orders`.`order_qty`), 0) AS `scrap_rate`,
  AVG(CASE WHEN `fct_work_orders`.`is_on_time` THEN 1.0 ELSE 0.0 END) AS `on_time_rate`,
  AVG(
    CASE
      WHEN `fct_work_orders`.`is_on_time`
      THEN NULL
      ELSE `fct_work_orders`.`days_late`
    END
  ) AS `avg_days_late_when_late`
FROM `bi`.`marts`.`fct_work_orders` AS `fct_work_orders`
GROUP BY
  CAST(DATE_TRUNC(`fct_work_orders`.`end_date`, MONTH) AS DATE)
