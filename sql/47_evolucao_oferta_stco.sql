-- pg. 30, anuário 2025
CREATE TABLE IF NOT EXISTS evolucao_oferta_stco (
    id SERIAL PRIMARY KEY,
    ano INTEGER,
    viagens DECIMAL(10, 1),
    pct_incremento_viagens INTEGER,
    quilometragem DECIMAL(15, 2),
    pct_incremento_quilometragem INTEGER
);

TRUNCATE TABLE evolucao_oferta_stco RESTART IDENTITY CASCADE;

INSERT INTO evolucao_oferta_stco(ano, viagens, pct_incremento_viagens, quilometragem, pct_incremento_quilometragem) VALUES
-- 2013 a 2025
(2013, 4278328.0, NULL, 173101082.52, NULL),
(2014, 4159479.5, -3, 168635929.49, -3),
(2015, 4211871.0, 1, 167626819.19, -1),
(2016, 4174984.0, -1, 170873582.04, 2),
(2017, 4234785.5, 1, 168874361.17, -1),
(2018, 4234894.5, 0, 160386559.81, -5),
(2019, 4145199.0, -2, 155718163.55, -3),
(2020, 3198645.5, -23, 108647284.32, -30),
(2021, 3378552.0, 6, 114708574.88, 6),
(2022, 3547722.5, 5, 114966206.58, 0),
(2023, 3666109.0, 3, 112475140.14, -2),
(2024, 3713886.5, 1, 108539331.22, -3),
(2025, 3615281.0, -3, 105616731.13, -3)
ON CONFLICT DO NOTHING;
