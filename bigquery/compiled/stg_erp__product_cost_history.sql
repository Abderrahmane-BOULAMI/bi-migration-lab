SELECT
  `product_cost_history`.`productid` AS `product_id`,
  CAST(`product_cost_history`.`startdate` AS DATE) AS `valid_from`,
  CAST(`product_cost_history`.`enddate` AS DATE) AS `valid_to`,
  CAST(`product_cost_history`.`standardcost` AS NUMERIC) AS `standard_cost`
FROM `bi`.`raw`.`product_cost_history` AS `product_cost_history`
