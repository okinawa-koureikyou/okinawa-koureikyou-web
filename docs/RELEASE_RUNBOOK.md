# 高齢協公式サイト 本番切替手順書（2026-12-23、実行前）
## 状態
- 12種類の公開ページ＋旧URL3つ＋検索=16ルート。PC確認済み。2026-12-23、320・390・768pxのブラウザ表示幅で合計48通り確認、外側横スクロール・ボタン文字のはみ出し/本文欠落0件。390pxでお問い合わせのボタン全文・モバイルメニューから配彩だよりへの遷移を実際に確認。iPhone/Android実機ではない。
- GitHub Pages用のサブパスビルド（確認向け）と独自ドメイン直下の正式ビルドをローカル検証済み。両方16ルート、729参照、エラー0。今回の正式ビルドは公開していない。
- 2026-12-23、対象リポジトリ限定の連携許可を確認。作業ブランチでレビューし、mainと公式サイトは承認まで維持する。
## 1. GitHubへの反映
1. 所有者アカウントで https://github.com/apps/chatgpt-codex-connector/installations/select_target を開き、対象リポジトリだけを許可。権限の確認後、既存リポジトリ main は直接上書きせず移行作業ブランチへ清浄な本ソース一式を反映。旧版はGit履歴に保持し、旧ブラウザ内簡易認証ページを現行の生成対象に残さない。
2. PRで差分確認、CI成功、必要な承認を得て main にマージ。GitHub Pagesの設定でビルド方式を GitHub Actions とする。旧Workflowはこのファイルで置換する。
3. リポジトリ変数 OFFICIAL_SITE_LIVE は未設定/falseのまま、https://okinawa-koureikyou.github.io/okinawa-koureikyou-web/ で検証。検索除外と確認用バナーあり。GitHub PagesのURLは公開なので、公開済み本文のみを置く。
4. 最新公式ページとの最終差分照合、iPhone/Android実機確認。正式な料金・求人・案内は事務局に確認。なお現行の組合加入PDFページは維持、フォームの西暦・必須項目・押印条件は別途本部回答待ち。
## 2. DNSの読み取り確認（2026-12-23）
- DNS権威NS: ns1.value-domain.com、ns2.value-domain.com。
- www CNAME: ghs.googlehosted.com（TTL 100秒）。現行Google Sites。
- ルート（okinawa-koureikyou.com）のA: 160.251.151.175、MX: 優先度10でルート自身を参照。ルートAをGitHub Pagesへ置き換えるとメールの経路を壊すおそれがある。**ルートA/MX/TXT/NSその他は絶対に変更しない。**
- apply CNAME: custom-domains.chatgpt.site（TTL 3600秒）。申込書ページのため変更しない。
- 方針：本番移行は www のみ。ルートドメインのWeb転送が必要なら、メールのAを維持したまま現在サーバーのHTTPリダイレクトを担当者と検討する。今回は対象外。
## 3. 本番切替（別途明示承認後）
- GitHub Pagesのカスタムドメインは www.okinawa-koureikyou.com のみ。GitHubのドメイン所有権確認、カスタムドメイン設定、HTTPS確立の順番に従う（公式手順：https://docs.github.com/ja/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site）。
- OFFICIAL_SITE_LIVE=true を設定してGitHub Actionsで正式ビルド（ルートパス、noindex・確認表示は除去）。GitHub Pages上の成果物が正しいこと、内容承認、DNS変更承認を確認。
- Value Domain側で www のCNAMEだけを ghs.googlehosted.com → okinawa-koureikyou.github.io に更新。リポジトリ名はCNAMEの値に含めない。DNS検証・HTTPSの有効化を確認。移行直後は時間差があるため、旧Google Sitesとその設定を維持しておく。
- 主要16ルート、申込書/加入案内への遷移、電話・メールのリンク、画像・価格・求人、HTTPS証明書、メール送受信（別途許可されたテスト）を確認。
## 4. 戻し
- 問題発生時は www CNAME を ghs.googlehosted.com に戻す。Google Sitesを削除しない。DNS/HTTPSの回復を確認。GitHubのドメイン設定とOFFICIAL_SITE_LIVEの状態は関係者と確認して戻す。ルートA、MX、TXT、apply、NSは最初から変更しない。
- 実行者・確認日時・差分・DNSの旧/新値・作業記録を残す。
