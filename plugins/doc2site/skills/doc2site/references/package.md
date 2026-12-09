# The document package

## Contents

- [Overview](#overview)
- [site.json](#sitejson)
- [Documents](#documents)
  - [Headings](#headings)
  - [Annotations on headings](#annotations-on-headings)
  - [Short titles](#short-titles)
  - [Jumps](#jumps)
  - [Body](#body)
  - [Images](#images)
  - [Formulas](#formulas)
- [What the script checks](#what-the-script-checks)
- [Running the script](#running-the-script)

## Overview

A document package is a folder. It is the only input `scripts/build.py` accepts: the script validates it and generates the page from it. The same package always produces the same page.

```
package/
├─ site.json
├─ 01-xxx.md
├─ 02-yyy.md
└─ images/
   └─ fig1.png
```

The smallest valid package is a `site.json` and one Markdown file that begins with a level-1 heading.

## site.json

```json
{
  "title": "Introduction to skills",
  "lang": "en",
  "docs": [
    { "file": "01-skill.md", "source": "../../notes/skill.md" },
    { "file": "02-plugin.md", "source": "../../notes/plugin.docx" },
    "03-doc2site.md"
  ]
}
```

| Field | Required | Value |
|---|---|---|
| `title` | Yes | The name of the site |
| `lang` | Yes | The language of the interface text on the page and of the script's output: `zh-CN`, `ja` or `en` |
| `docs` | Yes | The order of the documents. Each item is a file name, or an object with `file` and `source` |
| `source` | No | The original file the document comes from: the file the user provided, not a copy. It must be outside the package folder. A relative path is resolved from the package folder. An absolute path is also accepted |

When `source` is a `.md`, `.markdown` or `.txt` file, the script compares it with the package character by character and reports an error if they differ. Other formats cannot be compared, and the output states that no comparison was made. When several documents have the same `source`, they are joined in the order of `docs` and then compared.

A `source` that points to a file inside the package folder is an error, whatever its format: a document compared with a file in the package would always match.

## Documents

- One file per document, with the extension `.md`, encoded in UTF-8
- Any file name is accepted. A leading sequence number is recommended
- The syntax is standard Markdown

### Headings

- A file begins with one level-1 heading, `# Name`, and has no other level-1 heading. It becomes a top-level entry in the table of contents
- Subheadings start at `##` and go down one level at a time without skipping a level, to `######` at the deepest
- Every heading is written on its own line, beginning with `#`. Do not use the form underlined with `===` or `---`, and do not write headings inside lists or quotations

### Annotations on headings

Annotations are written at the end of the heading line, inside braces. There are at most three, separated by spaces:

```markdown
## plugin.json {key="plugin.json"}
## How long SKILL.md should be, and when to move content into other files under references/ {nav="How long SKILL.md should be"}
## Caching {made key="Caching"}
```

| Annotation | Meaning | Rules |
|---|---|---|
| `key="term1\|term2"` | Keywords for jumps. Where the body contains one of these terms, the script turns it into a link to this heading | Must be text from this heading. At least two characters. A term may be written on one heading only. The number of sections that jump to this heading must not exceed the limit |
| `nav="short title"` | The short title shown in the table of contents | Only for a heading whose width is more than 48. Made from the heading by deletion only. A number at the start is kept. Its own width is at most 28. Width counts every character, spaces included: see “Short titles” |
| `made` | The heading is not in the original and was added during organizing | The width of the heading is at most 28, spaces included, and it has no `nav`. Each `key` must also appear in the original text of its section |

Without the braces, what remains is the original heading. A heading with `made` is an added line as a whole. Everything else in a document is original text.

### Short titles

#### Width

The limits for headings and short titles are widths. The width of a text is counted over the text as it is displayed: without the `#` marks, without the annotation in braces, and without Markdown marks such as `**` or backticks. A run of spaces is one space.

| Character | Counts |
|---|---|
| A CJK character, a kana, or a full-width symbol or punctuation mark (`，` `：` `（`) | 2 |
| Any other character: a Latin letter, a digit, a space, a half-width punctuation mark or symbol | 1 |

Spaces are counted. For text with no character from the first row, the width is the length of the text as a string, spaces included (`len(text)` in Python).

The script decides between the two rows by the Unicode East Asian Width property of each character: Wide and Fullwidth characters count 2, and every other character counts 1.

| Text | Width | How it adds up |
|---|---|---|
| `What is a token in an LLM?` | 26 | 19 letters, 6 spaces, 1 question mark |
| `prompts and prompt engineering` | 30 | 27 letters, 3 spaces |
| `4.4 Reinforcement learning with a reward model` | 46 | 37 letters, 2 digits, 6 spaces, 1 full stop |
| `2.3 上下文窗口` | 14 | `2.3` is 3, the space is 1, the five CJK characters are 10 |
| `トークンとは何か` | 16 | eight kana and CJK characters, 2 each |

The script measures every heading and every `nav` in this way. Wherever a width decides something, its output gives the value it measured. The script's measurement decides, not a count made by eye.

#### Which headings may have `nav`

The table of contents shows the original heading and wraps it when it does not fit. How much fits on one line depends on the level of the heading and on its letters: a width of roughly 24 to 29 at the default setting, and roughly 48 to 56 at the widest.

A heading is long, and may have `nav`, only when its width is more than 48. A heading whose width is exactly 48 is not long. `nav` may only be made by deleting from the heading. The script checks this as follows:

- The heading and `nav` are each split into pieces: every CJK character, kana and punctuation mark is one piece, and a Latin word or a run of digits is one piece as a whole. Whitespace is ignored in this comparison. Every piece of `nav` must be in the heading, in the same order and with the same capitalization
- When the heading begins with a number (`2.3`, `2.3.1`, `5.`, `(1)`, `①`, `第 2 章`), `nav` must begin with the same number, followed by text
- The width of `nav` itself is at most 28, spaces included. A `nav` whose width is exactly 28 is accepted

```markdown
# What is a token in an LLM? A plain explanation, from how it works to API pricing and cost reduction {nav="What is a token in an LLM?"}
```

The heading has a width of 99 and the short title a width of 26.

`{nav="Tokens and API pricing"}` is not accepted: the heading does not contain the word “Tokens”.

`{nav="What is a token in an LLM? A plain"}` is not accepted: its width is 34, which is more than 28.

#### What the script reports

A long heading without `nav` is not an error. The table of contents shows the full heading and wraps it. The script lists every such heading in its output, with the width it measured:

```
Long heading without nav (width 49, above 48): 06-mcp.md "The relationship between MCP and Function Calling"
```

For each heading in this list, add `nav` if deletion gives a short title that meets the rules in `SKILL.md`, and check again with `--check`. A heading for which it does not stays in the list.

A `nav` that is too long, a `nav` on a heading that is not long, and a heading with `made` that is too long are errors. Each error gives the measured width and the limit:

```
Error: 05-prompt.md line 1 "The basic structure of prompts and the evolution of prompt engineering": nav "prompts and prompt engineering" is still too long: its width is 30, above the limit of 28. Delete more, or omit nav if no suitable short form remains. Width counts every character, spaces and punctuation included: 1 each, and 2 for each CJK character, kana or full-width symbol
```

### Jumps

The script adds jumps to the body from the `key` annotations, by fixed rules:

- Longer terms are matched first. Latin letters and digits must form a complete word: a term inside a longer word does not match, and compounds joined by `.` or `-` are not split (`skill` does not match inside `SKILL.md`)
- Text in headings, code, table headers and existing links is left alone
- No jump is added when the target is the current section, one of its ancestors, or the current document itself
- For each target, only the first occurrence in a section becomes a jump

There is a limit on how many sections may jump to one heading: one tenth of the number of sections that have body text, and never less than 8. With 144 headings of which 131 have body text, the limit is 13. Above the limit the script reports an error and lists how many of these jumps each keyword produces. Keywords written on the same heading are counted together.

### Body

| Content | Syntax | On the page |
|---|---|---|
| Paragraphs, bold, italics, strikethrough, inline code | Standard | Displayed as usual |
| Lists, including nested lists | Standard | Displayed as usual |
| Quotations | `>` | Displayed as usual |
| Tables | Pipe tables | Scroll horizontally when too wide |
| Code blocks | A line of three backticks above and below | Displayed unchanged. Long lines scroll horizontally |
| Images | `![description](images/file-name)` | Placed on a white background |
| External links | `[text](https://…)` | Open in a new window |
| Links to another document in the package | `[text](02-yyy.md)` or `[text](02-yyy.md#text of the subheading)` | Become jumps within the page |
| Inline formulas | `$…$`, with no whitespace after the opening `$` or before the closing `$` | Typeset. Clicking a formula shows its source |
| Display formulas | A `$$` line above and below the formula | Same as above |
| A real dollar sign | `\$`. Prices such as “from $0.10 to $0.029” are not taken for formulas even without the backslash, but writing it is the safest | `$` |
| Line breaks inside tables | `<br>` | A line break |
| Images written in HTML | `<img src="images/file-name" alt="description" width="600">`, kept as in the source | Displayed as an image. `width` and `height` are kept. Other attributes are not carried into the page |
| Other HTML tags in the body | Written as they are | Displayed as text, not executed |

Anything the script does not recognize is kept as text. No text is dropped.

### Images

- Images are placed inside the package, normally in the `images/` folder, and referenced by relative paths
- Accepted formats: PNG, JPEG, GIF, WebP, SVG, BMP, AVIF
- When the source references an image by a web address, the address may be kept. The script lists these images in its output. They are visible only with a network connection
- An image tag written in HTML is treated as an image, under the same rules, when it stands on its own line (it may be wrapped in `<p>` or `<div>`) or inside a sentence. It is not recognized when it is mixed with other text in one block of HTML or wrapped in a link `<a>`. In those cases it is displayed as text

When the images total 15 MB or less, the script embeds them in the page file, and the page is a single file. Above that, they are placed in an `images/` folder next to the page. `--images embed` and `--images folder` select either behaviour explicitly.

### Formulas

The script uses a converter to turn formula code into a form browsers display directly. A formula is converted only when all of the following hold:

- The converter knows every command and environment the formula uses
- The formula defines no custom commands (`\newcommand`, `\def` and the like)
- The converter reports no error, and the result contains no unprocessed command

Otherwise the page keeps the original formula code, and the script's output lists the formula and the reason. This is not an error.

The only environments known are the matrix family: `matrix`, `pmatrix`, `bmatrix`, `Bmatrix`, `vmatrix`, `Vmatrix`, `smallmatrix`, `array`, `cases`, `align`, `split`, `substack`. `aligned`, `gather`, `equation` and others are not known, and such formulas keep their source.

## What the script checks

If any of the following does not hold, the script prints error lines and does not generate the page.

- `site.json` can be read and has `title`, `lang` and `docs`. `lang` is one of the three values
- Every file in `docs` exists, is encoded in UTF-8, and is listed once
- Every document begins with one level-1 heading and has no other
- No heading level is skipped
- `nav` is written only on a heading whose width is more than 48, is made from the heading by deletion, keeps the number, and has a width of at most 28
- A heading with `made` has a width of at most 28
- Every `key` is text from its heading, has at least two characters, and is not used by two headings
- On a heading with `made`, every `key` appears in the original text of its section
- The number of sections that jump to one heading does not exceed the limit
- Every image is inside the package, in a format browsers can display
- No `source` points to a file inside the package folder
- A document with a text-file `source` matches it character by character

The following are not counted as differences in the comparison with the source: annotations on headings, headings with `made`, the number of `#` before a heading, whitespace and line breaks, the addresses of images and links, `\$` versus `$`, and `\(…\)` versus `$…$` for formulas.

## Running the script

```
python scripts/build.py <package folder> [-o output folder] [--force] [--images auto|embed|folder] [--check]
```

- Without `-o`, the page is written to a `site/` folder next to the package
- An `index.html` already in the output folder is not overwritten unless `--force` is given
- `--check` validates only and generates nothing
- The output is printed in the language of `lang`: English, Chinese or Japanese. Messages printed before `lang` has been read are in English
- Lines beginning with `Incomplete:` (`未完成：` in Chinese, `未完了：` in Japanese) describe places where the page was generated but differs from the original: images referenced by a web address, formulas left untypeset, and links that cannot be opened and are kept as text only. Pass these lines to the user unchanged on delivery
- When no page is generated and the output folder still holds an earlier `index.html`, the output states that it is not from this run
- Python 3.10 or later is required. The script does not use the network and needs nothing else installed
