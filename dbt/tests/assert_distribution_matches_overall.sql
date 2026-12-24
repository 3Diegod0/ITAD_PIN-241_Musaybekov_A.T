{{ config(tags=['mart_checks']) }}
-- ЛР № 5 (проверки 7 и 8): число и медиана отдельных значений цены совпадают с общим итогом.
select d.listings_count as distribution_rows, o.price_count, d.median_price, o.median_price as overall_median
from (
    select count(*) as listings_count, median(price_night) as median_price
    from {{ ref('distribution_values') }}
) as d,
{{ ref('overall_metrics') }} as o
where d.listings_count <> o.price_count
   or abs(d.median_price - o.median_price) > 1e-6
