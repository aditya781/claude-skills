# claude-skills

Personal [Claude Code skills](https://docs.claude.com/en/docs/claude-code/skills), kept in one repo.

Skills live in `.claude/skills/<name>/` (each has a `SKILL.md` plus optional `scripts/`, `references/`, `assets/`).
Claude Code picks them up automatically when it runs inside this folder.

## Using them from any project

Link a skill into your personal skills folder once:

```bash
mkdir -p ~/.claude/skills
ln -s "$PWD/.claude/skills/reel-editor" ~/.claude/skills/reel-editor
```

## Skills

| Skill | What it does |
|---|---|
| [reel-editor](.claude/skills/reel-editor/SKILL.md) | Short vertical promo reels (1080x1920) from your own footage, screen recordings, memes and voiceovers: captions (two-tier keyword style, text animations), hand-held phone composite of the app, hooks library, music + paired SFX, accent transitions, bundled fonts, end card. Run `bash .claude/skills/reel-editor/scripts/setup.sh` once. |

## Adding a skill

Create `.claude/skills/<name>/SKILL.md` with `name` and `description` front matter. The description decides
when Claude uses the skill, so say what it does *and* the situations it's for.
