SELECT
  `work_order`.`workorderid` AS `work_order_id`,
  `work_order`.`productid` AS `product_id`,
  `work_order`.`orderqty` AS `order_qty`,
  `work_order`.`stockedqty` AS `stocked_qty`,
  `work_order`.`scrappedqty` AS `scrapped_qty`,
  CAST(`work_order`.`startdate` AS DATE) AS `start_date`,
  CAST(`work_order`.`enddate` AS DATE) AS `end_date`,
  CAST(`work_order`.`duedate` AS DATE) AS `due_date`,
  `work_order`.`scrapreasonid` AS `scrap_reason_id`,
  `work_order`.`modifieddate` AS `modified_at`
FROM `bi`.`raw`.`work_order` AS `work_order`
