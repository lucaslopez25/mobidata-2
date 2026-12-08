# 02 — Arquitetura

Este documento explica como o Mobidata 2 está montado: a topologia dos containers, os dois bancos de dados, o roteamento do Django entre eles, o ciclo de uma requisição e o pipeline de dados.

---

## Visão de alto nível

```
                    ┌─────────────────────────────────────────────┐
  Navegador  ─────► │  mobidata-app (Django 6.1.1)                │
  :28000            │  container: mobidata_app                    │
                    │  código em /app (bind: ./mobidata2-app)     │
                    │  SQL em  /sql  (bind read-only: ./sql)      │
                    └───────────────┬─────────────────────────────┘
                                    │ psycopg2 (rede interna Docker)
                                    ▼
                    ┌─────────────────────────────────────────────┐
                    │  mobidata-postgres (PostgreSQL 17)          │
                    │  container: mobidata_postgres  :25432→5432  │
                    │  volume: mobidata-db-postgres               │
                    │                                             │
                    │  database "postgres"         (default)      │
                    │  database "dados_mobilidade" (dados_db)     │
                    └───────────────▲─────────────────────────────┘
                                    │
                    ┌───────────────┴─────────────────────────────┐
                    │  pgadmin-mobidata (dpage/pgadmin4) :25050→80│
                    │  volume: pgadmin-data                       │
                    └─────────────────────────────────────────────┘
```

- **`mobidata-app`** roda o Django com o comando `python manage.py migrate && python manage.py runserver 0.0.0.0:8000` (definido em `docker-compose.yml`). O host acessa em `localhost:28000`.
- **`mobidata-postgres`** expõe `5432` no host como `25432`. Só sobe depois do healthcheck `pg_isready -U mobidatauser -d dados_mobilidade`.
- **`pgadmin-mobidata`** é opcional para o funcionamento; serve para inspecionar o banco em `localhost:25050`.

Detalhes de portas, volumes e credenciais: [Como executar](03-como-executar.md).

---

## Dois bancos de dados e o roteador

O projeto separa **dados de aplicação** de **dados de mobilidade**:

| Alias Django | Banco real | Uso |
|--------------|-----------|-----|
| `default` | `postgres` | Tabelas internas do Django: `auth`, `admin`, `sessions`, `contenttypes`, `django_migrations` |
| `dados_db` | `dados_mobilidade` | Todas as tabelas/modelos do app `dashboard` (dados de mobilidade) |

A configuração fica em `mobidata2project/settings.py` (`DATABASES` + `DATABASE_ROUTERS`) e o roteamento em `mobidata2project/database_router.py`.

A classe `DadosRouter` decide, por operação:

- **`db_for_read` / `db_for_write`:** se o modelo pertence ao app `dashboard`, usa `dados_db`; caso contrário, `default`.
- **`allow_relation`:** só permite relação entre objetos do mesmo app (`dashboard` ↔ `dashboard`). Fora disso, delega (`None`).
- **`allow_migrate`:** migrations do app `dashboard` só vão para `dados_db`; as demais, para `default`.

### Por que isso importa para o schema

Os modelos de `dashboard/models.py` são todos `managed = False`. Isso significa que **o Django nunca cria nem altera** essas tabelas. Elas são criadas e populadas por **SQL puro** em `sql/*.sql`. As migrations do app existem apenas para o Django "conhecer" os modelos (estado interno), não para gerar DDL nos dados.

Consequência prática: **mudar um modelo não altera a tabela**. Para alterar a tabela, edite o `.sql` correspondente e recarregue com `make load-data` (ou `load_sql_data`). Ver [Banco de dados](07-banco-de-dados.md) e [Pipeline de dados](08-pipeline-de-dados.md).

---

## Ciclo de uma requisição (dashboard)

Exemplo: `GET /` (rota `home`).

1. **URL:** `mobidata2project/urls.py` inclui `dashboard.urls`; `dashboard/urls.py` mapeia `''` → `views.home`.
2. **View:** `dashboard/views/home.py::home` monta um `context` chamando uma função de `dashboard/charts_and_data/*` para cada gráfico.
3. **Dados:** cada função lê um modelo (`dashboard.models`), monta um `pandas.DataFrame`, cria uma figura `plotly` e devolve a figura (ou já o HTML).
4. **Conversão:** `home` converte as figuras em HTML com `.to_html(full_html=False, include_plotlyjs=False)` e coloca em chaves do `context` (ex.: `grafico_frota_total`).
5. **Template:** `render(request, 'home.html', context)`. O `home.html` injeta as seções com `{% include 'sections/*.html' %}`, e cada seção imprime `{{ grafico_...|safe }}`.
6. **Bibliotecas no cliente:** o `plotly-latest.min.js` é carregado **uma vez** no `<head>` do `home.html` (por isso `include_plotlyjs=False` nas figuras).
7. **CSV:** os botões "Exportar Dados" apontam para `{% url 'exportar_csv' '<tipo>' %}`, atendidos por `dashboard/views/exportar_dados_csv.py`, que gera um CSV a partir do modelo mapeado em `AVAILABLE_MODELS_FOR_EXPORT`.

### Fluxo do pipeline de dados (fora da requisição)

```
dados_crus/*.pdf ──(scripts manuais: pdfplumber)──► planilhas/valores
        │
        ▼
sql/NN_*.sql  (CREATE TABLE IF NOT EXISTS + TRUNCATE + INSERT ... ON CONFLICT)
        │  aplicado por: make load-data
        ▼
dashboard/models.py (managed=False)  ◄── lido por dashboard/charts_and_data/*
        │
        ▼
plotly figure ─► to_html ─► templates ─► navegador
```

---

## Separação de responsabilidades no código

| Camada | Onde | Papel |
|--------|------|-------|
| Configuração do projeto | `mobidata2project/` | settings, urls raiz, roteador de banco, wsgi/asgi |
| Acesso a dados (models) | `dashboard/models.py` | espelho `managed=False` das tabelas |
| Regras/transformação | `dashboard/charts_and_data/*` | query + pandas + plotly por gráfico |
| Orquestração de tela | `dashboard/views/*` | junta gráficos e renderiza templates / exporta CSV |
| Consultas SQL avançadas | `dashboard/geradores_de_graficos.py` + `sql/38_...` | gráficos que dependem de procedure (aspectos econômicos) |
| Apresentação | `dashboard/templates/*` | HTML + includes por seção |
| Dados versionados | `sql/*.sql` | DDL + DML idempotente |
| Fontes brutas | `dados_crus/` | PDFs, KML, CSV e scripts de extração (não vão para o container) |

---

## Postura de segurança

O projeto está em **modo desenvolvimento**:

- `DEBUG = True` e `SECRET_KEY` fixa em `settings.py`.
- Credenciais do banco e do pgAdmin **em texto plano** no `docker-compose.yml`.
- `ALLOWED_HOSTS` limitado a `localhost`, `127.0.0.1` e à variável de ambiente `MOBIDATA2_IP_HOST`.
- Não há autenticação para o dashboard público.

Antes de produção: mover segredos para variáveis de ambiente/segredos, desligar `DEBUG`, restringir `ALLOWED_HOSTS`, usar `gunicorn`/servidor WSGI, HTTPS e credenciais fortes. Ver [Operações](10-operacoes.md#endurecimento-para-produção).

