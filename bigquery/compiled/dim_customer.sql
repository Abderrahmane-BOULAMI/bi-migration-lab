SELECT
  `stg_erp__customers`.`customer_id` AS `customer_id`,
  `stg_erp__customers`.`account_number` AS `account_number`,
  CASE
    WHEN NOT `stg_erp__customers`.`store_id` IS NULL
    THEN 'Reseller'
    ELSE 'Individual'
  END AS `customer_type`,
  `stg_erp__customers`.`territory_id` AS `territory_id`
FROM `bi`.`staging`.`stg_erp__customers` AS `stg_erp__customers`
