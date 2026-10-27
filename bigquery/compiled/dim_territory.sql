SELECT
  `stg_erp__territories`.`territory_id` AS `territory_id`,
  `stg_erp__territories`.`territory_name` AS `territory_name`,
  `stg_erp__territories`.`country_code` AS `country_code`,
  `stg_erp__territories`.`territory_group` AS `territory_group`
FROM `bi`.`staging`.`stg_erp__territories` AS `stg_erp__territories`
