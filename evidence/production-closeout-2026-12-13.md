# Produção da Vitrine · 13/12/2026

Este registro complementa os relatórios históricos desta pasta. A revisão de conteúdo verificada é [a064f898](https://github.com/gsasr/gsasr.github.io/commit/a064f898dd8eab5c22cec4367d57c86318628033), com [validação e deploy bem-sucedidos](https://github.com/gsasr/gsasr.github.io/actions/runs/49133762112).

## Verificação pós-deploy

- Às 16:26:45 UTC, as 22 páginas públicas retornaram HTTP 200 sem login. Cada corpo HTML coincidiu byte por byte com o build independente da revisão acima. Em relação à revisão original de P1, só os dois HTMLs iniciais mudaram; os vinte estudos de caso em PT/EN mantiveram os hashes anteriores.
- As duas páginas iniciais apresentaram cinco jornadas, com People Analytics AI Copilot na primeira posição, além do catálogo completo de dez casos. Os pares de links para demo e código corresponderam ao catálogo. As chamadas institucionais aparecem somente nos quatro casos autorizados: Copilot e Nora para [Projetos ValoraLab](https://valoralab.com.br/projetos#matriz), Workforce e Simulador para [CHRO Amplificado](https://valoralab.com.br/chro-amplificado).
- Às 16:28:08 UTC, o teste existente de navegador terminou com 66 de 66 verificações: 22 rotas em desktop (1440 px), 22 em mobile emulado (390 px) e 22 em mobile estreito emulado (320 px). Chromium 158.0.8127.0, sessões novas sem login, renderizando respostas públicas do Pages. Os 66 atalhos de teclado passaram; zero violações do axe, erros/avisos de console ou requisições externas. O teste automatizado de contraste ficou inconclusivo nas 66 verificações; não é certificação de acessibilidade nem teste em celular físico.

| Rota PT / EN (mesmo slug) | SHA-256 PT (prefixo) | SHA-256 EN (prefixo) |
|---|---|---|
| Início: / e /en/ | ae062480fa10 | bb0b87040ee8 |
| continuous-quality-pipeline | 4a6f33152723 | 144a7facc280 |
| digital-presence-audit-agent | 960164e05531 | 3c996b15c849 |
| dio-lab-nora-nr1 | c9440fa282ae | b9a94b3edd63 |
| hr-onboarding-agent | 0bbb77319f24 | 75c9e8ce8557 |
| hr-workflow-automation-lab | c09adda64196 | 2c38ff6a781f |
| human-capital-business-simulator | 84e1cc3e7cda | 13a40b9ef375 |
| people-analytics-ai-copilot | 9e08a5fd581d | 7169cad92caa |
| structured-interview-intelligence-lab | 7867ff3c128d | acfcdfaa8737 |
| voice-intake-lab | 5b3761e8c471 | 36bfff605f69 |
| workforce-planning-forecasting-lab | 2e86fac3b264 | 67e2d6e29d81 |

As rotas de casos usam /projetos/ no português e /en/projects/ no inglês. Para repetir, faça checkout do SHA citado, execute `python build.py` e `python tools/check-production.py`. Com as dependências e o Chromium instalados, execute `PORTFOLIO_ORIGIN=https://gsasr.github.io SKIP_VIDEO=1 npm run verify:browser`.

## Rodada do Continuous Quality Pipeline

A [rodada de 13/12/2026, 16:22:40 UTC](https://github.com/gsasr/continuous-quality-pipeline/actions/runs/49133511620), executada após [a correção do Simulador](https://github.com/gsasr/human-capital-business-simulator/commit/2cd6f9a5afde34921de6820b15b936d38975ac73), registrou **144 aprovadas, 0 falhas, 0 indisponíveis e 0 não executadas** entre 10 projetos. As duas verificações que falharam na [rodada anterior](https://github.com/gsasr/continuous-quality-pipeline/actions/runs/48992930140) passaram sem alterações no pipeline: em 390 × 844 a largura de rolagem foi 390 px, os indicadores foram recalculados e o CSV incluiu a base e o plano do cenário atualizado. A Vitrine exibe o resultado datado em PT/EN. Essa contagem é diferente das 66 verificações pós-deploy acima.
