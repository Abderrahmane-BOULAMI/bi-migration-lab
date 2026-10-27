{# Generic test: the combination of columns is unique (a primary key spread over several columns). #}
{% test dbt_unique_combo(model, columns) %}
select {{ columns | join(', ') }}, count(*) as n
from {{ model }}
group by {{ columns | join(', ') }}
having count(*) > 1
{% endtest %}
