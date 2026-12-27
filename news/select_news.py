"""Select at most three unpublished stable releases from a GitHub JSON snapshot."""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

SOURCES = {'openai/codex', 'anthropics/claude-code', 'ollama/ollama',
           'openai/openai-python', 'microsoft/vscode', 'google-gemini/gemini-cli'}


def select(rows, now, history='', days=1):
    picks = {}
    for item in sorted(rows, key=lambda row: row['published_at'], reverse=True):
        repo = item['repo']
        if repo not in SOURCES or item.get('draft') or item.get('prerelease'):
            continue
        date = datetime.fromisoformat(item['published_at'].replace('Z', '+00:00'))
        link = 'https://github.com/' + repo + '/releases/tag/' + quote(item['tag_name'], safe='/')
        if not now - timedelta(days=days) < date <= now:
            continue
        if link != item['html_url'] or '(' + link + ')' in history:
            continue
        if not item['body'] or len(item['body'].strip()) < 100:
            continue
        picks.setdefault(repo, link)
    return list(picks.values())[:3]


if __name__ == '__main__':
    history = '\n'.join(p.read_text(encoding='utf8') for p in Path(__file__).parent.glob('*.md'))
    print(json.dumps(select(json.load(sys.stdin), datetime.fromisoformat(sys.argv[1]), history)))
