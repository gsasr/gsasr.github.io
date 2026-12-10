# Auditoria inicial e decisão de arquitetura

10 de dezembro de 2026. Escopo restrito a fontes públicas.

## Diagnóstico

A raiz [gsasr.github.io](https://gsasr.github.io/) retornou HTTP 404, assim como a consulta pública ao repositório homônimo. A consulta anônima não revela se o nome está reservado. As quatro demos abaixo retornaram HTTP 200. O [perfil público](https://github.com/gsasr) apresenta liderança de RH, ValoraLab e IA aplicada, com banner próprio, conteúdo bilíngue e transparência sobre o modo de execução. No recorte observado, faltavam um destino central e destaque para o Copilot. Os fixados visíveis eram Onboarding, DIO Agent na Prática, Nora e Voice.

O título e a descrição públicos do LinkedIn confirmam a associação de Gabriel à ValoraLab e a atuação sênior em liderança de RH. A síntese da vitrine usa esses elementos e a função de fundador indicada no GitHub. [LinkedIn público](https://www.linkedin.com/in/gabrielsantarosa/)

| Aplicação | Primeira impressão e evidência | Atrito de navegação |
| --- | --- | --- |
| [Copilot](https://gsasr.github.io/people-analytics-ai-copilot/) | Painel executivo, exploração, consultas e simulação. Avaliação compara regras e classificação local. | O painel exige entender recorte e abas. A página do GitHub em cache indicou repositório vazio, mas a árvore e os arquivos públicos responderam. |
| [Onboarding](https://gsasr.github.io/hr-onboarding-agent/) | Cenários de entrada completa, incompleta e conflito. Diagrama, contrato e gravação. | A demo usa “Onboarding Lab”, enquanto o repositório usa “HR Onboarding Agent”. O nome Agent pode induzir expectativa de inferência. |
| [Nora](https://gsasr.github.io/dio-lab-nora-nr1/) | Perguntas sobre NR-1, fontes, recusa e exemplos de referência. | Resultados históricos e a avaliação da demo são conjuntos diferentes. O visitante precisa entender que a demonstração tem escopo editorial fechado. |
| [Voice](https://gsasr.github.io/voice-intake-lab/) | Áudio, transcrição, edição, revisão e exportação. Vídeo e relatório local. | Termos como JSON Schema aparecem cedo. Áudio e texto podem sugerir transcrição ao vivo durante o percurso público. |

Cada demo tem ponto de entrada próprio e níveis distintos de navegação, terminologia e identidade. A vitrine resolve isso com ordem editorial, problema de negócio, modos de execução, fontes, limitações e retorno à lista em todas as páginas de caso. Os estudos nos dois idiomas permitem compreender os projetos mesmo quando a demo usa português.

Os quatro READMEs, relatórios, capturas e vídeos foram conferidos. O vídeo do Copilot mostra consulta e evidência, o de Onboarding percorre os estados do checklist, Nora mostra busca e uma resposta fundamentada, e Voice mostra transcrição de referência, rascunho e confirmação. Os arquivos públicos foram decodificados em Chromium. Os vídeos têm, respectivamente, 37,92 s, 6,07 s, 7,76 s e 11,16 s.

A direção visual reaproveita azul-marinho, textura geométrica e acento verde do banner pessoal, com composição própria e imagens das quatro aplicações. A ValoraLab aparece pelo nome e como destino da jornada comercial. [Identidade pública do GitHub](https://github.com/gsasr)

| Visitante | Pergunta inicial | Caminho na vitrine |
| --- | --- | --- |
| CEO | Como a atuação em pessoas se conecta à execução, ao crescimento e à margem? | Identidade executiva, ação primária para ValoraLab e caso de People Analytics. |
| Recrutador executivo | Quem é Gabriel e como conversar? | Nome, função, síntese profissional e LinkedIn já no início. |
| Profissional de RH | Qual cenário se aproxima do meu trabalho e posso experimentá-lo? | Descrições em linguagem de negócio e demos de livre acesso. |
| Avaliador técnico | Posso inspecionar código, replicação e limites? | Código, relatório, evidência visual e modo de execução no mesmo caso. |

A Fase 5 dá contexto e ações nos primeiros 30 segundos, coloca o Copilot primeiro, mantém PT/EN por URL, identifica o tipo de validação e disponibiliza as quatro rotas de evidência. Uma evolução futura pode harmonizar nomes, controles e alternância de idioma nos aplicativos originais. A ordem de fixação recomendada começa por Copilot, Onboarding, Nora e Voice, com a vitrine e o DIO Agent na Prática nos espaços seguintes.

## Benchmark público

Inspeção editorial das páginas públicas e renderização de primeira dobra em Chromium a 390 px. Os cinco documentos responderam HTTP 200 e couberam na largura testada. O teste carregou recursos da própria origem e manteve JavaScript desativado, o que deixou alguns estilos e imagens externas ausentes em Insight222 e David Green. A leitura desses dois casos se apoia na estrutura e na hierarquia editorial. Os caminhos de conversão são chamadas observáveis, sem acesso a dados de conversão.

| Referência | Posicionamento, visual e narrativa | Projetos, mobile e conversão | Aplicação |
| --- | --- | --- | --- |
| [Andrej Karpathy](https://karpathy.ai/) | Trajetória executiva em IA e autoria técnica em cronologia simples. | Projetos com links diretos. A extensão da página aumenta a rolagem e a conversão é principalmente para trabalhos e perfis. | Deixar a autoria e as provas acessíveis sem exigir que o visitante leia a trajetória inteira. |
| [Jonathan Ferrar e Insight222](https://www.insight222.com/about-insight222) | Autoridade executiva em RH, transformação digital e People Analytics. | Perfis institucionais e credenciais em blocos. A narrativa comercial depende do contexto do negócio. | Apresentar a função executiva primeiro e reduzir a biografia a fatos públicos. |
| [David Green](https://www.davidrgreen.com/services) | Especialização clara em People Analytics com linguagem de serviço. | Pouca fricção para ler serviços e achar canal de contato. Menor ênfase em artefatos executáveis. | Dar destino comercial explícito sem formulário. |
| [Simon Willison](https://simonwillison.net/) | Editor independente com experimentos e ferramentas navegáveis. | Arquivo textual denso, legível em coluna e com provas interligadas. Newsletter e ferramentas têm destinos claros. | Dar links diretos ao relatório, demo e vídeo perto de cada resultado. |
| [swyx](https://swyx.io/about) | Founder e investidor com narrativa pessoal e organização editorial. | Seções e links por interesse funcionam em coluna. Há destinos específicos para patrocínio e investimentos. | Criar caminhos separados para negócios, carreira e colaboração. |

## Arquitetura

- **GitHub Pages** hospeda repositório público gratuitamente, fornece HTTPS, URL estável e automação com GitHub Actions. É a infraestrutura escolhida. [Disponibilidade e limites](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
- **Desenvolvimento estático direto** gera HTML semântico PT/EN com Python padrão, catálogo JSON, CSS local e mídia da própria origem. Facilita exportar o site, controlar a identidade, manter metadados, testar sem rede e acrescentar componentes sem runtime de produção.
- **Lovable** oferece plano gratuito com créditos e integração GitHub para versionamento. A vitrine tem fluxos editoriais simples e precisa de HTML rastreável e testes reproduzíveis. A geração direta dá controle desses requisitos e dispensa uso de créditos e sincronização entre serviços. [Créditos](https://docs.lovable.dev/introduction/credits-and-usage) · [Integração](https://docs.lovable.dev/integrations/github)
- **llms.txt** é um índice textual complementar gerado do mesmo catálogo. A proposta é voluntária. Descoberta se apoia em HTML, sitemap, links, URLs canônicas, alternâncias de idioma e Schema.org. [Proposta llms.txt](https://llmstxt.org/)
