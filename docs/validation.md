# Validação da Vitrine Central

## Build e comportamento

- O build gera 10 páginas HTML em português e inglês, além de 404, sitemap, robots.txt e llms.txt. Os testes conferem catálogo, ordem de projetos, links internos, arquivos, fragmentos, URLs canônicas, alternâncias PT/EN, Open Graph e Schema.org.
- Uma entrada de teste em diretório temporário mais uma imagem gerou 12 páginas e passou pelas mesmas verificações. Os templates e o catálogo de produção ficaram intactos durante esse ensaio.
- Playwright em Chromium 159 executou as 10 rotas em 1440, 390 e 320 px. Verificou navegação entre idiomas, retorno aos projetos, foco do atalho de teclado, ausência de rolagem horizontal, avisos ou erros de console, formulários, cookies e uso de armazenamento local ou de sessão. As rotas de navegação também passaram com JavaScript desabilitado.
- A sessão de teste reproduziu os arquivos do build por interceptação da origem local. Esse método isolou a injeção de tráfego do Kaspersky observada no Chrome do Windows. A aplicação gerada manteve todos os recursos na própria origem. As verificações HTTP públicas foram executadas em separado.
- Axe retornou zero violações nos 30 ensaios. O contraste sobre gradientes exigiu inspeção complementar. Os pares principais da paleta passaram nas comparações manuais, incluindo texto principal sobre a base clara do hero (8,87:1), texto secundário (7,65:1), texto azul-claro (5,47:1) e texto do botão principal (11,91:1). A verificação cobre os pares indicados e as rotas em Chromium emulado.
- Os 31 links externos responderam com HTTP 200 ou 206 ao teste com Range. Os quatro demos também responderam com HTTP 200 em abertura integral. As capturas e vídeos dos projetos vieram de seus repositórios públicos.
- O teste funcional das quatro demos passou em desktop e mobile emulado, com HTTP intermediado pelo Node para obter os arquivos públicos. Foram exercitados o ranking de turnover, o checklist de onboarding, a resposta de referência da Nora e a confirmação de registro no Voice.
- As métricas editoriais de cada caso foram transcritas do relatório ou dos testes públicos associados. Roteamento determinístico, avaliação exploratória de modelos e dados sintéticos têm rótulos e limitações explícitos.

## Evidências da vitrine

As capturas desktop e mobile foram produzidas em Chromium. O vídeo WebM da versão pública tem 16,2 s e percorre a entrada em português, o caso do Copilot, o bloco de validação, a troca para inglês e os caminhos de contato.

Os resultados de links ficam em [links.json](../evidence/links.json) e os testes das quatro aplicações em [demos.json](../evidence/demos.json).

## Lighthouse

Rodada final local em Lighthouse 13.8.0, com os perfis desktop e mobile simulado. A medição excluiu o domínio do agente de segurança do ambiente, identificado no diagnóstico de rede. Acessibilidade, SEO e boas práticas pontuaram 100 nas seis medições. O CLS foi zero em todas.

| Página | Performance desktop | Performance mobile | LCP desktop / mobile | TBT desktop / mobile |
| --- | ---: | ---: | ---: | ---: |
| Início PT | 100 | 78 | 0,48 s / 0,76 s | 0 ms / 991 ms |
| Início EN | 100 | 77 | 0,44 s / 0,76 s | 0 ms / 1.111 ms |
| Caso do Copilot PT | 95 | 78 | 0,39 s / 1,32 s | 172 ms / 1.029 ms |

As páginas iniciais transferiram cerca de 103 kB cada e o caso do Copilot cerca de 47 kB no servidor de teste. O TBT foi o fator principal na perda de pontuação mobile. Os valores são da execução de laboratório. [Dados da rodada](../evidence/performance.json)

### Medição em produção

Lighthouse 13.8.0 acessou o GitHub Pages diretamente, com seis medições em desktop e mobile simulado. Acessibilidade, SEO e boas práticas pontuaram 100 em todas. O CLS foi zero nas seis medições.

| Página | Performance desktop | Performance mobile | LCP desktop / mobile | TBT desktop / mobile |
| --- | ---: | ---: | ---: | ---: |
| Início PT | 100 | 96 | 0,30 s / 0,98 s | 0 ms / 234 ms |
| Início EN | 100 | 100 | 0,28 s / 0,91 s | 0 ms / 9 ms |
| Caso do Copilot PT | 100 | 99 | 0,30 s / 1,06 s | 0 ms / 116 ms |

As páginas iniciais transferiram aproximadamente 87 kB e o caso do Copilot 33 kB. A série é um ensaio de laboratório sobre a URL pública e não inclui dados de usuários em campo. [Dados da rodada pública](../evidence/production-performance.json)

## Publicação

O GitHub Pages publicou a revisão `6298c45dfac6bb8f16fa1514cf488950ccbb5261` em [português](https://gsasr.github.io/) e [inglês](https://gsasr.github.io/en/). O repositório público usa GitHub Actions com publicação a partir de `main`. O terminal autenticado de Gabriel criou o repositório, enviou o commit e mudou a fonte inicial de Pages por branch para GitHub Actions. [Repositório](https://github.com/gsasr/gsasr.github.io) · [Execução de deploy](https://github.com/gsasr/gsasr.github.io/actions/runs/48626928566)

O teste HTTPS comparou o conteúdo de 21 arquivos do Pages com o build local e verificou a resposta 404 personalizada. O Playwright passou nas 30 combinações de rota e viewport com acesso direto à URL pública. O vídeo foi gravado em outra rodada, com os arquivos do Pages obtidos por requisições Node. [HTTP e hashes](../evidence/production-http.json) · [Testes de navegador](../evidence/production-browser.json)

O [PR 6 do perfil](https://github.com/gsasr/gsasr/pull/6) foi integrado no commit `9083dc41fa93fbe0a6c9a671bc748f1006607d3d`. A leitura do README público em `main` confirmou as URLs PT e EN e a primeira posição do Copilot nas duas tabelas.

O histórico local inclui o relatório de produção, as rotinas para repetir a validação e o tratamento da configuração inicial de Pages por branch no comando de publicação. A integração GitHub respondeu HTTP 403 ao criar uma branch no repositório recém-publicado. A aplicação pública corresponde à revisão de deploy indicada acima.

O custo incremental da execução e do build foi R$ 0,00. O GitHub Pages escolhido suporta o repositório público no plano gratuito.
