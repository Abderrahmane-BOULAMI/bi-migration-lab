-- Calendar 2022-2025. Written with UNNEST over a date array rather than dbt.date_spine: the date_spine
-- expansion did not survive the BigQuery round trip (see bml/bigquery_compat.py), this form does.
with days as (
    select cast(day_value as date) as date_day
    from unnest(generate_series(cast('2022-01-01' as date), cast('2025-12-31' as date), interval 1 day)) as calendar(day_value)
)

select
    date_day,
    {{ month_start('date_day') }}  as month_start,
    extract(year from date_day)    as year,
    extract(quarter from date_day) as quarter,
    extract(month from date_day)   as month_of_year
from days
