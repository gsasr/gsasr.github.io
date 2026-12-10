"""Validate generated navigation and SEO. Pass --external to check public links."""
import argparse
import concurrent.futures
import json
import posixpath
import sys
import urllib.error
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build import LANG, ROOT, SITE, case_url, home_url, load_catalog


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = Counter()
        self.ids = []
        self.hrefs = []
        self.srcs = []
        self.links = []
        self.meta = {}
        self.lang = None
        self.schema = None
        self.parse_schema = False
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.tags[tag] += 1
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "html":
            self.lang = attrs["lang"]
        if tag == "a":
            self.hrefs.append(attrs["href"])
        if tag in ("img", "script", "video", "audio", "iframe") and "src" in attrs:
            self.srcs.append(attrs["src"])
        if tag == "img":
            assert attrs.get("alt") and attrs.get("width") and attrs.get("height"), attrs
        if tag == "link":
            self.links.append(attrs)
            if attrs["rel"] in ("stylesheet", "icon"):
                self.srcs.append(attrs["href"])
        if tag == "meta" and ("name" in attrs or "property" in attrs):
            self.meta[attrs.get("name", attrs.get("property"))] = attrs["content"]
        if tag == "script":
            assert attrs.get("type") == "application/ld+json", attrs
            self.parse_schema = True

    def handle_data(self, data):
        if self.parse_schema:
            self.schema = json.loads(data)

    def handle_endtag(self, tag):
        if tag == "script":
            self.parse_schema = False


def file_at(output, urlpath):
    urlpath = posixpath.normpath(urlpath).lstrip("/")
    path = output / urlpath
    return path / "index.html" if path.is_dir() else path


def check(output):
    catalog = load_catalog()
    routes = {home_url(lang): None for lang in LANG}
    for project in catalog["projects"]:
        routes.update({case_url(project, lang): project for lang in LANG})
    pages = {route: Document(file_at(output, route)) for route in routes}
    external = set()
    for route, page in pages.items():
        assert page.tags["h1"] == page.tags["title"] == page.tags["main"] == 1, route
        assert not any(page.tags[tag] for tag in ("form", "input", "iframe")), route
        assert len(page.ids) == len(set(page.ids)), route
        lang = "en" if route.startswith("/en/") else "pt"
        assert page.lang == LANG[lang], route
        expected_type = "SoftwareApplication" if routes[route] else "ProfilePage"
        assert page.schema["@type"] == expected_type and page.schema["url"] == SITE + route, route
        canonical = [item["href"] for item in page.links if item["rel"] == "canonical"]
        assert canonical == [SITE + route] == [page.meta["og:url"]], route
        assert all(page.meta.get(key) for key in ("description", "og:title", "og:description", "og:image", "og:image:alt", "twitter:card")), route
        assert file_at(output, urlsplit(page.meta["og:image"]).path).is_file(), route
        alternates = {item["hreflang"]: item["href"] for item in page.links if item["rel"] == "alternate"}
        project = routes[route]
        expected = {code: SITE + (case_url(project, lang) if project else home_url(lang))
                    for lang, code in LANG.items()}
        assert alternates == {**expected, "x-default": expected["pt-BR"]}, route
        alternate = "en" if lang == "pt" else "pt-BR"
        assert urlsplit(expected[alternate]).path in page.hrefs, route
        assert all(source.startswith("/") and not source.startswith("//") for source in page.srcs), route
        if project:
            assert {"problem", "approach", "solution", "validation", "learning", "limitations"} <= set(page.ids), route
            assert {project["demo"], project["repository"]} <= set(page.hrefs), route
        else:
            assert {"projects", "skills", "about", "contact"}.issubset(page.ids), route
            deck = [href for href in page.hrefs if href in routes and routes[href] is not None]
            assert list(dict.fromkeys(deck)) == [case_url(item, lang) for item in catalog["projects"]], route
        for href in (*page.hrefs, *page.srcs):
            parts = urlsplit(urljoin(SITE + route, href))
            if href.startswith("https://") and (parts.netloc != urlsplit(SITE).netloc or parts.path not in routes):
                external.add(href)
                continue
            path = file_at(output, parts.path)
            assert path.is_file(), (route, href)
            if parts.fragment:
                assert parts.path in pages and parts.fragment in pages[parts.path].ids, (route, href)
    map_root = ElementTree.parse(output / "sitemap.xml")
    assert {element.text for element in map_root.findall(".//{*}loc")} == {SITE + route for route in routes}
    assert f"Sitemap: {SITE}/sitemap.xml" in (output / "robots.txt").read_text(encoding="utf-8")
    assert sum((output / "llms.txt").read_text(encoding="utf-8").count(SITE + route) for route in routes if routes[route]) == len(routes) - 2
    print(f"Validated {len(pages)} pages, catalog, internal links, assets and metadata. {len(external)} external URLs.")
    return external


def probe(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Portfolio link validation", "Range": "bytes=0-127"})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            return {"url": url, "status": response.status, "resolved": response.url}
    except urllib.error.HTTPError as error:
        return {"url": url, "status": error.code, "error": str(error)}
    except OSError as error:
        return {"url": url, "status": 0, "error": str(error)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    parser.add_argument("--external", action="store_true")
    parser.add_argument("--report", type=Path)
    arguments = parser.parse_args()
    links = check(arguments.output)
    if arguments.external:
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(probe, sorted(links)))
        for entry in results:
            print(f'{entry["status"]} {entry["url"]}')
        if arguments.report:
            arguments.report.parent.mkdir(parents=True, exist_ok=True)
            arguments.report.write_text(json.dumps(results, indent=2), encoding="utf-8")
        failures = [entry for entry in results if not 200 <= entry["status"] < 400]
        if failures:
            raise SystemExit(f"{len(failures)} external checks failed")
