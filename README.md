# Gabriel Santa Rosa · Vitrine Central

Portfólio pessoal bilíngue de liderança de RH, People Analytics, automação e IA aplicada. [Vitrine em português](https://gsasr.github.io/) · [Portfolio in English](https://gsasr.github.io/en/)

## Compilar e conferir

O build usa Python 3.12+ e a biblioteca padrão. O resultado estático fica em `dist/`.

```sh
python build.py
python tools/check.py
python tools/check.py --external --report evidence/links.json
python -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Abra [localhost na porta 8000](http://127.0.0.1:8000/). Navegação, conteúdo e idiomas funcionam com JavaScript desabilitado. Em produção, o site usa CSS e mídia locais, sem formulário, analytics, cookies da aplicação ou serviços de inferência.

Os testes de navegador usam Node.js 24 e Chromium.

```sh
npm ci
npx playwright install chromium
npm run verify:browser
npm run verify:lighthouse
```

Defina `CHROME_PATH` para usar uma instalação local de Chrome. O vídeo do Playwright usa seu executável FFmpeg, incluído pela instalação do Chromium. Use `SKIP_VIDEO=1` para executar apenas a validação e as capturas. A variável `PORTFOLIO_ORIGIN=https://gsasr.github.io` direciona os testes e o Lighthouse para o site publicado. Os relatórios e capturas ficam em `evidence/`.

Após o deploy, `python tools/check-production.py` compara os arquivos publicados com o build local e verifica a página 404. Em ambientes onde o Chromium não consegue alcançar o Pages diretamente, `RELAY_PUBLIC_HTTP=1` faz o teste de navegador buscar os arquivos de produção via Node.

## Incluir um projeto

1. Acrescente um registro em `catalog.json`, na ordem editorial. Use um `slug` estável, repositório e demo HTTPS, status, data de conferência, caminhos de documentação e evidências, métricas com fonte e os seis modos de execução.
2. Preencha a redação PT/EN, com os seis blocos do estudo de caso. Use métricas verificadas e identifique os denominadores no rótulo ou na validação do caso. A lista e as páginas são geradas automaticamente.
3. Adicione a captura pública otimizada em `assets/<slug>.webp`. O comando `node tools/prepare-assets.mjs` reproduz o tratamento das capturas registradas, com enquadramento em 960 × 540. Confirme procedência, resolução e descrição alternativa.
4. Para um caso preditivo futuro, inclua métricas do tipo `predictive`, e use o objeto opcional `model` para ligar um gráfico local à tabela acessível, método e documentação. Cada idioma tem título, alternativa textual, colunas, linhas, método e rótulo do link. O campo `documentation` recebe a URL da ficha de modelo e `chart` aponta para `/assets/`. A função `figure` renderiza essa estrutura na Validação.
5. Rode o build, os testes de links e o teste em navegador. O workflow de Pages valida a revisão da `main` antes de publicar.

A pesquisa de partida, o benchmark e a escolha tecnológica estão no [diagnóstico](docs/audit.md). O catálogo também alimenta sitemap, dados estruturados e llms.txt. O índice suplementar descreve as páginas disponíveis.

## Publicar pela conta proprietária

Se o GitHub CLI estiver autenticado no seu terminal e a sessão do agente não puder usar a mesma credencial, execute no diretório do projeto:

```sh
node tools/publish.mjs
```

O comando confere a conta, verifica o destino público, cria o repositório vazio quando necessário, envia o commit de `main`, habilita o GitHub Pages com GitHub Actions e dispara a publicação. Ele interrompe a operação se encontrar conteúdo remoto incompatível. Se o GitHub recusar o envio por falta do escopo `workflow`, conceda-o no terminal com `gh auth refresh --hostname github.com --scopes workflow` e repita o comando.
