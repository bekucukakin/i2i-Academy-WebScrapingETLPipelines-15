CREATE TABLE IF NOT EXISTS books (
    id BIGSERIAL PRIMARY KEY,
    upc VARCHAR(32) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    price NUMERIC(10, 2),
    availability VARCHAR(20),
    stock_count INTEGER,
    rating SMALLINT,
    category VARCHAR(100),
    description TEXT,
    product_url TEXT NOT NULL,
    scraped_at TIMESTAMPTZ NOT NULL,
    UNIQUE (upc)
);
