<h3 align="center">
  <a href="README.md">简体中文</a> &nbsp;|&nbsp; English &nbsp;|&nbsp; <a href="README.ja.md">日本語</a>
</h3>

<h1 align="center">doc2site</h1>

<p align="center"><b>Converts documents into a single-page reading site that can be opened offline.</b></p>

<p align="center">A skill in <a href="../../README.en.md">agent-skills</a></p>

The input is PDF, Word or Markdown files, or text pasted into the conversation. The output is a single web page. The table of contents on the left is generated from the headings, and the body is the original text, unmodified.

Page features:

- **Table of contents**: follows the heading hierarchy; every level is collapsible, and the width is adjustable by dragging
- **Search**: across all documents
- **Keyword jumps**: when the body contains a keyword of a heading, clicking it jumps to that heading; a button at the lower right returns to the previous position
- **Formulas**: formulas written as code are typeset; clicking a formula shows its source
- **Text size** adjustment and **light / dark** modes
- Interface text in Chinese, English or Japanese

The page is a single HTML file. It requires no network connection and can be shared as is.

## How it works

The process has two steps:

1. The agent organizes the input into a document package consisting of several Markdown files and a `site.json`. Sectioning, headings and keywords are determined in this step.
2. A script validates the package and generates the page from it.

The agent does not write the page code, so the same package always produces the same page. When the source is Markdown or plain text, the script also compares the package with the source character by character and stops if they differ.

The package format is documented in [references/package.md](skills/doc2site/references/package.md) (in Chinese).

## Installation

In Codex, copy the folder `plugins/doc2site/skills/doc2site` into `~/.agents/skills/`, or into `.agents/skills/` in a repository.

Alternatively, add this repository as a plugin source:

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

Python 3.10 or later is required. No other dependencies are needed, and page generation does not use the network.

## Usage

Ask the agent to "make a site from these docs", or enter `$doc2site`.

A package can also be written by hand and built directly with the script. [examples/skill-intro](examples/skill-intro) is an example. Run the following from the repository root:

```
python plugins/doc2site/skills/doc2site/scripts/build.py plugins/doc2site/examples/skill-intro -o out
```

## Known issues

- Only a subset of LaTeX is supported. Environments such as `aligned` and custom commands are not supported; such formulas are displayed as source code
- The appearance of formulas depends on the math fonts available on the device
- PDF and Word files are read by the agent, so accuracy depends on the agent's capability; this content cannot be compared with a source text
- Formulas are not displayed in very old browsers
- `SKILL.md` and the script's messages are written in Chinese

## License

[MIT](../../LICENSE). Third-party components are listed in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
