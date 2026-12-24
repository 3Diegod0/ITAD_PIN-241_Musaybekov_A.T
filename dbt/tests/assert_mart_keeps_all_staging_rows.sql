{{ config(tags=['mart_checks']) }}
-- ЛР № 4: витрина сохраняет все строки staging (исключённых, дедуплицированных и агрегированных строк нет).
select staging_rows, mart_rows
from (
    select
        (select count(*) from {{ ref('stg_listings') }}) as staging_rows,
        (select count(*) from {{ ref('listings') }}) as mart_rows
)
where staging_rows <> mart_rows
