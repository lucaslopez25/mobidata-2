-- pg. 20, anuário 2025
CREATE TABLE IF NOT EXISTS domingo_e_meia (
    id SERIAL PRIMARY KEY,
    ano INTEGER,
    mes INTEGER,
    demanda BIGINT,
    pct_demanda_total DECIMAL(5, 2)
);

TRUNCATE TABLE domingo_e_meia RESTART IDENTITY CASCADE;

INSERT INTO domingo_e_meia(ano, mes, demanda, pct_demanda_total) VALUES
-- 2025
(2025, 1, 494135, 1.90),
(2025, 2, 539385, 2.10),
(2025, 3, 655281, 2.50),
(2025, 4, 459927, 1.70),
(2025, 5, 413010, 1.50),
(2025, 6, 522446, 2.20),
(2025, 7, 402496, 1.50),
(2025, 8, 533611, 1.90),
(2025, 9, 337186, 1.20),
(2025, 10, 340985, 1.20),
(2025, 11, 492078, 1.90),
(2025, 12, 524120, 2.10)
ON CONFLICT DO NOTHING;
