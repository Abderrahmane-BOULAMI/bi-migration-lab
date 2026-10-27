SELECT
  `customer`.`customerid` AS `customer_id`,
  `customer`.`personid` AS `person_id`,
  `customer`.`storeid` AS `store_id`,
  `customer`.`territoryid` AS `territory_id`,
  `customer`.`accountnumber` AS `account_number`
FROM `bi`.`raw`.`customer` AS `customer`
