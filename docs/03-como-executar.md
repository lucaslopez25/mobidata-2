# 03 — Como Executar

Tutorial passo a passo para colocar o Mobidata 2 no ar a partir de um clone limpo, e para as operações de execução mais comuns.

---

## 1. Pré-requisitos

| Ferramenta | Por quê | Como verificar |
|-----------|---------|----------------|
| **Docker** | executa os containers | `docker --version` |
| **Docker Compose (v2)** | orquestra os serviços | `docker compose version` |
| **Git** | clonar o repositório | `git --version` |
| **GNU Make** | roda `make load-data` / `make backup-data` | `make --version` |
| **Portas livres** | `25432`, `28000`, `25050` | — |

> **Windows:** o `Makefile` usa recursos de shell POSIX (`$(date …)`). Rode `make` dentro do **WSL** ou do **Git Bash**, não no `cmd.exe`/PowerShell puro. Alternativamente, execute os comandos de `make` manualmente (ver seção 5).

> **Discrepância documentada:** o README original cita `mobidata2project/database-router.py`. O arquivo real é `mobidata2project/database_router.py` (com underline).

---

## 2. Obter o código

```bash
git clone https://github.com/lucaslopez25/mobidata-2
cd mobidata-2
```

A estrutura esperada na raiz: `docker-compose.yml`, `Makefile`, `requirements.txt`, `mobidata2-app/`, `sql/`, `docker/`, `dados_crus/`.

---

## 3. Subir o ambiente (primeira vez)

```bash
docker compose up -d
docker compose ps
```

O que acontece:

1. A imagem do Django é construída a partir de `docker/mobidata-django/Dockerfile` (Python 3.13 Alpine + dependências de `requirements.txt`).
2. A imagem do Postgres vem de `docker/mobidata-postgres/Dockerfile` (`postgres:17-alpine`).
3. O `mobidata-postgres` sobe e responde ao healthcheck `pg_isready -U mobidatauser -d dados_mobilidade`.
4. O `mobidata-app` espera o banco ficar saudável (`depends_on: condition: service_healthy`) e roda `python manage.py migrate` (cria as tabelas internas do Django em `postgres`) e depois `runserver 0.0.0.0:8000`.

Aguarde o `docker compose ps` mostrar os serviços `Up`. O app pode levar alguns segundos.

---

## 4. Carregar os dados de mobilidade

O banco `dados_mobilidade` **não** é criado pelas migrations. Use o alvo do Makefile:

```bash
make load-data
```

Esse alvo executa, dentro do container `mobidata-app`:

```bash
python manage.py create_database   # cria o banco dados_mobilidade se não existir
python manage.py load_sql_data     # aplica todos os sql/*.sql em ordem alfabética
```

Saída esperada: mensagens `--> 00_...sql`, `--> 05_...sql`, … e, ao final,
`N file(s) applied to dados_mobilidade.`

> Se você não tem `make`, rode manualmente:
> ```bash
> docker compose exec mobidata-app python manage.py create_database
> docker compose exec mobidata-app python manage.py load_sql_data
> ```

---

## 5. Acessar

| Serviço | URL | Observação |
|---------|-----|------------|
| **Portal (dashboard)** | http://localhost:28000 | página inicial `home` |
| **pgAdmin** | http://localhost:25050 | login: `acesso@mobidata2.net` / `acessoMobidata2025` |
| **PostgreSQL (host)** | `localhost:25432` | usuário `mobidatauser`, senha `k1llC4r5`, banco `postgres` ou `dados_mobilidade` |
| **Admin do Django** | http://localhost:28000/admin/ | requer superusuário (ver abaixo) |

Criar um superusuário do Django (opcional, para o `/admin/`):

```bash
docker compose exec mobidata-app python manage.py createsuperuser
```

---

## 6. Verificação rápida de que tudo funciona

1. http://localhost:28000 abre o painel com o menu lateral e os gráficos.
2. Nenhuma seção mostra o alerta amarelo "Nenhum dado disponível…".
3. Clicar em "Exportar Dados (CSV)" baixa um `.csv`.
4. `docker compose logs mobidata-app --tail=50` não mostra tracebacks.

Se algo falhar, siga [Solução de problemas](11-solucao-de-problemas.md).

---

## 7. Comandos do dia a dia

```bash
# parar (mantém os dados no volume)
docker compose stop

# iniciar novamente
docker compose start

# parar e remover containers (dados permanecem no volume)
docker compose down

# ver logs do app em tempo real
docker compose logs -f mobidata-app

# abrir um shell no container do app
docker compose exec mobidata-app bash

# rodar comandos de management
docker compose exec mobidata-app python manage.py <comando>
```

---

## 8. Recarregar dados e recriar o ambiente

- **Recarregar apenas os dados** (re-aplica todos os SQL; as tabelas são `TRUNCATE`adas):
  ```bash
  make load-data
  ```
- **Recriar o banco do zero** (apaga o volume — destrói todos os dados):
  ```bash
  docker compose down -v        # remove o volume mobidata-db-postgres
  docker compose up -d
  make load-data
  ```
- **Rebuild da imagem do app** (após mudar `requirements.txt`):
  ```bash
  docker compose build --no-cache mobidata-app
  docker compose up -d
  ```

---

## 9. Backup e restauração

Criar um dump do banco de mobilidade:

```bash
make backup-data
# equivalente a:
docker compose exec -T mobidata-postgres pg_dump -U mobidatauser dados_mobilidade > backup_$(date +%F_%H%M).sql
```

Restaurar um dump:

```bash
docker compose exec -T mobidata-postgres psql -U mobidatauser -d dados_mobilidade < backup_AAAA-MM-DD_HHMM.sql
```

> O `backup-data` depende de extensão POSIX de data. Em ambientes sem `make`, gere o nome do arquivo manualmente.

---

## 10. Exportar dependências

Após instalar/atualizar pacotes no container:

```bash
docker exec -it mobidata_app pip freeze > requirements.txt
```

> **Atenção:** o `requirements.txt` atual está codificado em **UTF-16 LE com BOM**. O `pip` lida com isso (auto-detecta o BOM), mas muitos editores exibem o arquivo "com caracteres estranhos". Ver [Solução de problemas](11-solucao-de-problemas.md).

---

## 11. Rodar as ferramentas de extração (fora do container)

Os scripts de `dados_crus/scripts/` usam `pdfplumber` e `pandas`, que **não** estão no `requirements.txt` do container. Rode-os **localmente** em um ambiente Python separado:

```bash
python -m venv .venv
# ativar o venv (Windows: .venv\Scripts\activate)
pip install pdfplumber pandas
cd dados_crus
python scripts/extract_all_data_from_annuary.py       # extrai todas as tabelas do PDF de 2024
python scripts/extract_only_one_table_from_annuary.py  # extrai 1 tabela e gera um CSV
```

Ajuste o nome do PDF dentro do script antes de rodar (ele referencia um arquivo específico). Ver [Referência de código](06-referencia-de-codigo.md).

