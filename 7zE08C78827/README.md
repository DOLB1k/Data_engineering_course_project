# ETL-конвейер для загрузки курсов валют

Проект реализует отказоустойчивый конвейер данных для ежедневной загрузки курсов валют из публичного API в аналитическое хранилище PostgreSQL.

## Архитектура

1. Извлечение данных из ExchangeRate-API.
2. Сохранение сырого ответа в MinIO.
3. Трансформация данных в плоскую таблицу.
4. Проверка качества данных с помощью Great Expectations.
5. Загрузка данных в PostgreSQL с использованием UPSERT.

## Используемые технологии

- Python 3.10+
- Apache Airflow
- Pandas
- Great Expectations
- PostgreSQL
- MinIO
- Prometheus
- Grafana
- Docker Compose
- pytest

## Быстрый старт

### 1. Клонировать репозиторий

```bash
git clone <repository-url>
cd currency-pipeline