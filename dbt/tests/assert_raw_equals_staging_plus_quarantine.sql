-- Баланс ЛР № 3: каждая строка raw попала либо в staging, либо в quarantine.
-- Тест проходит, если запрос не вернул строк.
select raw_rows, staging_rows, quarantine_rows
from (
    select
        (select count(*) from {{ source('raw', 'listings_csv') }}) as raw_rows,
        (select count(*) from {{ ref('stg_listings') }}) as staging_rows,
        (select count(*) from {{ ref('stg_listings_quarantine') }}) as quarantine_rows
)
where raw_rows <> staging_rows + quarantine_rows
