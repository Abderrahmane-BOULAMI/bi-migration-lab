SELECT
  `product_subcategory`.`productsubcategoryid` AS `product_subcategory_id`,
  `product_subcategory`.`productcategoryid` AS `product_category_id`,
  `product_subcategory`.`name` AS `product_subcategory_name`
FROM `bi`.`raw`.`product_subcategory` AS `product_subcategory`
