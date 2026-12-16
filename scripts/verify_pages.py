"""Compare the public Pages site with the three assets committed in HEAD."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://taiki-wada.github.io/ai-web-lab/"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def main():
    opener = build_opener(NoRedirect)
    revision = check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
    print("Expected revision", revision)
    for name, path in [("index.html", ""), ("style.css", "style.css"), ("calculator.js", "calculator.js")]:
        expected = check_output(["git", "show", f"{revision}:site/{name}"], cwd=ROOT)
        request = Request(BASE + path, headers={"Cache-Control": "no-cache"})
        try:
            with opener.open(request, timeout=12) as response:
                data = response.read(len(expected) + 1)
                if response.status != 200 or data != expected:
                    raise SystemExit(f"{name}: expected HTTP 200 and exact content, got {response.status}, mismatch")
                print(name, response.status, sha256(data).hexdigest())
        except (URLError, TimeoutError) as error:
            raise SystemExit(f"{name}: {error}") from error


if __name__ == "__main__":
    main()
