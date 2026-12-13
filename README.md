<div align="center">

# Wayfare: Language Translation Tool

**Move words between languages, in the browser or from your AI agent.**

![HTML5](https://img.shields.io/badge/Web%20app-HTML5%20%C2%B7%20CSS3%20%C2%B7%20JavaScript-e34f26)
![Python](https://img.shields.io/badge/Agent%20skill-Python%203.10%2B-3776ab)
![Languages](https://img.shields.io/badge/Languages-20-0d9488)
![Tests](https://img.shields.io/badge/Tests-28%20passing-0d9488)
![Dependencies](https://img.shields.io/badge/Dependencies-none-0d9488)
![API key](https://img.shields.io/badge/API%20key-not%20needed-d97706)
[![CI](https://github.com/ShaheerHabib12/Language-Translation-Tool/actions/workflows/ci.yml/badge.svg)](https://github.com/ShaheerHabib12/Language-Translation-Tool/actions/workflows/ci.yml)

**[Live demo](https://translation-theta-orpin.vercel.app)**

</div>

## At a glance

| Fact | Value | Where it is checked |
|---|---|---|
| Parts | A single-file web app and an agent skill for Claude Code, OpenAI Codex and Cursor | `index.html`, `agent-skill/wayfare-translate/` |
| Languages | 20, in both directions | `LANGS` in `index.html`, `LANGUAGES` in `translate.py` |
| Text per translation | Up to 4,000 characters, split into requests of at most 450 bytes (MyMemory accepts 500) | `tests/chunking.test.mjs`, `tests/test_translate.py` |
| Code size | 632 lines web app, 195 lines skill script, 132 lines packaging tool, 251 lines of tests | `wc -l` |
| Automated tests | 28 (20 Python, 8 Node), no network needed | `python -m unittest discover -s tests`, `node --test tests/*.test.mjs` |
| Dependencies | None: browser APIs, Python standard library | `index.html`, `translate.py` |
| Skill package | Passes name, description, file-type, secret and size checks; zip has one top-level folder | `python tools/package_skill.py --check` |

Every number above comes from a file or command in this repository. If a number here and the output of a command disagree, trust the command.

## Quick start

**Web app:** open `index.html` in a browser. That's it.

**Agent skill:**

```bash
python3 agent-skill/wayfare-translate/scripts/translate.py --from en --to ur "Where is the train station?"
```

## Table of contents

1. [Overview](#1-overview)
2. [Project goals](#2-project-goals)
3. [Features](#3-features)
4. [How it works](#4-how-it-works)
5. [Technology stack](#5-technology-stack)
6. [Agent skill](#6-agent-skill)
7. [Repository structure](#7-repository-structure)
8. [Getting started](#8-getting-started)
9. [Configuration](#9-configuration)
10. [Available commands](#10-available-commands)
11. [Testing](#11-testing)
12. [Development workflow](#12-development-workflow)
13. [Privacy and security notes](#13-privacy-and-security-notes)
14. [Known limitations](#14-known-limitations)
15. [Author](#15-author)
16. [Troubleshooting](#16-troubleshooting)
17. [Licence](#17-licence)

## 1. Overview

**Wayfare** translates text between 20 languages. It comes in two forms that share the same rules:

- **A web app** in one static HTML file. Type or paste text, pick two languages and read the translation, with swap, copy, download, share links, read-aloud, history and a light or dark theme. There is no backend, build step or API key.
- **An agent skill** (`agent-skill/wayfare-translate`) that lets an AI coding agent translate text by running one Python script. It follows the `SKILL.md` format used by Claude Code, OpenAI Codex, Cursor and skill marketplaces such as Agensi.

Both send text to the free [MyMemory Translation API](https://mymemory.translated.net/). Wayfare was first built for Task 1 of the CodeAlpha Artificial Intelligence Internship and has since been extended into a publishable tool.

## 2. Project goals

- Make quick translation free and instant: no sign-up, no key, no install.
- Handle real text, not just a sentence: long input is split safely under the API limit and joined back together.
- Work well for right-to-left languages such as Urdu, Arabic and Persian.
- Give AI agents a dependable, documented way to translate, with plain and JSON output and clear errors.
- Be honest about limits: machine translation, a free daily quota and a third-party service.

## 3. Features

### Web app

| Area | What you can do |
|---|---|
| Translate | 20 languages, up to 4,000 characters, with a live character count that warns near the limit |
| Long text | Split at sentence, then word, then character boundaries; progress shown as "part 2 of 5" |
| Swap | Swap the two languages and the text in both panels in one click |
| Copy, download, share | Copy the result, download it as a `.txt` file, or copy a link that opens the same text and languages |
| Read aloud | Listen to either panel with the browser's voices; press again to stop |
| History | The last 20 translations, kept in this browser only; click one to reopen it, or clear them all |
| Remembers you | Your last language pair and theme are kept between visits |
| Right-to-left text | Urdu, Arabic and Persian display in the correct direction automatically |
| Themes | Dark and light, following your system setting until you choose |
| Errors | Clear messages for empty input, identical languages, network failure, timeouts (15 s) and the daily limit |
| Accessibility | Labelled controls, visible focus, screen-reader announcements for results and status, reduced-motion support |
| Keyboard | **Ctrl + Enter** (or **Cmd + Enter**) translates |

### Agent skill

| Area | What it gives an agent |
|---|---|
| Trigger | A description that tells the agent when to load it ("Use when the user asks to translate...") |
| Script | `translate.py` with `--from`, `--to`, `--json`, `--list` and `--email`; reads an argument or standard input |
| Output | Plain text by default; a documented JSON object with `--json` |
| Errors | Exit code 1 with a one-line reason, exit code 2 for bad arguments |
| Guidance | Step-by-step instructions, an answer format, worked examples and language notes |
| Portability | Standard library only, UTF-8 output on Windows consoles, no files written |

## 4. How it works

```
┌──────────────────────────┐                          ┌──────────────────────────┐
│ Web app (index.html)      │                          │ Agent (Claude Code,      │
│ browser, no backend       │                          │ Codex, Cursor ...)        │
└────────────┬─────────────┘                          └────────────┬─────────────┘
             │ splitIntoChunks()                                     │ reads SKILL.md, runs
             │ pieces of ≤ 450 bytes                                 │ scripts/translate.py
             ▼                                                       ▼
        ┌───────────────────────────────────────────────────────────────────┐
        │ MyMemory Translation API   GET /get?q=<piece>&langpair=en|ur        │
        └───────────────────────────────────────────────────────────────────┘
             │ translated pieces, HTML entities decoded, joined in order
             ▼
        translation shown, copied, saved to history (web) or printed (skill)
```

- **Splitting.** MyMemory accepts at most 500 bytes of text per request. Non-Latin scripts use 2 to 3 bytes per character, so Wayfare measures bytes, not characters. Text is cut at sentence endings (including `。！？؟`), then spaces, then single characters, keeping each piece at 450 bytes or less. The same rule is in the web app and the skill, and both are tested with English, Urdu, Chinese and mixed text.
- **Requests.** Pieces are translated one after another so their order is kept, then joined with the original spacing.
- **Results.** HTML entities in MyMemory's replies (such as `&#39;`) are decoded. A quota warning or HTTP 429 is reported as the daily limit rather than shown as a translation.

## 5. Technology stack

| Layer | Used |
|---|---|
| Web app | HTML5, CSS3 (custom properties for theming), vanilla JavaScript |
| Browser APIs | Fetch with `AbortController`, Web Speech `SpeechSynthesis`, Clipboard, `localStorage`, `TextEncoder`, `DOMParser` |
| Fonts | Fraunces, IBM Plex Sans and IBM Plex Mono from Google Fonts |
| Translation | [MyMemory Translation API](https://mymemory.translated.net/) (free, no key) |
| Agent skill | Python 3.10+ standard library (`urllib`, `json`, `argparse`, `html`) |
| Tests | Python `unittest` with a mocked network, Node's built-in `node:test` |
| CI | GitHub Actions: Python 3.10 and 3.13, Node 22, skill check and zip build |
| Hosting | Static hosting (the live demo is on Vercel) |

## 6. Agent skill

The skill lives in `agent-skill/wayfare-translate/`:

| File | Purpose |
|---|---|
| `SKILL.md` | Frontmatter (`name`, `description`, `summary`, `version`, `tags`, `keywords`, `use_cases`), steps, options, output format, answer format, limits, privacy |
| `scripts/translate.py` | The translator, standard library only, commented for auditing |
| `references/languages.md` | Codes, scripts, text direction and common alternative names (Farsi, Mandarin, Bangla) |
| `examples/examples.md` | Six worked requests: one sentence, into English, several languages, a file, an unsupported language, the daily limit |
| `README.md` | Install and use, for people browsing the package |

### Install it in your agent

Copy the `wayfare-translate` folder into your agent's skills folder:

| Agent | User skills folder | Project skills folder |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` or `~/.agents/skills/` | `.cursor/skills/` or `.agents/skills/` |

Folder names can change between agent versions, so check your agent's documentation if the skill doesn't load. Then ask: *"Translate 'good morning' into Urdu."*

### Use the script on its own

```bash
python3 agent-skill/wayfare-translate/scripts/translate.py --from en --to ur "Good morning"
python3 agent-skill/wayfare-translate/scripts/translate.py --from fr --to en < message.txt
python3 agent-skill/wayfare-translate/scripts/translate.py --from en --to ja --json "Good morning"
python3 agent-skill/wayfare-translate/scripts/translate.py --list
```

`--json` prints:

```json
{
  "source": "en",
  "source_name": "English",
  "target": "ja",
  "target_name": "Japanese",
  "text": "Good morning",
  "translation": "<translated text>",
  "pieces": 1,
  "provider": "MyMemory"
}
```

### Package it for a marketplace

```bash
python tools/package_skill.py
```

This checks the skill (slug name that matches the folder, a "Use when..." description, valid YAML when PyYAML is installed, text files only, no symlinks, no secrets, scripts under 20 KB) and writes `dist/wayfare-translate.zip` with a single top-level `wayfare-translate/` folder and no cache or OS junk files. Agensi asks for exactly this: a zip with `SKILL.md` and valid `name` and `description` frontmatter, reviewed by an automated scan and a person. CI also builds the zip and attaches it to each run.

## 7. Repository structure

```
.
├── index.html                      the whole web app (HTML, CSS, JavaScript)
├── agent-skill/
│   └── wayfare-translate/
│       ├── SKILL.md                instructions the agent reads
│       ├── README.md
│       ├── scripts/translate.py    command-line translator
│       ├── references/languages.md
│       └── examples/examples.md
├── tools/package_skill.py          checks the skill and builds dist/wayfare-translate.zip
├── tests/
│   ├── test_translate.py           skill script: splitting, API replies, errors, CLI (mocked network)
│   ├── test_package_skill.py       skill checks and zip layout
│   └── chunking.test.mjs           the web app's splitter, read straight from index.html
├── .github/workflows/ci.yml        tests on Python 3.10 and 3.13 and Node 22, skill check, zip build
├── .gitignore
└── README.md
```

## 8. Getting started

**Requirements:** a modern browser (Chrome, Edge, Firefox or Safari). For the skill and the tests: Python **3.10+** and Node.js **18+**.

```bash
git clone https://github.com/ShaheerHabib12/Language-Translation-Tool.git
cd Language-Translation-Tool
```

Open `index.html` in your browser. If your browser blocks requests from a file opened from disk, serve the folder and open <http://localhost:8000>:

```bash
python -m http.server 8000
```

**Using the app:**

1. Type or paste text into the **Departure** panel.
2. Choose the source and target languages.
3. Click **Translate** (or press **Ctrl + Enter**). The result appears in the **Arrival** panel.
4. Use the buttons under each panel to listen, clear, copy, download or share.
5. Open an earlier translation from **Recent translations**.

## 9. Configuration

Nothing needs configuring. A few optional settings:

| Setting | Where | Effect |
|---|---|---|
| `?from=en&to=ur&text=...` | Web app address | Opens with these languages and this text (what the share button makes) |
| `wayfare-prefs`, `wayfare-theme`, `wayfare-history` | Browser `localStorage` | Last language pair, theme and the last 20 translations; cleared with **Clear history** or your browser's site data |
| `--email ADDRESS` | Skill script | Passed to MyMemory as `de`, which raises its free daily limit |

## 10. Available commands

| Command | What it does |
|---|---|
| `python -m http.server 8000` | Serve the web app locally |
| `python agent-skill/wayfare-translate/scripts/translate.py --to ur "text"` | Translate from the command line |
| `python -m unittest discover -s tests -v` | Run the 20 Python tests |
| `node --test tests/*.test.mjs` | Run the 8 web app splitter tests |
| `python tools/package_skill.py --check` | Check the agent skill |
| `python tools/package_skill.py` | Check the skill and build `dist/wayfare-translate.zip` |

## 11. Testing

All tests run without network access: the Python tests replace the HTTP call with a fake, and the Node tests load the splitter straight out of `index.html` so the tested code is the shipped code.

| Layer | Tool | What is checked |
|---|---|---|
| Splitting (web app) | `node:test` | every piece ≤ 450 bytes for English, Urdu, Chinese, mixed and line-broken text; pieces rejoin to the original; short text stays whole |
| Splitting (skill) | `unittest` | the same cases against the Python implementation |
| API replies | `unittest` + mock | HTML entities decoded, several requests for long text in order, `de` email parameter, error status, quota warning, HTTP 429, network failure |
| Input checks | `unittest` | empty text, unsupported code, identical languages, over 4,000 characters, 20 languages |
| Command line | `unittest` | plain output, JSON output, JSON error and exit code 1, `--list` |
| Packaging | `unittest` | the skill passes every check; the zip has one top-level folder with `SKILL.md` and no cache or junk files |
| CI | GitHub Actions | all of the above on every push and pull request, on Python 3.10 and 3.13 and Node 22 |

**Latest local run (Python 3.13, Node 22): 28 of 28 pass.** Live calls to MyMemory are not part of the automated tests; check a long passage by hand after a change to the splitter.

## 12. Development workflow

- `main` stays releasable; changes arrive by pull request with green CI.
- Branches: `feature/<name>`, `fix/<name>`, `docs/<topic>`.
- Keep the splitter rule the same in `index.html` and `translate.py`; both test files use the same cases.
- After changing the skill, run `python tools/package_skill.py` and test the zip in at least two agents (one of them Claude Code) before uploading it.

## 13. Privacy and security notes

- Text you translate is sent to MyMemory (mymemory.translated.net). Don't translate anything private.
- The web app has no backend, no accounts, no analytics and no cookies. History, theme and language choices stay in your browser's `localStorage`.
- Results are inserted with `textContent`, never as HTML, so a reply can't inject markup or scripts.
- The skill script reads no environment variables, writes no files, installs nothing and needs no credentials. The packaging tool scans for accidental secrets before building.
- A share link contains the text in its address, so anyone with the link can read it.

## 14. Known limitations

Stated plainly so nobody is surprised:

- Translation quality is MyMemory's: a mix of translation memory and machine translation. Check anything important with a fluent speaker.
- MyMemory has a free daily limit per user. When it's reached, Wayfare says so; passing `--email` to the skill raises the limit.
- Very long text is translated in pieces, so a sentence longer than 450 bytes is split mid-sentence, which can lower quality for that sentence.
- Read-aloud depends on the voices your browser and operating system provide; some languages may have none.
- There is no automatic language detection; choose the source language yourself.
- The automated tests do not call the live API, and the skill has not yet been tried in every agent listed above.
- There are no screenshots in this repository yet.

## 15. Author

**Muhammad Shaheer Habib**, BSc (Hons) Computer Science, University of Portsmouth

GitHub: [@ShaheerHabib12](https://github.com/ShaheerHabib12)

## 16. Troubleshooting

| Problem | Fix |
|---|---|
| "Could not translate. Check your connection" | You're offline, or the browser blocked the request from a file opened from disk. Serve the folder with `python -m http.server 8000`. |
| "The free translation limit for today has been reached" | MyMemory's daily quota is used up. Try again later, or use the skill with `--email`. |
| Read-aloud does nothing | Your system has no voice for that language. Try another browser or install a voice. |
| Urdu or Arabic prints as `?` in a Windows terminal | Use Windows Terminal, or run `chcp 65001` first. The script already switches its output to UTF-8. |
| `python3: command not found` on Windows | Use `python` or `py` instead. |
| The skill doesn't load in my agent | Check the folder is named `wayfare-translate`, `SKILL.md` is directly inside it, and it's in the skills folder your agent version reads. |
| `node --test` reports no tests | Pass the files: `node --test tests/*.test.mjs`. |

## 17. Licence

No open-source licence has been granted. All rights remain with the author unless stated otherwise.
