"""Generate the bilingual, script-free portfolio with Python's standard library."""
import argparse
import json
import shutil
from datetime import date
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
        "back": "Todos os projetos", "execution": "Como a aplicação executa", "evidence": "Evidências",
        "metrics": "Resultados de testes internos", "checked": "Links e documentação conferidos em",
        "next": "Próximo estudo de caso", "demonstrated": "Demonstrado", "planned": "Planejado",
        "skillsTitle": "Mapa de competências", "skillsDescription": "Cada competência leva aos projetos em que foi aplicada.",
        "aboutTitle": "Gabriel Santa Rosa", "aboutDescription": "Sou executivo de RH e fundador da ValoraLab. Minha atuação conecta estratégia de pessoas, liderança e execução empresarial. No meu portfólio autoral, investigo como projetar, testar e governar aplicações de IA, com critérios de avaliação e decisões sob responsabilidade humana.",
        "contactTitle": "Vamos conversar", "businessLabel": "Soluções empresariais", "execLabel": "Oportunidades executivas", "techLabel": "Colaboração técnica",
        "businessDesc": "Estratégia de pessoas e execução para empresas.", "execDesc": "Liderança de RH, posições de CHRO e Direção de RH.", "techDesc": "Experimentos, código aberto e avaliação de IA aplicada.",
        "footer": "Portfólio pessoal independente. Os laboratórios usam dados fictícios ou fontes públicas.",
        "caseLabels": ("Problema", "Abordagem", "Solução", "Validação", "Aprendizados", "Limitações"),
        "executionLabels": ("Inferência real", "Processamento determinístico", "Dados e fontes", "Material pré-processado", "Execução pública", "Execução local opcional"),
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
        "back": "All projects", "execution": "How it runs", "evidence": "Evidence",
        "metrics": "Internal test results", "checked": "Links and documentation checked on",
        "next": "Next case study", "demonstrated": "Demonstrated", "planned": "Planned",
        "skillsTitle": "Capability map", "skillsDescription": "See where each capability has been applied.",
        "aboutTitle": "Gabriel Santa Rosa", "aboutDescription": "I am an HR executive and the founder of ValoraLab. My work connects people strategy, leadership and business execution. In my independent portfolio, I explore how to design, test and govern AI applications with explicit evaluation criteria and human decision ownership.",
        "contactTitle": "Let’s talk", "businessLabel": "Business solutions", "execLabel": "Executive opportunities", "techLabel": "Technical collaboration",
        "businessDesc": "People strategy and execution for businesses.", "execDesc": "HR leadership, CHRO and HR Director opportunities.", "techDesc": "Experiments, open code and applied AI evaluation.",
        "footer": "Independent personal portfolio. Labs use fictional data or public sources.",
        "caseLabels": ("Problem", "Approach", "Solution", "Validation", "Lessons", "Limitations"),
        "executionLabels": ("Live inference", "Deterministic processing", "Data and sources", "Pre-processed material", "Public execution", "Optional local execution"),
        "metricKinds": {"deterministic": "Deterministic test", "inference": "Model experiment", "predictive": "Predictive validation"},
        "title": "Gabriel Santa Rosa | HR Leadership and Applied AI",
        "description": "Explore Gabriel Santa Rosa’s bilingual portfolio. Independent AI and People Analytics applications with demos, public code and evaluation evidence.",
    },
}
CASE_FIELDS = ("problem", "approach", "solution", "validation", "learning", "limitations")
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
            for metric in project["metrics"]:
                assert metric["value"] and metric[lang] and metric["kind"] in TEXT[lang]["metricKinds"], slug
        assert project["metrics"] and (project.get("cover_label") or (ROOT / "assets" / image_name(project)).is_file()), slug
    assert catalog["planned"]["status"] == "planned" and all(catalog["planned"][key] for key in ("name", *LANG))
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
<meta name="theme-color" content="#101d31">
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
<meta property="og:image:alt" content="{escape(project[lang]['alt'] if project else PERSON + ' · ' + ROLE)}">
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


def card(project, lang, featured=False):
    t, content = TEXT[lang], project[lang]
    path = case_url(project, lang)
    name = escape(project["name"])
    css = "project featured" if featured else "project"
    return f"""<article class="{css}">
  <div class="project-image">{image(project, lang, eager=featured)}</div>
  <div class="project-copy">
    <p class="eyebrow">{escape(content["category"])}</p>
    <h3>{link(path, project["name"])}</h3>
    <p>{escape(content["description"])}</p>
    <div class="inline-links">{link(path, t["case"], cls="text-link")} {link(project["demo"], t["demo"], external=True)}</div>
  </div>
</article>"""


def skill_map(projects, lang):
    t = TEXT[lang]
    rows = []
    for skill, labels in SKILLS.items():
        name = labels[list(LANG).index(lang)]
        links = [link(case_url(project, lang), project["name"]) for project in projects if skill in project["skills"]]
        status = t["demonstrated"] if links else t["planned"]
        rows.append(f'<div><dt>{name}</dt><dd><span class="status">{status}</span>'
                    f'<span class="skill-links">{" · ".join(links)}</span></dd></div>')
    return "".join(rows)


def home(catalog, lang):
    t = TEXT[lang]
    projects = catalog["projects"]
    planned = catalog["planned"]
    heading = "<br>".join(map(escape, t["heading"].splitlines()))
    cards = card(projects[0], lang, featured=True) + '<div class="project-grid">' + "".join(
        card(project, lang) for project in projects[1:]) + "</div>"
    planned_card = ""
    if not any(project["name"] == planned["name"] for project in projects):
        planned_card = (
            f'<aside class="planned"><p class="eyebrow">{t["planned"]}</p>'
            f'<h3>{escape(planned["name"])}</h3><p>{escape(planned[lang])}</p></aside>'
        )
    contacts = "".join(
        f'<article><h3>{t[key + "Label"]}</h3><p>{t[key + "Desc"]}</p>{link(url, label, external=True, cls="text-link")}</article>'
        for key, label, url in (("business", "ValoraLab", VALORA), ("exec", "LinkedIn", LINKEDIN), ("tech", "GitHub", GITHUB))
    )
    return layout(lang, f"""
<section class="hero">
  <div class="wrap hero-inner">
    <p class="identity">{escape(ROLE)}</p>
    <h1>{heading}</h1>
    <p class="lead">{t["intro"]}</p>
    <div class="actions">{link(VALORA, t["business"], cls="button primary", external=True)}
    {link("#projects", t["browse"], cls="button secondary")} {link(LINKEDIN, "LinkedIn", cls="hero-link", external=True)}</div>
  </div>
</section>
<section class="wrap section" id="projects">
  <div class="section-title"><p class="eyebrow">{t["portfolio"]}</p><h2>{t["work"]}</h2></div>
  {cards}
</section>
<section class="band" id="skills"><div class="wrap section">
  <div class="section-title"><h2>{t["skillsTitle"]}</h2><p>{t["skillsDescription"]}</p></div>
  <dl class="skill-map">{skill_map(projects, lang)}</dl>
  {planned_card}
</div></section>
<section class="wrap section about" id="about">
  <div><p class="eyebrow">{t["about"]}</p><h2>{t["aboutTitle"]}</h2></div>
  <div><p>{t["aboutDescription"]}</p>{link(LINKEDIN, "LinkedIn", cls="text-link", external=True)}</div>
</section>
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


def case(project, following, lang):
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
  <div class="actions">{link(project["demo"], t["demo"], cls="button primary", external=True)}
  {link(project["repository"], t["code"], cls="button secondary", external=True)}</div>
</div></div>
<div class="wrap case-content">
  <figure class="case-image">{image(project, lang, eager=True)}<figcaption>{escape(content["alt"])}</figcaption></figure>
  <div class="case-grid"><div>{"".join(fields)}</div>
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
                     f'<text x="120" y="230" fill="#d4f3bc" font-family="sans-serif" font-size="29">{escape(project["cover_label"])}</text>'
                     f'<text x="120" y="327" fill="#fff" font-family="sans-serif" font-size="49" font-weight="700">{escape(project["name"])}</text>'
                     '<text x="120" y="392" fill="#d7e6ea" font-family="sans-serif" font-size="25">Gabriel Santa Rosa · Applied AI Portfolio</text></svg>')
            (output / "assets" / image_name(project)).write_text(cover, encoding="utf-8")
    pages = {}
    for lang in LANG:
        pages[home_url(lang)] = home(catalog, lang)
        for index, project in enumerate(projects):
            pages[case_url(project, lang)] = case(project, projects[(index + 1) % len(projects)], lang)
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
