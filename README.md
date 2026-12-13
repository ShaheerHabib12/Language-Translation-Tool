# Wayfare: Language Translation Tool

Wayfare translates text between 20 languages right in your browser. Type or
paste text, pick a source and a target language, and the translation appears
in the next panel. You can swap the two languages, copy the result, and hear
either side read aloud.

It is a single static HTML file. There is no backend, no build step and no
API key.

**Live demo:** https://translation-theta-orpin.vercel.app

Wayfare also ships as an **agent skill** (`agent-skill/wayfare-translate`), so
AI coding agents such as Claude Code, Codex and Cursor can translate text from
the command line. See [Agent skill](#agent-skill) below.

## Features

- Translation between 20 languages: English, Urdu, Arabic, French, Spanish,
  German, Chinese, Hindi, Russian, Japanese, Korean, Italian, Portuguese,
  Turkish, Persian, Bengali, Dutch, Polish, Indonesian and Vietnamese
- Up to 4,000 characters at a time; longer text is split into pieces behind
  the scenes and joined back together
- One-click language swap, which also swaps the text in the two panels
- Copy to clipboard
- Read-aloud for both panels (Web Speech API)
- Clear messages for empty input, identical languages, network errors,
  timeouts and the free daily limit being reached
- Keyboard shortcut: **Ctrl + Enter** (or **Cmd + Enter** on a Mac) translates
- Responsive layout for desktop and mobile, with screen-reader labels

## How it works

Wayfare sends the text to the free
[MyMemory Translation API](https://mymemory.translated.net/). MyMemory
accepts at most 500 bytes of text per request, so Wayfare splits longer input
at sentence or word boundaries, translates each piece in turn and joins the
results. Read-aloud uses the voices built into your browser, so the languages
you can hear depend on your browser and operating system.

## Run it locally

1. Clone the repository:

   ```bash
   git clone https://github.com/ShaheerHabib12/Language-Translation-Tool.git
   cd Language-Translation-Tool
   ```

2. Open `index.html` in a modern browser (Chrome, Edge or Firefox). That's it.

If your browser blocks requests from a file opened straight from disk, serve
the folder instead and open http://localhost:8000:

```bash
python -m http.server 8000
```

## Usage

1. Type or paste text into the **Departure** panel.
2. Choose the source and target languages.
3. Click **Translate**. The result appears in the **Arrival** panel.
4. Use the buttons under each panel to listen, copy or clear.

## Agent skill

The `agent-skill/wayfare-translate` folder packages Wayfare's translation as
a skill that an AI agent can run:

```
agent-skill/wayfare-translate/
├── SKILL.md              # tells the agent when and how to translate
└── scripts/
    └── translate.py      # command-line translator (Python 3, standard library only)
```

You can also use the script on its own:

```bash
python3 agent-skill/wayfare-translate/scripts/translate.py --from en --to ur "Where is the train station?"
python3 agent-skill/wayfare-translate/scripts/translate.py --list
```

To make the zip that a skill marketplace expects (with `SKILL.md` inside),
run one of these from the repository root:

```bash
# macOS / Linux
cd agent-skill && zip -r ../wayfare-translate.zip wayfare-translate && cd ..
```

```powershell
# Windows PowerShell
Compress-Archive -Path agent-skill\wayfare-translate -DestinationPath wayfare-translate.zip
```

## Project structure

```
.
├── index.html            # the whole web app (HTML, CSS and JavaScript)
├── agent-skill/          # the agent skill package
└── README.md
```

## Technologies

- HTML5, CSS3 and vanilla JavaScript, in one file
- [MyMemory Translation API](https://mymemory.translated.net/) for translation
- Web Speech API (`SpeechSynthesis`) for read-aloud
- Clipboard API for copying
- Python 3 standard library for the agent skill script

## Limitations

- MyMemory has a free daily limit on how much text it translates. When it's
  reached, Wayfare says so and you can try again later.
- Translations come from MyMemory's translation memory and machine
  translation, so check anything important with a fluent speaker.
- Text you translate is sent to MyMemory, so avoid pasting anything private.

## Background

Wayfare was first built for Task 1 of the CodeAlpha Artificial Intelligence
Internship.

## Author

**Muhammad Shaheer Habib**, BSc (Hons) Computer Science, University of Portsmouth
GitHub: [@ShaheerHabib12](https://github.com/ShaheerHabib12)
