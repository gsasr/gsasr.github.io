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

As capturas desktop e mobile e o vídeo WebM de 15,4 s foram produzidos em Chromium. O vídeo percorre a entrada em português, o caso do Copilot, o bloco de validação, a troca para inglês e os caminhos de contato.

Os resultados de links ficam em [links.json](../evidence/links.json) e os testes das quatro aplicações em [demos.json](../evidence/demos.json).

## Lighthouse

Rodada final local em Lighthouse 13.8.0, com os perfis desktop e mobile simulado. A medição excluiu o domínio do agente de segurança do ambiente, identificado no diagnóstico de rede. Acessibilidade, SEO e boas práticas pontuaram 100 nas seis medições. O CLS foi zero em todas.

| Página | Performance desktop | Performance mobile | LCP desktop / mobile | TBT desktop / mobile |
| --- | ---: | ---: | ---: | ---: |
| Início PT | 100 | 78 | 0,48 s / 0,76 s | 0 ms / 991 ms |
| Início EN | 100 | 77 | 0,44 s / 0,76 s | 0 ms / 1.111 ms |
| Caso do Copilot PT | 95 | 78 | 0,39 s / 1,32 s | 172 ms / 1.029 ms |

As páginas iniciais transferiram cerca de 103 kB cada e o caso do Copilot cerca de 47 kB no servidor de teste. O TBT foi o fator principal na perda de pontuação mobile. Os valores representam a execução de laboratório, com medição de produção pendente. [Dados da rodada](../evidence/performance.json)

## Publicação

O deploy foi preparado para GitHub Pages com validação em GitHub Actions e publicação a partir de `main`. O destino de produção é `https://gsasr.github.io/`. O GitHub CLI retornou HTTP 401, o navegador conectado ficou indisponível e o conector GitHub não expôs a criação de repositório nem a configuração de Pages. A validação pública da vitrine depende da autenticação para essas duas operações. A atualização bilíngue do perfil está no [PR 6](https://github.com/gsasr/gsasr/pull/6), em rascunho até a confirmação das URLs de produção.

O custo incremental da execução e do build foi R$ 0,00. O GitHub Pages escolhido suporta o repositório público no plano gratuito.
