# 対戦パックの追加・更新

アカウント不要版のフォトブックは [対戦パック一覧](index.json) から、掲載期間内の全パックの対戦相手を1人ずつ表示します。既存の動物も新しい相手も同じ形式です。

## 1. 作業ブランチで編集する

1. 新しいパックは [1人分の例](packs/snow-dawn-wetland/manifest.json) を参考に、`opponents/packs/<packId>/` に `manifest.json` と `assets/` を用意します。パックの `id` をフォルダー名に合わせ、`players` に対戦相手を記載します。[入力仕様](schema/manifest.schema.json) に従い、タイトル・説明・名前には英語（必須）と日本語（推奨）を設定します。
2. 新規なら `schemaVersion` と `version` はともに 1 です。**既存のパックは `version` を公開済みの最大値より大きくします。** 写真だけの変更、相手の追加、以前の内容に戻す場合も同様です。攻略状況はパック ID とプレイヤー ID の組で管理するため、公開済みの ID を変更したり、別の相手に流用したりしません。
3. `banner` と各相手の画像を指定します。フォトブックには `portrait` を使います。バージョン1で同じ ID のアプリ同梱写真がある場合だけ同梱分が優先されます。結果画像は相手の視点で、利用者の勝利時は `loseImage`、敗北・引き分け時は `winImage` です。

## 2. 生成して確認する

リポジトリ直下で実行します。初回は Python 3.12 の仮想環境で `python -m pip install -r scripts/opponent-requirements.txt` を実行します。

```sh
python scripts/opponents.py build
python scripts/opponents.py validate
python -m unittest discover -s scripts -p test_opponents.py
git status --short
```

編集元、新しい `opponents/dist/<packId>-v<version>.zip`、生成された `opponents/index.json` を同じ PR に含めます。公開済み ZIP は上書き・削除せず残します。検証ではサイズ・SHA-256・マニフェスト・画像を照合します。同じ版の内容変更が拒否されたら、版番号を確認してください。

**承認後に main へ反映すると配信されます。** [配信チェック](../.github/workflows/validate.yml) は main 更新時に生成物の差分を書き戻す場合があります。反映後は検証端末でアプリのプロセスを終了して起動し直し、フォトブックから相手を選んで1手打ちます。準備後はオフラインで再起動し、再戦も確認します。

## 表示順・期間・強さ

- パックは `home.section`（FEATURED → CHALLENGES）、`home.order`、ID の順に並びます。パック内は `order`、ID の順です。`home.style` には HERO または COMPACT を指定します。
- `requires` は旧版互換用です。同じパック内の相手だけを指定し、循環を避けます。前提のない相手は `[]` です。アカウント不要版では未攻略でも全員と対戦でき、待ったを使わず勝つと攻略済みになります。
- 掲載期間は端末時計で判定します。日時には時差を付け、`availableFrom` 以上、`availableUntil` 未満が表示対象です。常設パックを最低1つ残します。
- `edaxLevel` は1〜4です。NATURAL は局面ごとの重みと評価差で手を選び、SERIOUS は最善手を選びます。どちらにも `moves`、`think`、`tension` の設定が必要です。評価データや定石ファイルはパックに含めません。

## 配信の上限と復旧

- [一覧](schema/index.schema.json) は128 KiB・32パックまで。1パックは64人、マニフェストは1 MiB、ZIP は32 MiB・展開後64 MiB・256項目までです。
- 画像は静止画の WebP・PNG・JPEG を使い、1枚8 MiB、各辺2048 px までです。`assets/portrait.webp` のようにファイル名には半角英小文字・数字・ハイフン・アンダースコアを使います。ZIP に入れるのはマニフェストと参照画像だけです。
- アプリはプロセス起動時に [公開一覧](https://raw.githubusercontent.com/shinp-dev/chanriva-content/main/opponents/index.json) を照合し、追加・更新・破損修復が必要なパックだけを取得します。メニューを開き直しても再取得しません。
- 一部の ZIP が不正でも正常なパックは更新でき、失敗した相手は利用可能な旧版やアプリ同梱分があれば表示します。一覧全体の取得・検証に失敗した場合は保存済み一覧、なければ同梱分を使います。「更新してください」が出たら通信を確認して「更新」を押します。[障害対応とログ](https://github.com/shinp-dev/othello/blob/main/docs/opponent-packs.md#表示されないとき) を確認し、棋譜を保持するためにアプリのデータは消去しません。

アプリ同梱分を変更する際だけ、アプリ側の `app/src/main/assets/opponents/` に対象の一覧と同一の ZIP をそろえ、`othello` 直下で `python3 tools/check_opponent_baseline.py --content-root ../chanriva-content` を実行します。日常の追加では同梱分の更新は不要です。
