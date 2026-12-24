# Musaibekov_PIN241_ITAD

# Анализ рынка краткосрочной аренды (Inside Airbnb)

**Автор:** Мусайбеков Адиль
**Группа:** ПИН-241
**Курс:** Information Technologies and Data Analysis

## Цель проекта
Анализ рынка краткосрочной аренды в городе Барселона на основе данных Inside Airbnb.

## Структура репозитория
- `airflow/` — DAG `ingest_raw` (ЛР2)
- `data/` — данные (`source/` — снимок источника, `raw/`, `processed/`)
- `dbt/` — каркас dbt (используется в следующих работах)
- `docs/` — Project Brief (`project_brief.md`), отчёт о качестве данных (`data_quality_report.md`), описание витрины (`mart.md`), определения метрик (`metrics.md`), маршрут данных (`lineage.md`), визуальный анализ (`visual_analysis.md`)
- `notebooks/` — Jupyter-ноутбуки (`profile_quality.ipynb` — ЛР3, `build_mart.ipynb` — ЛР4, `calculate_metrics.ipynb` — ЛР5 и ЛР7)
- `reports/` — доказательства ЛР2 (`lab2_evidence/`), графики ЛР7 (`figures/`)
- `scripts/` — вспомогательные скрипты (`read_raw.py`)
- `src/` — исходный код

## Запуск
```bash
cp .env.example .env        # в Windows: copy .env.example .env
uv sync --locked
docker compose up --build -d
```
Airflow: http://localhost:8080/, SeaweedFS: http://localhost:8888/buckets/

## Статус работы
- [x] ЛР1: Project Brief — `docs/project_brief.md`
- [x] ЛР2: Ingestion и слой raw — `airflow/dags/ingest_raw.py`, `reports/lab2_evidence/`
- [x] ЛР3: Профилирование и качество данных — `notebooks/profile_quality.ipynb`, `docs/data_quality_report.md`
- [x] ЛР4: Аналитическая витрина — `notebooks/build_mart.ipynb`, `docs/mart.md`
- [x] ЛР5: Расчёт метрик — `notebooks/calculate_metrics.ipynb`, `docs/metrics.md`
- [x] ЛР6: Маршрут данных (data lineage) — `docs/lineage.md`
- [x] ЛР7: Визуальный анализ — раздел «ЛР № 7» в `notebooks/calculate_metrics.ipynb`, `docs/visual_analysis.md`, `reports/figures/`
