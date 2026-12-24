{{ config(tags=['mart_checks']) }}
-- ЛР № 5 (проверка 2): сумма объявлений по группам район x тип жилья равна общему итогу.
select s.listings_count as segment_total, o.listings_count as overall_total
from (select sum(listings_count) as listings_count from {{ ref('segment_metrics') }}) as s,
     {{ ref('overall_metrics') }} as o
where s.listings_count <> o.listings_count
