# prompter

Agent-native CLI for **Elgato Prompter** scripts. Pushes plain `.txt` / `.md` into the Camera Hub library, lists/exports scripts, and can restart Camera Hub around writes.

There is no official Elgato Prompter API. This tool wraps the on-disk Camera Hub format via a vendored copy of [PrompterKit](https://github.com/snapsynapse/prompter-kit) (MIT).

Pair with:
- [`sonycam`](https://github.com/bcharleson/sonycam) — Sony Alpha REC / liveview / pull
- [`screcord`](https://github.com/bcharleson/screcord) — macOS screen / B-roll capture

## Prerequisites

- macOS
- [Elgato Camera Hub](https://www.elgato.com/camera-hub) installed
- Python 3.10+

## Install

```bash
git clone https://github.com/bcharleson/prompter.git
cd prompter
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e .
ln -sf "$(pwd)/.venv/bin/prompter" ~/.local/bin/prompter
```

Or: `make install`

## Quick start

```bash
prompter doctor
prompter list
prompter hub status

# Camera Hub must not hold the files open during writes:
prompter push ./script.md --name "My Take" --restart

prompter pull --name "My Take" -o ./exported.txt
prompter show --name "My Take"
```

## Commands

| Command | Purpose |
|---------|---------|
| `prompter doctor` | Library / Camera Hub health |
| `prompter list` | Registered scripts |
| `prompter push FILE --name NAME [--restart]` | Import script (use `--restart` live) |
| `prompter pull --name NAME -o FILE` | Export script to text |
| `prompter show --name NAME` | Print script to stdout |
| `prompter hub status\|start\|stop\|restart` | Camera Hub lifecycle |

## Agent entry

- [`AGENTS.md`](AGENTS.md)
- [`.cursor/skills/prompter/`](.cursor/skills/prompter/)
- [`.cursor/skills/prompter-dev/`](.cursor/skills/prompter-dev/)

## Notes

- Prefer `--restart` on every live `push`. Camera Hub overwrites disk state on quit if it stayed open during the write.
- After relaunch, select the script on the Prompter if it isn’t already active.
- Markdown formatting is stripped on import (PrompterKit behavior).

## License

MIT — see [`LICENSE`](LICENSE).

Vendored PrompterKit remains MIT; see [`THIRD_PARTY_PROMPTERKIT_LICENSE`](THIRD_PARTY_PROMPTERKIT_LICENSE).
