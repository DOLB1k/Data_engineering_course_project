-- 1. Все валюты по убыванию курса
SELECT currency_code AS "Код",
       rate           AS "Курс к USD",
       rate_date      AS "Дата"
FROM fact_currency_rates
ORDER BY rate DESC;

-- 2. Курс рубля
SELECT currency_code AS "Валюта",
       rate          AS "Курс",
       rate_date     AS "Дата",
       load_timestamp AS "Загружено"
FROM fact_currency_rates
WHERE currency_code = 'RUB';

-- 3. Кросс-курс: рублей за 1 евро
SELECT r1.rate / r2.rate AS "RUB за 1 EUR"
FROM fact_currency_rates r1
JOIN fact_currency_rates r2 ON r1.rate_date = r2.rate_date
WHERE r1.currency_code = 'RUB'
  AND r2.currency_code = 'EUR';

-- 4. Статистика загрузки
SELECT rate_date AS "Дата",
       count(*)  AS "Всего валют",
       min(rate) AS "Мин. курс",
       max(rate) AS "Макс. курс"
FROM fact_currency_rates
GROUP BY rate_date;

-- 5. Топ-10 самых дорогих валют
SELECT rank() OVER (ORDER BY rate DESC) AS "№",
       currency_code AS "Валюта",
       rate          AS "Курс к USD"
FROM fact_currency_rates
ORDER BY rate DESC
LIMIT 10;