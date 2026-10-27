SELECT
  `sales_order_header`.`salesorderid` AS `sales_order_id`,
  `sales_order_header`.`salesordernumber` AS `sales_order_number`,
  CAST(`sales_order_header`.`orderdate` AS DATE) AS `order_date`,
  CAST(`sales_order_header`.`duedate` AS DATE) AS `due_date`,
  CAST(`sales_order_header`.`shipdate` AS DATE) AS `ship_date`,
  `sales_order_header`.`status` AS `status`,
  `sales_order_header`.`onlineorderflag` AS `is_online`,
  `sales_order_header`.`customerid` AS `customer_id`,
  `sales_order_header`.`salespersonid` AS `sales_person_id`,
  `sales_order_header`.`territoryid` AS `territory_id`,
  `sales_order_header`.`shipmethodid` AS `ship_method_id`,
  CAST(`sales_order_header`.`subtotal` AS NUMERIC) AS `subtotal`,
  CAST(`sales_order_header`.`taxamt` AS NUMERIC) AS `tax_amount`,
  CAST(`sales_order_header`.`freight` AS NUMERIC) AS `freight`,
  CAST(`sales_order_header`.`totaldue` AS NUMERIC) AS `total_due`,
  `sales_order_header`.`modifieddate` AS `modified_at`
FROM `bi`.`raw`.`sales_order_header` AS `sales_order_header`
