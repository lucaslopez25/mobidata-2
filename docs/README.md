# Documentação do Mobidata 2

Esta pasta concentra toda a documentação técnica e operacional do **Mobidata 2**, a plataforma de dados abertos para análise histórica da mobilidade urbana de Salvador-BA.

O objetivo desta documentação é permitir que **qualquer pessoa** (desenvolvedor, analista de dados, estagiário ou responsável por infraestrutura) consiga entender, executar, manter e evoluir o projeto **sem depender de conhecimento tácito**. Tudo o que está descrito aqui foi verificado contra o código-fonte do repositório.

---

## Como navegar

Comece pelo **[README principal do repositório](../README.md)** para subir o projeto em poucos minutos. Depois use os documentos abaixo conforme a sua necessidade.

| # | Documento | Para quem / quando ler |
|---|-----------|------------------------|
| 01 | [Visão geral](01-visao-geral.md) | Entender o que o projeto faz, os domínios de dados e o glossário (STCO, STEC, BRT, SPE1-3…) |
| 02 | [Arquitetura](02-arquitetura.md) | Entender como as peças se conectam: containers, dois bancos, pipeline de dados e ciclo de uma requisição |
| 03 | [Como executar](03-como-executar.md) | Subir o ambiente do zero, carregar dados e verificar que tudo funciona |
| 04 | [Estrutura do projeto](04-estrutura-do-projeto.md) | Mapa comentado de todas as pastas e arquivos |
| 05 | [Referência de arquivos](05-referencia-de-arquivos.md) | Consultar **o que é cada arquivo** e para que serve |
| 06 | [Referência de código](06-referencia-de-codigo.md) | Consultar **cada módulo, classe e função** (assinatura, parâmetros, retorno, efeitos) |
| 07 | [Banco de dados](07-banco-de-dados.md) | Schema tabela por tabela, procedure armazenada e convenções SQL |
| 08 | [Pipeline de dados](08-pipeline-de-dados.md) | Como os dados entram e como **adicionar um novo dataset** do início ao fim |
| 09 | [Frontend](09-frontend.md) | Templates, seções, plotly, Leaflet, htmx, Bootstrap e assets estáticos |
| 10 | [Operações](10-operacoes.md) | Runbook do dia a dia: migrations, backup/restore, logs, rebuild, reset |
| 11 | [Solução de problemas](11-solucao-de-problemas.md) | Sintoma → diagnóstico → correção |
| 12 | [Manutenção e convenções](12-manutencao-e-convencoes.md) | Convenções de código/dados, checklist anual e definição de pronto |
| 13 | [Contribuição](13-contribuicao.md) | Fluxo de trabalho para propor e revisar mudanças |

---

## Trilhas de leitura sugeridas

- **Desenvolvedor novo no projeto**
  01 → 02 → 03 → 04 → 05 → 06 → 09
- **Pessoa responsável por dados / anuários**
  01 → 07 → 08 → 12 → (e depois 06 para entender as consultas)
- **Pessoa de infraestrutura / DevOps**
  02 → 03 → 10 → 11
- **Revisão de código / contribuição**
  04 → 06 → 12 → 13

---

## Convenções desta documentação

- **Idioma:** português (pt-BR), alinhado ao README, aos comentários do código e à interface.
- **Caminhos:** sempre relativos à raiz do repositório (`mobidata-2/`).
- **Identificadores:** nomes de arquivos, funções, tabelas e variáveis aparecem em `code` exatamente como no código (mesmo quando estão em inglês).
- **Fonte da verdade:** em caso de divergência entre esta documentação e o código, **o código é a verdade**. Divergências conhecidas estão listadas em [Solução de problemas](11-solucao-de-problemas.md) e marcadas com a observação “Discrepância documentada”.

---

## Aviso sobre o estado do projeto

O projeto está configurado para **ambiente de desenvolvimento** (ex.: `DEBUG = True`, `SECRET_KEY` fixa, credenciais do banco no `docker-compose.yml`). Antes de qualquer uso em produção, leia a seção de segurança em [Arquitetura](02-arquitetura.md#postura-de-segurança) e [Operações](10-operacoes.md).

---

> Esta documentação não altera o comportamento do projeto. Ela descreve o código existente tal como ele está.
