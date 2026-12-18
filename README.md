# mpox · social monitor

Monitor da conversa sobre mpox nas redes sociais brasileiras: volume diário por rede, assuntos, rede de interações no X e publicações de perfis públicos.

Um projeto independente de [Pedro Meirelles](https://www.linkedin.com/in/meirellespedro/) (insightee). Dados de social listening da [Stilingue (Blip)](https://www.stilingue.com.br/), consultados e processados por um agente de IA (Claude) por meio do MCP da Stilingue. Atualização automática duas vezes por dia.

## Estrutura

- `site/` — o site estático publicado (HTML único + `data/observatorio.json`).
- `pipeline/update.py` — recalcula os dados a partir das consultas ao painel.
- `pipeline/classify.py` — regras para exibir só publicações de perfis públicos.
- `RUNBOOK.md` — o roteiro seguido pela atualização automática.

## Privacidade

Só números agregados são publicados. Perfis de pessoas comuns não são identificados, e dados brutos não ficam neste repositório.

## Pesquisa acadêmica

Os dados podem ser compartilhados para pesquisa. Contato: [LinkedIn](https://www.linkedin.com/in/meirellespedro/) ou [X @peumeirelles](https://x.com/peumeirelles).
