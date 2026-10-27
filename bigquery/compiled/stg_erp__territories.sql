SELECT
  `sales_territory`.`territoryid` AS `territory_id`,
  `sales_territory`.`name` AS `territory_name`,
  `sales_territory`.`countryregioncode` AS `country_code`,
  `sales_territory`.`group` AS `territory_group`
FROM `bi`.`raw`.`sales_territory` AS `sales_territory`
