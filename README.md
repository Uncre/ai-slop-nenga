# AI Slop 年賀状 🎍

餅を焼いただけなのに、プロダクトをローンチした気分になれる年賀状。

[Slopstrap](https://slopstrap.mikelacher.com/) の着想を日本のお正月に持ち込んだ非公式のパロディです。図案は独自のインラインSVG。文章は [逆yomiyasu の対応表](skills/slop-nenga/patterns.md) に沿って、わざと回りくどくしています。

![初夢クラウドの2027年版](preview.png)

## ブラウザで作る

リポジトリをダウンロードし、[index.html](skills/slop-nenga/assets/index.html) をChromeで開きます。通信もアカウントも不要です。年、見出し、本文、署名を編集できます。盛り具合を上げると光輪や干支印、架空の成長率が加わります。

- PNG保存で1800×2664pxの一枚絵にできます。
- HTML保存で画像を含む編集可能なファイルを持ち運べます。元写真のメタデータも含まれ得ます。公開前に確認してください。
- 印刷ははがき縦100×148mmを想定しています。余白と倍率はプレビューで確認してください。
- 長い行は横に縮むので適宜改行してください。日本語フォントと絵文字の表示は端末に依存します。

### 文面と背景を組み合わせる

文面は初夢クラウド、寝正月の障害報告、お年玉の料金改定、初詣のリリースノート、おせちの年次レポート、親戚会議のAI議事録から選べます。切り替わるのは見出しと本文です。編集済みの場合は確認が出ます。

背景は初夢ネオン、朱の青海波、深緑の市松、桜の花びら、紺碧の雪、墨と金箔、紫の麻の葉、電脳ストライプ、夕焼けの七宝、銀河の星屑の10種類です。文面と背景の組み合わせはHTML保存後も変更できます。

## Cloudflare Pages で公開する

Git連携でこのリポジトリを選び、ルートディレクトリはリポジトリ直下、出力ディレクトリは `docs` に設定します。ビルドコマンドは不要です。

共有画像は `docs/og.png`（1200×630px）です。`functions/index.js` がアクセス先のドメインに合わせて OGP の URL を絶対URLにします。この処理には Pages Functions が必要です。`docs` だけを手動アップロードすると画像のURLは相対指定のままです。

公開対象は [docs/index.html](docs/index.html) です。写真や個人用の保存ファイルを docs に入れないでください。ページは外部サービスに画像や文面を送信しません。

## Codex で使う

[skills/slop-nenga](skills/slop-nenga) をフォルダごとユーザーの ~/.agents/skills/ にコピーして新しいセッションで呼び出します。yomiyasu のインストールは不要です。

> $slop-nenga 2027年、友達向け。寝正月を障害報告にして。全部盛りで。

> $slop-nenga 添付した犬の写真をそのまま使って。署名はポチ。

> $slop-nenga 添付写真をImageGenで金箔風に加工して配置して。

> $slop-nenga 宇宙で餅を焼く羊を生成して年賀状に入れて。

画像生成・加工には対応するエージェント環境が必要です。ブラウザ単体ではPNG、JPEG、WebPの直接配置ができます。

## コマンドで作る

Python 3.9以降の標準ライブラリで動作します。出力先は新しいファイル名を指定します。

```sh
python skills/slop-nenga/scripts/build.py card.html --year 2027 --sender "もち部" --slop 3
```

任意で `--copy message.txt`（UTF-8）、`--headline "謹賀新年"`、`--image photo.jpg` を追加します。

## 開発

編集元は `skills/slop-nenga/assets/index.html` です。変更後はこのファイルを `docs/index.html` にコピーしてください。テストで両者の一致を確認します。

Chromeとuvがある環境で `uv run --no-project --with playwright python test.py` を実行すると、プレビューを更新し、保存と再読込を確認します。サンプルの写真や署名は架空のものだけにしてください。

MIT License
