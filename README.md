# 高齢協 公式サイト Astro＋Markdown 全面移行試作
2026-12-23。現行Google Sites公開ページのみ対象。既存Astroリポジトリ（okinawa-koureikyou/okinawa-koureikyou-web）の技術を再利用した独立した安全なソース一式。旧簡易認証・非公開ページ・旧求人情報は含めない。
## 更新方法
- 通常の更新は src/content/pages/ 内のMarkdownを編集。ホームの料金表は home-fees.md、理事長挨拶は home-greeting.md。各事業・求人・配彩だよりは migrated/ 内。
- 組合員数、出資金、共通連絡先、ナビゲーションは src/data/official-site.json を1箇所更新。
- 上下バナーとメニューは src/layouts/OfficialLayout.astro、配色・文字・レスポンシブは src/styles/official.css。
- 写真は public/images/ 内。25種類の追加公開画像をローカル保存。PDF生成と組合加入案内の既存公開実装は変更せず apply サブドメインへリンク。
- npm ci と npm run build で16ルートを生成。npm run dev でプレビュー。Node 22.12以上。GitHub Pagesではビルド済み dist を成果物として公開。旧リポジトリ全体をビルド対象にしない。
- 現行wwwドメイン直下での運用が前提。別のベースパスを使うときはMarkdownの内部リンクも対応させる。
- 検証版は noindex・確認用バナーを残す。本番切替の承認後にのみ除外する。DNS、既存Google Sites、メール、applyサブドメインは今回は変更しない。
## 変更点・照合
- 12種類の公開ページ、ホーム旧URL・採用情報旧URL・加入案内旧URLの案内、検索ページ=16ルート。
- 採用案内の4エリアボタンは現行サイトの誤った同一行き先を解消。
- 既存配食サービスの詳細料金表8行を静的HTML表に再現。事業所の地図は4件のGoogle Mapsリンクとして維持。
- 10追加ページの本文は元ページと空白等を除き100%照合、PC全ルート表示および内部参照を検証。
- 個別の公開情報の正式性（料金・求人・医療的記述など）は新規に判断せず表示元の内容を維持。責任ある担当者による最終照合、実機スマホ点検、公開承認・DNS切替は残る。2026-12-23に対象リポジトリの連携許可を確認。

## GitHub Pagesへの移行準備（追加）
`SITE_BASE=/okinawa-koureikyou-web/` で既存のGitHub Pagesサブパス向け、`SITE_BASE=/` で公式ドメイン向け。環境変数 `PUBLIC_OFFICIAL_SITE=true` は本番切替承認後のみ指定。GitHub Actionsのビルド・検査・デプロイWorkflowと切替手順は docs/RELEASE_RUNBOOK.md（重要：ルートA・MX・applyを変更しない）。`node tools/check-build.mjs` で16ルートと全内部参照を確認する。両モードで検証済み。
