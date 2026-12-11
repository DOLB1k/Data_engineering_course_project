CREATE TABLE IF NOT EXISTS fact_currency_rates (
    currency_code VARCHAR(10) NOT NULL,
    base_currency VARCHAR(10) NOT NULL,
    rate_date DATE NOT NULL,
    rate NUMERIC(15, 6) NOT NULL CHECK (rate > 0),
    load_timestamp TIMESTAMP NOT NULL,
    CONSTRAINT pk_currency_rates
        PRIMARY KEY (currency_code, base_currency, rate_date)
);