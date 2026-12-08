<h3 align="center">
  <a href="README.md">简体中文</a> &nbsp;|&nbsp; <a href="README.en.md">English</a> &nbsp;|&nbsp; 日本語
</h3>

<h1 align="center">agent-skills</h1>

<p align="center"><b>AI エージェント用のスキル集。1 つのスキルが 1 つのフォルダーです。</b></p>

スキルは、エージェントに読ませる手順書です。必要なスクリプトやテンプレートも一緒に入っています。該当する作業が来ると、エージェントはこの手順書を読んで、そのとおりに進めます。ここには自分で作ったものを置いています。

## スキル一覧

| スキル | 内容 |
|---|---|
| [doc2site](plugins/doc2site/README.ja.md) | 文書を、オフラインで開ける 1 ページの閲覧サイトにします。左に目次、検索とキーワードジャンプ付きで、本文は元の文章のままです |

名前をクリックすると、使い方、しくみ、既知の問題を確認できます。

## インストール

スキルは 1 つずつ入れられます。Codex では、`plugins/<名前>/skills/<名前>` フォルダーを `~/.agents/skills/` か、リポジトリ内の `.agents/skills/` にコピーします。

このリポジトリをプラグインの配布元として追加し、そこから選ぶこともできます。

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

スキルごとに必要なものは、それぞれの紹介ページに書いてあります。

## フォルダー構成

```
plugins/
└─ doc2site/
   ├─ README.md          紹介
   ├─ plugin.json        プラグインとして配布するときの定義
   ├─ skills/doc2site/   スキル本体：SKILL.md、スクリプト、テンプレート、参考資料
   └─ examples/          サンプル
```

## ライセンス

[MIT](LICENSE)。スキルに同梱しているサードパーティ製コンポーネントは、各スキルのフォルダーにある `THIRD-PARTY-NOTICES.md` にまとめています。
