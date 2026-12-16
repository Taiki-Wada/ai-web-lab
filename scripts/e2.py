"""Daily fixed-format Pages check. No external inputs other than this repository and site."""
import argparse
import json
from datetime import date, datetime, timedelta, timezone
import os
import re
import subprocess
import time

from verify_pages import measure

BASE = "6f7e93a0c39d08d73d254c6eb2df071171c38bae"
TEMPLATE = "34503c8a68d29fae6b155cda8eb4f7306d828b3e"
FILES = ("calculator.js", "index.html", "style.css")
MARK = b"  </main>"
ROW = r"      <li>([0-9]{4}-[0-9]{2}-[0-9]{2}) ・ 3件一致 ・ ([0-9]{1,5}) ms</li>"
JST = timezone(timedelta(hours=9))


def git(*args, data=None):
    return subprocess.check_output(["git", *args], input=data)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def render(template, rows):
    require(template.count(MARK) == 1, "missing insertion point")
    require(1 <= len(rows) <= 7, "invalid sample count")
    previous = None
    lines = []
    for day, ms in rows:
        require(type(day) is date and type(ms) is int and 0 < ms <= 60000, "invalid sample")
        require(previous is None or day < previous, "duplicate or unordered day")
        previous = day
        lines.append(f"      <li>{day} ・ 3件一致 ・ {ms} ms</li>")
    section = [
        "    <details>",
        "      <summary>公開サイトの点検記録（直近7回まで）</summary>",
        "      <p>更新前にHTML・CSS・JavaScriptを公開URLから取得し、保存版と照合しました。"
        "日付は日本時間、取得時間は点検環境からの3件の合計です。成功した日だけを掲載します。</p>",
        "      <ul>", *lines, "      </ul>",
        '      <p><a href="https://github.com/Taiki-Wada/ai-web-lab/actions/workflows/e2.yml">失敗を含む実行履歴 ↗</a></p>',
        "    </details>",
    ]
    return template.replace(MARK, ("\n".join(section) + "\n").encode() + MARK)


def validate(template, live, initial=False):
    require(set(live) == set(template) == set(FILES), "missing or unexpected files")
    for name in FILES:
        if name != "index.html" or initial:
            require(live[name] == template[name], "static file drift")
    if initial:
        return []
    rows = [(date.fromisoformat(d), int(ms)) for d, ms in re.findall(ROW, live["index.html"].decode())]
    require(live["index.html"] == render(template["index.html"], rows), "unapproved HTML change")
    return rows


def read_state(revision):
    require(git("rev-parse", "HEAD:site").decode().strip() == TEMPLATE, "unapproved template")
    require(git("ls-tree", "--name-only", revision).decode().splitlines() == list(FILES), "invalid tree")
    require(all(line.startswith(b"100644 blob ") for line in git("ls-tree", revision).splitlines()), "invalid mode")
    template = {n: git("show", "HEAD:site/" + n) for n in FILES}
    live = {n: git("show", revision + ":" + n) for n in FILES}
    rows = validate(template, live, revision == BASE)
    return template, live, rows


def candidate(template, live, rows, day, ms):
    require(not rows or rows[0][0] <= day, "future record")
    if rows and rows[0][0] == day:
        return None
    new_rows = ([(day, ms)] + rows)[:7]
    updated = dict(live, **{"index.html": render(template["index.html"], new_rows)})
    require(validate(template, updated) == new_rows, "round trip failed")
    return updated


def commit(parent, updated):
    entries = []
    for name in FILES:
        blob = git("hash-object", "-w", "--stdin", data=updated[name]).strip().decode()
        entries.append(f"100644 blob {blob}\t{name}\n")
    tree = git("mktree", data="".join(entries).encode()).strip().decode()
    rev = git("-c", "user.name=github-actions[bot]", "-c",
              "user.email=41898282+github-actions[bot]@users.noreply.github.com",
              "commit-tree", tree, "-p", parent, "-m", "E2: record verified Pages sample").decode().strip()
    require(read_state(rev)[1] == updated, "commit mismatch")
    return rev


def request_if_missing(revision):
    # Observe branch-triggered builds first. Never retry a failed Pages deployment.
    repo = "repos/Taiki-Wada/ai-web-lab"
    time.sleep(15)
    result = json.loads(subprocess.check_output(
        ["gh", "api", f"{repo}/actions/runs?head_sha={revision}&branch=gh-pages"]))
    builds = [r for r in result["workflow_runs"] if r["head_sha"] == revision
              and r["path"] == "dynamic/pages/pages-build-deployment"]
    if builds:
        require(any(r["conclusion"] in (None, "success") for r in builds), "Pages build stopped")
        print("Found existing Pages build, no new request")
        return
    subprocess.run(["gh", "api", "--method", "POST", repo + "/pages/builds"], check=True)


def publish(revision):
    require(os.environ.get("GITHUB_REF") == "refs/heads/main" and
            os.environ.get("GITHUB_REPOSITORY") == "Taiki-Wada/ai-web-lab", "unexpected target")
    subprocess.run(["git", "push", "origin", revision + ":refs/heads/gh-pages"], check=True)
    request_if_missing(revision)


def run(parent, write=False, inject=False):
    template, live, rows = read_state(parent)
    if inject:
        del live["style.css"]
        validate(template, live, parent == BASE)
        raise RuntimeError("missing file was accepted")
    ms = measure(live)
    today = datetime.now(JST).date()
    updated = candidate(template, live, rows, today, ms)
    if updated is None:
        print("Verified, already recorded for", today)
        return
    print("Validated sample", today, ms, "ms")
    if not write:
        return
    revision = commit(parent, updated)
    print("Approved content", parent, "->", revision, flush=True)
    publish(revision)
    for attempt in range(1, 13):
        time.sleep(15)
        if measure(updated, previous=live["index.html"]) is not None:
            print("Verified public revision", revision, "on check", attempt)
            return
        print("Previous version still live", attempt, flush=True)
    raise TimeoutError("Pages release not observed within 12 checks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--inject-missing", action="store_true")
    options = parser.parse_args()
    head = git("rev-parse", "refs/remotes/origin/gh-pages").strip().decode()
    run(head, options.publish, options.inject_missing)
