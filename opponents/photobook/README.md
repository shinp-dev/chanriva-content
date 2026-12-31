# 旧版向けの写真一覧（v1）

アカウント不要版のフォトブックには [対戦パックの画像](../README.md) を使います。このフォルダーの `index.json` と `animals.json` は参照されません。以下は旧写真一覧に対応するクライアントの保守手順です。

- 公開一覧: `https://raw.githubusercontent.com/shinp-dev/chanriva-content/main/opponents/photobook/index.json`
- 形式: `{"schemaVersion":1,"covers":{"pack-id":"https://raw.githubusercontent.com/shinp-dev/chanriva-content/main/opponents/photobook/covers/pack-id-v1.webp"}}`
- キーは `opponents/index.json` に存在する pack ID。写真がないパックにはキーを追加しません。写真集対応クライアントは従来のパック画像を使えます。
- 画像は静止 WebP、1 MiB 以下、各辺 2048px 以下。縦 2:3 を推奨。文字・ロゴ・外枠は画像に入れません。
- 追加・差し替え時は `covers/<pack-id>-v<N>.webp` を作り、この一覧から参照します。公開済みの画像は上書き・削除せず、差し替えは新しいバージョン番号で行います。
- 既存の対戦パックの manifest、ZIP、配信インデックスの変更は不要です。

写真と `index.json` を同じ PR で追加し、次の検証を実行します。Pillow は既存の `scripts/opponent-requirements.txt` で導入できます。

```sh
python scripts/photobook.py
python -m unittest discover -s scripts -p test_photobook.py
```

初期3点のカバーは生成画像です。動物の実在の撮影記録ではありません。

## どうぶつ個別の写真（任意）

`animals.json` は、1体ずつ選ぶ「どうぶつ」の写真一覧です。パックのカバー一覧や解放条件、対局用データは変更しません。このファイルがない場合や未掲載のどうぶつでは、アプリが同梱画像などを使います。

- 公開一覧: `https://raw.githubusercontent.com/shinp-dev/chanriva-content/main/opponents/photobook/animals.json`
- キーは `opponents/packs/animal/manifest.json` のプレイヤー ID。各どうぶつに1〜8枚まで、重複のない URL を表示順に並べます。先頭が最初に見える写真です。
- 配置先は `animals/<player-id>-<slug>-v<N>.webp`。スラッグは半角小文字と数字のまとまりをハイフンでつなぎ、バージョンは1以上。例: `chick-portrait-v1.webp`。
- カバーと同じく静止 WebP、1 MiB 以下、各辺 2048px 以下。差し替える場合は、同じファイル名を上書きせずバージョンを進めてから一覧を更新します。
- 生成した写真は、実在の動物の撮影記録ではありません。

```json
{
  "schemaVersion": 1,
  "players": {
    "chick": [
      "https://raw.githubusercontent.com/shinp-dev/chanriva-content/main/opponents/photobook/animals/chick-portrait-v1.webp",
      "https://raw.githubusercontent.com/shinp-dev/chanriva-content/main/opponents/photobook/animals/chick-play-v1.webp"
    ]
  }
}
```

写真と `animals.json` を同じ PR に入れて、上記の検証コマンドを実行します。写真ファイルの公開は従来のカバーと同じくリポジトリの `main` 経由です。
