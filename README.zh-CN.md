<h3 align="center">
  简体中文 &nbsp;|&nbsp; <a href="README.md">English</a> &nbsp;|&nbsp; <a href="README.ja.md">日本語</a>
</h3>

<h1 align="center">agent-skills</h1>

<p align="center"><b>供智能体使用的 skill 合集，每个 skill 一个文件夹。</b></p>

Skill 是提供给智能体的一份说明，并附带所需的脚本和模板。智能体遇到对应的任务时读取说明，并按其执行。本仓库收录自制的 skill。

## Skill 列表

| Skill | 用途 |
|---|---|
| [doc2site](plugins/doc2site/README.zh-CN.md) | 将文档生成为可离线打开的单页阅读网站。左侧为目录，支持搜索和关键词跳转，不改动原文 |

点击名称查看详细介绍，包括使用方法、工作方式和已知问题。

## 安装

每个 skill 可单独安装。

在 Claude Code 中，按名称从本仓库安装：

```
/plugin install <名称> --marketplace chenyihang98-pixel/agent-skills
```

在 Codex 中，将 `plugins/<名称>/skills/<名称>` 文件夹复制到 `~/.agents/skills/`，或复制到某个仓库的 `.agents/skills/`。也可以将本仓库添加为插件源，再从中选择：

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

各 skill 的其他要求见其介绍页。

## 目录结构

```
docs/                    演示页
plugins/
└─ doc2site/
   ├─ README.md          介绍
   ├─ .claude-plugin/    插件清单（Claude Code）
   ├─ plugin.json        插件清单（Codex）
   ├─ skills/doc2site/   skill 本体：SKILL.md、脚本、模板、参考文档
   └─ examples/          示例
```

## 许可

[MIT](LICENSE)。各 skill 附带的第三方组件，列于其文件夹中的 `THIRD-PARTY-NOTICES.md`。
