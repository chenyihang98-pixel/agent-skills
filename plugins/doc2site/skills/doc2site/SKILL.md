---
name: doc2site
description: Turns one or more of the user's documents, or a long text without sections, into a single-page reading site with the original text unchanged. The page has a table of contents built from the headings, search, jumps from heading keywords, text-size control and light and dark modes. Use this skill whenever the user wants documents, notes, lecture scripts, manuals or reference material made into a site, a web page, a docs site or a study page, or wants a page that can be searched and browsed, even when the word “site” is not used. Typical requests are “make a site from these docs”, “turn my notes into a browsable page”, “把这些文档做成网站”, “把我的笔记整理成一个网页”, “この資料をサイトにして” and “ドキュメントを読みやすいページにまとめて”. Not for product websites, landing pages, applications with login or an admin area, or slides, and not for tasks that rewrite, summarize or translate the original text.
---

# Turning documents into a reading site

The user may provide anything: PDF, Word, Markdown, or text pasted into the conversation. First organize it into a well-formed **document package**, then run the script, which generates the page from the package. You do not write the page code.

## Workflow

Start working directly. Do not first describe what you intend to do.

1. Read everything the user provided. If something cannot be read, say so. Do not guess or invent content
2. Create an output folder. If the user did not specify a location, put it next to their documents and name it `doc2site-out`. Write the document package in its `package/` subfolder
3. Check the package with the script. It is `scripts/build.py` in this skill's folder, the folder that contains this `SKILL.md`. With `--check` it validates the package and generates nothing:

   ```
   python <skill folder>/scripts/build.py doc2site-out/package --check
   ```

4. When the script prints errors, fix the package as the messages say and check again until it passes. See “Rules for fixing errors”
5. When the output lists long headings without `nav`, review each of them as “Short titles in the table of contents” describes, and check again after any change. Go on when the check passes and every listed heading has been reviewed. Headings may remain in the list
6. Generate the page:

   ```
   python <skill folder>/scripts/build.py doc2site-out/package -o doc2site-out/site
   ```

7. Tell the user, following “The reply on delivery”

The script requires Python 3.10 or later. It needs nothing else installed and does not use the network. If Python is not available, stop and tell the user. Do not write the page by hand.

If the output folder already contains `index.html`, the script does not overwrite it. Ask the user first, and add `--force` only after they agree.

## The document package

```
package/
├─ site.json     site name, interface language, order of the documents
├─ 01-xxx.md     one file per document
├─ 02-yyy.md
└─ images/       images used in the documents
```

The full format is in `references/package.md`. Read it once before first use. Key points:

- One Markdown file per document, encoded in UTF-8
- Each file begins with exactly one level-1 heading, which is the name of the document
- Subheadings go down one level at a time, without skipping a level. The table of contents is generated from these headings
- A heading line may end with annotations: `{key="term1|term2" nav="short title" made}`
- The original text is not changed, and its order is kept

Set `lang` in `site.json` to the language the user is using with you: `zh-CN` for Chinese, `ja` for Japanese, `en` for any other language. The interface text of the page and the output of the script follow it. The body is not translated.

## Rules for organizing

### The original text

- When the source is Markdown or plain text, put it into the package by **copying the file**, then change only the heading lines. Do not retype the text
- In `site.json`, give each document a `source`: the path of the file the user provided, at the place where the user put it. It is not a copy you made, and it is never a file inside the package. The script compares the package with it character by character, and reports an error when `source` points inside the package
- When one file contains several level-1 headings, split it into one document per level-1 heading. A single very long document may also be split at its highest level of subheadings. Documents split from the same file all take that file as their `source`

### Text without headings

- Divide the text into parts by content. Make each part a document and give it a title. Within each document, divide the text into sections by content and give each a heading
- Every heading you add carries `made`
- Write headings in the language of the original, using its words as far as possible
- Add headings only. The original text is not changed, and its order is kept

### Short titles in the table of contents

The table of contents shows the original headings. A heading that does not fit wraps by itself, and the reader can drag the table of contents wider. None of this needs your attention.

Write a short title only for a long heading: one whose width, as the script measures it, is more than 48. Put the short form in `nav`. The table of contents then shows the short form, and the heading in the body stays unchanged. Do not write `nav` for a heading whose width is 48 or less.

Width is counted over the heading as it is displayed, without the `#` marks, the annotation in braces, and Markdown marks such as `**`:

- A CJK character, a kana or a full-width symbol counts 2
- Every other character counts 1: letters, digits, punctuation marks, and spaces
- For text without characters of the first kind, the width is therefore the length of the text as a string, spaces included

| Text | Width | How it adds up |
|---|---|---|
| `What is a token in an LLM?` | 26 | 19 letters, 6 spaces, 1 question mark |
| `prompts and prompt engineering` | 30 | 27 letters, 3 spaces |
| `2.3 上下文窗口` | 14 | `2.3` is 3, the space is 1, the five CJK characters are 10 |

Do not rely on a count made by eye. The script measures every heading and every `nav` in this way and prints the widths it measured. Its measurement decides.

A short title is made by deleting from the original heading, not by writing a new one:

- Delete only, never substitute. Everything kept comes from the original heading, in the same order. No translation, no synonyms, no change in how numbers are written. A word in Latin script is either kept whole or deleted whole. Capitalization is kept as it is: a short title may begin with a lowercase letter, also after a number
- A number at the start of the heading (`2.3`, `5.`, `①`) is kept as it is
- Keep the words that identify the section and distinguish it from the neighbouring headings. Negations, the objects of a comparison and key qualifiers must not be deleted
- The result must read naturally as a heading. A noun phrase is acceptable, and so is a list whose items are joined by commas or “and”. A complete sentence is not required. Do not leave disconnected keywords or an unfinished construction
- The width of the short title itself is at most 28, counted in the same way, spaces included
- If deletion does not give a short title that meets all of these rules, do not write `nav`. The table of contents shows the full heading

```markdown
# What is a token in an LLM? A plain explanation, from how it works to API pricing and cost reduction {nav="What is a token in an LLM?"}
## 4.4 Reinforcement learning with a reward model
```

The first heading has a width of 99, which is more than 48, so it has a short title, and the width of the short title is 26. The second has a width of 46 (37 letters, 2 digits, 6 spaces, 1 full stop), which is not more than 48, so it has none.

For the heading `4. The differences between monthly and annual billing plans`, `4. monthly and annual plans` is a readable short title. `4. monthly annual plans` is not: deleting “and” leaves disconnected keywords.

After each check, read what the output says about widths:

- The output lists every long heading that has no `nav`, with the width the script measured. For each of them, add `nav` when deletion gives a short title that meets all the rules above. Otherwise leave the heading without `nav`. A heading you have reviewed may stay in the list
- An error that a `nav` is too long gives its measured width and the limit. Shorten it only if the result still meets all the other rules. Otherwise remove the `nav`
- An error that a heading is not long gives its measured width, which is 48 or less. Remove the `nav`

Headings you add (those with `made`) are written short from the start, with a width of at most 28 counted in the same way, spaces included, and have no `nav`.

### Keywords

Jumps go only to headings. You do not add links in the body. The script adds them by fixed rules. Your only task is to write, on each heading worth jumping to, its keywords.

```markdown
## plugin.json {key="plugin.json"}
### SE (Squeeze-and-Excitation): channel reweighting {key="SE|Squeeze-and-Excitation"}
```

- A keyword must be text from that heading, exactly as written there. Separate several keywords with `|`
- Before writing a keyword, ask: when a reader sees this term elsewhere and clicks it, will they immediately find a focused explanation of it in that section? Write it only if so
- Write only specific terms: technical terms, names, file names, abbreviations. Do not write words that appear everywhere, such as “overview”, “process”, “method” or “problem”
- Do not write terms that the whole set of documents is about, even when they are technical terms. In a set of documents about LLMs, “LLM” and “token” appear in almost every section and do not need a jump from each of them
- When both the title of a document and one of its sections cover the term, write it on the section
- The script counts how many sections jump to each heading. Above the limit it reports an error and lists the keywords responsible. Remove the ones that are too broad
- At least two characters
- A keyword is written on one heading only. If two headings both want the same term, write it on neither
- Headings you add (those with `made`) follow one more rule: the keyword must appear, exactly as written, in the original text of that section. Do not change a heading in order to obtain a keyword

### Images and tables

- Use original images as they are: no redrawing, compression, cropping or change of format, and no replacing an image with a paragraph of text
- Copy image files referenced by the source into `images/` unchanged. For images stored inside Word or PDF files, extract the original image. A chart drawn inside a PDF has no original image to extract, so capture that region at high resolution
- Convert an image to PNG only when browsers cannot display its format
- When the source references an image by a web address, download it into `images/` if that is possible and change the reference to the local file. If it cannot be downloaded, keep the original address and report on delivery that these images require a network connection
- Images written as HTML tags in the source (`<img src="…" alt="…">`) are kept as they are. The script displays them as images. Their addresses are handled like those of other images
- An image stays at its position in the source, and its caption is kept as it is
- Convert a table to a Markdown table when that can be done accurately. A table with merged cells or a complex structure that cannot be converted accurately is captured whole as an image, not forced into Markdown

### Formulas

- Formulas written as code are written inline as `$…$`, and on their own lines with a `$$` line above and below the formula
- A real dollar sign in the body is written `\$`
- Not one character of the formula code is changed. Do not rewrite a formula in another notation, and do not write MathML yourself
- Formulas already typeset in a PDF or Word file are captured as images, not retyped

### Code and links

- Code goes into a code block unchanged, with its spaces and indentation
- External URLs are kept as they are
- A link to another document in the package is written with the file name of that document, such as `[see the second document](02-yyy.md)`
- A link to some other file on the user's computer cannot be opened from the page. The script keeps only its text

### Within your capability

- For scans and text inside images, recognize the text if you can do so yourself. If you cannot, say so
- Recognized text has no source to be compared with. On delivery, state which documents were obtained by recognition
- Do not install software on your own in order to read a file. Ask the user first

## Rules for fixing errors

- Resolve the errors the script reports only by changing what you added: the headings you wrote, the annotations on headings, `site.json`, and where images are placed
- Never change a character of the original text. When the script says the package does not match the source, the original text has been altered. Restore it
- If an error cannot be resolved this way, stop and tell the user which one

## Add no words of your own

The page contains only two kinds of text: the user's original text, and the interface text built into the page. You write only three things: the site name, headings for text that has none, and short titles for the table of contents.

Do not add any of the following to the package:

- An introduction at the start, a summary at the end, or a recap for each section
- Explanations of purpose: what the page is for, why a section matters, how to use the page
- Assurances, such as “content verified”, “the original is fully preserved” or “safe to use”
- Reminders and disclaimers, such as “note”, “tip” or “for reference only”
- Traces of generation, such as “generated by AI” or “automatically organized”, the time of generation, or the name of a tool
- Emoji, bold text or exclamation marks that are not in the original

Headings you add:

- State only what the section is about, in the words of the original
- Do not use words such as “comprehensive”, “in-depth”, “ultimate guide”, “demystified” or “everything you need to know”
- Do not attach a subtitle with a colon

## The reply on delivery

The script prints its output in the language of `lang`, and the reply uses the same language and the same labels:

| `lang` | Page | Gap | No page |
|---|---|---|---|
| `en` | `Page:` | `Incomplete:` | `No page generated:` |
| `zh-CN` | `页面：` | `未完成：` | `未生成页面：` |
| `ja` | `ページ：` | `未完了：` | `ページ未生成：` |

When the page has been generated, the reply has this form:

```
Page: <a path or link the user can open>
Incomplete: <document> "<section>": <what is missing, its effect on reading, and the confirmed cause>.
```

- Copy every line of the script's output that begins with the gap label into the reply unchanged, one gap per line
- Add the gaps the script cannot know, in the same form: files that could not be read, images that could not be extracted, documents obtained by recognition
- State only confirmed causes. Leave out anything that has not been confirmed
- When there are no gaps, the reply is the page line alone

When no page has been generated, the reply has this form:

```
No page generated: <the rule that could not be satisfied>.
```

A page left in the output folder by an earlier run is not the result of this run. Do not give it to the user.

The reply contains only the lines above. Say where the document package is only if the user asks.
