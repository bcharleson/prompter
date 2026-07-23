# AGENTS.md — prompter

Agent entrypoint for Elgato Prompter script automation.

## What this is

`prompter` pushes plain-text / Markdown scripts into the Elgato Camera Hub Prompter library and can restart Camera Hub around writes. No official Elgato API — on-disk format via vendored PrompterKit.

Not a camera recorder. Pair with `sonycam` + `screcord`.

## Read these skills

| Skill | When |
|-------|------|
| [`.cursor/skills/prompter/SKILL.md`](.cursor/skills/prompter/SKILL.md) | Push/list/pull scripts for a take |
| [`.cursor/skills/prompter-dev/SKILL.md`](.cursor/skills/prompter-dev/SKILL.md) | Change source / vendored kit |

## Quick commands

```bash
make install
prompter doctor
prompter list
prompter push ./take.md --name "Take Title" --restart
prompter hub status
```

## Non-negotiables

1. Live writes require `--restart` (or Camera Hub stopped).
2. Do not commit user script bodies, Camera Hub serials, or personal absolute paths.
3. After push+restart, confirm the script is selected on the Prompter device.
4. Prefer `--json` for agent parsing on `list` / `doctor`.

## Layout

```
prompter/           Python package + vendored PrompterKit
.cursor/skills/     Agent skills
Scripts/            helpers
Makefile            install + smoke
```
