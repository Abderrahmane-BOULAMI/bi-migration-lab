SELECT
  `o`.`work_order_id` AS `work_order_id`,
  `o`.`product_id` AS `product_id`,
  `o`.`operation_sequence` AS `operation_sequence`,
  `o`.`location_id` AS `location_id`,
  `l`.`location_name` AS `location_name`,
  `o`.`scheduled_start_date` AS `scheduled_start_date`,
  `o`.`scheduled_end_date` AS `scheduled_end_date`,
  `o`.`actual_start_date` AS `actual_start_date`,
  `o`.`actual_end_date` AS `actual_end_date`,
  `o`.`actual_resource_hours` AS `actual_resource_hours`,
  `o`.`planned_cost` AS `planned_cost`,
  `o`.`actual_cost` AS `actual_cost`
FROM `bi`.`staging`.`stg_erp__work_order_operations` AS `o`
LEFT JOIN `bi`.`staging`.`stg_erp__locations` AS `l`
  ON `l`.`location_id` = `o`.`location_id`
