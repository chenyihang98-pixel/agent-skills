<h3 align="center">
  <a href="README.md">简体中文</a> &nbsp;|&nbsp; <a href="README.en.md">English</a> &nbsp;|&nbsp; 日本語
</h3>

<h1 align="center">agent-skills</h1>

<p align="center"><b>AI エージェント向けのスキル集です。スキルごとに 1 つのフォルダーにまとめています。</b></p>

スキルとは、エージェント向けの手順書に、必要なスクリプトとテンプレートを添えたものです。該当する作業が発生すると、エージェントは手順書を読み込み、その内容に従って作業します。本リポジトリには自作のスキルを収録しています。

## スキル一覧

| スキル | 概要 |
|---|---|
| [doc2site](plugins/doc2site/README.ja.md) | 文書を、オフラインで開ける 1 ページの閲覧サイトに変換します。左側に目次を備え、検索とキーワードジャンプに対応し、本文は原文のまま保持します |

名前をクリックすると、使い方、しくみ、既知の問題を含む詳細を確認できます。

## インストール

スキルは個別にインストールできます。Codex の場合、`plugins/<名前>/skills/<名前>` フォルダーを `~/.agents/skills/`、またはリポジトリ内の `.agents/skills/` にコピーします。

本リポジトリをプラグインの配布元として追加し、そこから選択することもできます。

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

各スキルに固有の要件は、それぞれの紹介ページに記載しています。

## フォルダー構成

```
docs/                    デモページ
plugins/
└─ doc2site/
   ├─ README.md          紹介
   ├─ plugin.json        プラグイン定義
   ├─ skills/doc2site/   スキル本体：SKILL.md、スクリプト、テンプレート、参考資料
   └─ examples/          サンプル
```

## ライセンス

[MIT](LICENSE)。各スキルに同梱するサードパーティ製コンポーネントは、スキルのフォルダー内の `THIRD-PARTY-NOTICES.md` に記載しています。
