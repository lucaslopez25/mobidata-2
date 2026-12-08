# 09 — Frontend

O frontend é renderizado no servidor pelo **Django Templates**. O painel é uma página única (`home.html`) com menu lateral e **seções** incluídas por `{% include %}`. Não há build de frontend (sem npm): as bibliotecas são cópias locais em `static/` ou CDN.

---

## Página principal: `home.html`

Estrutura macro:

1. `<head>`: carrega `css/estilo.css`, `css/bootstrap.min.css`, `css/leaflet.css`, `js/alpine.min.js`, `js/bootstrap.bundle.min.js`, `js/leaflet.js`, `plotly-latest.min.js` (CDN) e `{% htmx_script %}` (do `django-htmx`).
2. `<body data-bs-spy="scroll" data-bs-target="#sidebar-nav" data-bs-offset="140">` — habilita **scrollspy** (destaque do item do menu conforme a rolagem).
3. **Navbar** sticky bege (`#E6D4B9`) com logo, link do Observatório (OBMob) e link do GitHub.
4. **Layout** em grid Bootstrap: `<aside>` (menu lateral `#sidebar-nav`, sticky) + `<main>` (conteúdo).
5. O menu lateral tem grupos: *Ônibus Municipal*, *Metrô*, *STEC (Topic)*, *Mobilidade Ativa*, *Indicadores* — cada link é uma âncora (`#secao`).
6. O `<main>` inclui, nesta ordem: `renovacao-da-frota`, `tamanho-da-frota`, `oferta-de-onibus`, `passageiros-stco`, `viagens-e-quilometragem`, `climatizacao-da-frota`, `receitas-e-custos`, `passageiros-metro`, `passageiros-stec`, `bicicletas`, `seguranca-publica`.
7. **Footer** bege com créditos e logos (IFBA, OBMob).

---

## Seções (`templates/sections/*.html`)

Contrato de cada seção:

```html
<section id="<ancora>" class="py-4">
    <h2>Título</h2>
    <div class="row">
        {% if grafico_xxx %}
            <div class="grafico">{{ grafico_xxx|safe }}</div>
            <!-- opcional: botão CSV -->
        {% else %}
            <div class="alert alert-warning">Nenhum dado disponível.</div>
        {% endif %}
    </div>
</section>
```

- `{{ grafico_xxx|safe }}` injeta o HTML do Plotly (string gerada por `.to_html(...)`).
- O `{% if %}` cobre o caso de o contexto não trazer a chave/o gráfico estar vazio.
- Vários arquivos trazem **notas de rodapé** (`OBS.:`) explicando a origem/limitação do dado (ex.: frota operante = média de dias úteis).

### Mapa de seção → chave de contexto → tipo de exportação

| Seção | Chave(s) de contexto | CSV (`exportar_csv`) |
|-------|----------------------|----------------------|
| `renovacao-da-frota` | `grafico_historico_idade_media_da_frota`, `grafico_aquisicoes_onibus_novos_por_ano`, `…novos_por_mes`, `…usados_por_mes` | `fdo_stco_idade_media_frota`, `fdo_stco_veiculos_novos_por_ano`, `fdo_stco_aquisicoes_onibus_por_mes` |
| `tamanho-da-frota` | `grafico_comparativo_frota_operante_frota_total`, `grafico_frota_operante`, `grafico_frota_total` | `fdo_comparativo_frota_stco`, `fdo_stco_frota_operante`, `fdo_stco_frota_total` |
| `oferta-de-onibus` | `grafico_historico_linhas_regulares`, `grafico_comparativo_corredores_de_onibus` | `dop_historico_de_linhas`, `dop_corredores` |
| `passageiros-stco` | `grafico_historico_pax_transportados`, `grafico_demanda_pax_pagamento`, `grafico_demanda_pax_integracao` | `dop_passageiros`, `dop_demanda_pax_pagamento` |
| `viagens-e-quilometragem` | `grafico_historico_km_percorridos` | `dop_quilometragem` |
| `climatizacao-da-frota` | `grafico_climatizacao_frota_total`, `grafico_climatizacao_frota_por_consorcio` | `fdo_stco_ar_condicionado_frota` |
| `receitas-e-custos` | `grafico_receitas_por_concessionaria` | (comentado no template) |
| `passageiros-metro` | `grafico_metro_pax_transportados_por_ano`, `…por_mes` | `metro_pax_transportados_ano`, `metro_pax_transportados_mes` |
| `passageiros-stec` | `grafico_demanda_pax_stec` | `dopstec_demanda_pax_stec` |
| `bicicletas` | (estático + Leaflet) | — |
| `seguranca-publica` | `grafico_assaltos_por_viagem` | `indicador_indice_de_assaltos` |

---

## Gráficos (Plotly)

- A maioria das figuras é convertida com `.to_html(full_html=False, include_plotlyjs=False)` na view; o `plotly-latest.min.js` é carregado **uma vez** no `<head>` do `home.html`.
- **Exceção:** `receitas_por_concessionaria` devolve HTML já pronto com `include_plotlyjs='cdn'` (carrega o Plotly por CDN naquele gráfico). Funciona; é apenas uma inconsistência de estilo.
- Configurações recorrentes: `template="plotly_white"`, `markers=True` em linhas, `barmode="stack"/"group"`, `hovermode="x unified"`, cores de `get_cores_concessionarias()`.

---

## Mapas (Leaflet)

- `sections/bicicletas.html` contém cards (650 bicicletas, 62 estações, 300 km), um `<div id="map1">` e um **iframe** do CICLOMAPA; ao final carrega `{% static 'js/bicis_map.js' %}`.
- `static/js/bicis_map.js` inicializa `map1` (`#map1`, tiles OpenStreetMap) e faz `fetch('/static/geojson/estacoes_bicicletas.geojson')` para desenhar as estações (popup com `name`).
- O script também tenta inicializar `map2` (`ciclovias.geojson`) e `map3` (`infraestrutura_msvb/bicicletarios.geojson`), mas esses `<div>`s estão **comentados** no template → o navegador registrará erro "Map container not found" para `map2`/`map3`. O `map1` (e seu fetch) já foi montado antes, então ele funciona. Ver [Solução de problemas](11-solucao-de-problemas.md).

---

## htmx e Alpine

- `django-htmx` está instalado (`INSTALLED_APPS` + `HtmxMiddleware`); o `home.html` chama `{% htmx_script %}` e `{% load django_htmx %}`. **Não** há uso efetivo de atributos `hx-*` no template atual — a infraestrutura está pronta para uso futuro.
- `alpine.min.js` é carregado em `home.html`, mas não há diretivas `x-data`/`x-on` visíveis nos templates atuais — também preparado para uso futuro.

---

## Estilo (`static/css/estilo.css`)

- Fonte **Inter** (Google Fonts) como `--bs-body-font-family`.
- Fundo do body `#FFF9EF`; navbar/footer `#E6D4B9`.
- `html { scroll-behavior: smooth; scroll-padding-top: 90px; }` — âncoras com rolagem suave e compensação da navbar fixa.
- `.logo-navbar` responsivo (`clamp`).
- `#sidebar-nav .nav-link` e `.active` — item ativo com borda esquerda marrom (`#8b7355`) e fundo translúcido no hover.

---

## Templates legados e estáticos

- `base.html`, `landing.html`, `dash-taxis.html`, `aspectos-economicos.html`: **legados**; estendem `base.html`, que referencia `{% url 'landing' %}`, `{% url 'stco_dados_operacionais' %}` e `{% url 'bicicletas' %}` — nomes **inexistentes** em `urls.py` (ver [Solução de problemas](11-solucao-de-problemas.md)).
- `desambiguacao/desambiguacao.html`: página estática de dois cards (Live vs Painel), sem rota associada.

---

## Convenções de frontend

- Cada seção tem um `id` que corresponde a uma âncora do menu lateral.
- Use `{% if grafico_… %}` + `|safe` + alerta de fallback — é o padrão da casa.
- Nomes de arquivos de seção em `kebab-case` e iguais à âncora.
- Botões de exportação usam `class="btn btn-outline-success btn-sm"` e o ícone `fas fa-download`.
- Para novos textos de observação, use `style="font-size: small; margin-bottom: 0;"`.
- As listas de cores/operadoras devem vir de `get_cores_concessionarias()` para manter a consistência visual.

