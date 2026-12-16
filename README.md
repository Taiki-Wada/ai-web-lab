# AI Web Lab

Experimental platform for autonomous AI-driven web development and operations.

AIによるWebサイトの自律開発・運営モデルを構築し、実測する実験プロジェクトです。サイト完成は手段であり、主成果は再利用可能な運営基盤と検証結果です。

## Start here

- [プロジェクト憲章・実験方針](docs/CHARTER.md)
- [AI共通作業ルール](AGENTS.md)
- [実験記録とサイト選定](docs/EXPERIMENTS.md)

初回試作は [作業時間計算機](site/index.html) です。手元で `site/index.html` をブラウザで開けます。テストは Node.js 22 でリポジトリ直下から `node --test` を実行します。追加パッケージは不要です。

初期実行エージェント: Codex。Claude Code等は将来の比較・代替対象。GitHubは共通管理基盤。

現在は環境準備・初期実験段階です。Webサイト公開、自動起動、無人運営は未検証です。初回タスクは憲章の第6節を参照してください。

公開リポジトリのため、認証情報・個人情報・機密情報は格納しません。
