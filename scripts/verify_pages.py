"""Compare live bytes with the fetched gh-pages tree after checking its format."""
from hashlib import sha256
from time import monotonic
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

BASE = "https://taiki-wada.github.io/ai-web-lab/"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def measure(files, previous=None):
    opener = build_opener(NoRedirect)
    start = monotonic()
    for name, path in [("index.html", ""), ("style.css", "style.css"), ("calculator.js", "calculator.js")]:
        expected = files[name]
        request = Request(BASE + path, headers={"Cache-Control": "no-cache"})
        try:
            with opener.open(request, timeout=12) as response:
                data = response.read(65537)
                if previous is not None and name == "index.html" and response.status == 200 and data == previous:
                    return None
                if response.status != 200 or data != expected:
                    raise ValueError(f"{name}: unexpected response or content")
                print(name, response.status, sha256(data).hexdigest())
        except (URLError, TimeoutError) as error:
            raise SystemExit(f"{name}: {error}") from error
    return max(1, round((monotonic() - start) * 1000))


if __name__ == "__main__":
    from e2 import git, read_state
    revision = git("rev-parse", "refs/remotes/origin/gh-pages").decode().strip()
    print("Expected revision", revision)
    print(measure(read_state(revision)[1]), "ms")
