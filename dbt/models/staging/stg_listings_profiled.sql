{{ config(materialized='ephemeral') }}

-- ЛР № 3, раздел 4: технические поля для проверок (приведение типов без потери исходных значений).
-- Цена разбирается только по явному шаблону ($1,234.56); строка вроде abc123 в число не превращается.
with typed as (
    select
        *,
        try_cast(id as bigint) as _id,
        row_number() over (partition by id order by id) as _id_rn,
        case
            when price is null or trim(cast(price as varchar)) = '' then null
            when regexp_matches(trim(cast(price as varchar)), '^-?\$?([0-9]{1,3}(,[0-9]{3})+|[0-9]+)(\.[0-9]+)?$')
            then try_cast(
                regexp_replace(
                    regexp_replace(trim(cast(price as varchar)), '\$', '', 'g'),
                    ',', '', 'g'
                ) as double
            )
            else null
        end as _price,
        try_cast(latitude as double) as _latitude,
        try_cast(longitude as double) as _longitude,
        try_cast(number_of_reviews as bigint) as _reviews,
        try_cast(availability_365 as integer) as _availability,
        try_cast(first_review as date) as _first_review,
        try_cast(last_review as date) as _last_review,
        (neighbourhood_cleansed is null or trim(cast(neighbourhood_cleansed as varchar)) = '') as _missing_neighbourhood,
        (room_type is null or trim(cast(room_type as varchar)) not in
            ('Entire home/apt', 'Private room', 'Shared room', 'Hotel room')) as _bad_room_type,
        (try_cast(latitude as double) is null or try_cast(longitude as double) is null
            or try_cast(latitude as double) not between -90 and 90
            or try_cast(longitude as double) not between -180 and 180) as _bad_coordinates,
        coalesce(
            (try_cast(number_of_reviews as bigint) = 0 and try_cast(last_review as date) is not null)
            or (try_cast(number_of_reviews as bigint) > 0 and try_cast(last_review as date) is null)
            or (try_cast(first_review as date) > try_cast(last_review as date)),
            false) as _bad_review_dates
    from {{ source('raw', 'listings_csv') }}
)

-- Критические правила (действие quarantine): unique_listing_id, price_negative, room_type_allowed.
select
    *,
    (_id is null or _id_rn > 1) as _crit_unique_id,
    coalesce(_price < 0, false) as _crit_price_negative,
    _bad_room_type as _crit_room_type
from typed
