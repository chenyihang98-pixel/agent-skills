<h3 align="center">
  简体中文 &nbsp;|&nbsp; <a href="README.en.md">English</a> &nbsp;|&nbsp; <a href="README.ja.md">日本語</a>
</h3>

<h1 align="center">agent-skills</h1>

<p align="center"><b>给智能体用的 skill，一个 skill 一个文件夹。</b></p>

Skill 是写给智能体看的一份说明，带着它要用的脚本和模板。智能体遇到对应的任务时读这份说明，照着做。这里放的是我自己做的。

## 有哪些

| skill | 做什么 |
|---|---|
| [doc2site](plugins/doc2site/README.md) | 把文档做成一个能离线打开的单页阅读网站。左边是目录，带搜索和关键词跳转，原文的字不改 |

点名字看详细介绍：怎么用、怎么做的、已知问题。

## 安装

每个 skill 可以单独装。Codex 里，把 `plugins/<名字>/skills/<名字>` 这个文件夹拷到 `~/.agents/skills/`，或者拷到某个仓库的 `.agents/skills/`。

也可以把这个仓库整个加成插件源，再从里面挑：

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

各个 skill 另外需要什么，写在它自己的介绍里。

## 仓库里怎么放的

```
plugins/
└─ doc2site/
   ├─ README.md          介绍
   ├─ plugin.json        打包成插件时用的说明
   ├─ skills/doc2site/   skill 本身：SKILL.md、脚本、模板、参考文档
   └─ examples/          例子
```

## 许可

[MIT](LICENSE)。skill 里带的第三方组件，写在它自己文件夹的 `THIRD-PARTY-NOTICES.md` 里。
