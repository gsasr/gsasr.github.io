"""Fetch only the named public sources used by the portfolio."""
import concurrent.futures
import json
import pathlib
import re
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
SLUGS = ("people-analytics-ai-copilot", "hr-onboarding-agent", "dio-lab-nora-nr1", "voice-intake-lab")


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Portfolio source audit"})
    with urllib.request.urlopen(request, timeout=25) as response:
        return response.read()


def inspect(slug):
    base = f"https://api.github.com/repos/gsasr/{slug}"
    metadata = json.loads(fetch(base))
    if metadata["private"]:
        raise ValueError(f"Source is not public: {slug}")
    out = ROOT / "evidence" / "sources" / slug
    out.mkdir(parents=True, exist_ok=True)
    out.joinpath("live.html").write_bytes(fetch(f"https://gsasr.github.io/{slug}/"))
    result = []
    try:
        tree = json.loads(fetch(f"{base}/git/trees/{metadata['default_branch']}?recursive=1"))
    except urllib.error.HTTPError as error:
        return slug, metadata["size"], str(error)
    for entry in tree["tree"]:
        path = entry["path"]
        if entry["type"] != "blob":
            continue
        if re.search(r"readme|report|relat.rio|evalua|validac|evidenc|screenshot|demo|architecture|arquitetura", path, re.I):
            result.append(path)
        if (path.lower() == "readme.md" or path.startswith(("docs/", "reports/"))) and path.endswith(".md"):
            out.joinpath(path.replace("/", "__")).write_bytes(fetch(
                f"https://raw.githubusercontent.com/gsasr/{slug}/{metadata['default_branch']}/{path}"))
    return slug, metadata["size"], result


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor() as pool:
        for item in pool.map(inspect, SLUGS):
            print(json.dumps(item, ensure_ascii=True))
