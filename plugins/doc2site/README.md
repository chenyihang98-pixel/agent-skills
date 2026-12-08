<h3 align="center">
  简体中文 &nbsp;|&nbsp; <a href="README.en.md">English</a> &nbsp;|&nbsp; <a href="README.ja.md">日本語</a>
</h3>

<h1 align="center">doc2site</h1>

<p align="center"><b>将文档生成为可离线打开的单页阅读网站。</b></p>

<p align="center"><a href="../../README.md">agent-skills</a> 中的一个 skill</p>

<p align="center">
  <img src="images/demo.png" alt="doc2site 生成的页面" width="880">
</p>

输入 PDF、Word、Markdown 或直接粘贴的文字，输出一个网页文件。左侧为根据标题生成的目录，正文为原文，不作改动。

页面功能：

- **目录**：按标题层级排列，各级均可收起，宽度可拖动调整
- **搜索**：在全部文档中搜索
- **关键词跳转**：正文中出现某个标题的关键词时，点击即可跳转到该标题，并可通过右下角的按钮返回
- **公式**：以代码编写的公式会排版显示，点击可查看原始代码
- **字号**调整和**白天 / 夜间**切换
- 界面文字支持中文、英文、日文

页面为单个 HTML 文件，无需联网即可查看，可直接发送给他人。

## 演示

以七篇介绍 LLM 的文章为输入，向智能体提出「把这七篇文档做成一个网站」，在两个模型上各运行一次，生成的页面如下：

| 模型 | 页面 |
|---|---|
| `claude-sonnet-5-5` | [打开](https://chenyihang98-pixel.github.io/agent-skills/doc2site/claude/) |
| `gpt-6.2-sol` | [打开](https://chenyihang98-pixel.github.io/agent-skills/doc2site/gpt/) |

两个页面的正文相同。网站名称和关键词由模型各自确定。

## 工作方式

分为两步：

1. 智能体将输入的内容整理为文档包，由若干 Markdown 文件和一个 `site.json` 组成。分节、拟定标题、选定关键词均在这一步完成。
2. 脚本检查文档包，并据此生成页面。

页面代码不由智能体编写，同一文档包每次生成的页面完全相同。原文为 Markdown 或纯文本时，脚本还会将文档包与原文逐字比对，不一致时停止生成。

文档包的格式见 [references/package.md](skills/doc2site/references/package.md)。

## 安装

在 Codex 中，将 `plugins/doc2site/skills/doc2site` 文件夹复制到 `~/.agents/skills/`，或复制到某个仓库的 `.agents/skills/`。

也可以将本仓库添加为插件源：

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

需要 Python 3.10 或更高版本。无需安装其他依赖，生成过程无需联网。

## 使用

向智能体提出「把这些文档做成网站」，或输入 `$doc2site`。

也可以手动编写文档包，并直接运行脚本。[examples/skill-intro](examples/skill-intro) 为示例，在仓库根目录运行：

```
python plugins/doc2site/skills/doc2site/scripts/build.py plugins/doc2site/examples/skill-intro -o out
```

## 已知问题

- 公式仅支持部分写法。`aligned` 等环境和自定义命令不受支持，页面中显示为原始代码
- 公式的显示效果取决于设备上的数学字体
- PDF 和 Word 由智能体读取，准确程度取决于智能体的能力，这部分内容无法与原文比对
- 较旧的浏览器无法显示公式

## 许可

[MIT](../../LICENSE)。附带的第三方组件见 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。
