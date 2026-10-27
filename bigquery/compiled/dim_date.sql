/* Calendar 2022-2025. Written with UNNEST over a date array rather than dbt.date_spine: the date_spine */
/* expansion did not survive the BigQuery round trip (see bml/bigquery_compat.py), this form does. */
WITH `days` AS (
  SELECT
    CAST(`day_value` AS DATE) AS `date_day`
  FROM UNNEST(GENERATE_DATE_ARRAY(CAST('2022-01-01' AS DATE), CAST('2025-12-31' AS DATE), INTERVAL '1' DAY)) AS `day_value`
)
SELECT
  `days`.`date_day` AS `date_day`,
  CAST(DATE_TRUNC(`days`.`date_day`, MONTH) AS DATE) AS `month_start`,
  EXTRACT(YEAR FROM `days`.`date_day`) AS `year`,
  EXTRACT(QUARTER FROM `days`.`date_day`) AS `quarter`,
  EXTRACT(MONTH FROM `days`.`date_day`) AS `month_of_year`
FROM `days` AS `days`
