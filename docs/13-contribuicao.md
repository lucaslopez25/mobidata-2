# 13 — Contribuição

Guia de fluxo de trabalho para propor, implementar e revisar mudanças no Mobidata 2.

---

## Antes de começar

- Leia [Visão geral](01-visao-geral.md), [Arquitetura](02-arquitetura.md) e, conforme a área, [Banco de dados](07-banco-de-dados.md) / [Frontend](09-frontend.md).
- Suba o ambiente localmente ([Como executar](03-como-executar.md)) e carregue os dados (`make load-data`).
- Entenda a fronteira principal: **schema de dados vem do `sql/`** (não das migrations); **visualizações** vivem em `charts_and_data` + `templates/sections`.

---

## Fluxo de branch e commits

1. Crie uma branch descritiva a partir de `main`:
   ```bash
   git checkout -b feat/nome-curto
   # prefixos sugeridos: feat/, fix/, docs/, data/, chore/
   ```
2. Faça mudanças pequenas e focadas.
3. Rode a verificação local (abaixo).
4. Abra o Pull Request descrevendo: o quê, por quê, como testar, e impacto em dados/schema.

> A documentação atual foi criada na branch `docs/complete-documentation`.

---

## Verificação local (antes do PR)

```bash
docker compose up -d
docker compose exec mobidata-app python manage.py check
make load-data
# abrir http://localhost:28000 e conferir as seções afetadas
docker compose logs --tail=100 mobidata-app
```

- Não há suíte de testes automatizada (`tests.py` vazio). A verificação é manual + `manage.py check`.
- Se mexeu em dados, confira também um CSV afetado.
- Se mexeu em schema, rode `load_sql_data --dry-run` para ver a ordem dos arquivos.

---

## Checklist de revisão de código

- [ ] O modelo está `managed=False` com `db_table` correto.
- [ ] O SQL mantém o padrão idempotente (`IF NOT EXISTS` + `TRUNCATE` + `ON CONFLICT`).
- [ ] A função de gráfico retorna `None` quando vazio e o template trata isso.
- [ ] `to_html(... include_plotlyjs=False)` no dashboard (salvo exceção justificada).
- [ ] A seção tem `id` de âncora e foi incluída no `home.html`.
- [ ] CSV novo registrado em `AVAILABLE_MODELS_FOR_EXPORT` (se aplicável).
- [ ] Comentários/procedência de dados presentes.
- [ ] Nenhum segredo/credencial novo no código.
- [ ] Documentação em `docs/` atualizada quando necessário.

---

## Onde cada tipo de mudança “mora”

| Mudança | Arquivos típicos |
|---------|------------------|
| Novo dado/tabela | `sql/`, `dashboard/models.py`, (opcional) `charts_and_data`, `templates/sections`, `exportar_dados_csv.py` |
| Novo gráfico | `dashboard/charts_and_data/<novo>.py`, `charts_and_data/__init__.py`, `views/home.py`, `templates/sections/<secao>.html`, `home.html` |
| Ajuste de layout | `dashboard/templates/`, `static/css/estilo.css` |
| Nova rota | `dashboard/urls.py`, uma view em `dashboard/views/`, template |
| Infra | `docker-compose.yml`, `docker/*/Dockerfile` |
| Dependências | `requirements.txt` (e rebuild da imagem) |
| Documentação | `README.md`, `docs/*.md` |

---

## Padrões de mensagem de commit (sugestão)

```
tipo(escopo): descrição curta no imperativo

- detalhe 1
- detalhe 2
```
Exemplos: `feat(dashboard): add ferry-boat passengers chart`, `data(sql): add 2025 annual data`, `docs: expand README tutorial`.

---

## Reportando problemas

Inclua: passos para reproduzir, comportamento esperado vs. obtido, logs (`docker compose logs`), versões (Docker/SO) e, se for dado, a página/fonte do anuário. Consulte [Solução de problemas](11-solucao-de-problemas.md) antes.

---

## Filosofia de contribuição

- **Consistência > novidade:** siga os padrões existentes (mensagens, cores, estrutura de seção).
- **Rastreabilidade de dados:** todo número deve ter procedência registrada.
- **Não concentre decisões:** documente o “porquê” junto do “como”. Esta documentação existe justamente para que o conhecimento fique no repositório.
- **Mudanças mínimas:** prefira edições pequenas e verificáveis, com o ambiente rodando.
