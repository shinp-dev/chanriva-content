# 対戦パック写真集 CMS（v1）

対戦パックの本体とは独立した、任意の写真カバー一覧です。旧版は従来どおりの対戦パック配信データを使用します。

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
