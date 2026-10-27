{#
  Partitioning and clustering only exist on BigQuery: on DuckDB these return none and are ignored.
  Usage: config(partition_by=bq_month_partition('order_date'), cluster_by=bq_cluster(['product_id']))
#}
{% macro bq_month_partition(field) -%}
    {{ return({'field': field, 'data_type': 'date', 'granularity': 'month'} if target.type == 'bigquery' else none) }}
{%- endmacro %}

{% macro bq_cluster(fields) -%}
    {{ return(fields if target.type == 'bigquery' else none) }}
{%- endmacro %}
