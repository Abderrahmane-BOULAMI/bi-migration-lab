view: dim_territory {
  sql_table_name: marts.dim_territory ;;

  dimension: territory_id { primary_key: yes  type: number  hidden: yes  sql: ${TABLE}.territory_id ;; }
  dimension: territory_name { type: string  sql: ${TABLE}.territory_name ;; }
  dimension: territory_group { type: string  sql: ${TABLE}.territory_group ;; }
  dimension: country_code { type: string  map_layer_name: countries  sql: ${TABLE}.country_code ;; }
}
