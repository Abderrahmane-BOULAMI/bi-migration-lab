SELECT
  `sales_order_detail`.`salesorderid` AS `sales_order_id`,
  `sales_order_detail`.`salesorderdetailid` AS `sales_order_line_id`,
  `sales_order_detail`.`productid` AS `product_id`,
  `sales_order_detail`.`specialofferid` AS `special_offer_id`,
  `sales_order_detail`.`orderqty` AS `order_qty`,
  CAST(`sales_order_detail`.`unitprice` AS NUMERIC) AS `unit_price`,
  CAST(`sales_order_detail`.`unitpricediscount` AS NUMERIC) AS `unit_price_discount`,
  CAST(`sales_order_detail`.`linetotal` AS NUMERIC) AS `line_total`,
  `sales_order_detail`.`modifieddate` AS `modified_at`
FROM `bi`.`raw`.`sales_order_detail` AS `sales_order_detail`
