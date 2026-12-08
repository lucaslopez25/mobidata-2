# 11 — Solução de Problemas

Sintoma → causa provável → como resolver. Inclui as **peculiaridades reais** do projeto (verificadas no código), que a documentação registra sem alterar o comportamento.

---

## Ambiente / Docker

### “Port is already allocated” ao subir
- **Causa:** algo já usa `25432`, `28000` ou `25050`.
- **Resolver:** libere a porta ou edite `docker-compose.yml` (mapeamento host). Ex.: trocar `28000:8000` por `28001:8000`.

### `mobidata-app` reinicia em loop / `could not connect to server`
- **Causa:** o app subiu antes do banco ficar saudável.
- **Resolver:** `docker compose ps` (o banco precisa estar `healthy`); aguarde ou `docker compose restart mobidata-app`. O `depends_on: service_healthy` já cobre isso — se persistir, veja os logs do Postgres.

### `make` não encontrado / `$(date …)` falha no Windows
- **Causa:** o `Makefile` e `backup-data` usam recursos POSIX.
- **Resolver:** rode no **WSL** ou **Git Bash**; ou execute os comandos equivalentes manualmente (ver `03-como-executar.md`).

---

## Banco de dados

### `database "dados_mobilidade" does not exist`
- **Causa:** o banco não foi criado (não é criado pelas migrations).
- **Resolver:** `make load-data` (executa `create_database` antes).

### `relation "concessionarias" does not exist`
- **Causa:** ordem de aplicação/FK. `00_concessionarias.sql` precisa rodar antes.
- **Resolver:** garanta que o volume `./sql:/sql:ro` está montado e que o arquivo `00_` existe; rode `make load-data`.

### `Folder NOT FOUND: /sql`
- **Causa:** `SQL_DIR`/volume ausente.
- **Resolver:** confira a env `SQL_DIR: /sql` e o volume `./sql:/sql:ro` em `docker-compose.yml`.

### Dados duplicados após recarregar
- **Causa:** um `.sql` sem `TRUNCATE`/`ON CONFLICT`.
- **Resolver:** siga sempre o padrão idempotente (ver [Banco de dados](07-banco-de-dados.md)).

### `pip install -r requirements.txt` estranho / editor mostra “caracteres”
- **Causa:** `requirements.txt` está em **UTF-16 LE com BOM** (bytes iniciais `FF FE`).
- **Resolver:** o `pip` auto-detecta o BOM e funciona. Para editar, reabra com codificação UTF-16 ou converta para UTF-8 (sem alterar o conteúdo). Não é erro de instalação.

---

## Aplicação / Django

### `/dados_taxis` ou `/aspectos_economicos` retornam erro 500 (`NoReverseMatch`)
- **Causa:** são **rotas legadas**. Os templates `dash-taxis.html` e `aspectos-economicos.html` estendem `base.html`, que usa `{% url 'landing' %}`, `{% url 'stco_dados_operacionais' %}` e `{% url 'bicicletas' %}` — **nomes de URL que não existem** em `dashboard/urls.py`.
- **Resolver:** use o painel principal em `/` (funcional). Essas rotas são mantidas como legado; **não foram alteradas**. Se precisar delas, seria necessário criar as URLs/views ausentes (mudança de código — fora do escopo desta documentação).

### `aspectos_economicos` quebra com `'NoneType' object is not subscriptable`
- **Causa:** `gerar_grafico_indicador_financeiro` retorna `None` quando não há dados para o ano/concessionária, e a view faz `pacote['model_grafico']`.
- **Resolver:** garantir dados em `indicadores_financeiros_stco` (e o ano padrão `2023`). Alternativa futura: tratar `None` na view.

### `aspectos_economicos` quebra em `relation "resultado_analise" does not exist` / `procedure does not exist`
- **Causa:** a procedure `analise_comparativa_stco` não foi criada (ou as tabelas `dados_stco`/`tarifa_preco_stco`/`salario_minimo` estão vazias).
- **Resolver:** `make load-data` (aplica `38_procedure_analise_comparativa_stco.sql`). Lembre que `resultado_analise` é **TEMP** e só existe na mesma conexão da chamada.

### Ferramenta `make` não executa comandos de management
- **Causa:** o container `mobidata-app` não está no ar.
- **Resolver:** `docker compose up -d` e aguarde o `ps` mostrar `Up`.

### `ModuleNotFoundError: No module named 'dashboard.management'`
- **Causa:** `dashboard/management/` e `management/commands/` **não têm `__init__.py`** (funcionam por *namespace packages* implícitos do Python 3).
- **Resolver:** em Python 3.13 funciona como está. Se aparecer erro, confirme a versão do Python na imagem (`python:3.13-alpine3.20`) e a estrutura das pastas. Não é preciso criar `__init__.py` para o comportamento atual.

### `DISALLOWED_HOSTS` / `Invalid HTTP_HOST header`
- **Causa:** acesso por IP/host fora de `ALLOWED_HOSTS`.
- **Resolver:** defina a env `MOBIDATA2_IP_HOST` com o IP/host, ou acesse por `localhost`/`127.0.0.1`.

---

## Gráficos / Frontend

### Alerta amarelo “Nenhum dado disponível de …”
- **Causa:** a tabela está vazia ou a função `get_*` retornou `None` (queryset vazio).
- **Resolver:** rode `make load-data`; confira no pgAdmin/psql se a tabela tem linhas.

### Erro no console do navegador: “Map container not found” (`map2`/`map3`)
- **Causa:** `static/js/bicis_map.js` inicializa `map1`, `map2` e `map3`, mas `sections/bicicletas.html` só possui o `<div id="map1">` (os `map2`/`map3` estão comentados). O `map1` funciona; os demais lançam erro após o `map1` já ter sido montado.
- **Resolver:** é o comportamento atual (registrado, não alterado). Para eliminar o erro, seria necessário descomentar os `<div>`s ou remover os blocos `map2`/`map3` do JS (mudança de código).

### Gráfico sem o Plotly (sem interatividade / em branco)
- **Causa:** o `plotly-latest.min.js` deve ser carregado uma vez (`home.html`). Figuras usam `include_plotlyjs=False`.
- **Resolver:** confirme que a CDN está acessível; exceção é `receitas_por_concessionaria`, que usa `include_plotlyjs='cdn'`.

### Acentos “estranhos” no CSV
- **Causa:** Excel e codificação.
- **Resolver:** o CSV já é gerado com `utf-8-sig` (BOM). Abra no Excel normalmente; se necessário, importe como UTF-8.

---

## Divergências entre README/documentos e o código (registradas)

| Item | O que se dizia | Realidade no código |
|------|----------------|---------------------|
| Nome do roteador | `mobidata2project/database-router.py` | `mobidata2project/database_router.py` (underline) |
| Versão do Django | badge/`requirements.txt`: 6.1.1 | Cabeçalhos de `settings.py` e das migrations dizem “gerado por 5.1.6”. O que vale é o `requirements.txt` (6.1.1) |
| Alvo `migrate` | aparece em `.PHONY` | **não existe** como alvo; `migrate` roda no `command` do compose |
| `__init__.py` em `management/` | esperado no Django | **ausente** (namespace packages) |
| `tarifa_preco_stco` | — | tabela SQL **sem** coluna `id`; o modelo ORM esperaria `id` (não usado) |
| `base.html` | layout base | referencia URLs inexistentes → templates que o estendem falham |
| `map2`/`map3` | parte do mapa | `<div>`s comentados; JS tenta criá-los e gera erro no console |

> Essas divergências são **documentadas como estão**, pois a tarefa é documentar sem alterar o projeto.

---

## Como coletar informação para um chamado

1. `docker compose ps`
2. `docker compose logs --tail=200 mobidata-app`
3. `docker compose logs --tail=200 mobidata-postgres`
4. Saída de `make load-data` (ou `load_sql_data --dry-run`)
5. Versão do Docker/Compose (`docker --version`, `docker compose version`) e SO.
6. URL acessada e o que era esperado.

Com isso, a maioria dos problemas é reproduzível rapidamente.

