SELECT
  `w`.`work_order_id` AS `work_order_id`,
  `w`.`product_id` AS `product_id`,
  `w`.`start_date` AS `start_date`,
  `w`.`end_date` AS `end_date`,
  `w`.`due_date` AS `due_date`,
  `w`.`order_qty` AS `order_qty`,
  `w`.`stocked_qty` AS `stocked_qty`,
  `w`.`scrapped_qty` AS `scrapped_qty`,
  `r`.`scrap_reason` AS `scrap_reason`,
  CASE WHEN `w`.`end_date` <= `w`.`due_date` THEN TRUE ELSE FALSE END AS `is_on_time`,
  (
    DATE_DIFF(CAST(`w`.`end_date` AS DATETIME), CAST(`w`.`due_date` AS DATETIME), DAY)
  ) AS `days_late`,
  (
    DATE_DIFF(CAST(`w`.`end_date` AS DATETIME), CAST(`w`.`start_date` AS DATETIME), DAY)
  ) AS `lead_time_days`,
  COALESCE(`o`.`operations`, 0) AS `operations`,
  `o`.`planned_cost` AS `planned_cost`,
  `o`.`actual_cost` AS `actual_cost`,
  `o`.`actual_resource_hours` AS `actual_resource_hours`
FROM `bi`.`staging`.`stg_erp__work_orders` AS `w`
LEFT JOIN `bi`.`staging`.`stg_erp__scrap_reasons` AS `r`
  ON `r`.`scrap_reason_id` = `w`.`scrap_reason_id`
LEFT JOIN `bi`.`intermediate`.`int_work_order_operations_agg` AS `o`
  ON `o`.`work_order_id` = `w`.`work_order_id`
