---
description: A request in Japanese produces a page with Japanese interface text and a reply with the Japanese labels.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill]
---

次の文書をサイトにしてください。

````markdown
# 図書室の利用案内

## 開室時間

平日は 9 時から 18 時まで、土曜日は 10 時から 16 時まで開室しています。日曜日と祝日は休室です。

## 貸出

一度に借りられるのは 6 点までです。貸出期間は 2 週間で、予約が入っていなければ 1 回だけ延長できます。

## 返却

返却は窓口のほか、入口横の返却ポストでも受け付けています。
````
