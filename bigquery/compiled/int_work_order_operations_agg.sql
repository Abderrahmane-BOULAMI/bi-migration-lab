/* Routing operations rolled up to the work order: planned vs actual cost and hours. */
SELECT
  `stg_erp__work_order_operations`.`work_order_id` AS `work_order_id`,
  COUNT(*) AS `operations`,
  SUM(`stg_erp__work_order_operations`.`planned_cost`) AS `planned_cost`,
  SUM(`stg_erp__work_order_operations`.`actual_cost`) AS `actual_cost`,
  SUM(`stg_erp__work_order_operations`.`actual_resource_hours`) AS `actual_resource_hours`,
  MIN(`stg_erp__work_order_operations`.`actual_start_date`) AS `first_operation_start`,
  MAX(`stg_erp__work_order_operations`.`actual_end_date`) AS `last_operation_end`
FROM `bi`.`staging`.`stg_erp__work_order_operations` AS `stg_erp__work_order_operations`
GROUP BY
  `stg_erp__work_order_operations`.`work_order_id`
