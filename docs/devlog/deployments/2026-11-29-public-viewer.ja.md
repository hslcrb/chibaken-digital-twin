# 11月29日・公開ビューアの配備と切り戻し

[한국어](2026-11-29-public-viewer.ko.md) · [English](2026-11-29-public-viewer.en.md) · [日本語](2026-11-29-public-viewer.ja.md) · [Index](../README.md)

11月24日時点で、本番、Pages既定、ハッシュ付き配備先に別々のAccess規則があった。11月29日に**独自の本番ドメインだけ認証なしで公開**した。Pages側の規則、DNS、GitHubの公開設定、他サイトのポリシーは変更していない。

独自ドメインだけを宛先に持つ専用アプリに公開用規則を1件追加し、既存のGoogle・メールPIN規則は残した。Pagesで対象コミットの配備と独自ドメインへの反映を確かめてから適用した。切り戻す際は同アプリの新規公開規則だけを削除し、認証なしのルート・詳細・GLBで再びログインを要求するか確認する。共有ポリシーやエイリアスは変更不要である。

| 未認証リクエスト | 公開前 | 公開後 |
| --- | --- | --- |
| 本番ルート | Access 302 | 200、ヘッダーのソースリンク確認 |
| 本番・弥富の直接URL | 個別の事前結果なし | 200 |
| 本番・弥富のGLB | 個別の事前結果なし | 200、`glTF`ヘッダーを確認 |
| Pages既定・ハッシュ付き配備先 | 制限を残す方針 | いずれもAccessへ302 |
| 本番・新川の直接URL | 記録なし | 18時台KSTの再確認で200 |

HTTP検証の対象はHTMLと静的資産であり、実機の描画結果ではない。配備とアクセスは別々に検証した。

[Public viewer](https://twin.chibaken.rhee.life/) · [Yatomi](https://twin.chibaken.rhee.life/?view=sakura-yatomi) · [Shinkawa](https://twin.chibaken.rhee.life/?view=yachiyo-shinkawa) · [`42ad280f`](https://github.com/hslcrb/chibaken-digital-twin/commit/42ad280fec37a52d55f59296a86043e94f8d529c) · [2026-11-24 historical rollout](../../2026-11-24-access-rollout.ko.md)
