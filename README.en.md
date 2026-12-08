<h3 align="center">
  <a href="README.md">简体中文</a> &nbsp;|&nbsp; English &nbsp;|&nbsp; <a href="README.ja.md">日本語</a>
</h3>

<h1 align="center">agent-skills</h1>

<p align="center"><b>Skills for AI agents. One folder per skill.</b></p>

| Skill | What it does |
|---|---|
| [doc2site](plugins/doc2site) | Turns documents into a single-page reading site that opens offline |

## doc2site

Give it PDFs, Word files, Markdown, or text pasted into the chat. You get back one web page. The table of contents on the left is built from the headings, and the body is your original text, unchanged.

What the page has:

- **Table of contents**: follows the heading levels, every level can be collapsed, and the width can be dragged
- **Search**: across all documents
- **Keyword jumps**: when the body mentions a keyword from a heading, click it to jump there; a button at the bottom right takes you back
- **Formulas**: formulas written as code are typeset; click one to see its source
- **Text size** and **light / dark**
- Button labels in Chinese, English or Japanese

The page is a single HTML file. It works without a network connection and can be sent to someone as is.

### How it works

Two steps.

1. The agent turns what you gave it into a document package: a few Markdown files and a `site.json`. Splitting into sections, writing headings and choosing keywords all happen here.
2. A script checks the package and generates the page from it.

The agent never writes the page itself, so the same package always produces the same page. When the original is Markdown or plain text, the script also compares the package with the original character by character and stops if they differ.

The package format is described in [references/package.md](plugins/doc2site/skills/doc2site/references/package.md) (in Chinese).

### Install

In Codex, copy the folder `plugins/doc2site/skills/doc2site` into `~/.agents/skills/`, or into `.agents/skills/` in a repository.

You can also add this repository as a plugin source:

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

Python 3.10 or later is required. Nothing else to install, and nothing is downloaded when a page is generated.

### Use

Ask the agent to "make a site from these docs", or type `$doc2site`.

You can also write a package by hand and run the script directly. An example is included:

```
python plugins/doc2site/skills/doc2site/scripts/build.py examples/skill-intro -o out
```

### Known issues

- Only part of LaTeX is supported. Environments such as `aligned` and custom commands are not, and those formulas are shown as source code
- How formulas look depends on the math fonts on the device
- PDFs and Word files are read by the agent, so accuracy depends on the agent, and there is no original text to compare against
- Very old browsers cannot display the formulas
- `SKILL.md` and the script's messages are written in Chinese

## License

[MIT](LICENSE). Third-party components shipped with doc2site are listed in [THIRD-PARTY-NOTICES.md](plugins/doc2site/THIRD-PARTY-NOTICES.md).
