# 10 — Operações (Runbook)

Tarefas operacionais do dia a dia, em formato “comando → o que faz”.

---

## Subir / parar / reiniciar

```bash
docker compose up -d            # sobe tudo em background (build se necessário)
docker compose up -d --build    # força rebuild das imagens
docker compose ps               # status dos serviços
docker compose stop             # para os containers (dados permanecem)
docker compose start            # reinicia containers parados
docker compose restart mobidata-app
docker compose down             # remove containers+rede (mantém volumes)
docker compose down -v          # remove também os volumes (APAGA os dados!)
```

---

## Logs e diagnóstico

```bash
docker compose logs -f mobidata-app          # acompanha o Django
docker compose logs --tail=100 mobidata-postgres
docker compose exec mobidata-app python manage.py check   # checagem de configuração
docker compose exec mobidata-app python manage.py migrate --plan
```

---

## Migrations (tabelas internas do Django)

As tabelas internas (`auth`, `admin`, `sessions`, `contenttypes`) ficam no banco `default`.

```bash
docker compose exec mobidata-app python manage.py migrate          # aplica
docker compose exec mobidata-app python manage.py makemigrations   # só se mudar models.py
docker compose exec mobidata-app python manage.py showmigrations
```

> **Importante:** as migrations do app `dashboard` existem apenas para o estado interno (modelos `managed=False`). Elas **não** criam tabelas em `dados_mobilidade`. O DDL de dados é feito por `sql/` + `load_sql_data`.

> **Discrepância documentada:** o `Makefile` lista `migrate` em `.PHONY` mas **não** tem um alvo `migrate`. A migration roda automaticamente no `command` do `docker-compose.yml` (`python manage.py migrate && runserver …`).

---

## Carregar / recarregar dados

```bash
make load-data             # create_database + load_sql_data
# ou manualmente:
docker compose exec mobidata-app python manage.py create_database
docker compose exec mobidata-app python manage.py load_sql_data
# opções:
docker compose exec mobidata-app python manage.py load_sql_data --dry-run
docker compose exec mobidata-app python manage.py load_sql_data --only 37_dados_stco.sql
```

---

## Backup e restauração

```bash
# backup do banco de mobilidade
docker compose exec -T mobidata-postgres pg_dump -U mobidatauser dados_mobilidade > backup_$(date +%F_%H%M).sql

# backup do banco interno do Django
docker compose exec -T mobidata-postgres pg_dump -U mobidatauser postgres > backup_postgres_$(date +%F_%H%M).sql

# restaurar
docker compose exec -T mobidata-postgres psql -U mobidatauser -d dados_mobilidade < backup_AAA-MM-DD_HHMM.sql
```

> `make backup-data` faz o primeiro caso (usa `$$(date …)`, portanto exige bash/Git Bash/WSL).

---

## Acesso ao container e ao banco

```bash
docker exec -it mobidata_app bash                       # shell no app
docker compose exec mobidata-postgres psql -U mobidatauser -d dados_mobilidade
docker compose exec mobidata-app python manage.py shell  # shell Python do Django
```

Criar superusuário do admin:
```bash
docker compose exec mobidata-app python manage.py createsuperuser
```

---

## Dependências

```bash
# exportar do container para o requirements.txt
docker exec -it mobidata_app pip freeze > requirements.txt

# após editar requirements.txt, reconstruir a imagem
docker compose build --no-cache mobidata-app
docker compose up -d
```

> O `requirements.txt` está em **UTF-16 LE com BOM**. O `pip` lê corretamente, mas ferramentas/editor podem exibir caracteres estranhos. Se regenerar com `pip freeze`, o arquivo pode sair em UTF-8 (o que também funciona).

---

## Reset completo (recomeçar do zero)

```bash
docker compose down -v          # apaga volumes (dados + pgadmin)
docker compose up -d --build
make load-data
```

---

## Endurecimento para produção

O repositório está em modo desenvolvimento. Antes de produção:

1. **Segredos:** remover `SECRET_KEY`, senhas do banco e do pgAdmin do código/`docker-compose.yml`; usar variáveis de ambiente/segredos.
2. **DEBUG:** `DEBUG = False`.
3. **ALLOWED_HOSTS:** apontar apenas para os domínios reais.
4. **Servidor:** trocar `runserver` por `gunicorn`/`uwsgi` e um proxy reverso (Nginx).
5. **HTTPS:** TLS no proxy; cookies seguros; HSTS.
6. **Banco:** credenciais fortes, backup automatizado, volume persistente gerenciado.
7. **Estáticos:** `collectstatic` + servir via proxy (o `runserver` serve estáticos apenas em dev).
8. **Observabilidade:** logs centralizados, healthchecks, monitoramento.

---

## Checklist de saúde (após deploy/recarga)

- [ ] `docker compose ps` — três serviços `Up`.
- [ ] `http://localhost:28000/` abre o painel.
- [ ] Nenhuma seção com alerta "Nenhum dado disponível" (dados carregados).
- [ ] Exportação de um CSV funciona.
- [ ] `docker compose logs mobidata-app --tail=50` sem tracebacks.
- [ ] `/admin/` acessível com superusuário (se necessário).

---

## Manutenção periódica sugerida

| Frequência | Tarefa |
|-----------|--------|
| A cada mudança de dados | `make load-data` + conferência visual |
| Semanal | backup (`make backup-data`) e teste de restauração |
| A cada novo anuário | atualizar `sql/` (ver [Pipeline](08-pipeline-de-dados.md)) |
| A cada mudança de dependências | rebuild da imagem + `pip freeze` |
| A cada mudança de modelo | `makemigrations`/`migrate` (estado interno) + SQL |
