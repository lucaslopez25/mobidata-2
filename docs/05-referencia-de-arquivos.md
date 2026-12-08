# 05 — Referência de Arquivos

Este documento descreve **cada arquivo do repositório**: o que é, o que contém, quando é usado e como se relaciona com o restante. Para o detalhe de funções/classes, veja [Referência de código](06-referencia-de-codigo.md).

Legenda de "Executa quando": **Runtime** = usado em tempo de execução da aplicação; **Build** = usado na construção da imagem; **Dev** = ferramenta manual de desenvolvimento; **Dados** = aplicado ao banco; **Estático** = servido ao navegador; **N/A** = não executável.

---

## Raiz do repositório

### `README.md`
Tutorial principal (build, execução, manutenção) e porta de entrada para `docs/`. Executa quando: N/A (documentação).

### `Makefile`
Atalhos de operação (POSIX/bash). Alvos:
- `load-data` → executa `create_database` + `load_sql_data` dentro do container `mobidata-app`.
- `backup-data` → `pg_dump` do banco `dados_mobilidade` para um arquivo `backup_<data>.sql`.
- `.PHONY: load-data migrate backup-data` — note que **`migrate` é listado como phony mas não existe como alvo**; a migration roda automaticamente no comando do `docker-compose.yml`. Executa quando: Dev/ops.

### `docker-compose.yml`
Define os três serviços e volumes:
- `mobidata-postgres`: build de `docker/mobidata-postgres/Dockerfile`, volume `mobidata-db-postgres`, variáveis `POSTGRES_*`, porta `25432:5432`, healthcheck `pg_isready`.
- `mobidata-app`: build de `docker/mobidata-django/Dockerfile`, porta `28000:8000`, bind mounts `./mobidata2-app:/app` e `./sql:/sql:ro`, `command: migrate && runserver`, variáveis `DB_*`/`SQL_DIR`, `depends_on` (healthcheck do banco).
- `pgadmin-mobidata`: imagem `dpage/pgadmin4`, porta `25050:80`, volume `pgadmin-data`.
- `volumes:` `mobidata-db-postgres` e `pgadmin-data`.
Executa quando: Build/runtime (orquestração).

### `requirements.txt`
Dependências Python: `Django==6.1.1`, `django-htmx==1.29.0`, `psycopg2==2.9.13`, `plotly==7.1.0`, `pandas==3.0.6`, `asgiref==3.12.1`, `sqlparse==0.6.0`. **Codificado em UTF-16 LE com BOM** (ver [Solução de problemas](11-solucao-de-problemas.md)). Executa quando: Build (`pip install -r`).

### `.gitignore`
Ignora `__pycache__/`, `*.py[cod]`, ambientes (`.venv`, `env/`), `db.sqlite3`, `*.log`, `local_settings.py`, `postgres-password.txt`, `linhas_de_onibus_julio.sql`, `marca-ifba-horizontalcompleta/`, entre outros. Executa quando: N/A (Git).

### `temp_models.py`
Arquivo **vazio**. Não é importado por nada; resquício temporário. Executa quando: N/A.

---

## `docker/`

### `docker/mobidata-django/Dockerfile`
- `FROM python:3.13-alpine3.20`
- `WORKDIR /app`, `ENV PYTHONDONTWRITEBYTECODE=1`, `PYTHONUNBUFFERED=1`
- Copia `requirements.txt` para `/tmp` e `mobidata2-app` para `/app`.
- Cria venv em `/py`, atualiza pip, instala `postgresql-client`, dependências de build temporárias (`build-base`, `postgresql-dev`, `musl-dev`), instala `requirements.txt`, limpa e remove deps de build.
- Cria usuário `django-user` (sem senha, sem home), adiciona `/py/bin` ao `PATH`, troca para `USER django-user`, `EXPOSE 8000`.
Executa quando: Build.

### `docker/mobidata-postgres/Dockerfile`
- `FROM postgres:17-alpine` (imagem oficial). Executa quando: Build.

---

## `sql/` (dados versionados)

Cada arquivo segue o padrão **idempotente**: `CREATE TABLE IF NOT EXISTS …` + `TRUNCATE … RESTART IDENTITY CASCADE` + `INSERT … ON CONFLICT DO NOTHING/UPDATE`. O `load_sql_data` aplica em **ordem alfabética** (por isso os prefixos numéricos). Os `.txt` são ignorados na carga (`glob("*.sql")`).

| Arquivo | Tabela / objeto | Observação |
|---------|-----------------|-----------|
| `00_concessionarias.sql` | `concessionarias` | Tabela-base (SPE1, SPE2, SPE3, BRT1, STEC, STCO, TOTL). `id_concessionaria` (PK), `nome_concessionaria`, `endereco_garagens`, `cep`, `telefone` |
| `05_tipo_de_veiculo.sql` | `tipo_de_veiculo` | Tipos de ônibus e vida útil (anos) |
| `10_ascensores_urbanos.sql` | `ascensores_urbanos` | Elevadores/planos inclinados com data, horário, capacidade |
| `11_aquisicoes_de_onibus_por_mes.sql` | `aquisicoes_de_onibus_por_mes` | Aquisições por mês/concessionária; `novo_ou_usado` (bool) |
| `12_ar_condicionado.sql` | `ar_condicionado_stco` | % da frota com ar-condicionado por ano/concessionária |
| `13_comparativo_frota_stco.sql` | `comparativo_frota_stco` | Frota operante, total, idade média e % operante/total por ano |
| `14_corredores_de_onibus.sql` | `corredores_de_onibus` | Ônibus/hora, extensão (km), linhas convencionais por corredor/ano |
| `15_dummy.txt` | — | Placeholder vazio |
| `16_demanda_pax_ascensores.sql` | `demanda_pax_ascensores` | Passageiros por ascensor/mês/ano |
| `17_demanda_pax_por_pagamento.sql` | `demanda_pax_por_pagamento` | Demanda por tipo de pagamento + integrações (metro/stec/brt) |
| `18_demanda_pax_stec.sql` | `demanda_pax_stec` | Passageiros STEC (total e equivalente) por mês |
| `19_frota_operante.sql` | `frota_operante` | Qtd operante por concessionária/mês/ano |
| `20_frota_total.sql` | `frota_total` | Qtd total por concessionária/mês/ano |
| `21_historico_idade_media_frota.sql` | `historico_idade_media_frota` | Idade média por mês/ano |
| `22_historico_linhas_por_concessionaria.sql` | `historico_linhas_por_concessionaria` | Qtd de linhas por concessionária/mês (não modelado em models.py) |
| `23_historico_linhas_regulares.sql` | `historico_linhas_regulares` | Qtd de linhas regulares por mês/ano |
| `24_historico_linhas_stec.sql` | `historico_linhas_stec` | Qtd de linhas STEC por ano |
| `25_historico_pax_corujao.txt` | — | Template comentado (tabela ainda não criada) |
| `26_idade_media_da_frota_stco.sql` | `idade_media_da_frota` | Idade média por concessionária/mês/ano |
| `27_dummy.txt`, `29_dummy.txt`, `30_dummy.txt` | — | Placeholders vazios |
| `28_indice_assaltos_por_viagem.sql` | `indice_assaltos_por_viagem` | Índice de assaltos por viagem (ano/mês) |
| `31_veiculos_novos_adquiridos_por_ano.sql` | `veiculos_novos_adquiridos_por_ano` | Veículos novos por ano |
| `32_historico_passageiros_transportados.sql` | `historico_passageiros_transportados` | Passageiros por mês/ano |
| `33_historico_quilometragem_percorrida.sql` | `historico_quilometragem_percorrida` | Quilometragem por mês/ano |
| `34_indicadores_financeiros_stco.sql` | `indicadores_financeiros_stco` | Receita bruta/líquida, custos, despesas, EBITDA por ano/concessionária |
| `35_salario_minimo.sql` | `salario_minimo` | Salário mínimo por ano/data de ajuste |
| `36_tarifa_preco_stco.sql` | `tarifa_preco_stco` | Tarifa por ano/data |
| `37_dados_stco.sql` | `dados_stco` | Indicadores operacionais anuais do STCO |
| `38_procedure_analise_comparativa_stco.sql` | procedure `analise_comparativa_stco()` | Gera TEMP TABLE `resultado_analise` (tarifa × salário mínimo) |
| `39_historico_passageiros_transportados_metro_mes.sql` | `historico_passageiros_transportados_metro_mes` | Passageiros do metrô por mês |
| `40_historico_passageiros_transportados_metro_ano.sql` | `historico_passageiros_transportados_metro_ano` | Passageiros do metrô por ano |
| `41_frota_de_taxis.sql` | `frota_de_taxis` | Frota de táxis por ano |
| `42_distribuicao_taxis_por_tipo_de_servico.sql` | `distribuicao_taxis_por_tipo_de_servico` | Distribuição por tipo de serviço/entidade |
| `43_taxis_por_combustivel.sql` | `taxis_por_combustivel` | Táxis por combustível/ano |
| `44_idade_media_da_frota_de_taxis.sql` | `idade_media_da_frota_de_taxis` | Idade média da frota de táxis por ano |
| `45_tipos_veiculos_servico_taxis.sql` | `tipos_veiculos_servico_taxis` | Marcas/modelos de táxi por ano/mês |

Detalhes de colunas e chaves: [Banco de dados](07-banco-de-dados.md).

---

## `scripts/`

### `scripts/dummy.txt`
Placeholder vazio. Executa quando: N/A.

---

## `dados_crus/` (fontes brutas — fora do container)

### `dados_crus/anuarios/*.pdf`
Anuários de Transportes Urbanos de Salvador (2016 a 2025). **Fonte primária** dos dados. Não são lidos pela aplicação; servem para auditoria e para extração manual.

### `dados_crus/ciclovias_ciclofaxias/`
- `Ciclovias_e_Ciclofaixas_de_Salvador.kml`, `ESTAÇOES.kml`, `Infraestrutura MSVB.kml` — mapas cicloviários (KML).
- `fonte.txt` — links e datas de acesso das fontes (Salvador Dados, Salvador Vai de Bike, Bike Itaú, Transalvador).

### `dados_crus/csvs/`
- `demanda_de_passageiros_por_forma_de_pagamento.csv`
- `veiculos_cadastrados_novos_usados_2022.csv`, `…_2023.csv`, `…_2024.csv`
Saídas de extração usadas como apoio para montar os `INSERT`s.

### `dados_crus/demanda_de_passageiros/*.pdf`
PDFs de demanda por forma de pagamento (2021–2024), fonte da tabela `demanda_pax_por_pagamento`.

### `dados_crus/scripts/extract_all_data_from_annuary.py`
Extrai **todas** as tabelas de um PDF (via `pdfplumber`) e grava em `tabelas_extraidas.txt` (com número da página). Executa quando: Dev (manual, fora do container).

### `dados_crus/scripts/extract_only_one_table_from_annuary.py`
Extrai **uma** tabela de uma página específica do PDF e exporta um CSV. Executa quando: Dev (manual).

---

## `mobidata2-app/` (aplicação Django)

### `mobidata2-app/manage.py`
Utilitário de linha de comando do Django. Define `DJANGO_SETTINGS_MODULE=mobidata2project.settings` e chama `execute_from_command_line(sys.argv)` → `main()`. Executa quando: Runtime/Dev.

### `mobidata2-app/mobidata2project/__init__.py`
Marca o pacote de configuração como pacote Python. Executa quando: import.

### `mobidata2-app/mobidata2project/settings.py`
Configuração Django. Destaques: `SECRET_KEY` (fixa), `DEBUG=True`, `ALLOWED_HOSTS=['localhost','127.0.0.1', MOBIDATA2_IP_HOST]`, `INSTALLED_APPS` (inclui `django_htmx` e `dashboard`), `MIDDLEWARE` (com `HtmxMiddleware`), `TEMPLATES`, `WSGI/ASGI`, `DATABASE_ROUTERS`, `DATABASES` (`default` + `dados_db`), validadores de senha, `LANGUAGE_CODE='pt-BR'`, `TIME_ZONE='America/Bahia'`, `STATIC_URL`/`STATICFILES_DIRS`, `DEFAULT_AUTO_FIELD`. Executa quando: Runtime.

### `mobidata2-app/mobidata2project/urls.py`
Urlconf raiz. `urlpatterns = [ path('', include('dashboard.urls')), path('admin/', admin.site.urls) ]`. Executa quando: Runtime.

### `mobidata2-app/mobidata2project/database_router.py`
Classe `DadosRouter` (roteamento entre `default` e `dados_db`). Métodos: `db_for_read`, `db_for_write`, `allow_relation`, `allow_migrate`. Executa quando: Runtime.

### `mobidata2-app/mobidata2project/wsgi.py`
Expõe `application = get_wsgi_application()`. Executa quando: Runtime (servidor WSGI).

### `mobidata2-app/mobidata2project/asgi.py`
Expõe `application = get_asgi_application()`. Executa quando: Runtime (servidor ASGI).

---

### `mobidata2-app/dashboard/__init__.py`
Marca o app `dashboard` como pacote (necessário para `INSTALLED_APPS`). Executa quando: import.

### `mobidata2-app/dashboard/models.py`
**29 modelos** `managed=False` que espelham as tabelas de `dados_mobilidade` (ver [Banco de dados](07-banco-de-dados.md) para a lista completa e colunas). Executa quando: Runtime.

### `mobidata2-app/dashboard/urls.py`
Rotas do app: `dados_taxis`, `aspectos_economicos` (legado), `home` (`''`) e `exportar_csv/<str:tipo>/`. Executa quando: Runtime.

### `mobidata2-app/dashboard/admin.py`
Apenas `from django.contrib import admin` — **nenhum modelo registrado**. Executa quando: Runtime (admin).

### `mobidata2-app/dashboard/tests.py`
Apenas `from django.test import TestCase` — **sem testes**. Executa quando: `manage.py test`.

### `mobidata2-app/dashboard/utils.py`
Função `get_cores_concessionarias()`: devolve o dicionário de cores por operadora. Executa quando: Runtime.

### `mobidata2-app/dashboard/geradores_de_graficos.py`
Funções auxiliares de geração de gráficos (algumas usadas só pelas views legadas; `gerar_grafico_indicador_financeiro` e `gerar_graficos_dados_stco` são usadas por `aspectos_economicos`). Executa quando: Runtime.

### `mobidata2-app/dashboard/management/commands/create_database.py`
Comando `create_database`: cria o banco `dados_mobilidade` se não existir (via cursor em `connections["default"]`). Executa quando: `make load-data` / `manage.py create_database`.

### `mobidata2-app/dashboard/management/commands/load_sql_data.py`
Comando `load_sql_data`: aplica todos os `sql/*.sql` em ordem alfabética na conexão `dados_db`. Aceita `--dry-run` e `--only <arquivo>`. Usa `SQL_DIR` (env) ou `<BASE_DIR>/../sql`. Executa quando: `make load-data` / `manage.py load_sql_data`.

> **Discrepância documentada:** `dashboard/management/` e `management/commands/` **não possuem `__init__.py`**. Funciona por *namespace packages* implícitos do Python 3. Veja [Solução de problemas](11-solucao-de-problemas.md).

### `mobidata2-app/dashboard/migrations/__init__.py`
Marca o pacote de migrations.

### `mobidata2-app/dashboard/migrations/0001_initial.py`
Cria (no estado interno do Django) o modelo `HistoricoIdadeMediaFrota` (`db_table='historico_idade_media_frota'`).

### `mobidata2-app/dashboard/migrations/0002_…`, `0003_…`, `0004_…`
Demais migrations que registram os modelos no estado do Django (`concessionarias`, `dados_stco`, `frota`, `táxis`, `ar_condicionado`, etc.). Como os modelos são `managed=False`, essas migrations **não** criam tabelas em `dados_mobilidade`.

### `mobidata2-app/dashboard/views/__init__.py`
Reexporta `geradores_de_graficos` (`from ..geradores_de_graficos import *`) e as views (`home`, `dados_taxis`, `aspectos_economicos`, `exportar_dados_csv`) para que `dashboard.urls` use `views.<nome>`. Executa quando: import.

### `mobidata2-app/dashboard/views/home.py`
View principal `home(request)`: monta o `context` com ~20 gráficos e renderiza `home.html`. Executa quando: `GET /`.

### `mobidata2-app/dashboard/views/dados_taxis.py`
View legada `dados_taxis(request)`: 4 gráficos de táxis → `dash-taxis.html`. Executa quando: `GET /dados_taxis` (ver aviso de legado).

### `mobidata2-app/dashboard/views/aspectos_economicos.py`
View legada `aspectos_economicos(request)`: conecta via `psycopg2`, chama a procedure `analise_comparativa_stco`, lê `resultado_analise` e gera gráficos → `aspectos-economicos.html`. Executa quando: `GET /aspectos_economicos` (ver aviso de legado).

### `mobidata2-app/dashboard/views/exportar_dados_csv.py`
Define `AVAILABLE_MODELS_FOR_EXPORT` (17 tipos) e a view `exportar_dados_csv(request, tipo)`, que gera um CSV (`utf-8-sig`) a partir do modelo mapeado. Executa quando: `GET /exportar_csv/<tipo>/`.

---

### `mobidata2-app/dashboard/charts_and_data/` (1 módulo por gráfico)

Cada módulo expõe **uma** função `get_*()` que consulta um modelo, monta um DataFrame e devolve uma figura Plotly (ou `None` se não houver dados). O `__init__.py` reexporta todas.

| Arquivo | Função | Modelo | Gráfico |
|---------|--------|--------|---------|
| `__init__.py` | (reexports) | — | agrupa importações por seção do dashboard |
| `historico_idade_media_da_frota.py` | `get_historico_idade_media_da_frota` | `HistoricoIdadeMediaFrota` | linha (idade média por ano-mês) |
| `aquisicoes_onibus_novos_por_ano.py` | `get_grafico_aquisicoes_onibus_novos_por_ano` | `VeiculosNovosAdquiridosPorAno` | barras (novos por ano) |
| `aquisicoes_onibus_novos_por_mes.py` | `get_aquisicoes_onibus_novos_por_mes` | `AquisicoesDeOnibusPorMes` | barras empilhadas (novos por mês) |
| `aquisicoes_onibus_usados_por_mes.py` | `get_aquisicoes_onibus_usados_por_mes` | `AquisicoesDeOnibusPorMes` | barras empilhadas (usados por mês) |
| `comparativo_frota_operante_frota_total.py` | `get_comparativo_frota_operante_frota_total` | `ComparativoFrotaStco` | linha (operante × total) |
| `frota_operante.py` | `get_frota_operante` | `FrotaOperante` | barras por concessionária |
| `frota_total.py` | `get_frota_total` | `FrotaTotal` | barras por concessionária |
| `historico_linhas_regulares.py` | `get_historico_linhas_regulares` | `HistoricoLinhasRegulares` | linha |
| `comparativo_corredores_de_onibus.py` | `get_comparativo_corredores_de_onibus` | `CorredoresDeOnibus` | subplots + dropdown por corredor |
| `historico_pax_transportados.py` | `get_historico_pax_transportados` | `HistoricoPassageirosTransportados` | linha |
| `demanda_pax_pagamento.py` | `get_demanda_pax_pagamento` | `DemandaPaxPorPagamento` | barras empilhadas por tipo de pagamento |
| `demanda_pax_integracao.py` | `get_demanda_pax_integracao` | `DemandaPaxPorPagamento` | barras empilhadas (total + integrações) |
| `historico_km_percorridos.py` | `get_historico_km_percorridos` | `HistoricoQuilometragemPercorrida` | linha |
| `climatizacao_frota_total.py` | `get_climatizacao_frota_total` | `ArCondicionadoStco` | barras horizontais (% total STCO) |
| `climatizacao_frota_por_consorcio.py` | `get_climatizacao_frota_por_consorcio` | `ArCondicionadoStco` | barras horizontais (SPE2/SPE3) |
| `receitas_por_concessionaria.py` | `get_receitas_por_concessionaria` | `IndicadoresFinanceirosStco` | linhas + dropdown; retorna **HTML** (`include_plotlyjs='cdn'`) |
| `metro_pax_transportados_por_ano.py` | `get_metro_pax_transportados_por_ano` | `HistoricoPassageirosTransportadosMetroAno` | barras |
| `metro_pax_transportados_por_mes.py` | `get_metro_pax_transportados_por_mes` | `HistoricoPassageirosTransportadosMetroMes` | linha |
| `demanda_pax_stec.py` | `get_demanda_pax_stec` | `DemandaPaxStec` | linha (total × equivalente) |
| `assaltos_por_viagem.py` | `get_assaltos_por_viagem` | `IndiceAssaltosPorViagem` | linha |

Executa quando: Runtime (chamadas pela view `home`).

---

## `mobidata2-app/dashboard/templates/`

### `home.html`
Dashboard principal (HTML **standalone**, não estende `base.html`). Carrega CSS/JS (Bootstrap, Leaflet, Alpine, htmx, Plotly via CDN), monta a barra superior, o menu lateral (com âncoras para as seções) e inclui cada seção com `{% include 'sections/…' %}`. É o template servido pela view `home`.

### `base.html`
Layout **legado** (navbar, footer). Referencia `{% url 'landing' %}`, `{% url 'stco_dados_operacionais' %}` e `{% url 'bicicletas' %}`, **nomes que não existem** em `urls.py` — por isso qualquer template que o estenda falha com `NoReverseMatch`. Ver [Solução de problemas](11-solucao-de-problemas.md).

### `landing.html`, `dash-taxis.html`, `aspectos-economicos.html`
Templates **legados** que estendem `base.html` (portanto herdam o problema de URLs). `landing.html` é institucional; `dash-taxis.html` e `aspectos-economicos.html` são renderizados pelas views legadas.

### `desambiguacao/desambiguacao.html`
Página estática de escolha entre "Mobidata Live" e "Painel Mobidata" (cards com links externos). Não é referenciada por nenhuma view/url atual.

### `sections/` (incluídas por `home.html`)
Cada arquivo é uma `<section id="…">` correspondente a uma âncora do menu lateral. Cada um testa `{% if grafico_… %}`, imprime `{{ grafico_…|safe }}` e, na maioria, mostra um botão "Exportar Dados (CSV)" para `{% url 'exportar_csv' '<tipo>' %}` (ou um alerta amarelo quando não há dados):

- `renovacao-da-frota.html` (`#renovacao-da-frota`)
- `tamanho-da-frota.html` (`#tamanho-da-frota`)
- `oferta-de-onibus.html` (`#oferta-de-onibus`)
- `passageiros-stco.html` (`#passageiros-stco`)
- `viagens-e-quilometragem.html` (`#viagens-e-quilometragem`)
- `climatizacao-da-frota.html` (`#climatizacao-da-frota`)
- `receitas-e-custos.html` (`#receitas-e-custos`)
- `passageiros-metro.html` (`#passageiros-metro`)
- `passageiros-stec.html` (`#passageiros-stec`)
- `bicicletas.html` (`#bicicletas`) — cards + `<div id="map1">` + iframe do CICLOMAPA; carrega `js/bicis_map.js`
- `seguranca-publica.html` (`#seguranca-publica`)

Executa quando: Runtime.

---

## `mobidata2-app/static/` (assets servidos ao navegador)

`STATICFILES_DIRS = [BASE_DIR/static]` e `STATIC_URL='static/'`. O Django serve esses arquivos em desenvolvimento.

### `static/css/`
- `estilo.css` — estilos próprios (fonte Inter, cores de fundo `#FFF9EF`, navbar bege `#E6D4B9`, menu lateral, `.grafico`, `.logo-navbar`, rolagem suave).
- `bootstrap.min.css`, `leaflet.css` — cópias locais das bibliotecas (usadas por `home.html`).

### `static/js/`
- `alpine.min.js`, `bootstrap.bundle.min.js`, `leaflet.js` — bibliotecas locais.
- `bicis_map.js` — inicializa os mapas Leaflet e carrega GeoJSONs via `fetch('/static/geojson/…')`. **Atenção:** cria `map1`, `map2` e `map3`, mas só `map1` existe em `bicicletas.html` (ver [Solução de problemas](11-solucao-de-problemas.md)).
- `dummy.txt` — placeholder vazio.

### `static/geojson/`
- `estacoes_bicicletas.geojson` — estações de aluguel (usado pelo `map1`).
- `ciclovias.geojson` — ciclovias (usado pelo `map2`, atualmente comentado no template).
- `infraestrutura_msvb/` — `bicicletarios.geojson`, `estacoes_bike_salvador.geojson`, `Modais.geojson`, `Paraciclos.geojson`, `Problemas.geojson`, `REGIÃO.geojson`, `Sistema Cicloviário.geojson` (usado pelo `map3`, comentado).

### `static/img/`
Logos e imagens institucionais: `logo-mobidata2-horizontal.png`, `logo-mobidata2-vertical*.png`, `logo-mobidata-centralizado.png`, `logo-mobidata-lg.png`, `logo-mobidata-sm.png`, `logo-obmob.png`, `logo-obmob-sm.png`, `logo-github-sm.png`, `MARCA_IFBA_HORIZONTAL_completa_CMYK_IFBA.png`, bandeiras (`Bandeira_da_Bahia.png`, `Bandeira_de_Salvador.png`, `Flag_of_Brazil.png`), `favicon.png`, `img_onibus_1.png`, `salvador.jpg`, `django.gif` e `leaflet/marker-icon.png`.

---

## Rotas e templates: situação atual (mapa rápido)

| Rota | View | Template | Situação |
|------|------|----------|----------|
| `/` (name `home`) | `views/home.py::home` | `home.html` | **Funcional** |
| `/exportar_csv/<tipo>/` (`exportar_csv`) | `views/exportar_dados_csv.py` | — (CSV) | **Funcional** |
| `/dados_taxis` (`dados_taxis`) | `views/dados_taxis.py` | `dash-taxis.html` (extends `base.html`) | **Legado** — falha por `NoReverseMatch` em `base.html` |
| `/aspectos_economicos` (`aspectos_economicos`) | `views/aspectos_economicos.py` | `aspectos-economicos.html` (extends `base.html`) | **Legado** — idem |
| `/admin/` | admin do Django | — | Funcional com superusuário |

> **Importante:** as rotas "legado" e o `base.html` são mantidos no repositório como estão. Esta documentação apenas registra o comportamento real — não altera o projeto. O painel em `/` é o ponto de entrada suportado.

---

## Arquivos que NÃO são usados em runtime

- `dados_crus/**` (PDFs, KML, CSV, scripts) — material-fonte e ferramentas locais.
- `scripts/dummy.txt`, `sql/*.txt`, `static/js/dummy.txt`, `temp_models.py` — placeholders/sobras.
- `templates/desambiguacao/desambiguacao.html` — estático, sem view.
- As migrations servem apenas ao estado interno do Django (modelos são `managed=False`).




