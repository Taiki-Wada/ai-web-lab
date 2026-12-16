# AI Web Lab

Experimental platform for autonomous AI-driven web development and operations.

AIによるWebサイトの自律開発・運営モデルを構築し、実測する実験プロジェクトです。サイト完成は手段であり、主成果は再利用可能な運営基盤と検証結果です。

## Start here

- [プロジェクト憲章・実験方針](docs/CHARTER.md)
- [AI共通作業ルール](AGENTS.md)
- [実験記録とサイト選定](docs/EXPERIMENTS.md)

[作業時間計算機を使う](https://taiki-wada.github.io/ai-web-lab/) · [ソース](site/index.html)

手元では `site/index.html` をブラウザで開けます。リポジトリ直下で `node --test`（Node.js 22）を実行すると計算と画面処理を検査します。運営の試験は `python -B -m unittest discover -s scripts`。追加パッケージは不要です。

初期実行エージェント: Codex。Claude Code等は将来の比較・代替対象。GitHubは共通管理基盤。

## E2の運営手順

[日次点検](https://github.com/Taiki-Wada/ai-web-lab/actions/workflows/e2.yml)は毎日23:03 JST予定。制御ファイルをmainに導入した際と手動起動時も同じ検査を行います。日付は実行時の日本時間です。公開前の3ファイルの取得・一致を測り、直近7回の成功記録だけをHTMLに反映します。同日2回目は照合のみ。AIや外部データは使いません。

- 検証時は `git fetch origin` の後に `python -B scripts/verify_pages.py` を実行。固定テンプレート、取得した origin/gh-pages の内容、公開URLを照合します。ローカルの site/ 自体に点検履歴は入りません。
- 配信元は gh-pages。通常の開発用には使いません。E2は早送り更新後15秒待ち、対象コミットのPages実行が見つからない場合のみビルドを1回要求します。配信確認は旧版が返る場合のみ15秒おきに最大12回。E2の失敗・取消の次は公開前に停止します。
- 緊急時はActionsで当該ワークフローを無効にし、進行中の実行を取り消します。既に配信が始まったものは別途確認します。公開版と配信元に差が残った場合は、最後に照合済みのツリーを新規コミットで復元して再照合します。原因解消後にmainの手動実行で resume を選択すると、前回の失敗による停止だけが解除されます。内容検査は省略できません。

公開リポジトリのため、認証情報・個人情報・機密情報は格納しません。
