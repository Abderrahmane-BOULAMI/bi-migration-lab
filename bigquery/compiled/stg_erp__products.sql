SELECT
  `p`.`productid` AS `product_id`,
  `p`.`name` AS `product_name`,
  `p`.`productnumber` AS `product_number`,
  `p`.`makeflag` AS `is_manufactured`,
  `p`.`finishedgoodsflag` AS `is_finished_good`,
  `p`.`color` AS `color`,
  CAST(`p`.`standardcost` AS NUMERIC) AS `current_standard_cost`,
  CAST(`p`.`listprice` AS NUMERIC) AS `list_price`,
  `p`.`daystomanufacture` AS `days_to_manufacture`,
  `p`.`productline` AS `product_line`,
  `p`.`productsubcategoryid` AS `product_subcategory_id`,
  CAST(`p`.`sellstartdate` AS DATE) AS `sell_start_date`,
  CAST(`p`.`sellenddate` AS DATE) AS `sell_end_date`
FROM `bi`.`raw`.`product` AS `p`
