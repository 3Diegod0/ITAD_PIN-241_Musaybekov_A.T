-- ЛР № 3: staging - записи без критических нарушений. Хранится как s3://staging/stg_listings.parquet.
-- Цена и координаты приводятся к числам (исходные поля не меняются), добавляются признаки quality_flag_*.
-- Значения не исправляются по догадке, агрегаций нет.
select
    * exclude (
        _id, _id_rn, _price, _latitude, _longitude, _reviews, _availability, _first_review, _last_review,
        _missing_neighbourhood, _bad_room_type, _bad_coordinates, _bad_review_dates,
        _crit_unique_id, _crit_price_negative, _crit_room_type
    ),
    _price as price_normalized,
    _latitude as latitude_normalized,
    _longitude as longitude_normalized,
    (_price is null) as quality_flag_null_price,
    _missing_neighbourhood as quality_flag_missing_neighbourhood,
    _bad_coordinates as quality_flag_bad_coordinates,
    (_reviews is null or _reviews < 0) as quality_flag_bad_reviews,
    (_availability is null or _availability not between 0 and 365) as quality_flag_bad_availability,
    _bad_review_dates as quality_flag_inconsistent_review_dates
from {{ ref('stg_listings_profiled') }}
where not (_crit_unique_id or _crit_price_negative or _crit_room_type)
