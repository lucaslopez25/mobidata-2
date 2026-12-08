# 12 — Manutenção e Convenções

Regras práticas para manter o projeto consistente e previsível.

---

## Convenções de código (Python/Django)

- **Idioma dos comentários e textos:** português (pt-BR).
- **Identificadores:** o projeto mistura pt-BR e inglês. Mantenha o padrão do arquivo que está editando; nomes de gráficos estão em pt-BR (`grafico_*`), módulos em `snake_case`.
- **Modelos:** sempre `managed = False` + `db_table` explícito. Nunca remova essas linhas.
- **Funções de gráfico:** uma função `get_*()` por módulo em `charts_and_data`, sem parâmetros, retornando figura Plotly ou `None`.
- **Views:** montam o `context` e chamam `render`. Não colocam regra de dados pesada (isso fica em `charts_and_data`).
- **Cores:** use `get_cores_concessionarias()` para colorir por operadora.
- **To_html:** dentro do dashboard, use `.to_html(full_html=False, include_plotlyjs=False)` (o Plotly é carregado uma vez no `home.html`). A exceção existente (`receitas_por_concessionaria`) usa `'cdn'`.
- **Tratamento de dados vazios:** sempre verifique `queryset.exists()` e devolva `None`; o template usa `{% if grafico_… %}` + alerta.

---

## Convenções de dados (SQL)

- Prefixo numérico de 2 dígitos (`00_`, `05_`, …) para impor a ordem de aplicação.
- Estrutura fixa: `CREATE TABLE IF NOT EXISTS` → `TRUNCATE … RESTART IDENTITY CASCADE` → `INSERT … ON CONFLICT`.
- Um arquivo por tabela/objeto; agrupe linhas por ano com comentários.
- Registre a **procedência** (página do anuário, link, data de acesso) em comentários.
- Não edite o banco manualmente como estado final; o repositório é a fonte da verdade.
- Ao adicionar coluna, atualize o `models.py` correspondente no mesmo commit.

---

## Convenções de frontend

- Uma seção por assunto, com `id` igual ao `href` da âncora do menu.
- Padrão `{% if grafico_… %} … {{ grafico_…|safe }} … {% else %} alerta {% endif %}`.
- Botão CSV: `class="btn btn-outline-success btn-sm"`, ícone `fas fa-download`, e `{% url 'exportar_csv' '<tipo>' %}`.
- Notas de rodapé com `style="font-size: small; margin-bottom: 0;"`.
- Não introduza build de frontend (npm) sem decisão explícita; hoje tudo é estático/CDN.

---

## Checklist de atualização anual (novo anuário)

1. [ ] Adicionar o PDF em `dados_crus/anuarios/`.
2. [ ] Extrair tabelas (`dados_crus/scripts/extract_all_data_from_annuary.py`, ajustando o arquivo).
3. [ ] Atualizar os `INSERT`s dos `sql/*.sql` com o novo ano (mantendo idempotência).
4. [ ] Atualizar `models.py` se houver nova coluna/tabela.
5. [ ] Rodar `make load-data`.
6. [ ] Verificar cada seção em `http://localhost:28000` e cada CSV.
7. [ ] Atualizar textos de observação das seções, se a fonte mudar de metodologia.
8. [ ] Atualizar esta documentação se o schema/arquitetura mudar.
9. [ ] (Opcional) Backup do banco após a carga.

---

## Checklist de adição de feature (nova visualização)

1. [ ] Tabela/coluna existe em `sql/` (e `models.py` reflete).
2. [ ] Módulo em `charts_and_data/` com `get_*()`.
3. [ ] Import em `charts_and_data/__init__.py`.
4. [ ] Chave no `context` de `home.py`.
5. [ ] Seção em `templates/sections/` + include no `home.html` + âncora no menu.
6. [ ] (Se aplicável) entrada em `AVAILABLE_MODELS_FOR_EXPORT` + botão CSV.
7. [ ] Teste manual: aparece, não mostra alerta indevido, CSV baixa.

---

## Definição de pronto (DoD)

Uma mudança está “pronta” quando:

- O painel em `/` renderiza sem traceback e sem alertas indevidos.
- Os gráficos afetados exibem dados e os CSVs correspondentes baixam.
- `manage.py check` não aponta erro.
- O padrão idempotente dos SQL foi mantido.
- A documentação (`docs/`) foi atualizada quando o schema/estrutura/comandos mudaram.
- Nenhum segredo novo foi adicionado ao código/`docker-compose.yml`.

---

## Dívidas técnicas conhecidas (documentadas, não alteradas)

- Rotas/templates legados quebrados (`base.html` → URLs inexistentes).
- `requirements.txt` em UTF-16 LE.
- `management/` sem `__init__.py`.
- `map2`/`map3` no JS sem `<div>` no template.
- `tarifa_preco_stco` sem `id` (não usado pelo ORM).
- `tests.py` vazio — **não há testes automatizados**.
- Configuração de desenvolvimento (segredos/`DEBUG`) no repositório.

Ao decidir resolver alguma delas, trate como mudança de código com sua própria revisão — não como “ajuste de documentação”.

---

## Onde procurar as coisas (atalho)

| Preciso de… | Vá para |
|-------------|---------|
| Dados/schema | `sql/`, `dashboard/models.py` (doc [07](07-banco-de-dados.md)) |
| Um gráfico | `dashboard/charts_and_data/` (doc [06](06-referencia-de-codigo.md)) |
| A tela | `dashboard/templates/` (doc [09](09-frontend.md)) |
| Rotas | `dashboard/urls.py` |
| Carregar dados | `Makefile`, `management/commands/` (doc [08](08-pipeline-de-dados.md)) |
| Infra | `docker-compose.yml`, `docker/*/Dockerfile` (doc [10](10-operacoes.md)) |
| Fontes brutas | `dados_crus/` |
