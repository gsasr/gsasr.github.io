"""Compare GitHub Pages output with the local static build."""
import concurrent.futures
import hashlib
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

DIST = Path(__file__).resolve().parents[1] / "dist"
EVIDENCE = DIST.parent / "evidence" / "public"
SITE = "https://gsasr.github.io"
NONCE = str(time.time_ns())


def compare(path):
    relative = path.relative_to(DIST).as_posix()
    route = "/" + relative.removesuffix("index.html")
    request = urllib.request.Request(
        SITE + route + "?validation=" + NONCE,
        headers={"User-Agent": "Vitrine Central production verification", "Cache-Control": "no-cache"},
    )
    local = path.read_bytes()
    with urllib.request.urlopen(request, timeout=25) as response:
        deployed = response.read()
        assert response.status == 200, route
        assert response.url.startswith(SITE + "/"), response.url
        assert not response.headers.get("Set-Cookie"), route
        if path.suffix in {".html", ".txt", ".xml", ".css"}:
            deployed = deployed.replace(b"\r\n", b"\n")
            local = local.replace(b"\r\n", b"\n")
        assert local == deployed, f"Published content differs for {route}"
        return {"route": route, "status": response.status, "sha256": hashlib.sha256(deployed).hexdigest()}


def main():
    paths = sorted(path for path in DIST.rglob("*") if path.is_file() and not path.name.startswith("."))
    assert paths and DIST.joinpath("index.html").exists(), "Run python build.py first"
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(compare, paths))
    try:
        urllib.request.urlopen(SITE + "/vitrine-validation-missing-" + NONCE + "/", timeout=20)
    except urllib.error.HTTPError as error:
        assert error.code == 404 and "Página não encontrada".encode() in error.read()
    else:
        raise AssertionError("Unrecognized route returned a successful response")
    results.append({"route": "/vitrine-validation-missing-…/", "status": 404})
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    EVIDENCE.joinpath("http.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n",
    )
    print(f"Verified {len(paths)} production files and the custom 404 at {SITE}/")


if __name__ == "__main__":
    main()
