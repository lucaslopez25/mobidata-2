# 07 — Banco de Dados

O banco de mobilidade (`dados_mobilidade`, alias Django `dados_db`) é definido por **SQL puro** em `sql/*.sql`. Os modelos de `dashboard/models.py` são apenas um **espelho `managed=False`** (o Django lê/escreve, mas não cria/altera). Para mudar o schema, edite o `.sql` e recarregue.

---

## Convenções dos SQL

Todo arquivo segue o mesmo formato **idempotente** (pode ser reexecutado sem duplicar/erro):

1. `CREATE TABLE IF NOT EXISTS <tabela> (...)` — DDL.
2. `TRUNCATE TABLE <tabela> RESTART IDENTITY CASCADE;` — limpa e reinicia IDs (rápido; evita `DELETE`).
3. `INSERT INTO <tabela>(...) VALUES (...) ON CONFLICT DO NOTHING;` (ou `ON CONFLICT (chave) DO UPDATE SET ...` para upsert).
4. Comentários de **procedência** (página do anuário, fonte, data de acesso).
5. Nomes com prefixo numérico (`00_`, `05_`, `10_`, …) definem a **ordem alfabética** de aplicação. Os `.txt` (dummies e templates) **não** são executados (`glob("*.sql")`).

**Por que `TRUNCATE`?** `make load-data` reaplica todos os arquivos; o `TRUNCATE` garante que não haja duplicatas a cada recarga. **Cuidado:** em produção, reaplicar os SQL apaga e recarrega os dados daquelas tabelas.

**Faixas de numeração** (por convenção, para manter ordem e espaço para novos arquivos): `00`–`05` base/referência; `10`–`30` frota/oferta/operação; `31`–`40` históricos e financeiro; `41`–`45` táxis.

---

## Fonte de verdade e procedência

- O DDL/DML vive em `sql/`.
- `dashboard/models.py` deve refletir as colunas existentes (mas não altera o banco).
- A procedência dos números está nos comentários de cada `.sql` (ex.: “página 14 anuário 2024”) e em `dados_crus/ciclovias_ciclofaxias/fonte.txt`.
- Tabelas SQL **sem** modelo: `ascensores_urbanos`, `demanda_pax_ascensores`, `historico_linhas_por_concessionaria`.

---

## Grupo A — Base e referência

### `concessionarias` (`00_concessionarias.sql`)
Tabela-base referenciada por várias FKs.
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_concessionaria` | VARCHAR(10) | **PK** |
| `nome_concessionaria` | VARCHAR(60) | |
| `endereco_garagens` | VARCHAR(255) | |
| `cep` | VARCHAR(10) | |
| `telefone` | VARCHAR(30) | |

Conteúdo: `SPE1` (INTEGRA SALVADOR NORTE), `SPE2` (OT TRANS), `SPE3` (PLATAFORMA), `BRT1` (BRT CCO), `STEC`, `STCO` (total das concessionárias), `TOTL` (total geral). Upsert por `ON CONFLICT (id_concessionaria) DO UPDATE`.

### `tipo_de_veiculo` (`05_tipo_de_veiculo.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_tipo_veiculo` | SERIAL | **PK** |
| `nome_tipo` | VARCHAR(60) | |
| `vida_util_em_anos` | INTEGER | |

Conteúdo: micro/midi/mini-ônibus, padron, básico, convencional alongado, articulado, biarticulado, super articulado. `id_tipo_veiculo` é `SERIAL` no SQL (o modelo usa `AutoField`).

### `ascensores_urbanos` (`10_ascensores_urbanos.sql`) — sem modelo ORM
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | VARCHAR(4) | **PK** |
| `nome` | VARCHAR(255) | NOT NULL |
| `data_de_inauguracao` | DATE | |
| `horario_operacao` | TEXT | |
| `quantidade_bondes` | INTEGER | |
| `capacidade_por_bonde` | INTEGER | |
| `observacoes` | TEXT | |

Conteúdo: `gonc`, `pilc`, `lcrd`, `pilr`, `tabo`.

---

## Grupo B — Frota e oferta (STCO)

### `frota_operante` (`19_frota_operante.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_frota_operante_mes` | SERIAL | **PK** |
| `id_concessionaria` | VARCHAR(10) | **FK** → `concessionarias` |
| `mes` | INTEGER | |
| `ano` | INTEGER | |
| `qtd_operante_de_onibus` | INTEGER | |

### `frota_total` (`20_frota_total.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_frota_total_mes` | SERIAL | **PK** |
| `id_concessionaria` | VARCHAR(10) | **FK** → `concessionarias` |
| `mes` | INTEGER | |
| `ano` | INTEGER | |
| `qtd_total_de_onibus` | INTEGER | |

### `comparativo_frota_stco` (`13_comparativo_frota_stco.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `ano` | INTEGER | **PK** |
| `frota_operante` | INTEGER | |
| `frota_total` | INTEGER | |
| `idade_media` | NUMERIC(4,2) | |
| `percentual_operante_total` | NUMERIC(5,2) | |

### `idade_media_da_frota` (`26_idade_media_da_frota_stco.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_idade_media_mes` | SERIAL | **PK** |
| `id_concessionaria` | VARCHAR(10) | **FK** → `concessionarias` |
| `mes` | INTEGER | |
| `ano` | INTEGER | |
| `idade_media` | FLOAT | |

### `historico_idade_media_frota` (`21_historico_idade_media_frota.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_historico` | SERIAL | **PK** |
| `ano` | INTEGER | |
| `mes` | INTEGER | |
| `idade_media` | FLOAT | |

### `aquisicoes_de_onibus_por_mes` (`11_aquisicoes_de_onibus_por_mes.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_aquisicao_mes` | SERIAL | **PK** |
| `id_concessionaria` | VARCHAR(10) | **FK** → `concessionarias` |
| `mes` | INTEGER | |
| `ano` | INTEGER | |
| `qtd_onibus` | INTEGER | |
| `novo_ou_usado` | BOOLEAN | `true`=novo, `false`=usado |

### `veiculos_novos_adquiridos_por_ano` (`31_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL (implícito) | **PK** |
| `ano` | INTEGER | |
| `veiculos` | INTEGER | |

### `ar_condicionado_stco` (`12_ar_condicionado.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL (implícito) | **PK** |
| `ano` | INTEGER | NOT NULL |
| `id_concessionaria` | VARCHAR(10) | **FK** → `concessionarias` |
| `qtd_frota_total` | INTEGER | |
| `qtd_frota_com_ar_condicionado` | INTEGER | |
| `pct_frota_com_ar_condicionado` | NUMERIC(5,2) | |

### `corredores_de_onibus` (`14_corredores_de_onibus.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_corredor` | SERIAL | **PK** |
| `nome_corredor` | VARCHAR(255) | |
| `qtd_onibus_por_hora` | INTEGER | |
| `extensao_em_kms` | FLOAT | |
| `qtd_linhas_convencionais` | INTEGER | |
| `ano` | INTEGER | |

### `historico_linhas_regulares` (`23_historico_linhas_regulares.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL (implícito) | **PK** |
| `ano` | INTEGER | |
| `mes` | INTEGER | |
| `qtd_linhas` | FLOAT | |

### `historico_linhas_por_concessionaria` (`22_…`) — sem modelo ORM
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL | **PK** |
| `id_concessionaria` | VARCHAR(10) | **FK** → `concessionarias` |
| `ano` | INTEGER | |
| `mes` | INTEGER | |
| `qtd_linhas` | INTEGER | |

Contém séries mensais por operadora (SPE1/SPE2/SPE3) e BRT (anos 2016, 2018, 2019 detalhados; 2020–2024 com valor de dezembro/janeiro). Inclui comentários indicando página/fonte.

### `historico_linhas_stec` (`24_historico_linhas_stec.sql`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL (implícito) | **PK** |
| `ano` | INTEGER | |
| `qtd_linhas` | FLOAT | |

---

## Grupo C — Passageiros e operação

### `historico_passageiros_transportados` (`32_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL (implícito) | **PK** |
| `ano` | INTEGER | |
| `mes` | INTEGER | |
| `passageiros` | FLOAT | |

### `demanda_pax_por_pagamento` (`17_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL (implícito) | **PK** |
| `ano` | INTEGER | |
| `mes` | INTEGER | |
| `tipo_pagamento` | VARCHAR(50) | |
| `demanda` | BIGINT | |
| `demanda_int_metro` | BIGINT | integrações com metrô |
| `demanda_int_stec` | BIGINT | integrações com STEC |
| `demanda_int_brt` | BIGINT | integrações com BRT |

### `demanda_pax_stec` (`18_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL (implícito) | **PK** |
| `ano` | INTEGER | |
| `mes` | INTEGER | |
| `pax_total` | BIGINT | |
| `pax_equivalente` | BIGINT | |
| `percentual_comparativo_equivalente_total` | NUMERIC(5,2) | |

### `historico_quilometragem_percorrida` (`33_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL (implícito) | **PK** |
| `ano` | INTEGER | |
| `mes` | INTEGER | |
| `quilometragem` | FLOAT | |

### `dados_stco` (`37_dados_stco.sql`)
Indicadores operacionais **anuais**.
| Coluna | Tipo |
|--------|------|
| `id` | SERIAL **PK** |
| `ano` | INT |
| `passageiros_total` | BIGINT |
| `passageiros_equivalente` | BIGINT |
| `quilometragem_total` | DECIMAL(15,2) |
| `frota_operante` | INT |
| `viagens` | DECIMAL(10,1) |
| `desempenho_operacional` | DECIMAL(5,2) |
| `passageiros_por_viagem` | DECIMAL(10,2) |
| `passageiros_por_veiculo` | DECIMAL(10,2) |
| `kms_por_viagem` | DECIMAL(10,2) |

### `indice_assaltos_por_viagem` (`28_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_indice_assaltos_por_viagem` | SERIAL | **PK** |
| `ano` | INTEGER | |
| `mes` | INTEGER | |
| `indice` | NUMERIC(4,2) | assaltos por (1000 viagens/mês) |

---

## Grupo D — Metrô

### `historico_passageiros_transportados_metro_mes` (`39_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL (implícito) | **PK** |
| `ano` | INTEGER | |
| `mes` | INTEGER | |
| `passageiros` | FLOAT | |

### `historico_passageiros_transportados_metro_ano` (`40_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id` | SERIAL (implícito) | **PK** |
| `ano` | INTEGER | |
| `passageiros` | FLOAT | |

---

## Grupo E — Táxis (rotas legadas)

### `frota_de_taxis` (`41_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_frota_taxis` | SERIAL | **PK** |
| `ano` | INTEGER | |
| `taxis_comum_autonomos` | INTEGER | |
| `taxis_comum_empresas` | INTEGER | |
| `total_taxis_comum` | INTEGER | |
| `taxis_especiais` | INTEGER | |
| `total_geral` | INTEGER | |

### `distribuicao_taxis_por_tipo_de_servico` (`42_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_distribuicao_taxis_por_tipo_de_servico` | SERIAL | **PK** |
| `ano` | INTEGER | |
| `tipo_de_servico` | TEXT | |
| `entidade_operadora` | TEXT | |
| `total_de_veiculos` | INTEGER | |

### `taxis_por_combustivel` (`43_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_taxis_por_combustivel` | SERIAL | **PK** |
| `ano` | INTEGER | |
| `tipo_combustivel` | TEXT | |
| `quantidade` | INTEGER | |

### `idade_media_da_frota_de_taxis` (`44_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_idade_media_taxis` | SERIAL | **PK** |
| `ano` | INTEGER | |
| `idade_media` | FLOAT | |

### `tipos_veiculos_servico_taxis` (`45_…`)
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_tipos_veiculos_taxis` | SERIAL | **PK** |
| `ano_registro` | INTEGER | |
| `mes_registro` | INTEGER | |
| `marca` | TEXT | |
| `modelo` | TEXT | |
| `quantidade` | INTEGER | |

---

## Grupo F — Financeiro e tarifas

### `indicadores_financeiros_stco` (`34_…`)
| Coluna | Tipo | Chave/obs |
|--------|------|-----------|
| `id` | SERIAL | **PK** |
| `id_concessionaria` | VARCHAR(10) | **FK** → `concessionarias` |
| `tipo_conta` | VARCHAR(50) | NOT NULL (`Receita Bruta`, `Receita Líquida`, `Custos Operacionais`, `Despesas Administrativas`, `Margem EBITDA`) |
| `ano` | INTEGER | NOT NULL |
| `valor` | NUMERIC(15,2) | |
| `unidade_medida` | VARCHAR(20) | `R$` ou `%` |
| `fonte` | VARCHAR(100) | ex.: `Auditoria de balanço`, `FIPECAFI (balanços)`, `ASSAL` |
| `observacoes` | TEXT | |

`CONSTRAINT uk_indicador UNIQUE (id_concessionaria, tipo_conta, ano)`; a tabela e algumas colunas têm `COMMENT ON`. Cobertura: SPE2 2015–2023, SPE3 2015–2023, SPE1 2015–2019.

### `salario_minimo` (`35_…`)
| Coluna | Tipo | Chave/obs |
|--------|------|-----------|
| `id` | SERIAL | **PK** |
| `ano` | INTEGER | NOT NULL |
| `data_ajuste` | DATE | NOT NULL |
| `valor_salario` | NUMERIC(10,2) | NOT NULL |
| `ato_legal` | VARCHAR(50) | NOT NULL |
| `percentual_ajuste` | NUMERIC(5,2) | NOT NULL |
| `data_criacao` | TIMESTAMP | default `CURRENT_TIMESTAMP` |

`CONSTRAINT uk_ano_data UNIQUE (ano, data_ajuste)`. Série 2015–2024.

### `tarifa_preco_stco` (`36_…`)
| Coluna | Tipo |
|--------|------|
| `ano` | INT |
| `valor` | DECIMAL(10,2) |
| `data_alteracao` | DATE |

> **Discrepância documentada:** este `.sql` **não** define coluna `id`, mas o modelo `TarifaPrecoStco` (sem PK explícita) faria o Django esperar uma coluna `id` implícita. Como **nenhuma view usa o modelo** (a `aspectos_economicos` lê via SQL/procedure), isso não quebra o dashboard. Registre/ajuste apenas se for passar a usar o ORM.

---

## Grupo G — Ascensores (demanda)

### `demanda_pax_ascensores` (`16_…`) — sem modelo ORM
| Coluna | Tipo | Chave |
|--------|------|-------|
| `id_demanda` | SERIAL | **PK** |
| `id_ascensor_urbano` | VARCHAR(4) | **FK** → `ascensores_urbanos(id)` |
| `mes` | INTEGER | |
| `ano` | INTEGER | |
| `qtd_pax` | INTEGER | |

Dados de 2024 por equipamento; meses sem operação/paralisados estão como `0`.

---

## Grupo H — Procedure `analise_comparativa_stco`

`sql/38_procedure_analise_comparativa_stco.sql` cria (ou substitui) `analise_comparativa_stco()` em `plpgsql`:

- Declara variáveis (`salario_minimo_ano`, `custo_por_km`, `percentual_tarifa_sm`, `qtd_passagens_compra_um_sm`).
- `DROP TABLE IF EXISTS resultado_analise;` e `CREATE TEMP TABLE resultado_analise(ano INT, salario_minimo_ano NUMERIC(10,2), tarifa_sobre_sm NUMERIC(10,2), custo_operacional_por_km NUMERIC(15,2), qtd_passagens_compra_um_sm NUMERIC(10,2));`
- Loop sobre `SELECT DISTINCT d.ano FROM dados_stco d JOIN tarifa_preco_stco t ON d.ano = t.ano ORDER BY d.ano DESC`.
- Para cada ano: busca salário mínimo (`ORDER BY data_ajuste DESC LIMIT 1`), calcula `passageiros_equivalente / quilometragem_total`, `(tarifa / salário) * 100` e `FLOOR(salário / tarifa)`.
- Insere o resultado na tabela temporária.

> **Por que TEMP?** A tabela `resultado_analise` é **temporária de sessão**. A view `aspectos_economicos` executa `CALL` e, **na mesma conexão psycopg2**, faz o `SELECT` dela. Se fossem conexões diferentes, a tabela não existiria.

---

## Como inspecionar o banco

- **pgAdmin:** http://localhost:25050 (login em [Como executar](03-como-executar.md)); servidor `mobidata-postgres`, bancos `postgres` e `dados_mobilidade`.
- **psql no container:**
  ```bash
  docker compose exec mobidata-postgres psql -U mobidatauser -d dados_mobilidade
  # \dt   (lista tabelas)
  # \d nome_da_tabela   (descreve colunas/chaves)
  ```
- **Via Django shell:**
  ```bash
  docker compose exec mobidata-app python manage.py shell
  # from dashboard.models import FrotaTotal; print(FrotaTotal.objects.count())
  ```

Backup/restauração estão em [Operações](10-operacoes.md).

---

## Checklist ao alterar o schema

1. Editar/criar o `sql/NN_nome.sql` (mantendo o padrão idempotente).
2. Atualizar o modelo correspondente em `dashboard/models.py` (mesmos nomes de coluna/`db_table`).
3. Se a tabela for exibida por um gráfico, criar/ajustar o módulo em `charts_and_data` e o include na view/template.
4. Se precisar exportar CSV, adicionar a chave em `AVAILABLE_MODELS_FOR_EXPORT`.
5. Recarregar: `make load-data` (ou `--only NN_nome.sql` para uma tabela).


