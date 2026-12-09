<h3 align="center">
  <a href="README.zh-CN.md">简体中文</a> &nbsp;|&nbsp; English &nbsp;|&nbsp; <a href="README.ja.md">日本語</a>
</h3>

<h1 align="center">agent-skills</h1>

<p align="center"><b>A collection of skills for AI agents. One folder per skill.</b></p>

A skill is a set of instructions for an agent, bundled with the scripts and templates it requires. When a matching task arises, the agent reads the instructions and follows them. This repository hosts the skills listed below.

## Skills

| Skill | Description |
|---|---|
| [doc2site](plugins/doc2site/README.md) | Converts documents into a single-page reading site that can be opened offline. Provides a table of contents, search and keyword jumps, and leaves the original text unchanged |

Select a name to view its documentation, including usage, design and known issues.

## Installation

Each skill can be installed separately.

In Claude Code, install a skill from this repository by name:

```
/plugin install <name> --marketplace chenyihang98-pixel/agent-skills
```

In Codex, copy the folder `plugins/<name>/skills/<name>` into `~/.agents/skills/`, or into `.agents/skills/` in a repository. Alternatively, add this repository as a plugin source and select skills from it:

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

Additional requirements of each skill are listed on its page.

## Repository structure

```
docs/                    demo pages
plugins/
└─ doc2site/
   ├─ README.md          documentation
   ├─ .claude-plugin/    plugin manifest (Claude Code)
   ├─ plugin.json        plugin manifest (Codex)
   ├─ skills/doc2site/   the skill itself: SKILL.md, scripts, template, reference
   └─ examples/          examples
```

## License

[MIT](LICENSE). Third-party components bundled with a skill are listed in `THIRD-PARTY-NOTICES.md` in that skill's folder.
