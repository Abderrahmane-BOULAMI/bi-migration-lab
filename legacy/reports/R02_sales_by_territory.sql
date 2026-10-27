-- R02 · Sales by territory and month
-- Audience: regional sales managers. Refresh: nightly. Source: ERP replica (raw schema).
select
    strftime(h.OrderDate, '%Y-%m')   as month,
    t.Name                            as territory,
    count(distinct h.SalesOrderID)    as orders,
    sum(h.SubTotal)                   as net_sales
from raw.sales_order_header h
join raw.sales_territory t on t.TerritoryID = h.TerritoryID
group by 1, 2
order by 1, 2
