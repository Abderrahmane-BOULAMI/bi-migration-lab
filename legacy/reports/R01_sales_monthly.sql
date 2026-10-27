-- R01 · Monthly sales overview
-- Audience: sales management, finance. Refresh: nightly. Source: ERP replica (raw schema).
select
    strftime(h.OrderDate, '%Y-%m')                     as month,
    count(distinct h.SalesOrderID)                      as orders,
    sum(d.OrderQty)                                     as units,
    sum(d.LineTotal)                                    as net_sales,
    sum(h.Freight)                                      as freight,
    sum(d.LineTotal - d.OrderQty * p.StandardCost)      as gross_margin
from raw.sales_order_header h
join raw.sales_order_detail d on d.SalesOrderID = h.SalesOrderID
join raw.product p            on p.ProductID    = d.ProductID
group by 1
order by 1
