# wayfare-translate (agent skill)

An agent skill that translates text between 20 languages. It works with any
agent that reads `SKILL.md` files, such as Claude Code, OpenAI Codex and
Cursor.

## What's inside

| File | Purpose |
|---|---|
| `SKILL.md` | When to use the skill, the steps, options, output format and limits |
| `scripts/translate.py` | The translator: Python 3 standard library only |
| `references/languages.md` | Codes, scripts, text direction and naming tips |
| `examples/examples.md` | Worked requests and replies |

## Install

Copy this folder into your agent's skills folder, keeping the folder name:

| Agent | Your user skills folder | Project skills folder |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` or `~/.agents/skills/` | `.cursor/skills/` or `.agents/skills/` |

Folder names can change between agent versions, so check your agent's
documentation if the skill doesn't load.

Then ask your agent something like "Translate 'good morning' into Urdu".

## Use the script directly

```bash
python3 scripts/translate.py --from en --to ur "Good morning"
python3 scripts/translate.py --from en --to fr --json "Good morning"
python3 scripts/translate.py --list
```

## Configuration

None is needed. `--email` passes a contact address to MyMemory, which raises
its free daily limit.

## Privacy

Text is sent to the MyMemory service (mymemory.translated.net) to be
translated. Nothing is stored by the script.
