# Доказательства ЛР № 8

Скриншоты для раздела «Автоматизация обработки» итогового отчёта [`docs/final_report.md`](../../docs/final_report.md):

| Файл | Что показывает |
|---|---|
| `dags_success.png` | Успешное выполнение всех DAG проекта (`ingest_raw` и `dbt_build`) в Airflow, один и тот же логический день |
| `dag_dependencies.png` | Граф зависимостей DAG из Airflow (Browse → DAG Dependencies): связь `ingest_raw` → `dbt_build` |
| `dbt_lineage.png` | Граф происхождения данных (data lineage) из dbt docs: от источника `raw.listings_csv` до метрик |
