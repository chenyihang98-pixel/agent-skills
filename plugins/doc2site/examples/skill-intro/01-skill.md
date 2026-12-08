# Skill 是什么 {key="skill"}

Skill 是写给智能体看的一份说明，放在一个文件夹里。智能体遇到对应的任务时读这份说明，照着做。

> A skill is a directory containing, at minimum, a `SKILL.md` file.
>
> Agent Skills 规范

## 最少要有什么

一个文件夹，里面一份 `SKILL.md`。文件开头有两项必填。

| 项 | 要求 |
|---|---|
| `name` | 1 到 64 个字符，只用小写字母、数字和连字符，和文件夹同名 |
| `description` | 1 到 1024 个字符，写清楚做什么、什么时候用 |

```
---
name: doc2site
description: 把文档做成一个单页的阅读网站。
---

# 文档做成阅读网站
```

## 可以附带什么

三个文件夹，都是可选的。要分发给别人安装时，再包成插件。

![一个 skill 的文件夹：SKILL.md 必须有，scripts、references、assets 三个文件夹可选](images/skill-folder.svg)

### scripts/

能运行的代码。说明里写了什么时候运行，智能体才会去用。

### references/ {key="references/"}

参考文档。内容多的时候放这里，需要时再读。

### assets/ {key="assets/"}

模板和资源。这个网站的页面模板就放在这里。

#### 放什么

##### 模板

文档模板、配置模板。

##### 其他资源

- 图片
- 数据文件

## SKILL.md 写多长，内容多了以后什么时候拆到 references/ 里的别的文件 {nav="SKILL.md 写多长"}

`SKILL.md` 建议写在 500 行以内。再长就把内容拆到 references/ 里。
