SELECT
  `work_order_routing`.`workorderid` AS `work_order_id`,
  `work_order_routing`.`productid` AS `product_id`,
  `work_order_routing`.`operationsequence` AS `operation_sequence`,
  `work_order_routing`.`locationid` AS `location_id`,
  CAST(`work_order_routing`.`scheduledstartdate` AS DATE) AS `scheduled_start_date`,
  CAST(`work_order_routing`.`scheduledenddate` AS DATE) AS `scheduled_end_date`,
  CAST(`work_order_routing`.`actualstartdate` AS DATE) AS `actual_start_date`,
  CAST(`work_order_routing`.`actualenddate` AS DATE) AS `actual_end_date`,
  CAST(`work_order_routing`.`actualresourcehrs` AS NUMERIC) AS `actual_resource_hours`,
  CAST(`work_order_routing`.`plannedcost` AS NUMERIC) AS `planned_cost`,
  CAST(`work_order_routing`.`actualcost` AS NUMERIC) AS `actual_cost`
FROM `bi`.`raw`.`work_order_routing` AS `work_order_routing`
