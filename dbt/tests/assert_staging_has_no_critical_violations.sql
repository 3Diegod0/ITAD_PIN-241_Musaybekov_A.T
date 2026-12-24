-- Замечания по ЛР № 3: в сохранённом staging нет пропусков и повторов id, отрицательных цен и недопустимых типов
-- жилья, а пустая цена не карантинится, а помечена флагом quality_flag_null_price.
select id, price_normalized, room_type, quality_flag_null_price
from {{ ref('stg_listings') }}
where id is null
   or price_normalized < 0
   or room_type is null
   or room_type not in ('Entire home/apt', 'Private room', 'Shared room', 'Hotel room')
   or (price_normalized is null and not quality_flag_null_price)

union all

select id, null, null, null
from {{ ref('stg_listings') }}
where id is not null
group by id
having count(*) > 1
