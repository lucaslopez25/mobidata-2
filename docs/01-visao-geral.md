# 01 — Visão Geral

O **Mobidata 2** é uma plataforma de dados abertos que reúne, organiza e visualiza o histórico da mobilidade urbana de **Salvador-BA**. O produto principal é um **painel web (dashboard)** com gráficos interativos gerados a partir de bases históricas de transporte, além de permitir o **download dos dados em CSV**.

O projeto é uma aplicação **Django** servida em container Docker, apoiada por um **PostgreSQL** e por um **pgAdmin** para inspeção do banco.

---

## Objetivo

Transformar dados dispersos em anuários, planilhas e portais públicos em uma base única, consultável e visual, acessível a cidadãos, pesquisadores e gestores públicos.

---

## Domínios de dados cobertos

O dashboard é organizado nas seguintes áreas (as mesmas do menu lateral de `home.html`):

| Domínio | O que apresenta |
|---------|-----------------|
| **Ônibus Municipal (STCO)** | Idade e renovação da frota, tamanho da frota (operante e total), oferta de linhas e ônibus, passageiros, oferta de viagens e quilometragem, climatização da frota, receitas e custos |
| **Metrô** | Histórico de passageiros transportados (anual e mensal) |
| **STEC** | Histórico de passageiros do Sistema de Transporte Especial Complementar |
| **Mobilidade Ativa** | Mapa da rede cicloviária e estações de bicicleta |
| **Indicadores** | Segurança pública e mobilidade (índice de assaltos por viagem) |
| **Táxis** | Frota, combustível, idade média, modelos (rota legada `/dados_taxis`) |
| **Aspectos Econômicos** | Indicadores financeiros do STCO, salário mínimo, tarifa (rota legada `/aspectos_economicos`) |

---

## Glossário de siglas

| Sigla | Significado |
|-------|-------------|
| **STCO** | Sistema de Transporte Coletivo por Ônibus (municipal). Agrega os consórcios SPE1 + SPE2 + SPE3 |
| **STEC** | Sistema de Transporte Especial Complementar (as antigas "lotações"/tópicos) |
| **BRT** | Bus Rapid Transit (corredores de ônibus de alta capacidade) |
| **SPE1** | Consórcio **Integra Salvador Norte** (também aparece como `SPE1`) |
| **SPE2** | Consórcio **OT Trans** |
| **SPE3** | Consórcio **Plataforma** |
| **BRT1** | Operadora/identificador do BRT no banco |
| **STCO / TOTL** | Linhas "totalizadoras" usadas em agregações: `STCO` = total das concessionárias; `TOTL` = total geral (STCO + BRT + STEC) |
| **Passageiro equivalente** | Passageiro ponderado pelo valor da tarifa/desconto/isenção, relativo à tarifa predominante |
| **Frota operante** | Média dos ônibus que circulam em dias úteis |
| **Frota total** | Todos os ônibus cadastrados pelos consórcios na SEMOB |
| **SEMOB** | Secretaria Municipal de Mobilidade de Salvador |
| **CICLOMAPA** | Plataforma colaborativa de mapeamento cicloviário (UCB/ITDP) |

A paleta de cores oficial por operadora está em `dashboard/utils.py` (`get_cores_concessionarias`): `SPE1` azul, `SPE2` verde, `SPE3` amarelo, `BRT1` azul-escuro, `STEC` laranja, `STCO` cinza, `TOTL` cinza-escuro.

---

## Fontes dos dados

- **Anuários de Transportes Urbanos de Salvador** (PDFs de 2016 a 2025) — em `dados_crus/anuarios/`.
- **Portal Salvador Dados / Salvador Vai de Bike / CICLOMAPA** — mapas cicloviários e infraestrutura (KML/GeoJSON).
- **Portais de transparência e balanços das concessionárias** — indicadores financeiros.
- **Bike Itaú / TemBici** — números de estações e bicicletas de aluguel.

A procedência detalhada (página do anuário, data de acesso, link) está registrada **dentro dos próprios arquivos SQL** (comentários) e em `dados_crus/ciclovias_ciclofaxias/fonte.txt`.

---

## Tecnologias

- **Backend / Dashboard:** Python, Django, Pandas, Plotly.
- **Banco de dados:** PostgreSQL 17, pgAdmin 4.
- **Infraestrutura:** Docker e Docker Compose.
- **Frontend:** Bootstrap 5, htmx (`django-htmx`), Leaflet (mapas), Alpine.js (presente em `static/js`, carregado em `home.html`).

Consulte as versões exatas em `requirements.txt` (ver observação sobre codificação em [Solução de problemas](11-solucao-de-problemas.md)).

---

## O que este projeto NÃO é

- Não é um sistema transacional em tempo real (é um painel **histórico**).
- Não faz coleta automática de dados: a ingestão é feita por **scripts SQL curados** e scripts manuais de extração de PDF.
- O schema de dados **não é gerenciado pelas migrations do Django** — é criado por SQL puro (ver [Banco de dados](07-banco-de-dados.md)).
