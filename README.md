# Mobidata 2

![Django](https://img.shields.io/badge/Django-6.1.1-092E20?style=for-the-badge&logo=django)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?style=for-the-badge&logo=postgresql)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?style=for-the-badge&logo=docker)

O **Mobidata 2** é uma plataforma de dados abertos para análise histórica da mobilidade urbana de Salvador-BA. O projeto agrega dados de transporte, organiza-os em um banco relacional e os apresenta em um **painel web interativo**, tornando a exploração mais fácil e acessível a cidadãos, pesquisadores e gestores públicos.

> 📚 **Documentação completa:** toda a documentação técnica está em [`docs/`](docs/README.md) (arquitetura, referência de arquivos e de código, banco de dados, pipeline, frontend, operações, manutenção e solução de problemas). Este README é o **tutorial de entrada**.

---

## Sumário

- [O que o projeto faz](#o-que-o-projeto-faz)
- [Dados disponíveis](#dados-disponíveis)
- [Tecnologias](#tecnologias)
- [Pré-requisitos](#pré-requisitos)
- [Como executar (passo a passo)](#como-executar-passo-a-passo)
- [Acessos](#acessos)
- [Utilidades do dia a dia](#utilidades-do-dia-a-dia)
- [Banco de dados](#banco-de-dados)
- [Dados brutos (RAW)](#dados-brutos-raw)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Solução de problemas](#solução-de-problemas)
- [Limitações conhecidas](#limitações-conhecidas)

---

## O que o projeto faz

- **Armazena** séries históricas de mobilidade (STCO, BRT, STEC, Metrô, Táxis, Bicicletas, Segurança).
- **Visualiza** essas séries em gráficos Plotly organizados por seção.
- **Exporta** os dados de cada seção em **CSV**.
- **Versiona** os dados em arquivos SQL idempotentes (`sql/`), permitindo recarregar o banco de forma reproduzível.

## Dados disponíveis

- **Ônibus Municipal (STCO)**: Idade e Renovação da Frota, Tamanho da Frota, Oferta de Linhas e Ônibus, Passageiros, Oferta de Viagens e Quilometragem Percorrida, Climatização da Frota, Receitas e Custos (dados referentes a STCO e BRT).
- **Metrô**: Histórico de Passageiros ao longo dos anos.
- **STEC (Sistema de Transporte Especial Complementar)**: Histórico de Passageiros ao longo dos anos.
- **Mobilidade Ativa**: Mapa da Rede Cicloviária de Salvador (fornecido pelo CICLOMAPA).
- **Outros Indicadores**: Segurança Pública e Mobilidade, como índice de assaltos a ônibus.
- **Táxis** e **Aspectos Econômicos**: rotas adicionais (ver [limitações](#limitações-conhecidas)).

## Tecnologias

- **Backend / Dashboard**: Python, Django, Pandas, Plotly.
- **Banco de Dados**: PostgreSQL 17, pgAdmin 4.
- **Infraestrutura**: Docker & Docker Compose.
- **Frontend**: Django Templates, Bootstrap 5, Leaflet, htmx (`django-htmx`), Alpine.js.

## Pré-requisitos

- [Docker](https://docs.docker.com/get-docker/) e Docker Compose (v2).
- [Git](https://git-scm.com/).
- GNU Make (`make`) — em Windows, use **WSL** ou **Git Bash** com `make` instalado (o `Makefile` usa recursos POSIX).
- Portas livres: `28000` (portal), `25050` (pgAdmin), `25432` (PostgreSQL).

---

## Como executar (passo a passo)

### 1) Clonar o repositório

```bash
git clone https://github.com/lucaslopez25/mobidata-2
cd mobidata-2
```

### 2) Subir os containers

```bash
docker compose up -d
docker compose ps
```

Isso constrói/sobe três serviços:
- **`mobidata-postgres`** (PostgreSQL 17, porta host `25432`);
- **`mobidata-app`** (Django, porta host `28000` → `8000`);
- **`pgadmin-mobidata`** (pgAdmin 4, porta host `25050`).

O app aguarda o banco ficar saudável (`depends_on: service_healthy`) e, ao iniciar, roda `python manage.py migrate` e `python manage.py runserver 0.0.0.0:8000`.

### 3) Carregar os dados de mobilidade

O banco `dados_mobilidade` **não** é criado pelas migrations. Use o alvo do Makefile:

```bash
make load-data
```

Ele executa, dentro do container:
```bash
python manage.py create_database   # cria o banco dados_mobilidade (se não existir)
python manage.py load_sql_data     # aplica todos os sql/*.sql em ordem alfabética
```

> Sem `make`? Rode manualmente:
> ```bash
> docker compose exec mobidata-app python manage.py create_database
> docker compose exec mobidata-app python manage.py load_sql_data
> ```

### 4) Verificar

- Abra **http://localhost:28000** → o painel deve carregar com o menu lateral e os gráficos.
- Nenhuma seção deve mostrar o alerta amarelo “Nenhum dado disponível…”.
- Clique em um botão **“Exportar Dados (CSV)”** para confirmar o download.
- `docker compose logs --tail=50 mobidata-app` não deve mostrar tracebacks.

---

## Acessos

| Serviço | URL / Endereço | Credenciais |
|---------|----------------|-------------|
| **Portal (dashboard)** | http://localhost:28000 | público |
| **pgAdmin** | http://localhost:25050 | `acesso@mobidata2.net` / `acessoMobidata2025` |
| **PostgreSQL (host)** | `localhost:25432` | usuário `mobidatauser`, senha `k1llC4r5`, banco `postgres` ou `dados_mobilidade` |
| **Admin do Django** | http://localhost:28000/admin/ | requer superusuário |

Criar superusuário do admin (opcional):
```bash
docker compose exec mobidata-app python manage.py createsuperuser
```

> ⚠️ As credenciais acima estão no `docker-compose.yml`/`settings.py` e servem **apenas para desenvolvimento**. Veja [endurecimento para produção](docs/10-operacoes.md#endurecimento-para-produção).

---

## Utilidades do dia a dia

```bash
# parar / iniciar / remover
docker compose stop
docker compose start
docker compose down            # mantém os dados (volumes)

# logs
docker compose logs -f mobidata-app

# shell no container do app
docker exec -it mobidata_app bash

# exportar dependências
docker exec -it mobidata_app pip freeze > requirements.txt

# carregar apenas um arquivo SQL
docker compose exec mobidata-app python manage.py load_sql_data --only 37_dados_stco.sql

# ver quais arquivos SQL seriam aplicados (sem executar)
docker compose exec mobidata-app python manage.py load_sql_data --dry-run
```

**Backup / restauração:**
```bash
make backup-data
# ou manualmente:
docker compose exec -T mobidata-postgres pg_dump -U mobidatauser dados_mobilidade > backup_$(date +%F_%H%M).sql
docker compose exec -T mobidata-postgres psql -U mobidatauser -d dados_mobilidade < backup_AAA-MM-DD_HHMM.sql
```

**Reset completo (APAGA os dados):**
```bash
docker compose down -v
docker compose up -d
make load-data
```

Lista completa em [Operações](docs/10-operacoes.md).

---

## Banco de dados

O projeto usa **dois bancos** logicamente separados no mesmo PostgreSQL:

- **`postgres`** (alias Django `default`) — tabelas internas do Django (`auth`, `admin`, `sessions`, `contenttypes`).
- **`dados_mobilidade`** (alias Django `dados_db`) — todas as tabelas de mobilidade do app `dashboard`.

O roteamento entre os dois é feito em `mobidata2project/database_router.py` (classe `DadosRouter`).

Todas as tabelas de dados são **`managed = False`**: o Django **não cria nem altera** o schema. O schema é criado por **SQL puro** em `sql/`, aplicado por `load_sql_data`, e o Django tem apenas privilégios de leitura/escrita (rw). Detalhes do schema em [Banco de dados](docs/07-banco-de-dados.md).

---

## Dados brutos (RAW)

Os dados em script SQL puro estão em **`/sql`**. As fontes originais (PDFs dos Anuários de Transportes Urbanos de Salvador 2016–2025, KMLs, CSVs e scripts de extração com `pdfplumber`) estão em **`dados_crus/`**, que **não** vai para o container.

Para adicionar dados, siga a receita ponta a ponta em [Pipeline de dados](docs/08-pipeline-de-dados.md).

---

## Estrutura do repositório

```
mobidata-2/
├── docker-compose.yml     # serviços: postgres, app, pgadmin
├── Makefile               # load-data, backup-data
├── requirements.txt       # dependências Python (UTF-16 LE)
├── sql/                   # DDL + DML (aplicado por load_sql_data)
├── dados_crus/            # fontes brutas (PDF/KML/CSV) + scripts locais
├── docker/                # Dockerfiles (django e postgres)
├── docs/                  # documentação completa
└── mobidata2-app/         # código Django
    ├── manage.py
    ├── mobidata2project/  # settings, urls, database_router, wsgi, asgi
    └── dashboard/         # models, views, charts_and_data, templates, static
```

Mapa completo e comentado em [Estrutura do projeto](docs/04-estrutura-do-projeto.md).

---

## Solução de problemas

Os problemas mais comuns e as divergências conhecidas estão em [Solução de problemas](docs/11-solucao-de-problemas.md). Destaques:

- **`make` no Windows** → use WSL/Git Bash.
- **`database "dados_mobilidade" does not exist`** → rode `make load-data`.
- **Gráfico vazio** → tabela sem dados; rode `make load-data`.
- **Erro no console do mapa (`map2`/`map3`)** → comportamento atual do `bicis_map.js`.

---

## Limitações conhecidas

Este repositório é mantido **como está**; a documentação registra o comportamento real:

- As rotas **`/dados_taxis`** e **`/aspectos_economicos`** são **legadas** e falham (`NoReverseMatch`), pois `base.html` referencia nomes de URL inexistentes. O painel suportado é **`/`**.
- `requirements.txt` está em **UTF-16 LE com BOM** (o `pip` lê corretamente).
- `dashboard/management/` não tem `__init__.py` (funciona via *namespace packages*).
- Não há **testes automatizados** (`tests.py` vazio).
- Configuração de **desenvolvimento** (segredos/`DEBUG`) versionada — ver [endurecimento](docs/10-operacoes.md#endurecimento-para-produção).

---

## Documentação

| Documento | Conteúdo |
|-----------|----------|
| [docs/README.md](docs/README.md) | Índice e trilhas de leitura |
| [01 — Visão geral](docs/01-visao-geral.md) | Domínios, glossário, fontes |
| [02 — Arquitetura](docs/02-arquitetura.md) | Containers, dois bancos, ciclo de requisição |
| [03 — Como executar](docs/03-como-executar.md) | Tutorial detalhado |
| [04 — Estrutura](docs/04-estrutura-do-projeto.md) | Árvore comentada |
| [05 — Referência de arquivos](docs/05-referencia-de-arquivos.md) | Cada arquivo |
| [06 — Referência de código](docs/06-referencia-de-codigo.md) | Cada função/classe |
| [07 — Banco de dados](docs/07-banco-de-dados.md) | Schema completo + procedure |
| [08 — Pipeline de dados](docs/08-pipeline-de-dados.md) | Ingestão e como adicionar dados |
| [09 — Frontend](docs/09-frontend.md) | Templates, plotly, mapas, CSS |
| [10 — Operações](docs/10-operacoes.md) | Runbook (backup, reset, prod) |
| [11 — Solução de problemas](docs/11-solucao-de-problemas.md) | Sintoma → correção |
| [12 — Manutenção](docs/12-manutencao-e-convencoes.md) | Convenções e checklists |
| [13 — Contribuição](docs/13-contribuicao.md) | Fluxo de PR e revisão |

---

## Créditos

Projeto do **Observatório da Mobilidade de Salvador (OBMob)** com o **IFBA**. Conteúdo © Mobidata 2.0, 2025–2026.


