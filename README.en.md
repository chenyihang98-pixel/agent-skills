<h3 align="center">
  <a href="README.md">简体中文</a> &nbsp;|&nbsp; English &nbsp;|&nbsp; <a href="README.ja.md">日本語</a>
</h3>

<h1 align="center">agent-skills</h1>

<p align="center"><b>Skills for AI agents. One folder per skill.</b></p>

A skill is a set of instructions written for an agent, shipped with the scripts and templates it needs. When a matching task comes up, the agent reads the instructions and follows them. These are the ones I have made.

## Skills

| Skill | What it does |
|---|---|
| [doc2site](plugins/doc2site/README.en.md) | Turns documents into a single-page reading site that opens offline. Table of contents on the left, search, keyword jumps, and the original text left unchanged |

Click a name for the details: how to use it, how it works, and known issues.

## Install

Each skill can be installed on its own. In Codex, copy the folder `plugins/<name>/skills/<name>` into `~/.agents/skills/`, or into `.agents/skills/` in a repository.

You can also add this repository as a plugin source and pick from it:

```
codex plugin marketplace add chenyihang98-pixel/agent-skills
```

Anything else a skill needs is listed on its own page.

## Layout

```
plugins/
└─ doc2site/
   ├─ README.md          introduction
   ├─ plugin.json        manifest used when it is packaged as a plugin
   ├─ skills/doc2site/   the skill itself: SKILL.md, scripts, template, reference
   └─ examples/          examples
```

## License

[MIT](LICENSE). Third-party components shipped with a skill are listed in `THIRD-PARTY-NOTICES.md` in that skill's folder.
