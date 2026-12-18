# Instruções para o Claude

- Para atualizar os dados do site, siga `RUNBOOK.md` à risca.
- Este repositório é público: nunca adicione dados brutos (publicações, nomes de usuário de pessoas comuns, `pipeline/in/`) nem IDs de conta ou painel da Stilingue.
- O site é publicado pelo Cloudflare Workers (assets estáticos, ver `wrangler.jsonc`) a cada push na `main`, a partir da pasta `site/`.
- Mudanças de layout ou de texto do site (`site/index.html`) só quando o Pedro pedir.
