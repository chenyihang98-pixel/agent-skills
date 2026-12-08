<h3 align="center">
  简体中文 &nbsp;|&nbsp; <a href="README.en.md">English</a> &nbsp;|&nbsp; <a href="README.ja.md">日本語</a>
</h3>

<h1 align="center">agent-skills</h1>

<p align="center"><b>给智能体用的 skill，一个 skill 一个文件夹。</b></p>

| skill | 做什么 |
|---|---|
| [doc2site](plugins/doc2site) | 把文档做成一个能离线打开的单页阅读网站 |

## doc2site

给它 PDF、Word、Markdown，或者直接贴一段文字，拿回一个网页文件。左边是按标题生成的目录，正文是原文，字不改。

页面上有这些：

- **目录**：按标题的层级排，每一级都能收起，宽度可以拖
- **搜索**：全部文档一起搜
- **关键词跳转**：正文里出现某个标题的关键词，点一下跳过去，右下角能返回
- **公式**：用代码写的公式会排好版，点一下能看到原来的代码
- **字号**和**白天夜间**
- 按钮的文字有中文、英文、日文

页面是一个 HTML 文件，不联网也能看，可以直接发给别人。

### 怎么做的

分两步。

1. 智能体把你给的东西整理成一个文档包：几份 Markdown，加一个 `site.json`。分节、起标题、定关键词，都在这一步。
2. 脚本检查文档包，再照着它生成页面。

页面的代码不经智能体的手，同一个文档包每次生成的页面都一样。原文是 Markdown 或纯文本时，脚本还会拿文档包和原文逐字比，对不上就停下。

文档包的写法在 [references/package.md](plugins/doc2site/skills/doc2site/references/package.md)。

### 安装

Codex 里，把 `plugins/doc2site/skills/doc2site` 这个文件夹拷到 `~/.agents/skills/`，或者拷到某个仓库的 `.agents/skills/`。

也可以把这个仓库整个加成插件源：

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

需要 Python 3.10 以上。不用装别的东西，生成时不联网。

### 用

对智能体说「把这些文档做成网站」，或者输入 `$doc2site`。

也可以自己写文档包，直接运行脚本。仓库里带了一个例子：

```
python plugins/doc2site/skills/doc2site/scripts/build.py examples/skill-intro -o out
```

### 已知问题

- 公式只认一部分写法。`aligned` 这类环境和自定义命令不认，页面上原样显示成代码
- 公式排得好不好看，取决于设备上的数学字体
- PDF、Word 靠智能体来读，读得准不准看它的能力，这部分没有原文可以比
- 很老的浏览器显示不了公式

## 许可

[MIT](LICENSE)。doc2site 带的第三方组件见 [THIRD-PARTY-NOTICES.md](plugins/doc2site/THIRD-PARTY-NOTICES.md)。
