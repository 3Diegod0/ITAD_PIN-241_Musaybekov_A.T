{{ config(tags=['mart_checks']) }}
-- ЛР № 5 (проверки 1, 3, 4, 5, 6): итоги по районам сходятся с общим итогом.
with n as (
    select
        sum(listings_count) as listings_count,
        sum(price_count) as price_count,
        sum(price_sum) / nullif(sum(price_count), 0) as avg_price,
        sum(reviews_sum) / nullif(sum(listings_count), 0) as avg_reviews,
        sum(percent_of_listings) as percent_total
    from {{ ref('neighbourhood_metrics') }}
),

o as (
    select * from {{ ref('overall_metrics') }}
)

select *
from n, o
where n.listings_count <> o.listings_count
   or n.price_count <> o.price_count
   or abs(n.avg_price - o.avg_price) > 1e-6
   or abs(n.avg_reviews - o.avg_reviews) > 1e-6
   or abs(n.percent_total - 100.0) > 1e-6
