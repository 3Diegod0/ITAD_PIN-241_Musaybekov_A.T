"""ЛР № 8: сверка результатов dbt с ноутбуками ЛР № 3-5 и отпечатки результатов dbt.

Запуск из корня проекта (стенд запущен, ноутбуки ЛР № 3 и № 4 выполнены,
DAG `dbt_build` завершён):

    uv run python scripts/compare_dbt_with_notebooks.py --date ГГГГ-ММ-ДД

Скрипт только читает данные из S3, ничего не создаёт и не изменяет. Код возврата 0 - всё совпало.
"""
import argparse
import os
import sys

import duckdb
from dotenv import load_dotenv

DATASET_SLUG = "inside_airbnb_barcelona"
METRIC_TABLES = [
    "overall_metrics",
    "neighbourhood_metrics",
    "segment_metrics",
    "distribution_values",
    "price_band_metrics",
]

# Эталонный расчёт ЛР № 5 (M04-M07) и ЛР № 7 (V02) по витрине ноутбука ЛР № 4.
REFERENCE_SQL = {
    "overall_metrics": """
        SELECT count(*) AS listings_count, count(price_night) AS price_count,
               sum(price_night) AS price_sum, avg(price_night) AS avg_price,
               median(price_night) AS median_price, sum(number_of_reviews) AS reviews_sum,
               avg(number_of_reviews) AS avg_reviews
        FROM nb_listings""",
    "neighbourhood_metrics": """
        WITH grouped AS (
            SELECT neighbourhood, count(*) AS listings_count, count(price_night) AS price_count,
                   sum(price_night) AS price_sum, avg(price_night) AS avg_price,
                   median(price_night) AS median_price, sum(number_of_reviews) AS reviews_sum,
                   avg(number_of_reviews) AS avg_reviews
            FROM nb_listings GROUP BY neighbourhood)
        SELECT *,
               100.0 * listings_count / nullif(sum(listings_count) OVER (), 0)
                   AS percent_of_listings
        FROM grouped""",
    "segment_metrics": """
        SELECT neighbourhood, room_type, count(*) AS listings_count,
               count(price_night) AS price_count, sum(price_night) AS price_sum,
               avg(price_night) AS avg_price,
               median(price_night) AS median_price, sum(number_of_reviews) AS reviews_sum,
               avg(number_of_reviews) AS avg_reviews
        FROM nb_listings GROUP BY neighbourhood, room_type""",
    "distribution_values": """
        SELECT listing_id, price_night, number_of_reviews
        FROM nb_listings WHERE price_night IS NOT NULL""",
    "price_band_metrics": """
        WITH banded AS (
            SELECT price_night, number_of_reviews,
                   ntile(4) OVER (ORDER BY price_night, listing_id) AS price_quartile
            FROM (SELECT listing_id, price_night, number_of_reviews FROM nb_listings
                  WHERE price_night IS NOT NULL))
        SELECT price_quartile, count(*) AS listings_count, min(price_night) AS min_price,
               max(price_night) AS max_price, median(price_night) AS median_price,
               median(number_of_reviews) AS median_reviews, avg(number_of_reviews) AS avg_reviews
        FROM banded GROUP BY price_quartile ORDER BY price_quartile""",
}


def literal(value):
    return "'" + value.replace("'", "''") + "'"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", required=True, help="логическая дата загрузки, ГГГГ-ММ-ДД")
    parser.add_argument("--staging-root", default="s3://staging")
    parser.add_argument("--mart-root", default="s3://mart")
    args = parser.parse_args()

    load_dotenv()
    con = duckdb.connect()
    if args.staging_root.startswith("s3://") or args.mart_root.startswith("s3://"):
        endpoint = os.getenv("S3_ENDPOINT", "localhost:8333")
        endpoint = endpoint.removeprefix("http://").removeprefix("https://").rstrip("/")
        con.execute("INSTALL httpfs")
        con.execute("LOAD httpfs")
        con.execute(f"SET s3_endpoint = {literal(endpoint)}")
        con.execute("SET s3_url_style = 'path'")
        con.execute("SET s3_use_ssl = false")
        access_key = os.getenv("S3_ACCESS_KEY", "s3admin")
        secret_key = os.getenv("S3_SECRET_KEY", "s3admin123")
        con.execute(f"SET s3_access_key_id = {literal(access_key)}")
        con.execute(f"SET s3_secret_access_key = {literal(secret_key)}")

    nb_prefix = f"{DATASET_SLUG}/source_ingested_on={args.date}"
    sources = {
        "nb_staging": f"{args.staging_root}/{nb_prefix}/staging.parquet",
        "nb_quarantine": f"{args.staging_root}/{nb_prefix}/quarantine.parquet",
        "nb_listings": f"{args.mart_root}/{nb_prefix}/listings.parquet",
        "dbt_staging": f"{args.staging_root}/stg_listings.parquet",
        "dbt_quarantine": f"{args.staging_root}/stg_listings_quarantine.parquet",
        "dbt_listings": f"{args.mart_root}/listings.parquet",
    }
    for table in METRIC_TABLES:
        sources[f"dbt_{table}"] = f"{args.mart_root}/{table}.parquet"
    for name, path in sources.items():
        con.execute(
            f"CREATE OR REPLACE TEMP VIEW {name} AS "
            f"SELECT * FROM read_parquet({literal(path)}, hive_partitioning = false)"
        )

    results = []

    def record(label, left, right):
        results.append((label, left, right, left == right))

    def rounded(view_or_query, is_query=False):
        """DOUBLE-поля округляются до 6 знаков: порядок суммирования не даёт ложных расхождений."""
        source = f"({view_or_query})" if is_query else view_or_query
        schema = con.execute(f"DESCRIBE SELECT * FROM {source}").fetchall()
        columns = ", ".join(
            f'round("{name}", 6) AS "{name}"' if kind == "DOUBLE" else f'"{name}"'
            for name, kind, *_ in schema
        )
        return f"(SELECT {columns} FROM {source})"

    def difference(left, right):
        sql = f"SELECT count(*) FROM (SELECT * FROM {left} EXCEPT ALL SELECT * FROM {right})"
        return con.execute(sql).fetchone()[0]

    def rows(view):
        return con.execute(f"SELECT count(*) FROM {view}").fetchone()[0]

    # 1. staging и quarantine (ЛР № 3)
    record("staging: число строк (ноутбук = dbt)", rows("nb_staging"), rows("dbt_staging"))
    record("staging: строк только в ноутбуке", difference("nb_staging", "dbt_staging"), 0)
    record("staging: строк только в dbt", difference("dbt_staging", "nb_staging"), 0)
    record("quarantine: число строк (ноутбук = dbt)", rows("nb_quarantine"), rows("dbt_quarantine"))

    # 2. витрина (ЛР № 4)
    record("listings: число строк (ноутбук = dbt)", rows("nb_listings"), rows("dbt_listings"))
    record("listings: строк только в ноутбуке", difference("nb_listings", "dbt_listings"), 0)
    record("listings: строк только в dbt", difference("dbt_listings", "nb_listings"), 0)

    # 3. метрики (ЛР № 5 и № 7): эталонный расчёт ноутбука по витрине ноутбука против таблиц dbt
    for table, sql in REFERENCE_SQL.items():
        reference = rounded(sql, is_query=True)
        produced = rounded(f"dbt_{table}")
        reference_rows = con.execute(f"SELECT count(*) FROM {reference}").fetchone()[0]
        record(f"{table}: число строк", reference_rows, rows(f"dbt_{table}"))
        record(f"{table}: строк только в эталоне", difference(reference, produced), 0)
        record(f"{table}: строк только в dbt", difference(produced, reference), 0)

    print(f"{'Проверка':<52} {'Результат':>12} {'Ожидание':>12}  Итог")
    for label, left, right, ok in results:
        print(f"{label:<52} {left!s:>12} {right!s:>12}  {'OK' if ok else 'РАСХОЖДЕНИЕ'}")

    print("\nКлючевые числа dbt:")
    overall = con.execute(
        "SELECT listings_count, price_count, round(avg_price, 2), round(median_price, 2), "
        "round(avg_reviews, 2) FROM dbt_overall_metrics").fetchone()
    print(f"  объявлений {overall[0]}, с ценой {overall[1]}, средняя цена {overall[2]}, "
          f"медиана {overall[3]}, среднее число отзывов {overall[4]}")

    print("\nОтпечатки результатов dbt (при повторном запуске на тех же данных не меняются):")
    fingerprint_views = ["dbt_staging", "dbt_quarantine", "dbt_listings"]
    fingerprint_views += [f"dbt_{t}" for t in METRIC_TABLES]
    for view in fingerprint_views:
        digest = con.execute(
            "SELECT coalesce(md5(string_agg(CAST(t AS VARCHAR), '|' "
            "ORDER BY CAST(t AS VARCHAR))), 'пусто'), "
            f"count(*) FROM {rounded(view)} AS t").fetchone()
        print(f"  {view.removeprefix('dbt_'):<24} строк {digest[1]:>6}  md5 {digest[0]}")

    failed = [label for label, _, _, ok in results if not ok]
    if failed:
        print(f"\nНайдено расхождений: {len(failed)}")
        return 1
    print("\nВсе проверки совпали.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
