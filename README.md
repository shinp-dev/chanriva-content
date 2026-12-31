# ちゃんりばの対戦相手を配信する

アカウント不要版の「気軽に遊ぶ → 対戦相手のフォトブック」には、対戦相手ごとに1ページが並びます。日常の編集先は [opponents/packs/](opponents/packs/) です。通常の追加・写真変更にアプリの再リリースや公式サイトの更新は不要です。

1. [対戦パックの追加・更新手順](opponents/README.md) に沿って、作業ブランチで `manifest.json` と `assets/` を編集します。
2. パックを生成・検証し、編集元、新しい ZIP、[対戦相手の一覧](opponents/index.json) を同じ PR に含めます。**承認後に main へ反映すると配信されます。**
3. アプリのプロセスを起動し直し、フォトブックで相手を選んで対局を確認します。[反映されないときの確認手順](https://github.com/shinp-dev/othello/blob/main/docs/opponent-packs.md#表示されないとき) も参照してください。

リアルイベントの編集先は [chanriva-events](https://github.com/shinp-dev/chanriva-events) です。[アプリ本体の運用手順](https://github.com/shinp-dev/othello/blob/main/docs/operations.md) にも両方の入口があります。

## 旧版との互換性

ルートのカード一覧と [旧写真一覧](opponents/photobook/README.md) は当時の対応クライアント向けです。アカウント不要版のフォトブックはこれらを参照しません。[配信チェック](.github/workflows/validate.yml) は互換性維持のため、対戦パックに加えてカードと旧写真一覧も検証します。

<details>
<summary>旧版のガチャ・リバーシ図鑑用カードを保守する場合のみ</summary>

- [index.json](index.json) は旧版のカードパック一覧です。編集元は [packs/](packs/) 内の各 `manifest.json`、`cards.json` と任意の `assets/`、配信物は [dist/](dist/) 内の ZIP です。[スキーマ](schema/) は対戦パックと別です。
- `schemaVersion` は 1 です。公開済みのカード ID は変更・再利用せず、パックの変更ごとに `version` を上げます。
- `type` は `trivia`、`book`、`history`、`person`、`collab` の5種類、`rarity` は `common`、`rare`、`special` の3種類です。旧アプリで未対応のカテゴリを追加しないでください。
- `sourceUrl` と `externalUrl` は HTTPS に限ります。任意の `imagePath` には `assets/` 内の WebP、PNG、JPEG を指定します。画像がない場合は旧アプリがカテゴリの標準アイコンを表示します。
- リポジトリ直下で `python scripts/build.py`、`python scripts/validate.py` の順に実行し、一覧のサイズと SHA-256 が ZIP に一致することを確認します。

</details>
