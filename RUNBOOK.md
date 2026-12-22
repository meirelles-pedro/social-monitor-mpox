# Roteiro de atualização automática

Este roteiro é seguido pela tarefa agendada do Claude, duas vezes por dia. Cada execução começa do zero, sem memória das anteriores, então tudo o que é preciso está aqui. O painel da Stilingue a usar (conta e universo) vem no texto da própria tarefa, e não fica neste repositório público.

O site é estático (`site/`) e publicado pelo Cloudflare Workers (https://mpox.monitorsocial.workers.dev) a cada push na branch `main`. Atualizar o site = atualizar `site/data/observatorio.json` e fazer push.

## 0. Preparar

1. Anexe e clone o repositório `meirelles-pedro/social-monitor-mpox` com acesso de escrita (push).
2. Crie a pasta de entradas, que nunca vai para o git: `mkdir -p pipeline/in`
3. Defina as datas no horário de Brasília (UTC−3): HOJE, ONTEM e ANTEONTEM.

## 1. Consultar o painel (MCP da Stilingue)

Em **todas** as consultas abaixo use `account_id` e `universe_id` do texto da tarefa e `_save_result_to_file: true`. Depois de cada uma, copie o arquivo salvo para `pipeline/in/` com `cp` (o nome não importa, o script reconhece cada arquivo pelo conteúdo). Se algum resultado vier na própria resposta em vez de arquivo, grave o JSON exatamente como veio em `pipeline/in/` com a ferramenta Write.

**a) Total diário** — `warroom_query`, `path: linechart`, `groups: MPOX`
- `date_range`: do dia 1 do mês atual 00:00 até HOJE 23:59 (ex.: `202612010000:202612182359`).
- Se HOJE for dia 1, 2 ou 3, faça também a mesma consulta para o mês anterior inteiro (o linechart aceita no máximo 30 dias por vez).

**b) Por canal** — `data_chart`, `metricsMetadata: [{"label":"n","operators":["count"]}]`, `grouping: ["postedAt","channel"]`, `datePortion: dayOfMonth`, `filter: {"names":{"value":["MPOX_5050007"]}}`
- Mesmos intervalos de datas da consulta (a).

**c) Assuntos** — uma consulta `data_chart` por assunto, todas com `metricsMetadata: [{"label":"n","operators":["count"]}]`, `grouping: ["postedAt"]`, `datePortion: dayOfMonth`, `date_range: 202611010000:` até HOJE 23:59 e `filter: {"names":{"value":["MPOX_5050007"]},"themes":{"value":["<ID>"]}}`, com cada um destes IDs:

```
MPOX · Vacina e acesso_5897892
MPOX · Carnaval e festas_3805557
MPOX · Casos e mortes_4968251
MPOX · Cobrança e disputa política_6929886
MPOX · Sintomas e transmissão_1695052
MPOX · Covid e pandemia_7557546
MPOX · Celebridades_9704295
MPOX · Tentativa de vacinação (relatos)_2622565
MPOX · Termo varíola dos macacos_3515654
MPOX · Recorte LGBT+ e estigma_9603166
MPOX · Transmissão sexual em debate (é IST?)_7058889
MPOX · Desinformação (como assunto)_6786737
MPOX · Moralização e ofensa_1961293
MPOX · Relato em primeira pessoa_3712636
MPOX · Crianças_4760669
MPOX · Medo e autodiagnóstico_4632651
MPOX · Outras doenças e crises_9514310
MPOX · Conteúdo explicativo_7991915
```

Um assunto sem nenhuma publicação no período simplesmente não aparece no site, e isso não é erro.

**d) Publicações do dia** — `warroom_query`, `path: publicacoes`, `groups: MPOX`, `order_by: shares`, `limit: 15`, `projection: text,username,posted_at,post_url,shares,likes,channel`
- Uma consulta para cada dia: HOJE, ONTEM e ANTEONTEM (`date_range` do dia 00:00 às 23:59).
- Não leia nem reproduza o texto dessas publicações fora do arquivo: o script decide sozinho quais autores são públicos e pode aparecer no site.

## 2. Processar

```
python3 pipeline/update.py
```

A última linha precisa começar com `OK`. Ela mostra o total, o dia de hoje, o pico e quantos assuntos entraram.

## 3. Conferir antes de publicar

Rode e leia o resultado:

```
python3 - <<'PY'
import json; D=json.load(open('site/data/observatorio.json')); S=D['serie']
print('últimos dias:', [(e['d'][5:], e['painel']) for e in S[-5:]])
print('total:', D['kpi']['painel_total'], '| assuntos:', len(D['temas']), '| atualizado:', D['kpi']['atualizado'])
PY
```

Não publique e avise na resposta final se acontecer qualquer um destes:
- a linha `OK` não apareceu ou o script deu erro;
- o total geral **diminuiu** em relação ao commit anterior (`git show HEAD:site/data/observatorio.json`) em mais de 2%;
- algum dia completo (que não seja HOJE) ficou com 0 publicações;
- vieram menos de 12 assuntos.

## 4. Publicar

```
git add site/data/observatorio.json
git commit -m "dados: atualização DD/MM HHh"
git -c push.negotiate=true push origin main
```

Só `site/data/observatorio.json` entra no commit. Nunca adicione `pipeline/in/` nem dados brutos: o repositório é público e eles contêm publicações e nomes de usuário de pessoas comuns.

## 5. Se algo falhar

- **Erro de login/autorização na Stilingue (401, 403, token expirado):** não publique. Termine dizendo que o conector da Stilingue precisa ser reconectado no claude.ai.
- **Erro de push:** tente uma vez mais após `git pull --rebase origin main`. Se falhar de novo, termine relatando o erro.
- Em qualquer falha o site continua no ar com os dados da última atualização bem-sucedida.

## O que não muda nas atualizações automáticas

Os arquivos `site/data/estados.json` (menções por estado), `site/data/rede_tempo.json` (rede ao longo do tempo) e `site/data/blocos.json` (blocos de assuntos) **não** são atualizados por este roteiro. Os dois primeiros têm atualização semanal à parte; não os altere aqui.

A rede de interações no X, os perfis em destaque, a seção "Informe-se bem" e a lista de eventos são mantidos como estão. A rede foi montada com cerca de 51 mil tuítes extraídos um a um e cobre 01/11 a 17/12/2026; atualizá-la é um trabalho à parte, feito sob demanda.
