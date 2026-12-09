<h3 align="center">
  <a href="README.zh-CN.md">简体中文</a> &nbsp;|&nbsp; <a href="README.md">English</a> &nbsp;|&nbsp; 日本語
</h3>

<h1 align="center">doc2site</h1>

<p align="center"><b>文書を、オフラインで開ける 1 ページの閲覧サイトに変換します。</b></p>

<p align="center"><a href="../../README.ja.md">agent-skills</a> に含まれるスキルです</p>

<p align="center">
  <img src="images/demo.ja.png" alt="doc2site が生成したページ" width="880">
</p>

PDF、Word、Markdown、またはチャットに貼り付けたテキストを入力すると、Web ページを 1 つ出力します。左側の目次は見出しから生成し、本文は原文のまま変更しません。

ページの機能：

- **目次**：見出しの階層に沿って並びます。各階層は折りたたみ可能で、幅はドラッグで調整できます
- **検索**：すべての文書を対象に検索します
- **キーワードジャンプ**：本文に見出しのキーワードが現れると、クリックでその見出しに移動できます。右下のボタンで元の位置に戻れます
- **数式**：コードで記述された数式を組版して表示します。クリックすると元のコードを確認できます
- **文字サイズ**の調整と**ライト / ダーク**の切り替え
- 画面の表記は中国語・英語・日本語に対応しています

ページは単一の HTML ファイルです。ネットワーク接続なしで閲覧でき、そのまま共有できます。

## デモ

筆者（[CHEN98](https://qiita.com/CHEN98)）が Qiita で公開している LLM の解説記事 7 本を入力とし、エージェントに「この 7 本の文書をサイトにしてください。」と指示して、2 つのモデルで 1 回ずつ実行しました。生成されたページは次のとおりです。

| モデル | ページ |
|---|---|
| `claude-sonnet-5-5` | [開く](https://chenyihang98-pixel.github.io/agent-skills/doc2site/ja/claude/) |
| `gpt-6.2-sol` | [開く](https://chenyihang98-pixel.github.io/agent-skills/doc2site/ja/gpt/) |

2 つのページの本文は同一です。サイト名、目次の短い見出し、キーワードは、それぞれのモデルが決めたものです。

元の記事は Qiita で公開しています。7 本の一覧は[こちら](https://qiita.com/CHEN98/stocks/4f9c47a632be1413f378)です。

- [LLM とは何か？その歴史、仕組み及び学習プロセスを基礎から解説](https://qiita.com/CHEN98/items/9c534d12b8ecd595a1d2)
- [LLM のトークンとは？仕組みから API 料金・コスト削減までわかりやすく解説](https://qiita.com/CHEN98/items/a9a76a4d8116a94ebe01)
- [LLM のコンテキストとは何か？コンテキストウィンドウと管理方法をわかりやすく解説](https://qiita.com/CHEN98/items/0051981a5b6df920b567)
- [RAG とは何か：LLM に資料を調べさせてから答えさせる仕組み](https://qiita.com/CHEN98/items/0b2d40fc46bd567a5582)
- [プロンプトの基本構造とプロンプトエンジニアリングの変遷](https://qiita.com/CHEN98/items/6a1dbe39d5b95e5b9965)
- [MCP とは何か](https://qiita.com/CHEN98/items/578b188526aa853b73e4)
- [AI エージェントと Agent Skills の基礎を徹底解説](https://qiita.com/CHEN98/items/c8bb47f0b0aabcffdb92)

## しくみ

2 段階で生成します。

1. エージェントが入力内容を「文書パッケージ」に整理します。パッケージは複数の Markdown ファイルと `site.json` で構成されます。節の分割、見出しの作成、キーワードの選定はこの段階で行います。
2. スクリプトがパッケージを検証し、その内容に基づいてページを生成します。

ページのコードはエージェントが記述しないため、同じパッケージからは常に同じページが生成されます。原文が Markdown またはプレーンテキストの場合、スクリプトはパッケージと原文を 1 文字ずつ照合し、差異があれば生成を中止します。

パッケージの形式は [references/package.md](skills/doc2site/references/package.md) に記載しています（英語）。

## インストール

Claude Code の場合、本リポジトリからプラグインをインストールします。

```
/plugin install doc2site --marketplace chenyihang98-pixel/agent-skills
```

Codex の場合、`plugins/doc2site/skills/doc2site` フォルダーを `~/.agents/skills/`、またはリポジトリ内の `.agents/skills/` にコピーします。本リポジトリをプラグインの配布元として追加することもできます。

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

Python 3.10 以降が必要です。ほかの依存関係は不要で、生成時にネットワークは使用しません。

## 使い方

エージェントに、普段の言葉で依頼します。名前を指定して呼び出すこともできます。Claude Code では `/doc2site:doc2site`、Codex では `$doc2site` と入力します。

依頼の例：

- フォルダーに複数の Markdown ファイルがある場合：「この資料をサイトにして」
- 長い文章をチャットに貼り付けた場合：「次の文章を、検索できるページにまとめて」
- 別の言語で依頼する場合：“Make a site from these docs.”。ページの画面表記は、依頼に使用した言語に合わせて表示されます

パッケージを手作業で作成し、スクリプトを直接実行することもできます。[examples/skill-intro](examples/skill-intro) はそのサンプルです。リポジトリのルートで次のコマンドを実行します。

```
python plugins/doc2site/skills/doc2site/scripts/build.py plugins/doc2site/examples/skill-intro -o out
```

## 既知の問題

- 数式は一部の記法にのみ対応しています。`aligned` などの環境や独自定義のコマンドには対応しておらず、該当する数式は元のコードのまま表示します
- 数式の表示品質は、端末にインストールされている数式フォントに依存します
- PDF と Word はエージェントが読み取るため、精度はエージェントの能力に依存します。この部分は原文との照合ができません
- 古いブラウザーでは数式を表示できません

## 実行内容とアクセス範囲

本プラグインに含まれるのはスキル 1 つのみです。フック、MCP サーバー、コマンド、サブエージェントは含みません。

- **スクリプト**：エージェントが、ローカルの Python で `skills/doc2site/scripts/build.py` を実行します。スクリプトは、パッケージと `site.json` で指定された原文ファイルを読み取り、出力フォルダーに `index.html` を書き出します。画像の合計が 15 MB を超える場合は、`images/` フォルダーも書き出します。使用するのは Python の標準ライブラリと、[THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) に記載した同梱ライブラリ 2 つのみです。ネットワークへのアクセスや、ほかのプログラムの起動は行いません。
- **エージェント**：スキルの指示に従い、ユーザーが指定した文書を読み取り、その隣の `doc2site-out` フォルダーにパッケージとページを書き出します。文書が画像を URL で参照している場合、可能であればその画像をパッケージにダウンロードします。それ以外のダウンロードや、外部サービスへのデータ送信を、スキルが指示することはありません。
- **生成されたページ**：静的な HTML ファイルです。外部のリソースは読み込みません。ただし、原文が URL で参照しており、ダウンロードできなかった画像は例外です。表示設定（テーマ、文字サイズ、目次の幅と表示状態）は、ブラウザーのローカルストレージに保存されます。

## ライセンス

[MIT](LICENSE)。同梱するサードパーティ製コンポーネントは [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) に記載しています。
