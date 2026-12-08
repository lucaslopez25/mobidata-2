# 06 — Referência de Código

Detalhe de **cada módulo, classe e função**: assinatura, parâmetros, retorno, efeitos colaterais e observações. Convenção: `→` indica o tipo de retorno; "Efeitos" lista o que a função altera fora do retorno.

---

## `mobidata2-app/manage.py`

### `main() → None`
- **Função:** ponto de entrada de linha de comando do Django.
- **Comportamento:** define `os.environ['DJANGO_SETTINGS_MODULE']='mobidata2project.settings'`, importa `execute_from_command_line` (com mensagem de erro amigável se o Django não estiver instalado) e executa `execute_from_command_line(sys.argv)`.
- **Usado por:** execução `python manage.py <comando>`.

---

## `mobidata2-app/mobidata2project/settings.py`

Não define funções; é um módulo de constantes de configuração. Constantes relevantes:

| Constante | Valor / observação |
|-----------|--------------------|
| `BASE_DIR` | `Path(__file__).resolve().parent.parent` (raiz de `mobidata2-app/`) |
| `SECRET_KEY` | string fixa (dev) |
| `DEBUG` | `True` |
| `ALLOWED_HOSTS` | `['localhost', '127.0.0.1', os.environ.get('MOBIDATA2_IP_HOST')]` |
| `INSTALLED_APPS` | apps do Django + `django_htmx` + `dashboard` |
| `MIDDLEWARE` | security, sessions, common, `django_htmx.middleware.HtmxMiddleware`, csrf, auth, messages, xframe |
| `ROOT_URLCONF` | `mobidata2project.urls` |
| `TEMPLATES` | backend Django, `APP_DIRS=True` |
| `WSGI_APPLICATION` | `mobidata2project.wsgi.application` |
| `DATABASE_ROUTERS` | `['mobidata2project.database_router.DadosRouter']` |
| `DATABASES['default']` | PostgreSQL, host/name/user/password/port das variáveis `DB_*` |
| `DATABASES['dados_db']` | PostgreSQL, `NAME=DB_NAME_2` → `dados_mobilidade` |
| `AUTH_PASSWORD_VALIDATORS` | os 4 validadores padrão |
| `LANGUAGE_CODE` | `'pt-BR'` |
| `TIME_ZONE` | `'America/Bahia'`, `USE_I18N=True`, `USE_TZ=True` |
| `STATIC_URL` | `'static/'` |
| `STATICFILES_DIRS` | `[os.path.join(BASE_DIR, 'static')]` |
| `DEFAULT_AUTO_FIELD` | `'django.db.models.BigAutoField'` |

---

## `mobidata2-app/mobidata2project/urls.py`

Módulo de rotas (sem funções). `urlpatterns`:
- `path('', include('dashboard.urls'))`
- `path('admin/', admin.site.urls)`

---

## `mobidata2-app/mobidata2project/database_router.py`

### `class DadosRouter`
Constantes: `APP_DADOS='dashboard'`, `DB_DADOS='dados_db'`, `DB_DEFAULT='default'`.

### `DadosRouter.db_for_read(self, model, **hints) → str`
- **Retorno:** `dados_db` se `model._meta.app_label == 'dashboard'`; senão `default`.
- **Usado por:** ORM em toda leitura (`objects.all()`, `.filter()`, etc.).

### `DadosRouter.db_for_write(self, model, **hints) → str`
- **Retorno:** `dados_db` para o app `dashboard`; senão `default`.
- **Usado por:** toda escrita.

### `DadosRouter.allow_relation(self, obj1, obj2, **hints) → bool | None`
- **Retorno:** se algum dos objetos é do app `dashboard`, permite a relação **somente** quando ambos são do app `dashboard`; caso contrário (`None`) deixa o Django decidir.

### `DadosRouter.allow_migrate(self, db, app_label, model_name=None, **hints) → bool`
- **Retorno:** para `app_label == 'dashboard'` → `db == 'dados_db'`; para os demais apps → `db == 'default'`.
- **Efeito:** garante que as migrations do `dashboard` não tentem criar tabelas em `postgres`.

---

## `mobidata2-app/mobidata2project/wsgi.py`

### `application`
- `application = get_wsgi_application()` — callable WSGI. Sem funções próprias.

## `mobidata2-app/mobidata2project/asgi.py`

### `application`
- `application = get_asgi_application()` — callable ASGI.

---

## `mobidata2-app/dashboard/utils.py`

### `get_cores_concessionarias() → dict[str, str]`
- **Retorno:** mapa `id_concessionaria → cor hex`:
  `SPE1=#1631cc`, `SPE2=#26ae00`, `SPE3=#ffc600`, `BRT1=#192c96`, `STEC=#ea5a17`, `STCO=#808080`, `TOTL=#404040`.
- **Usado por:** `charts_and_data` que colorem por concessionária (frota, aquisições, receitas).

---

## `mobidata2-app/dashboard/models.py`

**29 modelos** ORM. Todos têm `class Meta: managed = False` e `db_table` explícito — o Django **não cria/altera** essas tabelas (ver [Banco de dados](07-banco-de-dados.md)). Todo acesso passa pelo `DadosRouter` para `dados_db`.

| Modelo | `db_table` | PK | Campos principais |
|--------|-----------|----|-------------------|
| `AquisicoesDeOnibusPorMes` | `aquisicoes_de_onibus_por_mes` | `id_aquisicao_mes` | `id_concessionaria`(FK), `mes`, `ano`, `qtd_onibus`, `novo_ou_usado`(bool) |
| `ArCondicionadoStco` | `ar_condicionado_stco` | implícito `id` | `ano`, `id_concessionaria`(FK), `qtd_frota_total`, `qtd_frota_com_ar_condicionado`, `pct_frota_com_ar_condicionado` |
| `ComparativoFrotaStco` | `comparativo_frota_stco` | `ano` | `frota_operante`, `frota_total`, `idade_media`, `percentual_operante_total` |
| `Concessionarias` | `concessionarias` | `id_concessionaria`(Char10) | `nome_concessionaria`, `endereco_garagens`, `cep`, `telefone` |
| `CorredoresDeOnibus` | `corredores_de_onibus` | `id_corredor` | `nome_corredor`, `qtd_onibus_por_hora`, `extensao_em_kms`, `qtd_linhas_convencionais`, `ano` |
| `DadosStco` | `dados_stco` | implícito `id` | `ano`, `passageiros_total`, `passageiros_equivalente`, `quilometragem_total`, `frota_operante`, `viagens`, `desempenho_operacional`, `passageiros_por_viagem`, `passageiros_por_veiculo`, `kms_por_viagem` |
| `DemandaPaxPorPagamento` | `demanda_pax_por_pagamento` | implícito `id` | `ano`, `mes`, `tipo_pagamento`, `demanda`, `demanda_int_metro`, `demanda_int_stec`, `demanda_int_brt` |
| `DemandaPaxStec` | `demanda_pax_stec` | implícito `id` | `ano`, `mes`, `pax_total`, `pax_equivalente`, `percentual_comparativo_equivalente_total` |
| `DistribuicaoTaxisPorTipoDeServico` | `distribuicao_taxis_por_tipo_de_servico` | `id_distribuicao_taxis_por_tipo_de_servico` | `ano`, `tipo_de_servico`, `entidade_operadora`, `total_de_veiculos` |
| `FrotaDeTaxis` | `frota_de_taxis` | `id_frota_taxis` | `ano`, `taxis_comum_autonomos`, `taxis_comum_empresas`, `total_taxis_comum`, `taxis_especiais`, `total_geral` |
| `FrotaOperante` | `frota_operante` | `id_frota_operante_mes` | `id_concessionaria`(FK), `mes`, `ano`, `qtd_operante_de_onibus` |
| `FrotaTotal` | `frota_total` | `id_frota_total_mes` | `id_concessionaria`(FK), `mes`, `ano`, `qtd_total_de_onibus` |
| `HistoricoIdadeMediaFrota` | `historico_idade_media_frota` | `id_historico` | `ano`, `mes`, `idade_media` |
| `HistoricoLinhasRegulares` | `historico_linhas_regulares` | implícito `id` | `ano`, `mes`, `qtd_linhas` |
| `HistoricoLinhasStec` | `historico_linhas_stec` | implícito `id` | `ano`, `qtd_linhas` |
| `HistoricoPassageirosTransportados` | `historico_passageiros_transportados` | implícito `id` | `ano`, `mes`, `passageiros` |
| `HistoricoPassageirosTransportadosMetroAno` | `…_metro_ano` | implícito `id` | `ano`, `passageiros` |
| `HistoricoPassageirosTransportadosMetroMes` | `…_metro_mes` | implícito `id` | `ano`, `mes`, `passageiros` |
| `HistoricoQuilometragemPercorrida` | `historico_quilometragem_percorrida` | implícito `id` | `ano`, `mes`, `quilometragem` |
| `IdadeMediaDaFrota` | `idade_media_da_frota` | `id_idade_media_mes` | `id_concessionaria`(FK), `mes`, `ano`, `idade_media` |
| `IdadeMediaDaFrotaDeTaxis` | `idade_media_da_frota_de_taxis` | `id_idade_media_taxis` | `ano`, `idade_media` |
| `IndicadoresFinanceirosStco` | `indicadores_financeiros_stco` | implícito `id` | `id_concessionaria`(FK), `tipo_conta`, `ano`, `valor`, `unidade_medida`, `fonte`, `observacoes`; `unique_together` (id_concessionaria, tipo_conta, ano) |
| `IndiceAssaltosPorViagem` | `indice_assaltos_por_viagem` | `id_indice_assaltos_por_viagem` | `ano`, `mes`, `indice` |
| `SalarioMinimo` | `salario_minimo` | implícito `id` | `ano`, `data_ajuste`, `valor_salario`, `ato_legal`, `percentual_ajuste`, `data_criacao`; `unique_together` (ano, data_ajuste) |
| `TarifaPrecoStco` | `tarifa_preco_stco` | implícito `id` | `ano`, `valor`, `data_alteracao` |
| `TaxisPorCombustivel` | `taxis_por_combustivel` | `id_taxis_por_combustivel` | `ano`, `tipo_combustivel`, `quantidade` |
| `TipoDeVeiculo` | `tipo_de_veiculo` | `id_tipo_veiculo` | `nome_tipo`, `vida_util_em_anos` |
| `TiposVeiculosServicoTaxis` | `tipos_veiculos_servico_taxis` | `id_tipos_veiculos_taxis` | `ano_registro`, `mes_registro`, `marca`, `modelo`, `quantidade` |
| `VeiculosNovosAdquiridosPorAno` | `veiculos_novos_adquiridos_por_ano` | implícito `id` | `ano`, `veiculos` |

> Tabelas SQL **sem** modelo ORM correspondente (não usadas pelo dashboard): `ascensores_urbanos`, `demanda_pax_ascensores`, `historico_linhas_por_concessionaria`. Existem no banco, mas nenhuma view as consulta.

---

## `mobidata2-app/dashboard/charts_and_data/*` (funções `get_*`)

Padrão comum: cada função **não recebe parâmetros**, consulta um modelo `managed=False`, monta `pandas.DataFrame(list(qs.values(...)))`, cria a figura `plotly` e a devolve. Se o queryset estiver vazio, devolve `None`. Não têm efeitos colaterais no banco (somente leitura).

### `historico_idade_media_da_frota.get_historico_idade_media_da_frota() → Figure | None`
Consulta `HistoricoIdadeMediaFrota` ordenado por `ano, mes`. Cria coluna `ano_mes` (`AAAA-MM`, mês com 2 dígitos) e devolve `plotxp.line` (idade média, com marcadores).

### `aquisicoes_onibus_novos_por_ano.get_grafico_aquisicoes_onibus_novos_por_ano() → Figure | None`
`VeiculosNovosAdquiridosPorAno` ordenado por `ano`. `plotxp.bar` (novos por ano), com `tickvals` nos anos.

### `aquisicoes_onibus_novos_por_mes.get_aquisicoes_onibus_novos_por_mes() → Figure | None`
`AquisicoesDeOnibusPorMes.objects.filter(novo_ou_usado=True)`. DataFrame com `ano_mes`; `plotxp.bar` empilhado por `id_concessionaria`, cores de `get_cores_concessionarias()`.

### `aquisicoes_onibus_usados_por_mes.get_aquisicoes_onibus_usados_por_mes() → Figure | None`
Igual à anterior, mas `filter(novo_ou_usado=False)` (usados).

### `comparativo_frota_operante_frota_total.get_comparativo_frota_operante_frota_total() → Figure | None`
`ComparativoFrotaStco` ordenado por `ano`. Faz `melt` de `frota_operante`/`frota_total`, renomeia os rótulos e devolve `plotxp.line` com `hovermode="x unified"`.

### `frota_operante.get_frota_operante() → Figure | None`
`FrotaOperante` por `ano, mes`. DataFrame com `ano_mes`; `plotxp.bar` por `id_concessionaria` (cores por operadora).

### `frota_total.get_frota_total() → Figure | None`
Igual à anterior para `FrotaTotal.qtd_total_de_onibus`.

### `historico_linhas_regulares.get_historico_linhas_regulares() → Figure | None`
`HistoricoLinhasRegulares` por `ano, mes`. Linha de `qtd_linhas` por `ano_mes`.

### `comparativo_corredores_de_onibus.get_comparativo_corredores_de_onibus() → Figure | None`
`CorredoresDeOnibus` por `ano`. Agrupa por `nome_corredor`, monta `make_subplots(2,1)` ("Ônibus por Hora" e "Linhas Convencionais"), cria 2 traces por corredor e um **dropdown** (`updatemenus`) para alternar corredor. Devolve a figura ou `None` se o DataFrame estiver vazio.

### `historico_pax_transportados.get_historico_pax_transportados() → Figure | None`
`HistoricoPassageirosTransportados` por `ano, mes`. Linha de `passageiros` por `periodo`.

### `demanda_pax_pagamento.get_demanda_pax_pagamento() → Figure | None`
`DemandaPaxPorPagamento` por `ano, mes`. Barras empilhadas por `tipo_pagamento`.

### `demanda_pax_integracao.get_demanda_pax_integracao() → Figure | None`
`DemandaPaxPorPagamento`. Soma por `ano_mes` (`demanda`, `demanda_int_metro`, `demanda_int_stec`, `demanda_int_brt`), faz `melt` e devolve barras empilhadas (total + integrações).

### `historico_km_percorridos.get_historico_km_percorridos() → Figure | None`
`HistoricoQuilometragemPercorrida` por `ano, mes`. Linha de `quilometragem`.

### `climatizacao_frota_total.get_climatizacao_frota_total() → Figure`
`ArCondicionadoStco` por `ano`. Filtra `id_concessionaria == 'STCO'` e devolve barras horizontais de `pct_frota_com_ar_condicionado` (0–100%), com rótulo de texto `x%`. **Não** trata o caso vazio (retorna figura possivelmente vazia).

### `climatizacao_frota_por_consorcio.get_climatizacao_frota_por_consorcio() → Figure`
`ArCondicionadoStco`. Para `SPE2` e `SPE3`, cria barras horizontais agrupadas com cores próprias; devolve a figura.

### `receitas_por_concessionaria.get_receitas_por_concessionaria() → str | None`
`IndicadoresFinanceirosStco` filtrado por `SPE1/SPE2/SPE3` e `tipo_conta in ['Receita Bruta','Receita Líquida']`. Cria traces e um dropdown (`updatemenus`) e devolve **HTML** (`fig.to_html(full_html=False, include_plotlyjs='cdn')`). Se o queryset estiver vazio, devolve `None`. **Atenção:** é a única função que devolve HTML em vez de figura, e a única que inclui o Plotly via CDN.

### `metro_pax_transportados_por_ano.get_metro_pax_transportados_por_ano() → Figure | None`
`HistoricoPassageirosTransportadosMetroAno` por `ano`. Barras.

### `metro_pax_transportados_por_mes.get_metro_pax_transportados_por_mes() → Figure | None`
`HistoricoPassageirosTransportadosMetroMes` por `ano, mes`. Monta coluna `data_dt` (`AAAA-MM-01` via `pandas.to_datetime`) e devolve linha ordenada.

### `demanda_pax_stec.get_demanda_pax_stec() → Figure | None`
`DemandaPaxStec` por `ano, mes`. `melt` de `pax_total`/`pax_equivalente` e linha com legenda horizontal.

### `assaltos_por_viagem.get_assaltos_por_viagem() → Figure | None`
`IndiceAssaltosPorViagem` por `ano, mes`. Linha da coluna `indice`, cor `#d9534f`.

---

## `mobidata2-app/dashboard/geradores_de_graficos.py`

Funções genéricas de gráfico. As três primeiras e a `gerar_grafico_indicador_financeiro*` estão disponíveis em `views` via `from ..geradores_de_graficos import *`. As duas últimas (`gerar_grafico_indicador_financeiro`, `gerar_graficos_dados_stco`) são efetivamente usadas pela view `aspectos_economicos`.

### `gerar_grafico_linhas_simples_por_ano_mes(model, yaxis_titulo, titulo_grafico, yaxis_modelname) → str | None`
- **Parâmetros:** `model` (classe de modelo), `yaxis_titulo` (rótulo do eixo Y), `titulo_grafico`, `yaxis_modelname` (nome do campo a plotar).
- **Comportamento:** lê `model.objects.all().order_by('ano','mes')`; se existir, monta `periodo` (`AAAA-MM`) e devolve `plotxp.line(...).to_html(full_html=False)`; senão `None`.

### `gerar_lista_de_anos_disponiveis_distinct(model) → QuerySet`
- **Comportamento:** `model.objects.values_list('ano', flat=True).distinct().order_by('ano')` — anos distintos ordenados.

### `gerar_grafico_linhas_simples_por_ano_mes_filtravel_por_ano(model, ano_selecionado, yaxis_titulo, titulo_grafico, yaxis_modelname) → str | None`
- Igual à primeira, mas filtra `ano=ano_selecionado`.

### `gerar_grafico_indicador_financeiro_todas_concessionarias_por_ano(dataframe, ano) → str`
- **Comportamento:** `plotxp.bar` com `x=tipo_conta`, `y=valor`, cor por `id_concessionaria__nome_concessionaria`, `barmode="group"`. Devolve HTML.

### `gerar_grafico_indicador_financeiro_historico_anual_da_concessionaria(dataframe, concessionaria) → str`
- **Comportamento:** `plotxp.line` com `x=ano`, `y=valor`, cor por `tipo_conta`. Devolve HTML.

### `gerar_grafico_indicador_financeiro(model, ano_selecionado, concessionaria_selecionada) → dict | None`
- **Comportamento:** consulta `select_related("id_concessionaria").values(...)`; monta DataFrame. Se `ano_selecionado`: filtra pelo ano e gera o gráfico "todas as concessionárias por ano". Senão, se `concessionaria_selecionada`: filtra e gera o histórico anual da concessionária.
- **Retorno:** `{'model_grafico', 'lista_anos', 'lista_concessionarias'}` ou `None` se não houver dados.
- **Observação:** se retornar `None`, a view `aspectos_economicos` quebra ao indexar o dicionário (ver [Solução de problemas](11-solucao-de-problemas.md)).

### `gerar_graficos_dados_stco(model) → dict`
- **Parâmetros:** `model` (esperado `DadosStco`).
- **Comportamento:** extrai listas (`anos`, `passageiros_total`, `passageiros_equivalente`, `quilometragem_total`, `kms_por_viagem`, `passageiros_por_viagem`) e monta **duas** figuras `plotgo.Figure`: `grafico_passageiros` (passageiros totais × equivalentes) e `grafico_quilometragem` (quilometragem total). Devolve `{'grafico_passageiros': str, 'grafico_quilometragem': str}` (HTML) ou ambos `None` se vazio.

---

## `mobidata2-app/dashboard/views/home.py`

### `home(request) → HttpResponse`
- **Parâmetros:** `request` (HttpRequest).
- **Comportamento:** monta um `context` com ~20 chaves `grafico_*`. A maioria é `get_*().to_html(full_html=False, include_plotlyjs=False)`. Exceção: `grafico_receitas_por_concessionaria` recebe o valor de `get_receitas_por_concessionaria()` **diretamente** (já é HTML).
- **Retorno:** `render(request, 'home.html', context)`.
- **Efeitos:** nenhuma escrita no banco; apenas leitura.
- **Chaves do contexto (ordem/serviço):** `grafico_historico_idade_media_da_frota`, `grafico_aquisicoes_onibus_novos_por_ano`, `grafico_aquisicoes_onibus_novos_por_mes`, `grafico_aquisicoes_onibus_usados_por_mes`, `grafico_comparativo_frota_operante_frota_total`, `grafico_frota_operante`, `grafico_frota_total`, `grafico_historico_linhas_regulares`, `grafico_comparativo_corredores_de_onibus`, `grafico_historico_pax_transportados`, `grafico_demanda_pax_pagamento`, `grafico_demanda_pax_integracao`, `grafico_historico_km_percorridos`, `grafico_climatizacao_frota_total`, `grafico_climatizacao_frota_por_consorcio`, `grafico_receitas_por_concessionaria`, `grafico_metro_pax_transportados_por_ano`, `grafico_metro_pax_transportados_por_mes`, `grafico_demanda_pax_stec`, `grafico_assaltos_por_viagem`.
- **Observação:** como `climatizacao_frota_total`/`por_consorcio` e `receitas_por_concessionaria` podem devolver `None`/figura vazia, o template usa `{% if grafico_… %}`; ainda assim, `.to_html` sobre `None` ocorreria se essas funções um dia retornassem `None` (hoje elas sempre retornam figura/HTML).

---

## `mobidata2-app/dashboard/views/dados_taxis.py`

### `dados_taxis(request) → HttpResponse`
- **Parâmetros:** `request` (não usa query string).
- **Comportamento:** monta 4 gráficos com `pandas` + `plotxp`:
  - `grafico_frota_taxis` — `FrotaDeTaxis` (barras agrupadas após `melt`);
  - `grafico_taxis_combustivel` — `TaxisPorCombustivel` (barras empilhadas);
  - `grafico_idade_media_frota_taxis` — `IdadeMediaDaFrotaDeTaxis` (linha);
  - `grafico_taxis_por_marca` — `TiposVeiculosServicoTaxis` (linha por modelo, com `período`).
- **Retorno:** `render(request, 'dash-taxis.html', {...})` com `titulo_da_pagina="Dados dos Táxis"`, `exportar_sql_csv_ativado=False` e os 4 gráficos.
- **Observação:** todos usam `to_html(full_html=False)`; cada gráfico é `None` se o queryset estiver vazio.

---

## `mobidata2-app/dashboard/views/aspectos_economicos.py`

### `aspectos_economicos(request) → HttpResponse`
- **Parâmetros:** `request`; lê `ano_selecionado_indicador_financeiro` e `concessionaria_selecionada_indicador_financeiro` da query string. Se nenhum for informado, assume `ano_selecionado_indicador_financeiro = 2023`.
- **Comportamento:**
  1. `gerar_grafico_indicador_financeiro(IndicadoresFinanceirosStco, ano, concessionaria)` → gráfico de indicadores financeiros.
  2. `gerar_graficos_dados_stco(DadosStco)` → gráficos de passageiros e quilometragem.
  3. Conecta em `psycopg2` usando as variáveis de ambiente `DB_*`, executa `CALL analise_comparativa_stco();` e, **na mesma conexão**, `SELECT ano, salario_minimo_ano, tarifa_sobre_sm, custo_operacional_por_km, qtd_passagens_compra_um_sm FROM resultado_analise ORDER BY ano;`. Fecha cursor e conexão.
  4. Monta `pandas.DataFrame` e gera 3 figuras: salário mínimo × passagens, custo operacional/km e tarifa % do salário mínimo.
- **Retorno:** `render(request, 'aspectos-economicos.html', context)`.
- **Efeitos:** cria uma **tabela temporária** (`resultado_analise`) dentro da sessão do banco durante a procedure; é temporária por natureza (descartada ao fim da conexão).
- **Observação:** requer que a procedure já tenha sido criada por `38_procedure_analise_comparativa_stco.sql` (via `load_sql_data`) e que `dados_stco`, `tarifa_preco_stco` e `salario_minimo` tenham dados.

---

## `mobidata2-app/dashboard/views/exportar_dados_csv.py`

### `AVAILABLE_MODELS_FOR_EXPORT` (dict)
Mapeia **17 tipos** → `{model, filename, fields}`. `fields=None` exporta todas as colunas. Usado pelas URLs dos botões "Exportar Dados (CSV)".

| Chave (tipo) | Modelo | Arquivo CSV gerado |
|--------------|--------|--------------------|
| `dop_passageiros` | `HistoricoPassageirosTransportados` | `historico_passageiros.csv` |
| `dop_quilometragem` | `HistoricoQuilometragemPercorrida` | `historico_quilometragem.csv` |
| `dop_corredores` | `CorredoresDeOnibus` | `corredores_de_onibus.csv` |
| `dop_historico_de_linhas` | `HistoricoLinhasRegulares` | `historico_quantidade_de_linhas.csv` |
| `dop_demanda_pax_pagamento` | `DemandaPaxPorPagamento` | `demanda_pax_pagamento.csv` |
| `fdo_stco_idade_media_frota` | `HistoricoIdadeMediaFrota` | `historico_idade_media_frota.csv` |
| `fdo_stco_veiculos_novos_por_ano` | `VeiculosNovosAdquiridosPorAno` | `veiculos_novos_adquiridos_por_ano.csv` |
| `fdo_stco_frota_operante` | `FrotaOperante` | `stco_frota_operante.csv` |
| `fdo_stco_frota_total` | `FrotaTotal` | `stco_frota_total.csv` |
| `fdo_stco_aquisicoes_onibus_por_mes` | `AquisicoesDeOnibusPorMes` | `stco_aquisicoes_onibus_por_mes_novos_e_usados.csv` |
| `fdo_stco_ar_condicionado_frota` | `ArCondicionadoStco` | `dados_de_climatizacao_na_frota.csv` |
| `fdo_comparativo_frota_stco` | `ComparativoFrotaStco` | `comparativo_frota_stco.csv` |
| `ae_indicadores_financeiros_stco` | `IndicadoresFinanceirosStco` | `indicadores_financeiros_stco.csv` |
| `dopstec_demanda_pax_stec` | `DemandaPaxStec` | `demanda_passageiros_stec.csv` |
| `indicador_indice_de_assaltos` | `IndiceAssaltosPorViagem` | `indice_de_assaltos.csv` |
| `metro_pax_transportados_ano` | `HistoricoPassageirosTransportadosMetroAno` | `passageiros_metro_ano.csv` |
| `metro_pax_transportados_mes` | `HistoricoPassageirosTransportadosMetroMes` | `passageiros_metro_mes.csv` |

### `exportar_dados_csv(request, tipo) → HttpResponse`
- **Parâmetros:** `request`; `tipo` (str vindo da URL `exportar_csv/<str:tipo>/`).
- **Comportamento:** busca `tipo` em `AVAILABLE_MODELS_FOR_EXPORT`; se não existir, levanta `Http404("Tipo de dado não encontrado")`. Lê `chosen_model['model'].objects.all()`, projeta `.values(...)` (todos os campos ou a lista `fields`), monta `pandas.DataFrame`, cria `HttpResponse(content_type='text/csv')` com `Content-Disposition: attachment; filename="…"` e escreve o CSV com `encoding='utf-8-sig'` (BOM, para acentuação correta no Excel).
- **Retorno:** `HttpResponse` com o CSV.
- **Erros:** `Http404` se `tipo` for desconhecido.

---

## `mobidata2-app/dashboard/management/commands/create_database.py`

### `class Command(BaseCommand)`
`help = "Create dados_mobilidade database if it does not exist yet."`

### `Command.handle(self, *args, **options) → None`
- **Comportamento:** obtém `connections["default"]`, executa `SELECT 1 FROM pg_database WHERE datname = %s` com `"dados_mobilidade"`; se existir, escreve "Database dados_mobilidade already exists." e retorna; senão executa `CREATE DATABASE dados_mobilidade` e escreve mensagem de sucesso.
- **Efeitos:** cria um banco no servidor PostgreSQL.

---

## `mobidata2-app/dashboard/management/commands/load_sql_data.py`

### `class Command(BaseCommand)`
`help = "Apply all sql files in sql/*.sql to dados_mobilidade, in alphabetical order."`

### `Command.add_arguments(self, parser) → None`
- `--dry-run` (`store_true`): lista os arquivos sem executar.
- `--only <arquivo>` (`str`): aplica somente um arquivo (ex.: `04_comparativo_frota_stco.sql`).

### `Command.handle(self, *args, **options) → None`
- **Comportamento:**
  1. `sql_dir = Path(os.environ.get("SQL_DIR", BASE_DIR.parent / "sql"))`.
  2. Se o diretório não existir → `CommandError("Folder NOT FOUND: …")`.
  3. `files = sorted(sql_dir.glob("*.sql"))`.
  4. Se `--only`, filtra pelo nome; se não achar → `CommandError("FILE NOT FOUND: …")`.
  5. Se `--dry-run`, escreve os nomes e retorna.
  6. Para cada arquivo: escreve cabeçalho `--> nome.sql`, lê o conteúdo (`utf-8`) e executa via `conn.cursor()` na conexão `dados_db`.
  7. Escreve `N file(s) applied to dados_mobilidade.`
- **Efeitos:** executa DDL/DML no banco `dados_mobilidade` (tabelas recriadas/`TRUNCATE`adas conforme o SQL).
- **Observação:** cada `cursor.execute(sql)` envia o arquivo inteiro; funciona porque os statements são separados por `;`. Falhas em um arquivo interrompem a execução.

---

## `dados_crus/scripts/*` (ferramentas locais, não são Django)

### `extract_all_data_from_annuary.py` (script de nível de módulo, sem funções)
- Abre um PDF com `pdfplumber`, itera as páginas, extrai todas as tabelas (`page.extract_tables({})`) e grava em `tabelas_extraidas.txt` com o número da página e o DataFrame formatado. Configura `pandas` para exibir todas as colunas/linhas.

### `extract_only_one_table_from_annuary.py` (script de nível de módulo, sem funções)
- Abre o PDF, extrai **uma** tabela de uma página (índice fixo `40`), monta `DataFrame`, imprime e grava um CSV (`veiculos_cadastrados_novos_usados_2022.csv`).
- **Ajuste necessário:** o nome do PDF e o índice de página estão fixos no arquivo.

---

## Resumo de "quem chama quem"

```
urls.py (raiz)
  └─ dashboard.urls
       ├─ '' .......................... views.home → charts_and_data.* → models
       ├─ 'dados_taxis' ............... views.dados_taxis → models (legado)
       ├─ 'aspectos_economicos' ....... views.aspectos_economicos → geradores_de_graficos + psycopg2/CALL (legado)
       └─ 'exportar_csv/<tipo>/' ...... views.exportar_dados_csv → AVAILABLE_MODELS_FOR_EXPORT → models

manage.py
  ├─ create_database ................. connections['default'] (cria banco)
  └─ load_sql_data ................... connections['dados_db'] (aplica sql/*.sql)
```

> Funções em `geradores_de_graficos.py` que **não** são chamadas por nenhuma view atual: `gerar_grafico_linhas_simples_por_ano_mes`, `gerar_lista_de_anos_disponiveis_distinct`, `gerar_grafico_linhas_simples_por_ano_mes_filtravel_por_ano`, `gerar_grafico_indicador_financeiro_todas_concessionarias_por_ano`, `gerar_grafico_indicador_financeiro_historico_anual_da_concessionaria`. Elas são reexportadas por `views/__init__.py`, mas o uso efetivo está restrito a `gerar_grafico_indicador_financeiro` e `gerar_graficos_dados_stco`.





