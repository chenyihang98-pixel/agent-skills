# 插件是什么 {key="插件"}

插件是分发用的包装：把一个或多个 skill 装进一个包，别人可以安装。

## 目录结构

```
doc2site/
├─ plugin.json
└─ skills/
   └─ doc2site/
      ├─ SKILL.md
      ├─ assets/
      ├─ references/
      └─ scripts/
```

## plugin.json {key="plugin.json"}

放在插件的根目录，写名字、版本和一句描述。

```json
{
  "name": "doc2site",
  "version": "0.1.0",
  "description": "把文档做成一个单页的阅读网站"
}
```

## 什么时候需要

1. 只是自己用：不需要，一个 skill 文件夹就够了。
2. 放在 GitHub 上公开：不需要。
3. 提交到插件目录，让别人安装：需要。

skill 本身只要一份 SKILL.md，不用打包。
