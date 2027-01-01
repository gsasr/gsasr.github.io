"""Validate generated navigation and SEO. Pass --external to check public links."""
import argparse
import base64
import hashlib
import concurrent.futures
import json
import posixpath
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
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
        self.interactive = []
        self.inline_script = None
        self.csp = ""
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        assert not any(k.startswith("on") for k in attrs), tag
        if tag == "meta" and attrs.get("http-equiv") == "Content-Security-Policy":
            self.csp = attrs["content"]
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
            assert attrs.get("alt")
            if not attrs["src"].startswith("data:image/webp;base64,"):
                assert attrs.get("width") and attrs.get("height")
        if tag == "link":
            self.links.append(attrs)
            if attrs["rel"] in ("stylesheet", "icon"):
                self.srcs.append(attrs["href"])
        if tag == "meta" and ("name" in attrs or "property" in attrs):
            self.meta[attrs.get("name", attrs.get("property"))] = attrs["content"]
        if tag == "script":
            assert not attrs.get("src")
            self.parse_schema = attrs.get("type") == "application/ld+json"
            if not self.parse_schema:
                assert not attrs, attrs
                self.inline_script = []

    def handle_data(self, data):
        if self.parse_schema:
            self.schema = json.loads(data)
        elif self.inline_script is not None:
            self.inline_script.append(data)

    def handle_endtag(self, tag):
        if tag == "script":
            if self.inline_script is not None:
                self.interactive.append("".join(self.inline_script))
                self.inline_script = None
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
        assert expected[alternate] in [urljoin(SITE + route, a) for a in page.hrefs], route
        if project:
            assert not page.interactive, route
            assert all(source.startswith("/") and not source.startswith("//") for source in page.srcs), route
            assert {"problem", "approach", "solution", "validation", "learning", "limitations"} <= set(page.ids), route
            assert {project["demo"], project["repository"]} <= set(page.hrefs), route
        else:
            assert {"projects", "skills", "about", "contact"}.issubset(page.ids), route
            assert len(page.interactive) == 1 and page.tags["img"] == 2, route
            digest = hashlib.sha256(page.interactive[0].encode("utf-8")).digest()
            token = base64.b64encode(digest).decode("ascii")
            assert f"script-src 'sha256-{token}';" in page.csp and "connect-src 'none'" in page.csp, route
            assert {"inicio", "decisoes", "lideranca", "projetos", "sobre", "rh", "contato"} <= set(page.ids)
            # The homepage has its own editorial order and four featured studies.
            section = SITE + home_url(lang) + ("projetos/" if lang == "pt" else "projects/")
            deck = {href for href in page.hrefs if href.startswith(section)}
            assert deck == {SITE + case_url(item, lang) for item in catalog["projects"]}, route
            for source in page.srcs:
                if source.startswith("data:image/webp;base64,"):
                    assert base64.b64decode(source.split(",", 1)[1], validate=True)[8:12] == b"WEBP"
                else:
                    assert source.startswith("data:image/svg+xml,"), route
        for href in (*page.hrefs, *page.srcs):
            if href in page.srcs and href.startswith("data:image/") and not project:
                continue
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
    # A partial response is enough to check a link. Not all servers accept
    # Range requests, so try a regular GET as well if the first was refused.
    headers = {"User-Agent": "Portfolio link validation", "Range": "bytes=0-127"}
    result = {"url": url}
    for partial in (True, False):
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=25) as response:
                return {**result, "status": response.status, "resolved": response.url}
        except urllib.error.HTTPError as error:
            error.close()
            if partial and error.code in (400, 403, 416):
                result["range_status"] = error.code
                del headers["Range"]
                continue
            return {**result, "status": error.code, "error": str(error)}
        except OSError as error:
            return {**result, "status": 0, "error": str(error)}


def reviewed_profile(entry, now):
    """Manual review for the portrait update, valid only on 1 Jan 2027 in Brasília."""
    if entry["url"] != "https://substack.com/@gentenobalanco" or entry["status"] != 403:
        return False
    if now.astimezone(timezone(timedelta(hours=-3))).date().isoformat() != "2027-01-01":
        return False
    approved = {
        "home-pt.html": "2dd1f31f35fd46a9505741ad9d9b5b1ad61b61f649db0d87cfe0420af831c293",
        "home-en.html": "6d83c0bec5c0391855e0d9ca31617bf219a9d5f55b272f2daf6d44d71865dd79",
    }
    return all(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
               for name, digest in approved.items())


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
        failures = []
        checked_at = datetime.now(timezone.utc)
        for entry in results:
            if reviewed_profile(entry, checked_at):
                entry["review"] = "Portrait update: signed-in profile manually verified on 2027-01-01 (Brasilia)"
                print("::warning::Substack @gentenobalanco returned HTTP 403. "
                      "Manual verification for the portrait update expires on Jan 2, 2027 at 00:00 Brasilia time.")
            elif not 200 <= entry["status"] < 400:
                failures.append(entry)
            print(f'{entry["status"]} {entry["url"]}')
        if arguments.report:
            arguments.report.parent.mkdir(parents=True, exist_ok=True)
            arguments.report.write_text(json.dumps(results, indent=2), encoding="utf-8")
        if failures:
            raise SystemExit(f"{len(failures)} external checks failed")
