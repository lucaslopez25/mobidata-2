# 04 — Estrutura do Projeto

Mapa comentado do repositório. Para a descrição detalhada de cada arquivo, veja [Referência de arquivos](05-referencia-de-arquivos.md).

```
mobidata-2/
├── .gitignore                  # padrões ignorados pelo Git (inclui __pycache__, .venv, db.sqlite3, etc.)
├── README.md                   # tutorial principal (build, run, manutenção)
├── Makefile                    # alvos: load-data, backup-data
├── docker-compose.yml          # define os 3 serviços (postgres, app, pgadmin) e volumes
├── requirements.txt            # dependências Python (ATENÇÃO: codificado em UTF-16 LE)
├── temp_models.py              # VAZIO — arquivo temporário sem conteúdo
│
├── docker/
│   ├── mobidata-django/
│   │   └── Dockerfile          # imagem Python 3.13 Alpine + venv /py + usuário django-user
│   └── mobidata-postgres/
│       └── Dockerfile          # FROM postgres:17-alpine
│
├── docs/                       # ESTA documentação (criada nesta branch)
│   ├── README.md               # índice
│   └── 01-visao-geral.md … 13-contribuicao.md
│
├── sql/                        # DDL + DML da base dados_mobilidade (aplicado por load_sql_data)
│   ├── 00_concessionarias.sql
│   ├── 05_tipo_de_veiculo.sql
│   ├── 10_ascensores_urbanos.sql
│   ├── 11_aquisicoes_de_onibus_por_mes.sql
│   ├── 12_ar_condicionado.sql
│   ├── 13_comparativo_frota_stco.sql
│   ├── 14_corredores_de_onibus.sql
│   ├── 15_dummy.txt            # placeholder vazio (mantém a numeração)
│   ├── 16_demanda_pax_ascensores.sql
│   ├── 17_demanda_pax_por_pagamento.sql
│   ├── 18_demanda_pax_stec.sql
│   ├── 19_frota_operante.sql
│   ├── 20_frota_total.sql
│   ├── 21_historico_idade_media_frota.sql
│   ├── 22_historico_linhas_por_concessionaria.sql
│   ├── 23_historico_linhas_regulares.sql
│   ├── 24_historico_linhas_stec.sql
│   ├── 25_historico_pax_corujao.txt   # template comentado (tabela ainda não criada)
│   ├── 26_idade_media_da_frota_stco.sql
│   ├── 27_dummy.txt · 29_dummy.txt · 30_dummy.txt
│   ├── 28_indice_assaltos_por_viagem.sql
│   ├── 31_veiculos_novos_adquiridos_por_ano.sql
│   ├── 32_historico_passageiros_transportados.sql
│   ├── 33_historico_quilometragem_percorrida.sql
│   ├── 34_indicadores_financeiros_stco.sql
│   ├── 35_salario_minimo.sql
│   ├── 36_tarifa_preco_stco.sql
│   ├── 37_dados_stco.sql
│   ├── 38_procedure_analise_comparativa_stco.sql
│   ├── 39_historico_passageiros_transportados_metro_mes.sql
│   ├── 40_historico_passageiros_transportados_metro_ano.sql
│   ├── 41_frota_de_taxis.sql
│   ├── 42_distribuicao_taxis_por_tipo_de_servico.sql
│   ├── 43_taxis_por_combustivel.sql
│   ├── 44_idade_media_da_frota_de_taxis.sql
│   └── 45_tipos_veiculos_servico_taxis.sql
│
├── scripts/
│   └── dummy.txt               # placeholder vazio
│
├── dados_crus/                 # dados BRUTOS + scripts de extração (NÃO vão para o container)
│   ├── anuarios/               # PDFs "Anuário de Transportes Urbanos de Salvador" 2016–2025
│   ├── ciclovias_ciclofaxias/  # KMLs e fonte.txt (links/procedência)
│   ├── csvs/                   # CSVs extraídos (ex.: veiculos_cadastrados_novos_usados_2022-2024.csv)
│   ├── demanda_de_passageiros/# PDFs de demanda por forma de pagamento (2021–2024)
│   └── scripts/
│       ├── extract_all_data_from_annuary.py
│       └── extract_only_one_table_from_annuary.py
```

```
└── mobidata2-app/              # código da aplicação Django (montado em /app no container)
    ├── manage.py
    ├── mobidata2project/       # configuração do projeto
    │   ├── __init__.py
    │   ├── settings.py
    │   ├── urls.py             # root urlconf: inclui dashboard.urls + admin
    │   ├── database_router.py  # DadosRouter (dashboard → dados_db)
    │   ├── wsgi.py
    │   └── asgi.py
    │
    ├── dashboard/              # app principal
    │   ├── __init__.py
    │   ├── models.py           # 29 modelos managed=False
    │   ├── urls.py
    │   ├── admin.py            # vazio (nenhum modelo registrado)
    │   ├── tests.py            # vazio
    │   ├── utils.py            # get_cores_concessionarias()
    │   ├── geradores_de_graficos.py
    │   │
    │   ├── management/         # comandos de management (SEM __init__.py — namespace package)
    │   │   └── commands/
    │   │       ├── create_database.py
    │   │       └── load_sql_data.py
    │   │
    │   ├── migrations/         # migrations internas (0001..0004) — não geram DDL nos dados
    │   │   ├── __init__.py
    │   │   ├── 0001_initial.py
    │   │   ├── 0002_…
    │   │   ├── 0003_…
    │   │   └── 0004_…
    │   │
    │   ├── views/              # views (pacote)
    │   │   ├── __init__.py     # reexporta geradores + views
    │   │   ├── home.py
    │   │   ├── dados_taxis.py
    │   │   ├── aspectos_economicos.py
    │   │   └── exportar_dados_csv.py
    │   │
    │   ├── charts_and_data/    # 1 módulo por gráfico
    │   │   ├── __init__.py     # reexporta os 20 getters
    │   │   ├── aquisicoes_onibus_novos_por_ano.py
    │   │   ├── … (20 arquivos)
    │   │   └── historico_pax_transportados.py
    │   │
    │   └── templates/
    │       ├── home.html               # dashboard principal (standalone)
    │       ├── base.html               # layout legado (referencia URLs inexistentes)
    │       ├── landing.html            # legado (extends base.html)
    │       ├── dash-taxis.html         # legado (extends base.html)
    │       ├── aspectos-economicos.html# legado (extends base.html)
    │       ├── desambiguacao/
    │       │   └── desambiguacao.html  # página estática de escolha (Live vs Painel)
    │       └── sections/               # seções incluídas no home.html
    │           ├── renovacao-da-frota.html
    │           ├── tamanho-da-frota.html
    │           ├── oferta-de-onibus.html
    │           ├── passageiros-stco.html
    │           ├── viagens-e-quilometragem.html
    │           ├── climatizacao-da-frota.html
    │           ├── receitas-e-custos.html
    │           ├── passageiros-metro.html
    │           ├── passageiros-stec.html
    │           ├── bicicletas.html
    │           └── seguranca-publica.html
    │
    └── static/                # assets servidos pelo Django (STATICFILES_DIRS)
        ├── css/  (estilo.css, bootstrap.min.css, leaflet.css)
        ├── js/   (alpine.min.js, bootstrap.bundle.min.js, leaflet.js, bicis_map.js, dummy.txt)
        ├── img/  (logos, bandeiras, favicon — ver Referência de arquivos)
        └── geojson/
            ├── ciclovias.geojson
            ├── estacoes_bicicletas.geojson
            └── infraestrutura_msvb/
                ├── bicicletarios.geojson
                ├── estacoes_bike_salvador.geojson
                ├── Modais.geojson
                ├── Paraciclos.geojson
                ├── Problemas.geojson
                ├── REGIÃO.geojson
                └── Sistema Cicloviário.geojson
```

---

## Leitura rápida por área

- **Quer mexer nos gráficos?** `dashboard/charts_and_data/` (dados+figura) e `dashboard/templates/sections/` (exibição).
- **Quer adicionar um dado novo?** `sql/` (nova tabela) + `dashboard/models.py` + um módulo em `charts_and_data` + `__init__.py` + view + seção + `AVAILABLE_MODELS_FOR_EXPORT`.
- **Quer entender o banco?** `sql/` e `dashboard/models.py` (ver [Banco de dados](07-banco-de-dados.md)).
- **Quer mexer em infra?** `docker-compose.yml`, `docker/*/Dockerfile`, `Makefile`.
- **Quer os dados brutos/fontes?** `dados_crus/`.

> Observação: `mobidata2-app/` é montado como `/app` no container e `sql/` como `/sql` (somente leitura). Alterações em `mobidata2-app/` refletem imediatamente no `runserver` (reload automático do Django).

