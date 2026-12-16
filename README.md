# AI Web Lab

Experimental platform for autonomous AI-driven web development and operations.

AIによるWebサイトの自律開発・運営モデルを構築し、実測する実験プロジェクトです。サイト完成は手段であり、主成果は再利用可能な運営基盤と検証結果です。

## Start here

- [プロジェクト憲章・実験方針](docs/CHARTER.md)
- [AI共通作業ルール](AGENTS.md)
- [実験記録とサイト選定](docs/EXPERIMENTS.md)

[作業時間計算機を使う](https://taiki-wada.github.io/ai-web-lab/) · [ソース](site/index.html)

手元では `site/index.html` をブラウザで開けます。リポジトリ直下で `node --test`（Node.js 22）を実行すると計算と画面処理を検査します。`python scripts/verify_pages.py`（Python 3、Git）は公開中の3ファイルを現在のコミットの `site/` と照合します。いずれも追加パッケージ不要です。

初期実行エージェント: Codex。Claude Code等は将来の比較・代替対象。GitHubは共通管理基盤。

E1で初回公開と復元を検証しました。配信元は `gh-pages` です。このブランチを更新すると公開されます。`main` の変更だけでは公開されません。定期起動・無人運営は未実施です。

公開リポジトリのため、認証情報・個人情報・機密情報は格納しません。
