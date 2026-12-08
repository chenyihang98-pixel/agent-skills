<h3 align="center">
  <a href="README.md">简体中文</a> &nbsp;|&nbsp; <a href="README.en.md">English</a> &nbsp;|&nbsp; 日本語
</h3>

<h1 align="center">doc2site</h1>

<p align="center"><b>文書を、オフラインで開ける 1 ページの閲覧サイトにします。</b></p>

<p align="center"><a href="../../README.ja.md">agent-skills</a> のスキルの 1 つです</p>

PDF、Word、Markdown、あるいはチャットに貼り付けた文章を渡すと、Web ページが 1 つ返ってきます。左側の目次は見出しから作られ、本文は元の文章のままです。

ページにあるもの：

- **目次**：見出しの階層どおりに並び、どの階層も折りたためます。幅はドラッグで変えられます
- **検索**：すべての文書をまとめて検索します
- **キーワードジャンプ**：本文に見出しのキーワードが出てくると、クリックでその見出しへ移動できます。右下のボタンで元の位置に戻れます
- **数式**：コードで書かれた数式は組版して表示します。クリックすると元のコードを確認できます
- **文字サイズ**と**ライト / ダーク**
- ボタンの表記は中国語・英語・日本語から選べます

ページは HTML ファイル 1 つです。ネットワークがなくても開けるので、そのまま人に渡せます。

## しくみ

2 段階で作ります。

1. エージェントが、渡された内容を「文書パッケージ」に整理します。Markdown ファイル数個と `site.json` です。節の分け方、見出し、キーワードはここで決めます。
2. スクリプトがパッケージを検査し、そこからページを生成します。

ページのコードをエージェントが書くことはないので、同じパッケージからは毎回同じページができます。元の文書が Markdown かプレーンテキストの場合、スクリプトはパッケージと元の文書を 1 文字ずつ照合し、違いがあれば止まります。

パッケージの書き方は [references/package.md](skills/doc2site/references/package.md) にあります（中国語）。

## インストール

Codex では、`plugins/doc2site/skills/doc2site` フォルダーを `~/.agents/skills/` か、リポジトリ内の `.agents/skills/` にコピーします。

このリポジトリをプラグインの配布元として追加することもできます。

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

Python 3.10 以上が必要です。ほかに入れるものはなく、生成時にダウンロードも行いません。

## 使い方

エージェントに「この資料をサイトにして」と頼むか、`$doc2site` と入力します。

パッケージを自分で書いて、スクリプトを直接実行することもできます。[examples/skill-intro](examples/skill-intro) がサンプルです。リポジトリのルートで実行します。

```
python plugins/doc2site/skills/doc2site/scripts/build.py plugins/doc2site/examples/skill-intro -o out
```

## 既知の問題

- 数式は一部の書き方にしか対応していません。`aligned` などの環境や独自定義のコマンドは未対応で、その場合は元のコードのまま表示します
- 数式の見た目は、端末に入っている数式フォントに左右されます
- PDF と Word はエージェントが読み取るため、精度はエージェント次第です。この部分は照合できる元のテキストがありません
- かなり古いブラウザーでは数式を表示できません
- `SKILL.md` とスクリプトのメッセージは中国語です

## ライセンス

[MIT](../../LICENSE)。同梱しているサードパーティ製コンポーネントは [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) にまとめています。
