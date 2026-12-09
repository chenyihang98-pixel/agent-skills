---
description: Two Markdown documents given in the conversation are made into a site.
tags: [smoke]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill]
---

Make these two documents into a site.

File `brewing.md`:

````markdown
# Pour-over coffee

## Equipment

A dripper, paper filters, a kettle with a narrow spout, a scale and a timer are enough. Rinse the paper with hot water before use so that it does not flavour the cup.

## Ratio and grind

| Coffee | Water | Grind |
|---|---|---|
| 15 g | 250 g | Medium-fine |
| 30 g | 500 g | Medium |

## The bloom

Pour twice the weight of the coffee in water and wait 30 seconds. Fresh beans release gas during this pause, and skipping it leaves dry pockets in the bed.

## Pouring in stages, and how the total brew time tells you whether to change the grind

Add the rest of the water in three pours. If the brew finishes in under two and a half minutes, grind finer. If it takes longer than three and a half, grind coarser.
````

File `storage.md`:

````markdown
# Storing beans

## Containers

Keep beans in an opaque, airtight container at room temperature. Write the roast date on every bag as soon as it is opened.

## Freezing

Freeze only what will not be used within three weeks, in small sealed portions. Do not refreeze. The bloom matters less with frozen beans, because they have lost most of their gas.
````
