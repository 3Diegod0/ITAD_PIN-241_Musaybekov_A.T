-- ЛР № 5 (M07): цена и число отзывов каждого объявления с ценой (для распределения и связи).
select
    listing_id,
    price_night,
    number_of_reviews
from {{ ref('listings') }}
where price_night is not null
