SELECT
  `p`.`product_id` AS `product_id`,
  `p`.`product_name` AS `product_name`,
  `p`.`product_number` AS `product_number`,
  COALESCE(`c`.`product_category_name`, 'Unassigned') AS `product_category`,
  COALESCE(`s`.`product_subcategory_name`, 'Unassigned') AS `product_subcategory`,
  `p`.`product_line` AS `product_line`,
  `p`.`color` AS `color`,
  `p`.`is_manufactured` AS `is_manufactured`,
  `p`.`is_finished_good` AS `is_finished_good`,
  `p`.`days_to_manufacture` AS `days_to_manufacture`,
  `p`.`list_price` AS `list_price`,
  `p`.`current_standard_cost` AS `current_standard_cost`,
  `p`.`sell_start_date` AS `sell_start_date`,
  `p`.`sell_end_date` AS `sell_end_date`
FROM `bi`.`staging`.`stg_erp__products` AS `p`
LEFT JOIN `bi`.`staging`.`stg_erp__product_subcategories` AS `s`
  ON `s`.`product_subcategory_id` = `p`.`product_subcategory_id`
LEFT JOIN `bi`.`staging`.`stg_erp__product_categories` AS `c`
  ON `c`.`product_category_id` = `s`.`product_category_id`
