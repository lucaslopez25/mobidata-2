# 08 — Pipeline de Dados

Como os dados vão da fonte bruta até o painel e como **adicionar um novo conjunto de dados** sem quebrar nada.

---

## Visão do fluxo

```
1. FONTE BRUTA           dados_crus/  (PDF dos anuários, KML, CSV)
        │
        │  (ferramenta manual, fora do container: pdfplumber)
        ▼
2. DADOS CURADOS         sql/NN_nome.sql  (CREATE TABLE + TRUNCATE + INSERT)
        │
        │  make load-data  (create_database + load_sql_data)
        ▼
3. BANCO                 dados_mobilidade  (tabelas reais)
        │
        │  ORM (managed=False), via DadosRouter → dados_db
        ▼
4. MODELO                dashboard/models.py
        │
        │  pandas + plotly
        ▼
5. GRÁFICO               dashboard/charts_and_data/<nome>.py → get_<nome>()
        │
        │  home.py monta o context; .to_html(full_html=False, include_plotlyjs=False)
        ▼
6. TELA                  dashboard/templates/sections/<secao>.html  (include no home.html)
        │
        └─(opcional) CSV   AVAILABLE_MODELS_FOR_EXPORT → /exportar_csv/<tipo>/
```

---

## Etapas do carregamento (`make load-data`)

### `create_database`
- Conexão usada: `default` (banco `postgres`).
- Verifica `pg_database` por `dados_mobilidade`; cria se não existir. É **idempotente**.

### `load_sql_data`
- Conexão usada: `dados_db` (banco `dados_mobilidade`).
- Diretório: `$SQL_DIR` (no container, `/sql`) ou `<BASE_DIR>/../sql` (execução local).
- Lista `*.sql` em **ordem alfabética** e executa cada arquivo inteiro.
- Opções úteis:
  ```bash
  # ver o que seria aplicado, sem executar
  docker compose exec mobidata-app python manage.py load_sql_data --dry-run
  # aplicar um único arquivo
  docker compose exec mobidata-app python manage.py load_sql_data --only 37_dados_stco.sql
  ```

> **Ordem importa:** `00_concessionarias.sql` cria a tabela referenciada por FKs em vários outros arquivos. Por isso o prefixo `00` e a ordenação alfabética.

> **Recarga = substituição:** todo arquivo faz `TRUNCATE` antes de inserir. Reexecutar `load-data` **zera e recarrega** cada tabela, não duplica.

---

## Receita: adicionar um novo dataset (exemplo: “passageiros do ferry-boat”)

### Passo 1 — Criar o SQL
Crie `sql/46_historico_passageiros_ferryboat.sql` seguindo o padrão:
```sql
CREATE TABLE IF NOT EXISTS historico_passageiros_ferryboat (
    id SERIAL PRIMARY KEY,
    ano INT,
    mes INT,
    passageiros BIGINT
);

TRUNCATE TABLE historico_passageiros_ferryboat RESTART IDENTITY CASCADE;

INSERT INTO historico_passageiros_ferryboat (ano, mes, passageiros) VALUES
(2024, 1, 123456),
(2024, 2, 130000)
ON CONFLICT DO NOTHING;
```
> Use o próximo prefixo livre (`46_`) e registre a **fonte/procedência** em comentários.

### Passo 2 — Criar/atualizar o modelo
Em `dashboard/models.py`:
```python
class HistoricoPassageirosFerryboat(models.Model):
    id = models.AutoField(primary_key=True)
    ano = models.IntegerField(blank=True, null=True)
    mes = models.IntegerField(blank=True, null=True)
    passageiros = models.BigIntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'historico_passageiros_ferryboat'
```
> `managed=False` é obrigatório. `db_table` deve bater exatamente com o SQL.

### Passo 3 — Criar o módulo de gráfico
Crie `dashboard/charts_and_data/historico_passageiros_ferryboat.py`:
```python
from dashboard.models import HistoricoPassageirosFerryboat

import pandas
import plotly.express as plotxp

def get_historico_passageiros_ferryboat():
    qs = HistoricoPassageirosFerryboat.objects.all().order_by('ano', 'mes')
    if not qs.exists():
        return None
    df = pandas.DataFrame(list(qs.values('ano', 'mes', 'passageiros')))
    df['mes_str'] = df['mes'].apply(lambda x: f"{x:02d}")
    df['periodo'] = df['ano'].astype(str) + '-' + df['mes_str']
    fig = plotxp.line(df, x='periodo', y='passageiros', markers=True,
                      title='Passageiros do Ferry-boat')
    fig.update_layout(xaxis_title='Período (Ano-Mês)', yaxis_title='Passageiros',
                      template='plotly_white')
    return fig
```

### Passo 4 — Registrar no `charts_and_data/__init__.py`
```python
from .historico_passageiros_ferryboat import get_historico_passageiros_ferryboat
```

### Passo 5 — Adicionar ao `home.py`
No `import` de `dashboard.charts_and_data` inclua o nome e, no `context`:
```python
'grafico_historico_passageiros_ferryboat':
    historico_passageiros_ferryboat.get_historico_passageiros_ferryboat().to_html(full_html=False, include_plotlyjs=False),
```

### Passo 6 — Criar a seção e incluí-la no `home.html`
Crie `dashboard/templates/sections/passageiros-ferryboat.html`:
```html
<section id="passageiros-ferryboat" class="py-4">
    <h2>Ferry-boat</h2>
    {% if grafico_historico_passageiros_ferryboat %}
        <div class="grafico">{{ grafico_historico_passageiros_ferryboat|safe }}</div>
    {% else %}
        <div class="alert alert-warning">Nenhum dado disponível.</div>
    {% endif %}
</section>
```
No `home.html`, adicione `{% include 'sections/passageiros-ferryboat.html' %}` e, se quiser, um link no menu lateral (`#passageiros-ferryboat`).

### Passo 7 — (Opcional) Exportação CSV
Em `dashboard/views/exportar_dados_csv.py`, adicione uma entrada:
```python
'ferry_pax': {
    'model': HistoricoPassageirosFerryboat,
    'filename': 'historico_passageiros_ferryboat.csv',
    'fields': ['ano', 'mes', 'passageiros'],
},
```
E, na seção, um botão:
```html
<a href="{% url 'exportar_csv' 'ferry_pax' %}" class="btn btn-outline-success btn-sm">Exportar Dados (CSV)</a>
```

### Passo 8 — Carregar e validar
```bash
make load-data
# abra http://localhost:28000 e confira a nova seção
```
Se algo não aparecer, ver [Solução de problemas](11-solucao-de-problemas.md).

---

## Boas práticas de dados

- **Nunca** edite o banco “à mão” de forma definitiva: registre em `sql/` para que `load-data` reproduza o estado.
- Mantenha a **procedência** (página do anuário/link) em comentário no `.sql`.
- Um arquivo por tabela (ou por objeto), com prefixo numérico que preserve a ordem de dependências (FKs).
- Use `ON CONFLICT DO NOTHING` (ou `DO UPDATE` para upsert) para manter a idempotência.
- Ao acrescentar um novo ano de dados, prefira **adicionar linhas** ao `INSERT` do arquivo existente (não criar um novo arquivo para a mesma tabela), salvo se a fonte exigir estrutura diferente.
- Se criar uma tabela que **não** será exibida no dashboard, ainda assim atualize `models.py` se quiser consultá-la; caso contrário, documente que é “sem modelo”.

---

## Atualização anual (novo anuário)

1. Coloque o PDF novo em `dados_crus/anuarios/`.
2. Extraia as tabelas com `dados_crus/scripts/extract_all_data_from_annuary.py` (ajustando o nome do arquivo).
3. Atualize os `INSERT`s dos `sql/*.sql` correspondentes (acrescente o ano).
4. `make load-data`.
5. Verifique cada seção e os CSVs.
6. Registre a fonte/página nos comentários e, se necessário, nos textos de observação das seções.

Checklist completo em [Manutenção e convenções](12-manutencao-e-convencoes.md).

---

## Solução de problemas no pipeline

| Sintoma | Causa provável | Ação |
|---------|----------------|------|
| `Folder NOT FOUND: /sql` | `SQL_DIR` ausente / volume não montado | Confira `docker-compose.yml` (volume `./sql:/sql:ro`) e a env `SQL_DIR=/sql` |
| `relation "concessionarias" does not exist` | FKs criadas antes da tabela base | Garanta que `00_concessionarias.sql` ordena primeiro |
| Dados duplicados | `INSERT` sem `TRUNCATE`/`ON CONFLICT` | Siga o padrão idempotente |
| Gráfico vazio (alerta amarelo) | tabela sem dados ou função retornando `None` | Rode `load-data` e confira no pgAdmin/psql |
| `dados_mobilidade does not exist` | `create_database` não foi executado | `make load-data` (ele roda `create_database` primeiro) |

