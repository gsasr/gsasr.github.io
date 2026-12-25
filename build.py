"""Generate the bilingual, script-free portfolio with Python's standard library."""
import argparse
import json
import shutil
from datetime import date, datetime
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as XML

ROOT = Path(__file__).resolve().parent
SITE = "https://gsasr.github.io"
LANG = {"pt": "pt-BR", "en": "en"}
PERSON = "Gabriel Santa Rosa"
ROLE = "HR Executive, ValoraLab Founder & Applied AI Builder"
GITHUB = "https://github.com/gsasr"
LINKEDIN = "https://www.linkedin.com/in/gabrielsantarosa/"
VALORA = "https://valoralab.com.br/"
SKILLS = {
    "agents": ("Agentes inteligentes", "Intelligent agents"),
    "generative": ("IA generativa", "Generative AI"),
    "retrieval": ("Recuperação de conhecimento", "Knowledge retrieval"),
    "multimodal": ("Multimodalidade", "Multimodal AI"),
    "analytics": ("People Analytics", "People Analytics"),
    "data": ("Engenharia de dados", "Data engineering"),
    "automation": ("Automação", "Automation"),
    "governance": ("Governança de IA", "AI governance"),
    "ml": ("Machine Learning", "Machine Learning"),
}
TEXT = {
    "pt": {
        "skip": "Pular para o conteúdo", "projects": "Projetos", "skills": "Competências",
        "about": "Sobre", "contact": "Contato", "language": "Idioma", "nav": "Principal",
        "heading": "Estratégia de pessoas.\nIA aplicada a negócios.",
        "intro": "Conecto decisões de capital humano à eficiência, ao crescimento e à margem. Construo e avalio aplicações de IA para problemas reais, com evidência e responsabilidade humana.",
        "business": "Conheça a ValoraLab", "browse": "Explore os projetos", "portfolio": "Portfólio autoral",
        "work": "Projetos de RH e IA aplicada", "case": "Ler estudo de caso", "demo": "Abrir demonstração",
        "code": "Código público", "report": "Relatório e testes", "architecture": "Arquitetura",
        "desktop": "Captura desktop", "mobile": "Captura mobile", "video": "Vídeo da aplicação",
        "back": "Voltar às jornadas", "execution": "Como a aplicação executa", "evidence": "Evidências",
        "metrics": "Resultados de testes internos", "checked": "Links e documentação conferidos em",
        "next": "Próximo estudo de caso", "demonstrated": "Documentado", "planned": "Planejado",
        "skillsTitle": "Mapa de competências", "skillsDescription": "As competências abrangem as demonstrações e os testes locais. Cada estudo informa o que roda no navegador e o que exige execução separada.",
        "aboutTitle": "Gabriel Santa Rosa", "aboutDescription": "Meu trabalho em RH conecta liderança, planejamento da força de trabalho e desempenho organizacional. Neste portfólio, construo modelos e aplicações para testar escolhas de gestão. Documento as premissas, os erros encontrados e os motivos para avançar ou interromper um experimento.",
        "contactTitle": "Vamos conversar", "businessLabel": "Soluções empresariais", "execLabel": "Oportunidades executivas", "techLabel": "Colaboração técnica",
        "businessDesc": "Estratégia de pessoas e execução para empresas.", "execDesc": "Liderança de RH, posições de CHRO e Direção de RH.", "techDesc": "Experimentos, código aberto e avaliação de IA aplicada.",
        "footer": "Portfólio pessoal de Gabriel Santa Rosa. Os laboratórios são independentes da ValoraLab e usam dados fictícios ou fontes públicas.",
        "caseLabels": ("Problema", "Abordagem", "Solução", "Validação", "Aprendizados", "Limitações"),
        "executionLabels": ("Uso de modelos", "Processamento determinístico", "Dados e fontes", "Material pré-processado", "Execução pública", "Execução local opcional"),
        "metricKinds": {"deterministic": "Teste determinístico", "inference": "Experimento com modelo", "predictive": "Validação preditiva"},
        "title": "Gabriel Santa Rosa | Liderança de RH e IA aplicada",
        "description": "Portfólio bilíngue de Gabriel Santa Rosa, executivo de RH e fundador da ValoraLab. Demonstrações, código e avaliações de aplicações autorais de IA e People Analytics.",
    },
    "en": {
        "skip": "Skip to content", "projects": "Projects", "skills": "Capabilities",
        "about": "About", "contact": "Contact", "language": "Language", "nav": "Main",
        "heading": "People strategy.\nAI applied to business.",
        "intro": "I connect human capital decisions to efficiency, growth and margin. I build and evaluate AI applications for real problems, with evidence and human accountability.",
        "business": "Explore ValoraLab", "browse": "Explore projects", "portfolio": "Independent portfolio",
        "work": "HR and applied AI projects", "case": "Read case study", "demo": "Launch demo",
        "code": "Public code", "report": "Evaluation and tests", "architecture": "Architecture",
        "desktop": "Desktop screenshot", "mobile": "Mobile screenshot", "video": "Application video",
        "back": "Back to journeys", "execution": "How it runs", "evidence": "Evidence",
        "metrics": "Internal test results", "checked": "Links and documentation checked on",
        "next": "Next case study", "demonstrated": "Documented", "planned": "Planned",
        "skillsTitle": "Capability map", "skillsDescription": "These skills cover browser demos and local tests. Each case distinguishes browser features from separately run experiments.",
        "aboutTitle": "Gabriel Santa Rosa", "aboutDescription": "My HR work connects leadership, workforce planning and organizational performance. In this portfolio, I build models and applications to test management decisions. I document assumptions, errors and the reasons to proceed or stop.",
        "contactTitle": "Let’s talk", "businessLabel": "Business solutions", "execLabel": "Executive opportunities", "techLabel": "Technical collaboration",
        "businessDesc": "People strategy and execution for businesses.", "execDesc": "HR leadership, CHRO and HR Director opportunities.", "techDesc": "Experiments, open code and applied AI evaluation.",
        "footer": "Gabriel Santa Rosa’s personal portfolio. These labs are independent of ValoraLab and use synthetic data or public sources.",
        "caseLabels": ("Problem", "Approach", "Solution", "Validation", "Lessons", "Limitations"),
        "executionLabels": ("Model use", "Deterministic processing", "Data and sources", "Pre-processed material", "Public execution", "Optional local execution"),
        "metricKinds": {"deterministic": "Deterministic test", "inference": "Model experiment", "predictive": "Predictive validation"},
        "title": "Gabriel Santa Rosa | HR Leadership and Applied AI",
        "description": "Explore Gabriel Santa Rosa’s bilingual portfolio. Independent AI and People Analytics applications with demos, public code and evaluation evidence.",
    },
}
CASE_FIELDS = ("problem", "approach", "solution", "validation", "learning", "limitations")
EXECUTIVE_FIELDS = ("decision", "test", "evidence", "gate")
EVIDENCE_FIELDS = ("report", "architecture", "desktop", "mobile", "video")


def load_catalog():
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    seen = set()
    for project in catalog["projects"]:
        slug = project["slug"]
        assert slug and all(c in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in slug), slug
        assert slug not in seen, slug
        seen.add(slug)
        assert project["status"] == "published" and project["name"].strip(), slug
        date.fromisoformat(project["lastValidated"])
        assert all(urlsplit(project[key]).scheme == "https" and urlsplit(project[key]).hostname
                   for key in ("repository", "demo")), slug
        for key in EVIDENCE_FIELDS:
            value = project["evidence"].get(key)
            if key != "report" and not value and project.get("cover_label"):
                continue
            assert value and not value.startswith("/") and ".." not in value.split("/"), (slug, key)
        assert project["skills"] and set(project["skills"]) <= SKILLS.keys(), slug
        for lang in LANG:
            translated = project[lang]
            assert all(translated[key].strip() for key in (*CASE_FIELDS, "category", "description", "alt")), slug
            assert len(translated["execution"]) == 6 and all(translated["execution"]), slug
            brief = translated["executive"]
            assert set(brief) == set(EXECUTIVE_FIELDS) and all(isinstance(brief[key], str) and brief[key].strip() for key in EXECUTIVE_FIELDS), (slug, lang)
            for metric in project["metrics"]:
                assert metric["value"] and metric[lang] and metric["kind"] in TEXT[lang]["metricKinds"], slug
        assert project["metrics"] and (project.get("cover_label") or (ROOT / "assets" / image_name(project)).is_file()), slug
    # Public execution is displayed before the demo link on every localized case.
    assert all(item[lang]["execution"][4].strip() for item in catalog["projects"] for lang in LANG)
    journeys = catalog["journeys"]
    assert len(journeys) == 5 and [len(item["projects"]) for item in journeys] == [1, 2, 1, 2, 1]
    members = [slug for item in journeys for slug in item["projects"]]
    assert len(set(members)) == len(members)
    assert members == [project["slug"] for project in catalog["projects"][:len(members)]]
    for item in journeys:
        assert all(item[lang][field].strip() for lang in LANG for field in ("title", "problem", "value", "limit"))
    for slug, service in catalog["services"].items():
        url = urlsplit(service["url"])
        assert slug in members and url.scheme == "https" and url.hostname == "valoralab.com.br"
        assert all(len(service[lang]) == 2 and all(service[lang]) for lang in LANG)
    quality = catalog["quality"]
    assert datetime.fromisoformat(quality["ran_at"]).tzinfo
    assert set(quality["counts"]) == {"pass", "fail", "unavailable", "not_run"}
    assert all(type(count) is int and count >= 0 for count in quality["counts"].values())
    assert not quality["counts"]["not_run"]
    if "notes" in quality:
        assert set(quality["notes"]) == set(LANG)
        assert all(isinstance(note, str) and note.strip() for note in quality["notes"].values())
    assert quality["run_url"].startswith("https://github.com/gsasr/continuous-quality-pipeline/actions/runs/")
    return catalog


def home_url(lang):
    return "/" if lang == "pt" else "/en/"


def case_url(project, lang):
    segment = "projetos" if lang == "pt" else "projects"
    return f"{home_url(lang)}{segment}/{project['slug']}/"


def image_name(project):
    return f"{project['slug']}.svg" if project.get("cover_label") else f"{project['slug']}.webp"


def evidence_url(project, key):
    path = project["evidence"][key]
    branch = project.get("ref", "main")
    action = "raw" if key == "video" else "blob"
    return f"{project['repository']}/{action}/{branch}/{path}"


def link(url, label, *, cls="", external=False, lang=""):
    css = f' class="{escape(cls)}"' if cls else ""
    language = f' hreflang="{LANG[lang]}" lang="{LANG[lang]}"' if lang else ""
    arrow = ' <span aria-hidden="true">↗</span>' if external else ""
    return f'<a href="{escape(url, quote=True)}"{css}{language}>{escape(label)}{arrow}</a>'


def image(project, lang, *, eager=False):
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="/assets/{image_name(project)}" alt="{escape(project[lang]["alt"])}" '
            f'width="960" height="540" {loading} decoding="async">')


def schema(project, lang, url):
    person = {"@type": "Person", "@id": f"{SITE}/#gabriel", "name": PERSON,
              "url": SITE + "/", "jobTitle": ROLE, "sameAs": [LINKEDIN, GITHUB]}
    if not project:
        return {"@context": "https://schema.org", "@type": "ProfilePage", "url": url,
                "inLanguage": LANG[lang], "mainEntity": person}
    return {"@context": "https://schema.org", "@type": "SoftwareApplication",
            "name": project["name"], "description": project[lang]["description"], "url": url,
            "applicationCategory": project[lang]["category"], "operatingSystem": "Web",
            "author": person, "inLanguage": LANG[lang], "installUrl": project["demo"],
            "image": f"{SITE}/assets/{image_name(project)}",
            "offers": {"@type": "Offer", "price": 0, "priceCurrency": "BRL"}}


def layout(lang, body, project=None):
    t = TEXT[lang]
    alternate = "en" if lang == "pt" else "pt"
    routes = {code: case_url(project, code) if project else home_url(code) for code in LANG}
    url = SITE + routes[lang]
    title = f'{project["name"]} | {PERSON}' if project else t["title"]
    description = project[lang]["description"] if project else t["description"]
    cover = f"/assets/{image_name(project)}" if project else "/assets/social.jpg"
    preview_metadata = ""
    if project and project["slug"] == "human-capital-business-simulator":
        cover = "/assets/Human_Capital_Business_Simulator.png"
        preview_metadata = (
            '<meta property="og:image:type" content="image/png">\n'
            '<meta property="og:image:width" content="1200">\n'
            '<meta property="og:image:height" content="675">\n'
            f'<meta name="twitter:image" content="{SITE}{cover}">\n'
        )
    alternates = "".join(f'<link rel="alternate" hreflang="{LANG[code]}" href="{SITE}{route}">\n'
                         for code, route in routes.items())
    nav = "".join(link(home_url(lang) + "#" + key, t[key]) for key in ("projects", "skills", "about", "contact"))
    switch = link(routes[alternate], "English" if alternate == "en" else "Português", cls="language", lang=alternate)
    structured = json.dumps(schema(project, lang, url), ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!doctype html>
<html lang="{LANG[lang]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{escape(description)}">
<meta name="theme-color" content="#0c2038">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{escape(title)}</title>
<link rel="canonical" href="{url}">
{alternates}<link rel="alternate" hreflang="x-default" href="{SITE}{routes['pt']}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="{PERSON}">
<meta property="og:locale" content="{'pt_BR' if lang == 'pt' else 'en_US'}">
<meta property="og:locale:alternate" content="{'en_US' if lang == 'pt' else 'pt_BR'}">
<meta property="og:image" content="{SITE}{cover}">
{preview_metadata}<meta property="og:image:alt" content="{escape(project[lang]['alt'] if project else PERSON + ' · ' + ROLE)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/icon.png" type="image/png">
<link rel="stylesheet" href="/style.css">
<script type="application/ld+json">{structured}</script>
</head>
<body>
<a class="skip" href="#main">{t["skip"]}</a>
<header class="site-header">
  <div class="wrap masthead">
    <a class="brand" href="{home_url(lang)}"><span class="monogram" aria-hidden="true">GS</span>{PERSON}</a>
    <nav aria-label="{t["nav"]}">{nav}</nav>
    {switch}
  </div>
</header>
<main id="main" tabindex="-1">{body}</main>
<footer class="site-footer"><div class="wrap foot">
  <p>{t["footer"]}</p>
  <div>{link(GITHUB, "GitHub", external=True)} {link(LINKEDIN, "LinkedIn", external=True)}</div>
</div></footer>
</body>
</html>
"""


JOURNEY_TEXT = {
    "pt": {
        "heading": "Cinco questões para a direção de RH", "intro": "Do diagnóstico à execução, cada estudo mostra o problema, o que foi testado e os limites do resultado.",
        "flagship": "Projeto em destaque", "track": "Jornada executiva", "problem": "Problema empresarial", "value": "Como avaliar",
        "limit": "Limites", "catalog": "Todos os projetos", "catalogIntro": "Catálogo técnico completo. Cada caso tem demonstração, código e evidências.",
        "quality": "Qualidade e confiabilidade", "snapshot": "Verificação registrada em",
        "statuses": ("Aprovações", "Falhas", "Indisponíveis", "Não executados"),
        "result": "Duas verificações mobile do Human Capital Business Simulator falharam em Chromium emulado a 390 × 844: largura de rolagem e sequência de interação. O acesso por HTTP passou.",
        "qualityDetail": "O painel acompanha disponibilidade, aspectos técnicos e interações do navegador. A rodada é um registro datado, não uma garantia de qualidade ou disponibilidade.",
        "dashboard": "Consultar painel e histórico", "run": "Ver execução e evidências", "latest": "Relatório mais recente (JSON)",
        "institution": "Na ValoraLab", "serviceDisclaimer": "Link institucional. Este laboratório pessoal é independente da atuação da ValoraLab.",
    },
    "en": {
        "heading": "Five questions for HR leadership", "intro": "Each study explains the problem, what I tested and where the findings apply.",
        "flagship": "Featured project", "track": "Executive journey", "problem": "Business problem", "value": "What to examine",
        "limit": "Limits", "catalog": "All projects", "catalogIntro": "The complete technical catalog. Each case links to a demo, public code and evidence.",
        "quality": "Quality and reliability", "snapshot": "Recorded quality check on",
        "statuses": ("Passed", "Failed", "Unavailable", "Not run"),
        "result": "Two Human Capital Business Simulator mobile checks failed in emulated Chromium at 390 × 844: scroll width and the interaction sequence. HTTP access passed.",
        "qualityDetail": "The dashboard tracks availability, technical checks and browser interactions. This dated run does not guarantee quality or availability.",
        "dashboard": "Open dashboard and history", "run": "View run and evidence", "latest": "Latest report (JSON)",
        "institution": "At ValoraLab", "serviceDisclaimer": "Institutional link. This personal, independent lab is not part of ValoraLab’s services or methods.",
    },
}


def journey_card(journey, projects, lang, featured=False):
    t, jt = TEXT[lang], JOURNEY_TEXT[lang]
    copy = journey[lang]
    members = [projects[key] for key in journey["projects"]]
    first = members[0]
    title = link(case_url(first, lang), copy["title"]) if featured else escape(copy["title"])
    metrics = "".join(f'<div><dt>{jt[key]}</dt><dd>{escape(copy[key])}</dd></div>' for key in ("problem", "value", "limit"))
    links = "".join(
        f'<div><dt>{escape(project["name"])}</dt><dd>'
        f'{link(case_url(project, lang), t["case"], cls="text-link")} '
        f'{link(project["demo"], t["demo"], external=True)} '
        f'{link(evidence_url(project, "report"), t["report"], external=True)}</dd></div>'
        for project in members)
    visual = f'<div class="project-image">{image(first, lang, eager=True)}</div>' if featured else ""
    css = "project featured" if featured else "project"
    return f"""<article class="{css}" data-journey="{escape(first['slug'])}">
  {visual}<div class="project-copy">
    <p class="eyebrow">{jt["flagship" if featured else "track"]}</p><h3>{title}</h3>
    <dl class="journey-summary">{metrics}</dl><dl class="journey-labs">{links}</dl>
  </div>
</article>"""


def quality_section(quality, project, lang):
    t = JOURNEY_TEXT[lang]
    stamp = datetime.fromisoformat(quality["ran_at"])
    shown = stamp.strftime("%d/%m/%Y, %H:%M UTC" if lang == "pt" else "%Y-%m-%d, %H:%M UTC")
    tally = "".join(f'<div><dt>{label}</dt><dd>{quality["counts"][key]}</dd></div>' for key, label in
                    zip(("pass", "fail", "unavailable", "not_run"), t["statuses"]))
    return f"""<section class="band" id="quality"><div class="wrap section">
  <div class="section-title"><p class="eyebrow">{escape(project["name"])}</p><h2>{t["quality"]}</h2></div>
  <div class="quality-panel">
    <p>{t["snapshot"]} <time datetime="{escape(quality["ran_at"])}">{shown}</time>.</p>
    <dl class="quality-tally">{tally}</dl>
    <p>{escape(quality.get("notes", {}).get(lang, t["result"]))}</p><p>{t["qualityDetail"]}</p>
    <p class="quality-links">{link(project["demo"], t["dashboard"], external=True)}
      {link(quality["run_url"], t["run"], external=True)} {link(quality["report"], t["latest"], external=True)}</p>
  </div>
</div></section>"""


def skill_map(projects, lang):
    t = TEXT[lang]
    rows = []
    for skill, labels in SKILLS.items():
        name = labels[list(LANG).index(lang)]
        divider = '<span class="skill-divider"> · </span>'
        links = [link(case_url(project, lang), project["name"]) for project in projects if skill in project["skills"]]
        status = t["demonstrated"] if links else t["planned"]
        rows.append(f'<div><dt>{name}</dt><dd><span class="status">{status}</span>'
                    f'<span class="skill-links">{divider.join(links)}</span></dd></div>')
    return "".join(rows)


NEWSLETTER = "https://www.linkedin.com/newsletters/rh-de-valor-7311145806034604033"
LAB = SITE + "/hr-workflow-automation-lab/"
EXEC = {
    "pt": {
        "role": "Executivo de RH · Fundador da ValoraLab",
        "heading": "Estratégia de pessoas.\nDecisões de negócio.",
        "intro": "Como dimensionar equipes sem comprometer a margem? Quando a IA pode apoiar uma decisão de RH? Construo simulações e testo essas escolhas com dados fictícios.",
        "example": "Aurora · empresa fictícia",
        "gap": "R$ 483.760",
        "unit": "de diferença no resultado em 12 meses",
        "question": "Com arredondamento, os dois planos atendem 98,2% dos pedidos. O que muda entre investir em retenção e aumentar a produtividade?",
        "run": "Comparar os planos",
        "browse": "Ver decisões de RH",
        "talk": "Conversar no LinkedIn",
        "selected": "Três decisões de liderança",
        "note": "Experimentos autorais com dados sintéticos. Os números descrevem os testes do laboratório.",
        "cases": [
            ("Planejamento", "Quando ampliar a equipe?", "Compare a demanda prevista com a capacidade disponível. Compare a perda simulada por pedidos sem atendimento e por capacidade ociosa.", "Examinar a previsão", SITE + "/workforce-planning-forecasting-lab/"),
            ("People Analytics", "O indicador sustenta a conclusão?", "As regras do navegador acertaram a intenção em 58 de 60 perguntas de teste. Confira a base de cálculo e os limites antes de levar o resultado à diretoria.", "Investigar os indicadores", SITE + "/people-analytics-ai-copilot/"),
            ("Governança de IA", "Quem pode autorizar uma mudança?", "Mantive a IA fora da execução. Na V1, a rota mudou em 4 de 64 pares sintéticos. Explore os controles e a revisão humana.", "Explorar a arquitetura", LAB + "architecture.html"),
        ],
        "catalog": "Ver os dez projetos",
        "writing": "RH de Valor",
        "column": "Na minha newsletter, escrevo sobre liderança, desenho organizacional e as escolhas que aproximam a gestão de pessoas dos resultados do negócio.",
        "subscribe": "Ler RH de Valor no LinkedIn",
        "labTitle": "Da automação à decisão de manter a IA em teste",
        "labBody": "Separei a autoridade para executar tarefas da avaliação dos agentes. Em 84 pedidos sintéticos, a V3 corrigiu uma decisão da V1 e introduziu quatro erros. Bloqueei a mudança e testei a reversão com uma cópia isolada da referência.",
        "links": ["Arquitetura", "Agentes", "Governança", "Desempenho", "Versões e reversão", "Equidade e contestação"],
    },
    "en": {
        "role": "HR executive · Founder of ValoraLab",
        "heading": "People strategy.\nBusiness decisions.",
        "intro": "How do we plan staffing without compromising margins? When can AI support an HR decision? I build simulations to test these choices using synthetic data.",
        "example": "Aurora · fictional company",
        "gap": "R$483,760",
        "unit": "difference in operating profit over 12 months",
        "question": "Both plans fill 98.2% of orders after rounding. What changes when you invest in retention or improve productivity?",
        "run": "Compare plans · select EN",
        "browse": "Explore HR decisions",
        "talk": "Connect on LinkedIn",
        "selected": "Three decisions for HR leaders",
        "note": "These independent experiments use synthetic data. Figures reflect lab results.",
        "cases": [
            ("Workforce planning", "When should we expand the team?", "Compare demand forecasts with available capacity. Compare simulated losses from unfilled orders and idle capacity.", "Explore the forecast", SITE + "/workforce-planning-forecasting-lab/"),
            ("People analytics", "Does the metric support the conclusion?", "Browser rules matched the expected intent for 58 of 60 test questions. Check the denominator and limitations before presenting to the board.", "Examine the metrics", SITE + "/people-analytics-ai-copilot/"),
            ("AI governance", "Who can authorize a change?", "I kept AI out of the execution path. In V1, routing changed in 4 of 64 synthetic pairs. Explore the controls and human review process.", "Explore the architecture · PT", LAB + "architecture.html"),
        ],
        "catalog": "Browse all ten projects",
        "writing": "RH de Valor",
        "column": "In my Portuguese newsletter, I write about leadership, organizational design and how decisions about people affect business outcomes.",
        "subscribe": "Read RH de Valor on LinkedIn · PT",
        "labTitle": "Why I kept AI in the lab",
        "labBody": "I separated the authority to execute tasks from the evaluation of agents. Across 84 synthetic requests, V3 fixed one V1 error and introduced four new ones. I blocked the release and tested rollback on an isolated copy of the baseline. The demos below are in Portuguese.",
        "links": ["Architecture", "Agents", "Governance", "Performance", "Versions and rollback", "Fairness and appeals"],
    },
}


def executive_intro(lang):
    copy = EXEC[lang]
    heading = "<br>".join(map(escape, copy["heading"].splitlines()))
    tiles = "".join(
        f'<article><p class="eyebrow">0{i} / {escape(area)}</p><h3>{escape(title)}</h3>'
        f'<p>{escape(body)}</p>{link(url, label, cls="text-link", external=True)}</article>'
        for i, (area, title, body, label, url) in enumerate(copy["cases"], 1))
    return f"""
<section class="hero">
 <div class="wrap hero-inner executive">
  <div><p class="identity">{copy['role']}</p><h1>{heading}</h1>
   <p class="lead">{copy['intro']}</p>
   <div class="actions">{link('#decisions', copy['browse'], cls='button primary')}
   {link(LINKEDIN, copy['talk'], cls='hero-link', external=True)}</div>
  </div>
  <aside class="aurora">
   <p class="eyebrow">{copy['example']}</p>
   <strong>{copy['gap']}</strong><p>{copy['unit']}</p>
   <p>{copy['question']}</p>
   {link(SITE+'/human-capital-business-simulator/',copy['run'],cls='button secondary',external=True)}
  </aside>
 </div>
</section>
<section class="wrap section decisions" id="decisions">
 <h2>{copy['selected']}</h2><p>{copy['note']}</p>
 <div class="lead-cases">{tiles}</div>
 <div class="inline-links">{link('#all-projects',copy['catalog'],cls='text-link')}
 {link(NEWSLETTER,copy['subscribe'],cls='text-link',external=True)}</div>
</section>"""


def lab_section(lang):
    copy = EXEC[lang]
    pages = ("architecture", "agents", "governance", "monitor", "lifecycle", "responsible")
    links = "".join(link(LAB + page + ".html", label, cls="text-link", external=True)
                    for page, label in zip(pages, copy["links"], strict=True))
    return f"""<section class="case-section"><h2>{copy['labTitle']}</h2>
    <p>{copy['labBody']}</p><div class="inline-links">{links}</div></section>"""


def home(catalog, lang):
    t = TEXT[lang]
    projects = catalog["projects"]
    jt = JOURNEY_TEXT[lang]
    lookup = {project["slug"]: project for project in projects}
    copy = EXEC[lang]
    cards = "".join(journey_card(item, lookup, lang, featured=index == 0)
                    for index, item in enumerate(catalog["journeys"]))
    all_projects = "".join(f'<li>{link(case_url(project, lang), project["name"])}</li>' for project in projects)
    contacts = "".join(
        f'<article><h3>{t[key + "Label"]}</h3><p>{t[key + "Desc"]}</p>{link(url, label, external=True, cls="text-link")}</article>'
        for key, label, url in (("exec", "LinkedIn", LINKEDIN), ("business", "ValoraLab", VALORA), ("tech", "GitHub", GITHUB))
    )
    return layout(lang, f"""
{executive_intro(lang)}
<section class="wrap section" id="projects">
  <div class="section-title"><p class="eyebrow">{t["portfolio"]}</p><h2>{jt["heading"]}</h2><p>{jt["intro"]}</p></div>
  <div class="journey-list">{cards}</div>
</section>
<section class="wrap section" id="all-projects">
  <div class="section-title"><h2>{jt["catalog"]}</h2><p>{jt["catalogIntro"]}</p></div>
  <ul class="all-projects">{all_projects}</ul>
</section>
{quality_section(catalog["quality"], lookup["continuous-quality-pipeline"], lang)}
<section class="band" id="skills"><div class="wrap section">
  <div class="section-title"><h2>{t["skillsTitle"]}</h2><p>{t["skillsDescription"]}</p></div>
  <dl class="skill-map">{skill_map(projects, lang)}</dl>
</div></section>
<section class="wrap section about" id="about">
  <div><p class="eyebrow">{t["about"]}</p><h2>{t["aboutTitle"]}</h2></div>
  <div><p>{t["aboutDescription"]}</p>{link(LINKEDIN, "LinkedIn", cls="text-link", external=True)}</div>
</section>
<section class="band"><div class="wrap section about">
  <h2>{copy["writing"]}</h2><div><p>{copy["column"]}</p>{link(NEWSLETTER,copy["subscribe"],external=True,cls="text-link")}</div>
</div></section>
<section class="contact" id="contact"><div class="wrap section">
  <h2>{t["contactTitle"]}</h2><div class="contact-grid">{contacts}</div>
</div></section>""")


def metric_list(project, lang):
    kinds = TEXT[lang]["metricKinds"]
    return '<ul class="metric-grid">' + "".join(
        f'<li><span class="metric-kind">{kinds[metric["kind"]]}</span><strong>{escape(metric["value"].replace(".", ",") if lang == "pt" else metric["value"])}</strong>'
        f'<span>{escape(metric[lang])}</span></li>' for metric in project["metrics"]) + "</ul>"


def figure(lang, model):
    """Render an optional chart with equivalent table and model documentation."""
    src = model["chart"]
    if not src.startswith("/assets/") or ".." in src.split("/"):
        raise ValueError("Use a local chart under /assets/")
    caption = model[lang]
    title = escape(caption["title"])
    columns = "".join(f'<th scope="col">{escape(value)}</th>' for value in caption["columns"])
    cells = "".join(f'<tr><th scope="row">{escape(row[0])}</th>' +
                    "".join(f'<td>{escape(str(value))}</td>' for value in row[1:]) + "</tr>"
                    for row in caption["rows"])
    return (f'<figure class="chart"><figcaption>{title}</figcaption>'
            f'<img src="{escape(src)}" alt="{escape(caption["alt"])}" loading="lazy">'
            f'<div class="table-scroll"><table><thead><tr>{columns}</tr></thead><tbody>{cells}</tbody></table></div>'
            f'<p>{escape(caption["method"])}</p>{link(model["documentation"], caption["documentation"], external=True)}</figure>')


def executive_brief(content, lang):
    """Lead with a management question and a bounded, actionable evidence summary."""
    brief = content["executive"]
    labels = {
        "pt": ("Teste na demonstração", "Evidência disponível", "Antes de aplicar"),
        "en": ("Try in the demo", "Available evidence", "Before applying"),
    }[lang]
    rows = "".join(f'<div><dt>{label}</dt><dd>{escape(brief[key])}</dd></div>'
                   for key, label in zip(EXECUTIVE_FIELDS[1:], labels))
    return (f'<section id="executive-decision" class="executive-brief" aria-labelledby="decision-heading">'
            f'<h2 id="decision-heading">{escape(brief["decision"])}</h2>'
            f'<dl>{rows}</dl></section>')


def case(project, following, lang, service=None):
    t, content = TEXT[lang], project[lang]
    fields = []
    for key, label in zip(CASE_FIELDS, t["caseLabels"]):
        validation = ""
        if key == "validation":
            validation = (f'<h3>{t["metrics"]}</h3>{metric_list(project, lang)}'
                          f'<p>{link(evidence_url(project, "report"), t["report"], cls="text-link", external=True)}</p>')
            if "model" in project:
                validation += figure(lang, project["model"])
        fields.append(f'<section id="{key}" class="case-section"><h2>{label}</h2>'
                      f'<p>{escape(content[key])}</p>{validation}</section>')
    service_note = ""
    if service:
        jt = JOURNEY_TEXT[lang]
        heading, label = service[lang]
        service_note = (f'<aside class="case-section service-note" aria-labelledby="institutional-service">'
                        f'<h2 id="institutional-service">{jt["institution"]}</h2>'
                        f'<p>{escape(heading)}. {link(service["url"], label, external=True, cls="text-link")}</p>'
                        f'<p>{jt["serviceDisclaimer"]}</p></aside>')
    modes = "".join(f'<div><dt>{label}</dt><dd>{escape(detail)}</dd></div>'
                    for label, detail in zip(t["executionLabels"], content["execution"]))
    reference = "".join(f'<li>{link(evidence_url(project, key), t[key], external=True)}</li>'
                        for key in ("architecture", "desktop", "mobile", "video") if project["evidence"].get(key))
    skills = " · ".join(SKILLS[key][list(LANG).index(lang)] for key in project["skills"])
    date = project["lastValidated"]
    shown = "/".join(reversed(date.split("-"))) if lang == "pt" else date
    return layout(lang, f"""
<div class="case-hero"><div class="wrap">
  {link(home_url(lang) + "#projects", "← " + t["back"], cls="back")}
  <p class="eyebrow">{escape(content["category"])}</p>
  <h1>{escape(project["name"])}</h1><p class="lead">{escape(content["description"])}</p>
  <p class="case-mode"><strong>{t["executionLabels"][4]}</strong> · {escape(content["execution"][4])}</p>
  <div class="actions">{link(project["demo"], t["demo"], cls="button primary", external=True)}
  {link(project["repository"], t["code"], cls="button secondary", external=True)}</div>
</div></div>
<div class="wrap case-content">
  {executive_brief(content, lang)}
  <figure class="case-image">{image(project, lang, eager=True)}<figcaption>{escape(content["alt"])}</figcaption></figure>
  <div class="case-grid"><div>{lab_section(lang) if project["slug"] == "hr-workflow-automation-lab" else ""}{"".join(fields)}{service_note}</div>
    <aside class="case-aside">
      <h2>{t["execution"]}</h2><dl class="execution">{modes}</dl>
      <h2>{t["skills"]}</h2><p>{escape(skills)}</p>
      {f'<h2>{t["evidence"]}</h2><ul>{reference}</ul>' if reference else ""}
      <p class="checked">{t["checked"]} <time datetime="{date}">{shown}</time>.</p>
    </aside>
  </div>
  <p class="next"><span>{t["next"]}</span>{link(case_url(following, lang), following["name"] + " →", cls="text-link")}</p>
</div>""", project)


def build(output):
    catalog = load_catalog()
    output.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "assets", output / "assets", dirs_exist_ok=True)
    shutil.copyfile(ROOT / "style.css", output / "style.css")
    projects = catalog["projects"]
    for project in projects:
        if project.get("cover_label"):
            cover = ('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">'
                     '<rect width="1200" height="675" fill="#142c38"/><rect x="72" y="83" width="1056" height="510" rx="32" fill="#1d4050" stroke="#acd4d4"/>'
                     '<path d="M120 420H1080M120 470H870M120 520H950" stroke="#80aabd" stroke-width="4" opacity=".35"/>'
                     f'<text x="120" y="230" fill="#a1ebdc" font-family="sans-serif" font-size="29">{escape(project["cover_label"])}</text>'
                     f'<text x="120" y="327" fill="#fff" font-family="sans-serif" font-size="49" font-weight="700">{escape(project["name"])}</text>'
                     '<text x="120" y="392" fill="#d7e6ea" font-family="sans-serif" font-size="25">Gabriel Santa Rosa · Applied AI Portfolio</text></svg>')
            (output / "assets" / image_name(project)).write_text(cover, encoding="utf-8")
    pages = {}
    for lang in LANG:
        pages[home_url(lang)] = home(catalog, lang)
        for index, project in enumerate(projects):
            pages[case_url(project, lang)] = case(project, projects[(index + 1) % len(projects)], lang, catalog["services"].get(project["slug"]))
    for route, html in pages.items():
        directory = output / route.strip("/")
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "index.html").write_text(html, encoding="utf-8")
    sitemap = XML.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for route in pages:
        XML.SubElement(XML.SubElement(sitemap, "url"), "loc").text = SITE + route
    XML.ElementTree(sitemap).write(output / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    (output / ".nojekyll").touch()
    (output / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    (output / "404.html").write_text(
        '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        '<title>Página não encontrada | Gabriel Santa Rosa</title><link rel="stylesheet" href="/style.css">'
        '<main class="wrap section"><h1>Página não encontrada</h1><p><a href="/">Portfólio em português</a> · '
        '<a href="/en/" lang="en">English portfolio</a></p></main></html>', encoding="utf-8")
    index = "\n".join(f'- [{project["name"]} ({lang})]({SITE}{case_url(project, lang)})'
                      for project in projects for lang in LANG)
    (output / "llms.txt").write_text(
        f"# {PERSON}\n\n> {ROLE}\n\n## Portfolio\n\n"
        f"- [Português]({SITE}/)\n- [English]({SITE}/en/)\n\n## Case studies\n\n{index}\n", encoding="utf-8")
    print(f"Generated {len(pages)} localized pages in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    build(parser.parse_args().output)
