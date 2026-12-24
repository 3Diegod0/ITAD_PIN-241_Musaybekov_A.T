-- ЛР № 3: карантин - записи с критическими нарушениями. Каждая запись один раз, все причины перечислены.
-- Исходные поля сохраняются. Результат может быть пустым, схема файла при этом определена.
select
    * exclude (
        _id, _id_rn, _price, _latitude, _longitude, _reviews, _availability, _first_review, _last_review,
        _missing_neighbourhood, _bad_room_type, _bad_coordinates, _bad_review_dates,
        _crit_unique_id, _crit_price_negative, _crit_room_type
    ),
    array_to_string(list_filter([
        case when _crit_unique_id then 'unique_listing_id' end,
        case when _crit_price_negative then 'price_negative' end,
        case when _crit_room_type then 'room_type_allowed' end
    ], x -> x is not null), ',') as quality_rule_ids,
    array_to_string(list_filter([
        case when _crit_unique_id then 'Отсутствует или повторяется id объявления' end,
        case when _crit_price_negative then 'Цена отрицательная' end,
        case when _crit_room_type then 'Тип жилья отсутствует или не входит в допустимый справочник' end
    ], x -> x is not null), '; ') as quarantine_reason
from {{ ref('stg_listings_profiled') }}
where _crit_unique_id or _crit_price_negative or _crit_room_type
