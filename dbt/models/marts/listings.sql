{{ config(options={'compression': 'zstd'}) }}

-- ЛР № 4: витрина listings. Одна строка - одно объявление; ключ listing_id.
-- Хранится как s3://mart/listings.parquet. Типы заданы явно, строки не отбрасываются и не агрегируются.
select
    cast(s.id as bigint) as listing_id,
    s.neighbourhood_cleansed as neighbourhood,
    s.room_type as room_type,
    cast(s.price_normalized as double) as price_night,
    cast(s.number_of_reviews as bigint) as number_of_reviews,
    cast(s.availability_365 as bigint) as availability_365,
    (s.number_of_reviews > 0) as has_reviews,
    s.quality_flag_null_price as price_missing_flag,
    s.quality_flag_missing_neighbourhood as neighbourhood_missing_flag,
    s.quality_flag_bad_reviews as reviews_invalid_flag,
    s.quality_flag_bad_availability as availability_invalid_flag,
    s.quality_flag_inconsistent_review_dates as review_dates_inconsistent_flag
from {{ ref('stg_listings') }} as s
