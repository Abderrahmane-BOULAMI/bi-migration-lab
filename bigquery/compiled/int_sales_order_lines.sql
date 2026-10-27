WITH `lines` AS (
  SELECT
    `stg_erp__sales_order_lines`.`sales_order_id` AS `sales_order_id`,
    `stg_erp__sales_order_lines`.`sales_order_line_id` AS `sales_order_line_id`,
    `stg_erp__sales_order_lines`.`product_id` AS `product_id`,
    `stg_erp__sales_order_lines`.`special_offer_id` AS `special_offer_id`,
    `stg_erp__sales_order_lines`.`order_qty` AS `order_qty`,
    `stg_erp__sales_order_lines`.`unit_price` AS `unit_price`,
    `stg_erp__sales_order_lines`.`unit_price_discount` AS `unit_price_discount`,
    `stg_erp__sales_order_lines`.`line_total` AS `line_total`,
    `stg_erp__sales_order_lines`.`modified_at` AS `modified_at`
  FROM `bi`.`staging`.`stg_erp__sales_order_lines` AS `stg_erp__sales_order_lines`
), `orders` AS (
  SELECT
    `stg_erp__sales_order_headers`.`sales_order_id` AS `sales_order_id`,
    `stg_erp__sales_order_headers`.`sales_order_number` AS `sales_order_number`,
    `stg_erp__sales_order_headers`.`order_date` AS `order_date`,
    `stg_erp__sales_order_headers`.`due_date` AS `due_date`,
    `stg_erp__sales_order_headers`.`ship_date` AS `ship_date`,
    `stg_erp__sales_order_headers`.`status` AS `status`,
    `stg_erp__sales_order_headers`.`is_online` AS `is_online`,
    `stg_erp__sales_order_headers`.`customer_id` AS `customer_id`,
    `stg_erp__sales_order_headers`.`sales_person_id` AS `sales_person_id`,
    `stg_erp__sales_order_headers`.`territory_id` AS `territory_id`,
    `stg_erp__sales_order_headers`.`ship_method_id` AS `ship_method_id`,
    `stg_erp__sales_order_headers`.`subtotal` AS `subtotal`,
    `stg_erp__sales_order_headers`.`tax_amount` AS `tax_amount`,
    `stg_erp__sales_order_headers`.`freight` AS `freight`,
    `stg_erp__sales_order_headers`.`total_due` AS `total_due`,
    `stg_erp__sales_order_headers`.`modified_at` AS `modified_at`
  FROM `bi`.`staging`.`stg_erp__sales_order_headers` AS `stg_erp__sales_order_headers`
), `cost_history` AS (
  SELECT
    `stg_erp__product_cost_history`.`product_id` AS `product_id`,
    `stg_erp__product_cost_history`.`valid_from` AS `valid_from`,
    `stg_erp__product_cost_history`.`valid_to` AS `valid_to`,
    `stg_erp__product_cost_history`.`standard_cost` AS `standard_cost`
  FROM `bi`.`staging`.`stg_erp__product_cost_history` AS `stg_erp__product_cost_history`
), `last_known_cost` AS (
  SELECT
    `ranked`.`product_id` AS `product_id`,
    `ranked`.`standard_cost` AS `standard_cost`,
    `ranked`.`valid_from` AS `valid_from`
  FROM (
    SELECT
      `cost_history`.`product_id` AS `product_id`,
      `cost_history`.`standard_cost` AS `standard_cost`,
      `cost_history`.`valid_from` AS `valid_from`,
      ROW_NUMBER() OVER (
        PARTITION BY `cost_history`.`product_id`
        ORDER BY `cost_history`.`valid_from` DESC
      ) AS `recency`
    FROM `cost_history` AS `cost_history`
  ) AS `ranked`
  WHERE
    `ranked`.`recency` = 1
), `allocated` AS (
  SELECT
    `lines`.`sales_order_id` AS `sales_order_id`,
    `lines`.`sales_order_line_id` AS `sales_order_line_id`,
    `lines`.`product_id` AS `product_id`,
    `lines`.`special_offer_id` AS `special_offer_id`,
    `orders`.`order_date` AS `order_date`,
    `orders`.`customer_id` AS `customer_id`,
    `orders`.`territory_id` AS `territory_id`,
    `orders`.`ship_method_id` AS `ship_method_id`,
    `orders`.`is_online` AS `is_online`,
    `lines`.`order_qty` AS `order_qty`,
    `lines`.`unit_price` AS `unit_price`,
    `lines`.`unit_price_discount` AS `unit_price_discount`,
    `lines`.`line_total` AS `net_sales`,
    CASE
      WHEN `orders`.`subtotal` = 0
      THEN 1.0 / COUNT(*) OVER (PARTITION BY `lines`.`sales_order_id`)
      ELSE `lines`.`line_total` / `orders`.`subtotal`
    END AS `share_of_order`,
    `orders`.`freight` AS `freight`,
    `orders`.`tax_amount` AS `tax_amount`
  FROM `lines` AS `lines`
  INNER JOIN `orders` AS `orders`
    ON `lines`.`sales_order_id` = `orders`.`sales_order_id`
)
SELECT
  `allocated`.`sales_order_id` AS `sales_order_id`,
  `allocated`.`sales_order_line_id` AS `sales_order_line_id`,
  `allocated`.`product_id` AS `product_id`,
  `allocated`.`special_offer_id` AS `special_offer_id`,
  `allocated`.`order_date` AS `order_date`,
  `allocated`.`customer_id` AS `customer_id`,
  `allocated`.`territory_id` AS `territory_id`,
  `allocated`.`ship_method_id` AS `ship_method_id`,
  `allocated`.`is_online` AS `is_online`,
  `allocated`.`order_qty` AS `order_qty`,
  `allocated`.`unit_price` AS `unit_price`,
  `allocated`.`unit_price_discount` AS `unit_price_discount`,
  `allocated`.`net_sales` AS `net_sales`,
  `allocated`.`freight` * `allocated`.`share_of_order` AS `allocated_freight`,
  `allocated`.`tax_amount` * `allocated`.`share_of_order` AS `allocated_tax`,
  COALESCE(`valid_cost`.`standard_cost`, `last_known_cost`.`standard_cost`) AS `standard_cost_at_order`,
  CASE
    WHEN NOT `valid_cost`.`standard_cost` IS NULL
    THEN 'valid_on_order_date'
    WHEN NOT `last_known_cost`.`standard_cost` IS NULL
    THEN 'carried_forward'
    ELSE 'missing'
  END AS `cost_source`
FROM `allocated` AS `allocated`
LEFT JOIN `cost_history` AS `valid_cost`
  ON `valid_cost`.`product_id` = `allocated`.`product_id`
  AND `allocated`.`order_date` >= `valid_cost`.`valid_from`
  AND (
    `valid_cost`.`valid_to` IS NULL
    OR `allocated`.`order_date` <= `valid_cost`.`valid_to`
  )
LEFT JOIN `last_known_cost` AS `last_known_cost`
  ON `last_known_cost`.`product_id` = `allocated`.`product_id`
  AND `allocated`.`order_date` > `last_known_cost`.`valid_from`
