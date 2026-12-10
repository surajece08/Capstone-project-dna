-- Fabric / SQL warehouse schema for the Retail Sales Analytics capstone.
-- fact_sales is populated by pyspark/transform_sales.py.

CREATE TABLE dim_product (
    product_id    VARCHAR(10)   NOT NULL PRIMARY KEY,
    product_name  VARCHAR(100)  NOT NULL,
    category      VARCHAR(50)   NOT NULL
);

CREATE TABLE dim_store (
    store_id      VARCHAR(10)   NOT NULL PRIMARY KEY,
    region        VARCHAR(20)   NOT NULL,
    region_code   VARCHAR(20)   NOT NULL
);

CREATE TABLE dim_customer (
    customer_id   VARCHAR(10)   NOT NULL PRIMARY KEY
);

CREATE TABLE fact_sales (
    order_id       INT           NOT NULL PRIMARY KEY,
    order_date     DATE          NOT NULL,
    store_id       VARCHAR(10)   NOT NULL,
    region         VARCHAR(20)   NOT NULL,
    region_code    VARCHAR(20)   NOT NULL,
    product_id     VARCHAR(10)   NOT NULL,
    quantity       INT           NULL,
    unit_price     DECIMAL(10,2) NOT NULL,
    total_amount   DECIMAL(10,2) NULL,
    customer_id    VARCHAR(10)   NOT NULL,
    FOREIGN KEY (store_id) REFERENCES dim_store(store_id),
    FOREIGN KEY (product_id) REFERENCES dim_product(product_id),
    FOREIGN KEY (customer_id) REFERENCES dim_customer(customer_id)
);

CREATE TABLE dim_date (
    date_key      INT           NOT NULL PRIMARY KEY,  -- yyyymmdd
    full_date     DATE          NOT NULL,
    year          SMALLINT      NOT NULL,
    quarter       TINYINT       NOT NULL,
    month         TINYINT       NOT NULL,
    month_name    VARCHAR(10)   NOT NULL,
    day_of_week   TINYINT       NOT NULL
);